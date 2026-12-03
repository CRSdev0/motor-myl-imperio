"""F4 D.AURA2: #107 Tercer Sello.

Un test por cláusula:

* al resolver, Busca un Sello en tu Castillo y lo pone en tu Mano;
* hasta tu próximo turno, los Aliados que YA están en juego pierden 3 de
  Fuerza;
* la misma pérdida alcanza a los Aliados que ENTRAN después;
* con Fuerza 0 no pueden disparar sus habilidades (tampoco su ETB de entrada);
* después se Barajan los Aliados oponentes de Fuerza 0;
* todo caduca al comenzar TU próximo turno (no el del rival), y no alcanza a
  las cartas fuera del juego.

La pieza de motor es `aura_global_temporal`: una regla temporal en
`GameState.reglas_globales_temporales` que `Game.fuerza_efectiva` y
`continuas.puede_disparar_habilidades` consultan en cada lectura, para que
alcance también a las cartas que entran después (algo que
`modificar_fuerza(todas)` no puede hacer).

Interpretación de IA (EDE), no ruling oficial: AMB-113.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, candidatas_fixture, colocar,
    definicion_libre, def_de, partida, relleno,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
TERCER = 107
LILITH = 91        # Aliado 2/1 con ETB "Roba una": Fuerza 0 bajo la regla
PRIMER_SELLO = 169


def montar(seed=10700):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g


def resolver(g, limite=12):
    """Resuelve elecciones pendientes y ventanas de respuesta."""
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        if e.tipo.value == "orden":
            libres = [u for u in e.candidatos if u not in e.eleccion_uids]
            g.aplicar(Action.elegir_orden(libres[0]))
            continue
        g.aplicar(Action.elegir_cartas(tuple(e.eleccion_uids)
                                       or tuple(e.candidatos[:e.maximo])))


def jugar_tercer_sello(g):
    """Juega Tercer Sello desde la Mano y resuelve la carta entera."""
    t = colocar(g, P0, TERCER, Zone.MANO)
    for _ in range(def_de(TERCER).coste_oro or 0):
        g.state.oro_de_prueba(P0)
    g.state.tp = TP.VIGILIA_LIBRE
    g.aplicar(Action.jugar(t.uid))
    return t


def jugar_aliado(g, carta):
    """Juega ``carta`` (ya en la Mano de P0) por la ruta real."""
    g.state.turno_de = g.state.activo = P0
    g.state.tp = TP.VIGILIA_LIBRE
    g.state.jugadores[P0].ha_hecho_accion_en_vigilia = False
    for _ in range(def_de_coste(carta) or 0):
        g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(carta.uid))


def def_de_coste(carta) -> int:
    import myl.engine as _e

    return _e.CardDb.load().get(carta.def_id).coste_oro or 0


class TercerSello107(PlantillaCartas):
    # ------------------------------------------------------------------
    # Entrada de catálogo
    # ------------------------------------------------------------------
    def test_c107_entrada_del_catalogo(self):
        e = self.assert_entrada(TERCER, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual([p["v"] for p in res["programa"]],
                         ["buscar", "aura_global_temporal", "barajar"])
        buscar, aura, barajar = res["programa"]
        self.assertEqual(buscar["params"]["filtro"], "nombre_sello")
        self.assertEqual(buscar["params"]["origen"], "castillo_propio")
        self.assertEqual(buscar["params"]["destino"], "mano")
        self.assertEqual(aura["params"]["fuerza"], -3)
        self.assertEqual(aura["params"]["bloquea_disparo_fuerza"], 0)
        self.assertEqual(aura["params"]["duracion"], "proximo_turno")
        self.assertEqual(barajar["params"]["objetivo"], "en_juego")
        self.assertEqual(barajar["params"]["controlador"], "oponente")
        self.assertEqual(barajar["params"]["filtro"], "fuerza_0")
        self.assertTrue(barajar["params"]["todas"])
        # El texto de la entrada es el de la BD, carácter por carácter.
        self.assertEqual(e["texto"], def_de(TERCER).habilidad)

    # ------------------------------------------------------------------
    # Cláusula 1: busca un Sello en el Castillo
    # ------------------------------------------------------------------
    def test_c107_busca_un_sello_del_castillo_a_la_mano(self):
        g = montar(10701)
        sello = colocar(g, P0, PRIMER_SELLO, Zone.CASTILLO)
        jugar_tercer_sello(g)
        self.assertTrue(g.elecciones)
        e = g.elecciones[0]
        self.assertEqual(tuple(e.candidatos), (sello.uid,))
        g.aplicar(Action.elegir_cartas((sello.uid,)))
        resolver(g)
        self.assertIs(sello.zona, Zone.MANO)

    def test_c107_sin_sellos_en_el_castillo_no_busca_nada(self):
        g = montar(10702)
        # El Castillo solo tiene Aliados: ningún Sello que buscar.
        no_sello = g.state.jugadores[P0].castillo[0]
        jugar_tercer_sello(g)
        self.assertEqual(g.elecciones, [])
        resolver(g)
        self.assertIs(no_sello.zona, Zone.CASTILLO)
        # -1 (Talismán jugado) y ningún robo.
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        motivo = [e.datos.get("motivo") for e in g.state.log.events
                  if e.tipo == "buscar_resuelto"]
        self.assertIn("sin_candidatas", motivo)

    # ------------------------------------------------------------------
    # Cláusula 2: −3 a los Aliados que ya están en juego
    # ------------------------------------------------------------------
    def test_c107_los_aliados_que_ya_estan_pierden_3(self):
        g = montar(10703)
        cinco = candidatas_fixture(CardType.ALIADO, g=g, fuerza=5)[0]
        tres = candidatas_fixture(CardType.ALIADO, g=g, fuerza=3)[0]
        propio = colocar(g, P0, cinco.numero, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, cinco.numero, Zone.LINEA_DEFENSA)
        propio_debil = colocar(g, P0, tres.numero, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(propio), 5)
        self.assertEqual(g.fuerza_efectiva(rival), 5)
        self.assertEqual(g.fuerza_efectiva(propio_debil), 3)
        jugar_tercer_sello(g)
        resolver(g)
        # La pérdida alcanza a los Aliados de LOS DOS jugadores.
        self.assertEqual(g.fuerza_efectiva(propio), 2)
        self.assertEqual(g.fuerza_efectiva(rival), 2)
        # 3 − 3 = 0, y la lectura nunca es negativa.
        self.assertEqual(g.fuerza_efectiva(propio_debil), 0)

    def test_c107_la_perdida_no_hace_negativa_la_fuerza_leida(self):
        g = montar(10704)
        debil = colocar(g, P0, LILITH, Zone.LINEA_DEFENSA)   # 2 de Fuerza
        jugar_tercer_sello(g)
        resolver(g)
        self.assertEqual(g.fuerza_efectiva(debil), 0)

    # ------------------------------------------------------------------
    # Cláusula 3: −3 también a los Aliados que ENTRAN después
    # ------------------------------------------------------------------
    def test_c107_los_aliados_que_entran_despues_pierden_3(self):
        g = montar(10705)
        jugar_tercer_sello(g)
        resolver(g)
        d = definicion_libre(g, CardType.ALIADO, excluir=(TERCER, LILITH))
        base = d.fuerza or 0
        entrante = colocar(g, P0, d.numero, Zone.MANO)
        jugar_aliado(g, entrante)
        resolver(g)
        self.assertIs(entrante.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(entrante), max(0, base - 3))

    def test_c107_la_regla_no_alcanza_a_las_cartas_fuera_de_juego(self):
        g = montar(10706)
        d = definicion_libre(g, CardType.ALIADO, excluir=(TERCER, LILITH))
        base = d.fuerza or 0
        en_mano = colocar(g, P0, d.numero, Zone.MANO)
        en_cementerio = colocar(g, P0, d.numero, Zone.CEMENTERIO)
        jugar_tercer_sello(g)
        resolver(g)
        self.assertEqual(g.fuerza_efectiva(en_mano), base)
        self.assertEqual(g.fuerza_efectiva(en_cementerio), base)

    # ------------------------------------------------------------------
    # Cláusula 4: con Fuerza 0 no pueden disparar sus habilidades
    # ------------------------------------------------------------------
    def test_c107_con_fuerza_0_no_puede_disparar(self):
        g = montar(10707)
        flojo = colocar(g, P0, LILITH, Zone.LINEA_DEFENSA)   # 2 → 0
        fuerte_def = candidatas_fixture(CardType.ALIADO, g=g, fuerza=5)[0]
        fuerte = colocar(g, P0, fuerte_def.numero, Zone.LINEA_DEFENSA)
        self.assertEqual(C.puede_disparar_habilidades(g, flojo), (True, ""))
        jugar_tercer_sello(g)
        resolver(g)
        puede, motivo = C.puede_disparar_habilidades(g, flojo)
        self.assertFalse(puede)
        self.assertIn("Fuerza 0", motivo)
        # Con Fuerza 2 (5 − 3) sigue pudiendo disparar: el umbral es 0.
        self.assertEqual(C.puede_disparar_habilidades(g, fuerte), (True, ""))

    def test_c107_el_aliado_que_entra_con_fuerza_0_no_dispara_su_etb(self):
        g = montar(10708)
        jugar_tercer_sello(g)
        resolver(g)
        lilith = colocar(g, P0, LILITH, Zone.MANO)
        mano = len(g.state.jugadores[P0].mano)
        jugar_aliado(g, lilith)
        resolver(g)
        self.assertIs(lilith.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(lilith), 0)
        # Su "Cuando entra en juego, Roba una" no se dispara: no roba.
        self.assertEqual(len(g.state.jugadores[P0].mano), mano - 1)
        etb = [e for e in g.state.log.events if e.tipo == "etb_dispara"]
        self.assertTrue(etb)
        self.assertTrue(etb[-1].datos.get("suprimida"))
        self.assertIn("Fuerza 0", etb[-1].datos.get("motivo", ""))

    # ------------------------------------------------------------------
    # Cláusula 5: baraja los Aliados oponentes de Fuerza 0
    # ------------------------------------------------------------------
    def test_c107_baraja_los_aliados_oponentes_de_fuerza_0(self):
        g = montar(10709)
        tres_def = candidatas_fixture(CardType.ALIADO, g=g, fuerza=3)[0]
        cinco_def = candidatas_fixture(CardType.ALIADO, g=g, fuerza=5)[0]
        rival_flojo = colocar(g, P1, tres_def.numero, Zone.LINEA_DEFENSA)
        rival_fuerte = colocar(g, P1, cinco_def.numero, Zone.LINEA_DEFENSA)
        propio_flojo = colocar(g, P0, tres_def.numero, Zone.LINEA_DEFENSA)
        jugar_tercer_sello(g)
        resolver(g)
        # 3 − 3 = 0: va al Castillo de SU dueño.
        self.assertIs(rival_flojo.zona, Zone.CASTILLO)
        self.assertIn(rival_flojo, g.state.jugadores[P1].castillo)
        # 5 − 3 = 2: sigue en juego.
        self.assertIs(rival_fuerte.zona, Zone.LINEA_DEFENSA)
        # Solo los OPONENTES: un Aliado propio de Fuerza 0 no se baraja.
        self.assertIs(propio_flojo.zona, Zone.LINEA_DEFENSA)

    def test_c107_sin_aliados_oponentes_de_fuerza_0_no_baraja_nada(self):
        g = montar(10710)
        cinco_def = candidatas_fixture(CardType.ALIADO, g=g, fuerza=5)[0]
        rival = colocar(g, P1, cinco_def.numero, Zone.LINEA_DEFENSA)
        jugar_tercer_sello(g)
        resolver(g)
        self.assertIs(rival.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(any(e.tipo == "barajar_sin_candidatas"
                            for e in g.state.log.events))

    # ------------------------------------------------------------------
    # Cláusula 6: caduca al comenzar TU próximo turno
    # ------------------------------------------------------------------
    def test_c107_caduca_al_comenzar_tu_proximo_turno(self):
        g = montar(10711)
        propio_def = candidatas_fixture(CardType.ALIADO, g=g, fuerza=5)[0]
        propio = colocar(g, P0, propio_def.numero, Zone.LINEA_DEFENSA)
        jugar_tercer_sello(g)
        resolver(g)
        self.assertEqual(g.fuerza_efectiva(propio), 2)
        # El comienzo del turno del RIVAL no lo caduca: dura todo su turno.
        g.state.expirar_efectos_comienzo_turno(P1)
        self.assertEqual(g.fuerza_efectiva(propio), 2)
        # El comienzo de TU próximo turno, sí.
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertEqual(g.fuerza_efectiva(propio), 5)
        self.assertEqual(g.state.reglas_globales_temporales, [])

    def test_c107_tras_caducar_vuelven_a_disparar(self):
        g = montar(10712)
        flojo = colocar(g, P0, LILITH, Zone.LINEA_DEFENSA)
        jugar_tercer_sello(g)
        resolver(g)
        self.assertFalse(C.puede_disparar_habilidades(g, flojo)[0])
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertEqual(C.puede_disparar_habilidades(g, flojo), (True, ""))


if __name__ == "__main__":
    unittest.main()
