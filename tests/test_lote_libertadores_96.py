"""Lote 96 de Libertadores: Escudo Nacional."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores96(unittest.TestCase):
    def test_c2185_etb_busca_copia(self):
        g = partida_libertadores(1)
        escudo = colocar_libertadores(g, P0, 2185, Zone.RESERVA_ORO)
        copia = colocar_libertadores(g, P0, 2185, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (escudo,))
        responder_libertadores(g, elegir=[copia.uid])
        self.assertIs(copia.zona, Zone.MANO)

    def test_c2185_paga_tres_para_jugar_aliado(self):
        g = partida_libertadores(1)
        escudos = [colocar_libertadores(g, P0, 2185, Zone.RESERVA_ORO)
                   for _ in range(3)]
        aliado = colocar_libertadores(g, P0, 2018, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        acc = activaciones_libertadores(g, escudos[0])
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 3)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    def test_c2185_no_se_ofrece_con_dos_copias(self):
        g = partida_libertadores(1)
        escudo = colocar_libertadores(g, P0, 2185, Zone.RESERVA_ORO)
        colocar_libertadores(g, P0, 2185, Zone.RESERVA_ORO)
        colocar_libertadores(g, P0, 2018, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones_libertadores(g, escudo), [])

    def test_c2185_configuracion(self):
        e = entrada_de_libertadores(2185)
        self.assertTrue(e["completo_carta"])
        self.assertTrue(e["copias_ilimitadas"])
        act = e["activadas"][0]
        self.assertEqual(act["coste"]["accion"], "pagar")
        self.assertEqual(act["coste"]["n"], 3)
        self.assertEqual(act["coste"]["filtro"], "copia_de_escudo_nacional")
        self.assertTrue(act["programa"][0]["params"]["sin_coste"])


if __name__ == "__main__":
    unittest.main()
