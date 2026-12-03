"""ECL-016 (adoptado por el usuario, F3_adopciones): disparadas surgidas en combate.

Q1: el daño de combate se aplica completo en C4.c (destrucciones y daño al
Castillo); las disparadas que nacen ahí (salidas de Aliados destruidos y de
las Armas que portaban) se declaran TODAS en C4.d (`TP.REACT_DANO`), en un solo
bloque APNAP (atacante primero), con un Paso D cada una e independientemente de
la configuración de la ventana de respuesta. Si un Castillo se vacía en C4.c,
la partida termina y no hay C4.d.

Q2 (CP-057): fuera del combate, una disparada que nace durante el efecto de otra
se declara al terminar ese efecto y se usa antes que las pendientes del bloque.

En el motor solo existe el evento `salida` entre los que nacen en C4.c (no hay
eventos «hacer daño», «Botar por daño» ni «entrar al Cementerio»); el resto
queda cubierto por el mismo punto de despacho cuando se añadan.

Fixtures inyectados en `game.habilidades` sobre definiciones reales sin
programa; #172 Garras de Demonio es carta real.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from myl.engine import Action, CardType, Zone  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_paso_d_disparadas import (  # noqa: E402
    correr, eventos, foto, preparar, ventana,
)
from tests.test_salida_apnap import aliado_en_juego, robos, salida  # noqa: E402

P0, P1 = 0, 1
MODOS = ("siempre", "solo_si_hay_respuesta")


def con_fuerza(game, inst, fuerza):
    inst.fuerza_mod = fuerza - game.db.get(inst.def_id).fuerza
    return inst


def atacar(game, inst):
    game.state.mover(inst, Zone.LINEA_ATAQUE, razon="atacante",
                     controlador=inst.controller)
    game.atacantes.append(inst.uid)


def bloquear(game, bloqueador, atacante):
    game.bloqueos[bloqueador.uid] = atacante.uid


def vaciar_a(game, jugador, n):
    """Deja ``n`` cartas en el Castillo de ``jugador``."""
    cas = game.state.jugadores[jugador].castillo
    while len(cas) > n:
        cas.pop()


def repartir_dano(game):
    """Ejecuta C4 (asignación de daño) desde el punto automático del motor."""
    game.state.tp = TP.INICIO_ASIGNACION_DANO
    game.auto_avanzar()
    # ECL-024: en el modo `siempre` la ventana de daño de combate (MarcoEvento)
    # se abre siempre; estos escenarios prueban lo que ocurre DESPUES de ella.
    from myl.engine.marcos import MarcoEvento
    while (game.elecciones and game.elecciones[0].tipo is TipoEleccion.RESPUESTA
           and isinstance(game._marco_por_id(game.elecciones[0].marco),
                          MarcoEvento)):
        game.aplicar(Action.no_responder())
    game.auto_avanzar()


def garras_en(game, portador):
    from tests.plantilla_cartas import colocar
    arma = colocar(game, portador.controller, 172, Zone.LINEA_APOYO)
    portador.armas.append(arma.uid)
    game.registrar_habilidades_de(arma)
    return arma


def secuencia_castillo(game):
    """Orden de los eventos de Castillo (daño de combate y Botar de efecto)."""
    return [(e.tipo, e.jugador) for e in game.state.log.events
            if e.tipo in ("danar_castillo", "botar_castillo")]


class Q1DanoCompletoYBloqueApnap(unittest.TestCase):
    def _garras_en_bloqueador(self, modo, seed):
        g = preparar(seed, turno_de=P0, modo=modo)
        atq = con_fuerza(g, O.aliado(g, P0), 5)
        blq = con_fuerza(g, O.aliado(g, P1), 2)
        garras_en(g, blq)
        atacar(g, atq)
        bloquear(g, blq, atq)
        c0, c1 = (len(g.state.jugadores[j].castillo) for j in (P0, P1))
        return g, c0, c1

    def test_caso1_garras_bota_despues_del_dano_en_ambos_modos(self):
        resultados = {}
        for modo in MODOS:
            g, c0, c1 = self._garras_en_bloqueador(modo, 99001)
            repartir_dano(g)
            correr(g)
            # Daño de combate 5-2 = 3 al defensor, y DESPUES Garras (controlada
            # por el defensor) hace botar 2 al atacante.
            (dano,) = eventos(g, "danar_castillo")
            (bota,) = eventos(g, "botar_castillo")
            self.assertEqual((dano.jugador, dano.datos["aplicado"],
                              dano.datos["castillo_restante"]), (P1, 3, c1 - 3),
                             modo)
            self.assertEqual((bota.jugador, bota.datos["botado"],
                              bota.datos["castillo_restante"]), (P0, 2, c0 - 2),
                             modo)
            self.assertEqual(secuencia_castillo(g),
                             [("danar_castillo", P1), ("botar_castillo", P0)],
                             modo)
            # C4.d es REACT_DANO: la salida y su efecto se registran ahi.
            for e in g.state.log.events:
                if e.tipo in ("salida_dispara", "botar_castillo"):
                    self.assertEqual(e.datos["tp"], "REACT_DANO", modo)
            resultados[modo] = [
                (e.tipo, e.jugador) for e in g.state.log.events
                if e.tipo in ("plan_dano", "danar_castillo", "salida_dispara",
                              "botar_castillo", "mover")]
            # (`salida_efecto` es un resumen que, con ventana, se registra al
            # suspenderse la disparada: solo cambia su posicion, F1 etapa 6b.)
            self.assertEqual(len(eventos(g, "salida_efecto")), 1, modo)
        self.assertEqual(resultados["siempre"],
                         resultados["solo_si_hay_respuesta"])

    def test_caso1_con_ventana_el_paso_d_es_antes_del_efecto(self):
        g, c0, c1 = self._garras_en_bloqueador("siempre", 99002)
        repartir_dano(g)
        self.assertIsNotNone(ventana(g))
        self.assertEqual(len(g.state.jugadores[P0].castillo), c0)   # sin Botar
        self.assertEqual(len(g.state.jugadores[P1].castillo), c1 - 3)
        self.assertIs(g.state.tp, TP.REACT_DANO)
        correr(g)
        self.assertEqual(len(g.state.jugadores[P0].castillo), c0 - 2)

    def test_caso2_castillo_vaciado_en_c_no_hay_paso_d(self):
        for modo in MODOS:
            g, c0, _c1 = self._garras_en_bloqueador(modo, 99003)
            vaciar_a(g, P1, 3)
            repartir_dano(g)
            self.assertEqual(g.state.ganador, P0, modo)
            self.assertEqual(eventos(g, "salida_dispara"), [], modo)
            self.assertEqual(eventos(g, "botar_castillo"), [], modo)
            self.assertEqual(len(g.state.jugadores[P0].castillo), c0, modo)
            self.assertEqual(g.elecciones, [], modo)

    def test_caso3_ambos_destruidos_atacante_primero_cada_uno_su_paso_d(self):
        g = preparar(99004, turno_de=P0)
        atq = con_fuerza(g, aliado_en_juego(
            g, P0, salida("fix:atq")), 3)
        blq = con_fuerza(g, aliado_en_juego(
            g, P1, salida("fix:def")), 3)
        atacar(g, atq)
        bloquear(g, blq, atq)
        repartir_dano(g)
        vistas = correr(g)
        self.assertEqual(vistas, [("fix:atq", P0), ("fix:def", P1)])
        self.assertEqual(eventos(g, "danar_castillo"), [])
        self.assertEqual([(e.jugador) for e in eventos(g, "robar")],
                         [P0, P1])

    def test_caso3_mismo_orden_sin_ventana(self):
        g = preparar(99005, turno_de=P0, modo="solo_si_hay_respuesta")
        atq = con_fuerza(g, aliado_en_juego(g, P0, salida("fix:atq")), 3)
        blq = con_fuerza(g, aliado_en_juego(g, P1, salida("fix:def")), 3)
        atacar(g, atq)
        bloquear(g, blq, atq)
        repartir_dano(g)
        self.assertEqual(g.elecciones, [])
        claves = [e.datos["clave"] for e in g.state.log.events
                  if e.tipo == "salida_efecto"]
        self.assertEqual(claves, ["fix:atq", "fix:def"])
        # (el tercer robo, de P0, es el de la Fase Final: la partida sigue)
        self.assertEqual([(e.jugador) for e in eventos(g, "robar")][:2],
                         [P0, P1])

    def test_caso4_dos_salidas_del_defensor_forman_un_bloque_con_orden(self):
        g = preparar(99006, turno_de=P0)
        a1 = con_fuerza(g, aliado_en_juego(g, P0, salida("fix:a1")), 3)
        a2 = con_fuerza(g, aliado_en_juego(g, P0, salida("fix:a2")), 4)
        b1 = con_fuerza(g, aliado_en_juego(g, P1, salida("fix:b1")), 3)
        b2 = con_fuerza(g, aliado_en_juego(g, P1, salida("fix:b2")), 2)
        for a in (a1, a2):
            atacar(g, a)
        bloquear(g, b1, a1)     # ambos destruidos: a1 (P0) y b1 (P1)
        bloquear(g, b2, a2)     # b2 (P1) destruido; a2 gana y hace 2 de daño
        repartir_dano(g)
        # Primero el bloque del atacante (una sola tarea: sin ORDEN)...
        guardia = 0
        orden_visto = False
        vistas = []
        while g.elecciones and guardia < 40:
            guardia += 1
            e = g.elecciones[0]
            if e.tipo is TipoEleccion.ORDEN:
                self.assertEqual(e.jugador, P1)
                self.assertEqual(vistas, [("fix:a1", P0)])
                orden_visto = True
                for clave in ("fix:b2", "fix:b1"):
                    e = g.elecciones[0]
                    etiquetas = {**e.candidatos_etiquetas,
                                 **e.orden_etiquetas}
                    token = next(u for u, t in etiquetas.items() if clave in t)
                    g.aplicar(Action.elegir_orden(token))
            else:
                marco = g._marco_por_id(e.marco)
                if not vistas or vistas[-1][0] != marco.clave:
                    vistas.append((marco.clave, marco.controlador))
                g.aplicar(Action.no_responder())
        self.assertTrue(orden_visto)
        self.assertEqual(vistas, [("fix:a1", P0), ("fix:b2", P1),
                                  ("fix:b1", P1)])
        # El daño de a2 (4-2) ya se habia repartido antes de declarar nada.
        dano = eventos(g, "danar_castillo")
        self.assertEqual(len(dano), 1)
        primer_salida = next(i for i, e in enumerate(g.state.log.events)
                             if e.tipo == "salida_dispara")
        idx_dano = next(i for i, e in enumerate(g.state.log.events)
                        if e.tipo == "danar_castillo")
        self.assertLess(idx_dano, primer_salida)

    def test_caso6_escudo_de_dano_actua_en_c_y_no_genera_disparada(self):
        from myl.engine.state import es_escudo_dano
        g = preparar(99007, turno_de=P0)
        atq = con_fuerza(g, O.aliado(g, P0), 4)
        atacar(g, atq)
        escudo = next(d for d in g.db.all() if es_escudo_dano(d))
        # El Escudo es la primera carta del Castillo del defensor.
        from tests.test_buscar_jugar_talismanes import poner
        e = poner(g, escudo, P1, Zone.CASTILLO)
        g.state.jugadores[P1].castillo.remove(e)
        g.state.jugadores[P1].castillo.appendleft(e)
        c1 = len(g.state.jugadores[P1].castillo)
        repartir_dano(g)
        self.assertIs(e.zona, Zone.DESTIERRO)
        self.assertEqual(len(eventos(g, "escudo_dano")), 1)
        self.assertEqual(len(g.state.jugadores[P1].castillo), c1 - 1)
        self.assertEqual(eventos(g, "salida_dispara"), [])
        self.assertEqual(g.elecciones, [])

    def test_caso7_consultas_puras_con_orden_pendiente_en_c4d(self):
        g = preparar(99008, turno_de=P0)
        atq = con_fuerza(g, O.aliado(g, P0), 5)
        b1 = con_fuerza(g, aliado_en_juego(g, P1, salida("fix:b1")), 1)
        b2 = con_fuerza(g, aliado_en_juego(g, P1, salida("fix:b2")), 1)
        a2 = con_fuerza(g, O.aliado(g, P0), 5)
        atacar(g, atq)
        atacar(g, a2)
        bloquear(g, b1, atq)
        bloquear(g, b2, a2)
        repartir_dano(g)
        self.assertIs(g.elecciones[0].tipo, TipoEleccion.ORDEN)
        antes = foto(g)
        for j in (P0, P1):
            g.acciones_legales(j)
        self.assertEqual(foto(g), antes)


class Q2DisparadaNacidaEnUnEfecto(unittest.TestCase):
    def _escenario(self, modo, seed):
        """A (P0) y B (P1) salen a la vez; el efecto de A destruye a Z (de P1,
        con su propia salida). Z nace durante el efecto de A."""
        g = preparar(seed, turno_de=P0, modo=modo)
        z = aliado_en_juego(g, P1, salida("fix:z", pasos=[
            {"v": "robar", "params": {"n": 1}}]))
        destruir_z = {"v": "destruir",
                      "params": {"n": 1, "a": "rival", "carta": z.uid}}
        a = aliado_en_juego(g, P0, salida("fix:a", pasos=[destruir_z]))
        b = aliado_en_juego(g, P1, salida("fix:b", pasos=[
            {"v": "robar", "params": {"n": 2}}]))
        g.destruir_varias([a, b])
        return g, z

    def test_la_nacida_se_usa_antes_que_la_pendiente_del_bloque(self):
        for modo in MODOS:
            g, z = self._escenario(modo, 99020)
            correr(g)
            # z (nacida en el efecto de a) roba 1 y se usa antes que b (2).
            self.assertEqual([e.datos["n"] for e in eventos(g, "robar")],
                             [1, 2], modo)
            self.assertIs(z.zona, Zone.CEMENTERIO, modo)

    def test_emite_cp057_una_vez_por_aplicacion_efectiva(self):
        for modo in MODOS:
            g, _z = self._escenario(modo, 99021)
            correr(g)
            avisos = [e for e in g.state.log.events
                      if e.tipo == "criterio_provisional_aplicado"
                      and "CP-057" in str(e.datos)]
            self.assertEqual(len(avisos), 1, modo)

    def test_sin_disparada_anidada_no_hay_cp057(self):
        g = preparar(99022, turno_de=P0)
        a = aliado_en_juego(g, P0, salida("fix:a"))
        b = aliado_en_juego(g, P1, salida("fix:b"))
        g.destruir_varias([a, b])
        correr(g)
        self.assertEqual([e for e in g.state.log.events
                          if e.tipo == "criterio_provisional_aplicado"
                          and "CP-057" in str(e.datos)], [])

    def test_las_consultas_no_emiten_cp057(self):
        g, _z = self._escenario("siempre", 99023)
        for _ in range(3):
            for j in (P0, P1):
                g.acciones_legales(j)
        self.assertEqual([e for e in g.state.log.events
                          if e.tipo == "criterio_provisional_aplicado"
                          and "CP-057" in str(e.datos)], [])


if __name__ == "__main__":
    unittest.main()
