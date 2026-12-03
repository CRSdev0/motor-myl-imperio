"""Lote 86 de Libertadores: Trentren Vilu (dos impresiones)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activar_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores86(unittest.TestCase):
    def _no_sin_pagar(self, g, numero):
        tr = colocar_libertadores(g, P0, numero, Zone.MANO)
        libres = g.jugables_por_efecto(P0, ["mano"], sin_coste=True)
        self.assertNotIn(tr, libres)

    def test_c2003_no_jugable_sin_pagar(self):
        g = partida_libertadores(1)
        self._no_sin_pagar(g, 2003)

    def test_c2003_etb_baraja_las_demas_no_oro(self):
        g = partida_libertadores(1)
        tr = colocar_libertadores(g, P0, 2003, Zone.LINEA_DEFENSA)
        mio = colocar_libertadores(g, P0, 2048, Zone.LINEA_APOYO)
        suyo = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        oro_mio = colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        oro_suyo = colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (tr,))
        responder_libertadores(g)
        self.assertIs(tr.zona, Zone.LINEA_DEFENSA)
        self.assertIs(mio.zona, Zone.CASTILLO)
        self.assertIs(suyo.zona, Zone.CASTILLO)
        self.assertIs(oro_mio.zona, Zone.RESERVA_ORO)
        self.assertIs(oro_suyo.zona, Zone.RESERVA_ORO)

    def test_c2003_paga_bota_y_juega_aliado_4(self):
        g = partida_libertadores(1)
        tr = colocar_libertadores(g, P0, 2003, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P0, 2018, Zone.MANO)
        for _ in range(5):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P0)
        activar_libertadores(g, tr, 0)
        self.assertTrue(objetivo.zona.en_juego)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 4)

    def test_c2003_configuracion(self):
        e = entrada_de_libertadores(2003)
        self.assertTrue(e["completo_carta"])
        self.assertTrue(e["no_jugable_sin_pagar"])
        self.assertTrue(e["programa"][0]["params"]["excluir_fuente"])
        self.assertEqual(
            e["activadas"][0]["coste"],
            {"tipo": "accion", "accion": "botar", "n": 4, "oro": 1},
        )

    def test_c2169_no_jugable_sin_pagar(self):
        g = partida_libertadores(1)
        self._no_sin_pagar(g, 2169)

    def test_c2169_etb_baraja_las_demas_no_oro(self):
        g = partida_libertadores(1)
        tr = colocar_libertadores(g, P0, 2169, Zone.LINEA_DEFENSA)
        suyo = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (tr,))
        responder_libertadores(g)
        self.assertIs(suyo.zona, Zone.CASTILLO)
        self.assertIs(tr.zona, Zone.LINEA_DEFENSA)

    def test_c2169_paga_bota_y_juega_aliado_4(self):
        g = partida_libertadores(1)
        tr = colocar_libertadores(g, P0, 2169, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P0, 2018, Zone.MANO)
        for _ in range(5):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P0)
        activar_libertadores(g, tr, 0)
        self.assertTrue(objetivo.zona.en_juego)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 4)

    def test_c2169_replica_la_entrada(self):
        self.assertEqual(entrada_de_libertadores(2169)["programa"],
                         entrada_de_libertadores(2003)["programa"])
        self.assertEqual(entrada_de_libertadores(2169)["activadas"],
                         entrada_de_libertadores(2003)["activadas"])


if __name__ == "__main__":
    unittest.main()
