"""Remates del lote 2 (tercera tanda): #264 Lanza de Exorcista y #252 Torre de Babel.

Un test por cláusula nueva. Interpretación de IA (EDE), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
ALIADO = 158


def montar(seed):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def aceptar_disparada(g):
    if g.elecciones and g.elecciones[0].parametro == "declaracion_disparadores":
        g.aplicar(Action.elegir_cartas(tuple(g.elecciones[0].candidatos)))


def resolver(g, limite=8):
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
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))


class LanzaDeExorcista264(PlantillaCartas):
    def test_c264_fase_final_reparte_y_roba_una(self):
        g = montar(1430)
        lanza = colocar(g, P0, 264, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(lanza)
        for _ in range(4):
            colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        mano = len(g.state.jugadores[P0].mano)
        cem = len(g.state.jugadores[P1].cementerio)
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        aceptar_disparada(g)
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("repartir"))
        self.assertEqual((e.minimo, e.maximo), (0, 3))
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:3])))
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), cem - 3)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c264_solo_el_reparto_es_omisible_y_el_robo_es_obligatorio(self):
        # Regresión (auditoría 4b7af04): el disparador tenía `opcional: true`
        # sobre toda la secuencia; el texto no dice «puedes» y el «hasta tres»
        # ya permite elegir 0 cartas. Solo el reparto es omisible; Robar una
        # carta es obligatorio.
        g = montar(1431)
        lanza = colocar(g, P0, 264, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(lanza)
        for _ in range(3):
            colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        cem = len(g.state.jugadores[P1].cementerio)
        mano = len(g.state.jugadores[P0].mano)
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        # Si hubiera una declaración opcional, se declina: el disparador NO es
        # opcional y debe resolverse igualmente.
        if (g.elecciones
                and g.elecciones[0].parametro == "declaracion_disparadores"):
            g.aplicar(Action.elegir_cartas(()))
        if g.elecciones:
            e = g.elecciones[0]
            self.assertTrue(e.clave.startswith("repartir"), e.clave)
            g.aplicar(Action.elegir_cartas(()))      # 0 cartas: omite el reparto
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), cem)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c264_entry_del_catalogo(self):
        e = self.assert_entrada(264, completo_carta=True)
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["fase_final"])
        # El robo es obligatorio: el disparador no es opcional.
        self.assertFalse(e["programa"][0].get("opcional", False))


class TorreDeBabel252(PlantillaCartas):
    def test_c252_baraja_una_de_la_mano_y_reparte_cinco(self):
        g = montar(1432)
        torre = colocar(g, P0, 252, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(torre)
        for _ in range(5):
            colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        colocar(g, P0, ALIADO, Zone.MANO)
        mano = len(g.state.jugadores[P0].mano)
        acts = [a for a in g.acciones_legales(P0) if a.uid == torre.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("repartir"))
        self.assertEqual((e.minimo, e.maximo), (0, 5))
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:5])))
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 0)
        # -1 (coste) +2 (robar)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c252_entry_del_catalogo(self):
        e = self.assert_entrada(252, completo_carta=True)
        act = e["activadas"][0]
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "barajar", "n": 1,
                          "zona": "mano"})
        self.assertTrue(act["una_vez_por_turno"])

    def test_c252_sin_carta_en_la_mano_no_se_ofrece(self):
        g = montar(1433)
        torre = colocar(g, P0, 252, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(torre)
        colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == torre.uid], [])


if __name__ == "__main__":
    unittest.main()
