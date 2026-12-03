"""Lote 91 de Libertadores: Bandido Salas."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores91(unittest.TestCase):
    def test_c2144_etb_busca_aliado(self):
        g = partida_libertadores(1)
        salas = colocar_libertadores(g, P0, 2144, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (salas,))
        responder_libertadores(g, opcion="buscar", elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c2144_etb_intercambia_oros_y_los_paga(self):
        g = partida_libertadores(1)
        salas = colocar_libertadores(g, P0, 2144, Zone.LINEA_DEFENSA)
        propio = colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        rival = colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (salas,))
        responder_libertadores(g, opcion="intercambiar",
                               elegir=[propio.uid, rival.uid])
        self.assertIs(propio.zona, Zone.ORO_PAGADO)
        self.assertIs(rival.zona, Zone.ORO_PAGADO)
        self.assertEqual(propio.controller, P1)
        self.assertEqual(rival.controller, P0)

    def test_c2144_dos_bandidos_ganan_uno(self):
        g = partida_libertadores(1)
        salas = colocar_libertadores(g, P0, 2144, Zone.LINEA_DEFENSA)
        otro = colocar_libertadores(g, P0, 2038, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(salas), 4)
        self.assertEqual(g.fuerza_efectiva(otro), 4)

    def test_c2144_un_solo_bandido_no_gana(self):
        g = partida_libertadores(1)
        salas = colocar_libertadores(g, P0, 2144, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(salas), 3)

    def test_c2144_configuracion(self):
        e = entrada_de_libertadores(2144)
        self.assertTrue(e["completo_carta"])
        modos = e["programa"][0]["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos], ["buscar", "intercambiar"])
        paso = modos[1]["pasos"][0]
        self.assertEqual(paso["v"], "intercambiar_control")
        self.assertTrue(paso["params"]["a_oro_pagado"])
        self.assertEqual(e["continuas"][0]["filtro"],
                         {"tipo": "nombre_bandido_impreso"})


if __name__ == "__main__":
    unittest.main()
