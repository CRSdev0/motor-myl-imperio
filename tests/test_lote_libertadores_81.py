"""Lote 81 de Libertadores: Tyet."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activar_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores81(unittest.TestCase):
    def test_c2244_etb_busca_arma_u_oro(self):
        g = partida_libertadores(1)
        tyet = colocar_libertadores(g, P0, 2244, Zone.RESERVA_ORO)
        arma = colocar_libertadores(g, P0, 2031, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (tyet,))
        responder_libertadores(g, elegir=[arma.uid])
        self.assertIs(arma.zona, Zone.MANO)

    def test_c2244_paga_para_silenciar_y_mover_oro(self):
        g = partida_libertadores(1)
        tyet = colocar_libertadores(g, P0, 2244, Zone.RESERVA_ORO)
        otro = colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        g.state.tp = TP.VIGILIA_LIBRE
        acc = [x for x in g.acciones_legales(P0)
               if x.tipo.name == "ACTIVAR_HABILIDAD" and x.uid == tyet.uid][0]
        g.aplicar(acc)
        responder_libertadores(g, elegir=[otro.uid])
        self.assertIs(tyet.zona, Zone.ORO_PAGADO)
        self.assertIs(otro.zona, Zone.ORO_PAGADO)
        self.assertTrue(C.silenciada(g, otro))

    def test_c2244_esta_y_otra_al_fondo_y_roba_dos(self):
        g = partida_libertadores(1)
        tyet = colocar_libertadores(g, P0, 2244, Zone.RESERVA_ORO)
        otra = colocar_libertadores(g, P0, 2018, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, tyet, 1, elegir=[otra.uid])
        self.assertIs(tyet.zona, Zone.CASTILLO)
        self.assertIs(otra.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2244_configuracion(self):
        e = entrada_de_libertadores(2244)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["programa"][0]["params"]["filtro"], "oro_o_arma")
        self.assertEqual(e["activadas"][0]["coste"]["accion"], "pagar")
        self.assertTrue(e["activadas"][1]["una_vez_por_turno"])


if __name__ == "__main__":
    unittest.main()
