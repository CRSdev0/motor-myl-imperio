"""Lote 36 de Libertadores: Tangata Manu y Fonda."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, eventos_libertadores,
    jugar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores36(unittest.TestCase):
    # ------------------------------------------------------------ 2226
    def test_c2226_etb_juega_coste_2_de_las_seis_primeras(self):
        g = partida_libertadores(1)
        tangata = colocar_libertadores(g, P0, 2226, Zone.LINEA_DEFENSA)
        for _ in range(5):
            colocar_libertadores(g, P0, 2047, Zone.CASTILLO)
        barato = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.disparar_evento_lote("etb", (tangata,))
        responder_libertadores(g, elegir=[barato.uid])
        self.assertIs(barato.zona, Zone.LINEA_DEFENSA)

    def test_c2226_momentos_e_inmunidad(self):
        e = entrada_de_libertadores(2226)
        self.assertEqual(e["momentos_jugar"], ["bloqueo"])
        self.assertEqual(e["programa"][0]["inmunidades"], ["cancelar"])

    # ------------------------------------------------------------ 2250
    def test_c2250_talisman_hace_botar_dos(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2250, Zone.LINEA_APOYO)
        talisman = colocar_libertadores(g, P0, 2030, Zone.MANO)
        for _ in range(5):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.aplicar(__import__("myl.engine", fromlist=["Action"]).Action.jugar(
            talisman.uid))
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 3)

    def test_c2250_condicion_robar_con_terremoto(self):
        e = entrada_de_libertadores(2250)
        cond = e["programa"][0]["pasos"][1]["condicion"]
        self.assertEqual(cond["carta"], "evento")
        self.assertEqual(cond["filtro"], "nombre_terremoto_o_pie_de_cueca")

    def test_c2250_restriccion_tres_cartas(self):
        e = entrada_de_libertadores(2250)
        r = e["restricciones"][0]
        self.assertEqual(r["prohibe"], "limite_botar_desterrar_castillo")
        self.assertEqual(len(r["condiciones"]), 3)


if __name__ == "__main__":
    unittest.main()
