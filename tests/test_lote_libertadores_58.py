"""Lote 58 de Libertadores: Dinosaurio Carnotaurus."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, jugar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores58(unittest.TestCase):
    def test_c2088_coste_por_manos_y_dinosaurios(self):
        g = partida_libertadores(1)
        carta = colocar_libertadores(g, P0, 2088, Zone.MANO)
        colocar_libertadores(g, P1, 2001, Zone.MANO)
        colocar_libertadores(g, P1, 2001, Zone.MANO)
        colocar_libertadores(g, P0, 2127, Zone.LINEA_DEFENSA)
        # 4 + 1 (mi Mano) - 2 (Mano rival) - 1 (Dinosaurio) = 2.
        self.assertEqual(g.coste_efectivo(carta, jugador=P0), 2)

    def test_c2088_etb_roba_dos_y_descarta_una(self):
        g = partida_libertadores(1)
        carta = colocar_libertadores(g, P0, 2088, Zone.MANO)
        colocar_libertadores(g, P1, 2001, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, carta)
        responder_libertadores(g, aceptar=True)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2088_salida_roba_dos_y_descarta_una(self):
        g = partida_libertadores(1)
        carta = colocar_libertadores(g, P0, 2088, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.destruir_varias([carta], razon="destruida")
        responder_libertadores(g, aceptar=True)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2088_configuracion(self):
        e = entrada_de_libertadores(2088)
        self.assertEqual(len(e["coste_propio"]), 3)
        self.assertEqual(e["coste_propio"][0]["por_cada"]["contar"],
                         "cartas_en_mano")
        self.assertEqual(e["coste_propio"][2]["por_cada"]["filtro"],
                         "nombre_dinosaurio")
        self.assertEqual(e["programa"][1]["evento"], "salida")


if __name__ == "__main__":
    unittest.main()
