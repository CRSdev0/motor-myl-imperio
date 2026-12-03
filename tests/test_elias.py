"""F4 D.COMBATE / D.MOMENTOS: #086 Elías.

Un test por cláusula:

* entrada del catálogo con el texto EXACTO de la base e Indestructible;
* se puede jugar al comienzo del Bloqueo (ventana del DEFENSOR, que no tiene
  el turno);
* no puede atacar;
* puede bloquear hasta DOS Aliados, y no tres;
* no recibe el daño de los Aliados que bloquea (pero sí el de los demás);
* al bloquear, puede Robar una carta por cada Aliado al que bloquee, y no roba
  si declina.

Ambigüedad AMB-127: el DAR no cuantifica daño a Aliados (EIM-001 Q1b), así que
la cláusula «no recibe daño» se modela como que el atacante bloqueado no aporta
daño al Castillo. Interpretación de IA (EDE), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, TP, Zone, colocar, def_de, eventos, partida,
    relleno,
)
from myl.engine import GameError  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402

P0, P1 = 0, 1
ELIAS = 86
FUERTE = 33      # Enoc: Aliado de Fuerza 5
DEBIL = 158      # Aliado de Fuerza 3 (igual que Elías)
OTRO = 88        # Aliado de coste 2, sin habilidad relevante


def montar(seed: int):
    """Partida con el turno de P0 (atacante), Castillos llenos y sin ventanas."""
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.prioridad = P0
    g.state.tp = TP.VIGILIA_LIBRE
    return g


def atacar(g, atacantes, *, al_bloqueo=True):
    """Declara el ataque de ``atacantes`` (P0).

    ``al_bloqueo`` deja el punto en la DECLARACION de bloqueadores (como el
    flujo real tras cerrar la ventana); sin el, se queda en INICIO_BLOQUEO para
    probar la ventana del defensor.
    """
    for a in atacantes:
        a.turno_entrada_juego = 0
    g.state.tp = TP.DECLARAR_ATAQUE
    g._declarar_ataque([a.uid for a in atacantes])
    if al_bloqueo:
        g.state.tp = TP.DECLARAR_BLOQUEO


def resolver(g, limite=20):
    """Resuelve elecciones y ventanas de respuesta (acepta las opcionales)."""
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        g.aplicar(Action.elegir_cartas(
            tuple(e.candidatos[:max(e.minimo, 0)])))


def declinar(g, limite=20):
    """Cierra las elecciones RECHAZANDO las tareas opcionales."""
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(()))
            continue
        resolver(g)
        return


def aliado(g, definicion, jugador=P1, zona=Zone.LINEA_DEFENSA):
    return colocar(g, jugador, definicion, zona)


def con_disparadores(g, inst):
    """Registra el programa de ``inst`` como si hubiera ENTRADO EN JUEGO.

    ``colocar`` crea la copia fisica pero no pasa por la entrada real, asi que
    el registro de disparadores queda vacio (igual que las suites que activan
    habilidades de una carta colocada a mano).
    """
    g.registrar_habilidades_de(inst)
    return inst


class Elias086(PlantillaCartas):
    # ------------------------------------------------------------------
    # Entrada del catálogo / Indestructible
    # ------------------------------------------------------------------
    def test_c086_entrada_del_catalogo(self):
        e = self.assert_entrada(ELIAS, completo_carta=True)
        self.assertEqual(e["texto"], def_de(ELIAS).habilidad)
        self.assertEqual(e["momentos_jugar"], ["bloqueo_defensor"])
        self.assertEqual([c["clave"] for c in e["continuas"]],
                         ["cont:elias_bloquea_dos",
                          "cont:elias_no_recibe_dano_de_bloqueados"])
        self.assertEqual(e["restricciones"][0]["prohibe"], "atacar")
        self.assertIs(e["programa"][0]["opcional"], True)
        self.assertEqual(e["programa"][0]["evento"], "bloqueo")

    def test_c086_es_indestructible(self):
        g = montar(8601)
        elias = aliado(g, ELIAS)
        self.assertTrue(def_de(ELIAS).texto_flags & KW_INDESTRUCTIBLE)
        self.assertTrue(g.es_indestructible(elias))
        # Sobrevive a la destruccion por combate (la keyword es impresa).
        g.destruir(elias, razon="destruido_combate")
        self.assertIs(elias.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------------
    # «Puedes jugarlo al comienzo del Bloqueo»
    # ------------------------------------------------------------------
    def test_c086_se_juega_al_comienzo_del_bloqueo(self):
        g = montar(8602)
        elias = colocar(g, P1, ELIAS, Zone.MANO)
        g.state.oro_de_prueba(P1)
        atacar(g, [aliado(g, FUERTE, P0, Zone.LINEA_DEFENSA)],
               al_bloqueo=False)
        self.assertIsNone(g.state.ventana_fase)
        g.auto_avanzar()
        # La ventana es del DEFENSOR (P1), aunque el turno sea de P0.
        self.assertEqual(g.state.ventana_fase, "bloqueo")
        self.assertEqual(g.state.ventana_fase_jugador, P1)
        self.assertEqual(g.quien_decide(), P1)
        ofertas = [a for a in g.acciones_legales() if a.uid == elias.uid]
        self.assertTrue(ofertas, "Elías no se ofrece al comienzo del Bloqueo")
        g.aplicar(ofertas[0])
        self.assertIs(elias.zona, Zone.LINEA_DEFENSA)
        g.auto_avanzar()
        self.assertIs(g.state.tp, TP.DECLARAR_BLOQUEO)

    def test_c086_fuera_de_esa_ventana_no_se_ofrece(self):
        # El comienzo del Bloqueo es una ventana; ya en la declaracion de
        # bloqueadores no se puede jugar un Aliado.
        g = montar(8603)
        elias = colocar(g, P1, ELIAS, Zone.MANO)
        g.state.oro_de_prueba(P1)
        atacar(g, [aliado(g, FUERTE, P0, Zone.LINEA_DEFENSA)])
        g.state.ventana_fase = None
        g.state.tp = TP.DECLARAR_BLOQUEO
        ofertas = [a for a in g.acciones_legales(P1) if a.uid == elias.uid]
        self.assertEqual(ofertas, [])
        self.assertIs(elias.zona, Zone.MANO)

    # ------------------------------------------------------------------
    # «No puede atacar»
    # ------------------------------------------------------------------
    def test_c086_no_puede_atacar(self):
        g = montar(8604)
        elias = aliado(g, ELIAS)
        elias.turno_entrada_juego = 0
        puede, _motivo = g.puede_atacar_aliado(elias)
        self.assertFalse(puede)
        self.assertNotIn(elias, g.atacantes_posibles(P0))
        with self.assertRaises(GameError):
            g._declarar_ataque([elias.uid])
        self.assertIs(elias.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------------
    # «Puede bloquear hasta dos Aliados»
    # ------------------------------------------------------------------
    def test_c086_bloquea_hasta_dos_aliados(self):
        g = montar(8605)
        elias = con_disparadores(g, aliado(g, ELIAS))
        a1 = aliado(g, DEBIL, P0, Zone.LINEA_DEFENSA)
        a2 = aliado(g, OTRO, P0, Zone.LINEA_DEFENSA)
        self.assertEqual(g.limite_bloqueos_por_aliado(elias), 2)
        atacar(g, [a1, a2])
        declarar = [a for a in g.acciones_legales(P1) if len(a.pares) == 2]
        self.assertTrue(declarar, "no se ofrece el bloqueo doble")
        g.aplicar(declarar[0])
        declinar(g)
        self.assertEqual(g.bloqueos_de(elias.uid), [a1.uid, a2.uid])
        self.assertEqual(len(g.pares_de_bloqueo()), 2)
        entrada = [e for e in eventos(g, "declarar_bloqueo")][-1]
        self.assertEqual(len(entrada.datos["bloqueos_lista"]), 2)
        self.assertEqual(entrada.datos["bloqueos_tope"], {elias.uid: 2})

    def test_c086_no_puede_bloquear_a_tres(self):
        g = montar(8606)
        elias = aliado(g, ELIAS)
        atacantes = [aliado(g, a, P0, Zone.LINEA_DEFENSA)
                     for a in (DEBIL, OTRO, FUERTE)]
        atacar(g, atacantes)
        with self.assertRaises(GameError):
            g._declarar_bloqueo([(elias.uid, a.uid) for a in atacantes])
        # La validacion es atomica: no queda ningun bloqueo a medias.
        self.assertEqual(g.pares_de_bloqueo(), [])
        # El constructor de la accion tambien rechaza tres pares sin tope.
        with self.assertRaises(ValueError):
            Action.bloquear([(elias.uid, a.uid) for a in atacantes])

    # ------------------------------------------------------------------
    # «No recibe daño de Aliados bloqueados por este Aliado»
    # ------------------------------------------------------------------
    def test_c086_no_recibe_dano_de_los_aliados_que_bloquea(self):
        g = montar(8607)
        elias = aliado(g, ELIAS)                 # Fuerza 3
        a1 = aliado(g, FUERTE, P0, Zone.LINEA_DEFENSA)   # Fuerza 5
        atacar(g, [a1])
        castillo_antes = len(g.state.jugadores[P1].castillo)
        self.assertTrue(g.anula_dano_de_bloqueados(elias))
        g._declarar_bloqueo([(elias.uid, a1.uid)])
        declinar(g)
        g._asignar_dano()
        # El exceso 5-3 = 2 no llega al Castillo; la comparacion si destruye
        # al bloqueador (Elías sobrevive por Indestructible).
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo_antes)
        self.assertIs(elias.zona, Zone.LINEA_DEFENSA)
        self.assertIs(a1.zona, Zone.LINEA_ATAQUE)

    def test_c086_bloquea_dos_y_anula_el_dano_de_ambos(self):
        # Cada Aliado bloqueado se compara por separado contra Elías y ninguno
        # aporta dano al Castillo.
        g = montar(8611)
        elias = aliado(g, ELIAS)                 # Fuerza 3
        a1 = aliado(g, FUERTE, P0, Zone.LINEA_DEFENSA)   # Fuerza 5
        a2 = aliado(g, FUERTE, P0, Zone.LINEA_DEFENSA)   # Fuerza 5
        atacar(g, [a1, a2])
        castillo_antes = len(g.state.jugadores[P1].castillo)
        g._declarar_bloqueo([(elias.uid, a1.uid), (elias.uid, a2.uid)])
        declinar(g)
        g._asignar_dano()
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo_antes)
        # Elías pierde ambas comparaciones (5 > 3) pero es Indestructible.
        self.assertIs(elias.zona, Zone.LINEA_DEFENSA)

    def test_c086_la_proteccion_no_es_inmunidad_a_otras_habilidades(self):
        # La proteccion es solo frente al dano de combate de los bloqueados:
        # Elías sigue siendo un objetivo normal de otros efectos.
        g = montar(8612)
        elias = aliado(g, ELIAS)
        self.assertTrue(g.puede_ser_afectado(elias, fuente=None)[0])

    def test_c086_si_recibe_el_dano_de_los_que_no_bloquea(self):
        g = montar(8608)
        elias = aliado(g, ELIAS)
        bloqueado = aliado(g, FUERTE, P0, Zone.LINEA_DEFENSA)
        libre = aliado(g, DEBIL, P0, Zone.LINEA_DEFENSA)
        atacar(g, [bloqueado, libre])
        castillo_antes = len(g.state.jugadores[P1].castillo)
        g._declarar_bloqueo([(elias.uid, bloqueado.uid)])
        declinar(g)
        g._asignar_dano()
        # Solo aporta el atacante NO bloqueado por Elías (Fuerza 3).
        self.assertEqual(len(g.state.jugadores[P1].castillo),
                         castillo_antes - g.fuerza_efectiva(libre))

    def test_c086_un_bloqueador_normal_no_anula_el_dano(self):
        # Control negativo: la prevencion es de Elías, no del combate.
        g = montar(8609)
        normal = aliado(g, OTRO)                 # bloqueador sin la habilidad
        atacante = aliado(g, FUERTE, P0, Zone.LINEA_DEFENSA)
        atacar(g, [atacante])
        castillo_antes = len(g.state.jugadores[P1].castillo)
        self.assertFalse(g.anula_dano_de_bloqueados(normal))
        g._declarar_bloqueo([(normal.uid, atacante.uid)])
        g._asignar_dano()
        exceso = (g.fuerza_efectiva(atacante)
                  - g.fuerza_efectiva(normal))
        self.assertGreater(exceso, 0)
        self.assertEqual(len(g.state.jugadores[P1].castillo),
                         castillo_antes - exceso)

    # ------------------------------------------------------------------
    # «Cuando bloquee, puedes Robar una carta por cada Aliado al que bloquee»
    # ------------------------------------------------------------------
    def test_c086_roba_una_por_cada_aliado_que_bloquea(self):
        g = montar(8610)
        elias = con_disparadores(g, aliado(g, ELIAS))
        a1 = aliado(g, DEBIL, P0, Zone.LINEA_DEFENSA)
        a2 = aliado(g, OTRO, P0, Zone.LINEA_DEFENSA)
        atacar(g, [a1, a2])
        mano_antes = len(g.state.jugadores[P1].mano)
        g._declarar_bloqueo([(elias.uid, a1.uid), (elias.uid, a2.uid)])
        resolver(g)                       # acepta la disparada opcional
        self.assertEqual(len(g.state.jugadores[P1].mano), mano_antes + 2)
        calculos = eventos(g, "robar_calculo")
        self.assertEqual(calculos[-1].datos["resultado"], 2)

    def test_c086_si_declina_no_roba(self):
        g = montar(8611)
        elias = con_disparadores(g, aliado(g, ELIAS))
        a1 = aliado(g, DEBIL, P0, Zone.LINEA_DEFENSA)
        a2 = aliado(g, OTRO, P0, Zone.LINEA_DEFENSA)
        atacar(g, [a1, a2])
        mano_antes = len(g.state.jugadores[P1].mano)
        g._declarar_bloqueo([(elias.uid, a1.uid), (elias.uid, a2.uid)])
        declinar(g)                       # rechaza la disparada opcional
        self.assertEqual(len(g.state.jugadores[P1].mano), mano_antes)
        self.assertEqual(eventos(g, "robar"), [])

    def test_c086_roba_una_sola_si_bloquea_a_uno(self):
        g = montar(8612)
        elias = con_disparadores(g, aliado(g, ELIAS))
        a1 = aliado(g, DEBIL, P0, Zone.LINEA_DEFENSA)
        atacar(g, [a1])
        mano_antes = len(g.state.jugadores[P1].mano)
        g._declarar_bloqueo([(elias.uid, a1.uid)])
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano_antes + 1)
        self.assertEqual(eventos(g, "robar_calculo")[-1].datos["resultado"], 1)


if __name__ == "__main__":
    unittest.main()
