"""Lote 52 de Libertadores: Pachamama."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores52(unittest.TestCase):
    # ------------------------------------------------------------ 2021
    def test_c2021_convierte_carta_oponente_en_totem_y_gana_control(self):
        g = partida_libertadores(1)
        pachamama = colocar_libertadores(g, P0, 2021, Zone.LINEA_DEFENSA)
        barata = colocar_libertadores(g, P1, 2101, Zone.LINEA_DEFENSA)
        cara = colocar_libertadores(g, P1, 2054, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones_libertadores(g, pachamama)[0])
        responder_libertadores(g, elegir=[barata.uid])
        self.assertEqual(g.state.tipo_efectivo(barata).value, "Tótem")
        self.assertEqual(barata.controller, P0)
        self.assertTrue(C.silenciada(g, barata))
        self.assertNotEqual(g.state.tipo_efectivo(cara).value, "Tótem")

    def test_c2021_mira_por_totems_y_roba_dos(self):
        g = partida_libertadores(1)
        pachamama = colocar_libertadores(g, P0, 2021, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2162, Zone.LINEA_APOYO)
        colocar_libertadores(g, P1, 2162, Zone.LINEA_APOYO)
        for _ in range(5):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        handler = activaciones_libertadores(g, pachamama)[1]
        g.aplicar(handler)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2021_configuracion(self):
        e = entrada_de_libertadores(2021)
        conv = e["activadas"][0]["programa"][0]["params"]
        self.assertEqual(conv["control_si_hasta"], 1)
        self.assertTrue(conv["sin_habilidad"])
        mira = e["activadas"][1]["programa"][0]["params"]["n"]
        self.assertEqual(mira["filtro"], "totem")
        self.assertEqual(mira["de"], "ambos")


if __name__ == "__main__":
    unittest.main()
