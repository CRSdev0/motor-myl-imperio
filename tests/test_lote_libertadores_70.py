"""Lote 70 de Libertadores: Peripillán."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, jugar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores70(unittest.TestCase):
    def test_c2071_etb_convierte_carta_barata_y_roba(self):
        g = partida_libertadores(1)
        peripillan = colocar_libertadores(g, P0, 2071, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2059, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, peripillan)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertEqual(g.state.tipo_efectivo(objetivo).value, "Aliado")
        self.assertTrue(C.silenciada(g, objetivo))
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2071_al_salir_vuelve_como_sombra_sin_habilidad(self):
        g = partida_libertadores(1)
        peripillan = colocar_libertadores(g, P0, 2071, Zone.LINEA_DEFENSA)
        g.destruir_varias([peripillan], razon="destruida")
        responder_libertadores(g, aceptar=True)
        self.assertTrue(peripillan.zona.en_juego)
        self.assertEqual(g.state.tipo_efectivo(peripillan).value, "Aliado")
        self.assertTrue(C.silenciada(g, peripillan))
        self.assertEqual(g.fuerza_efectiva(peripillan), 2)

    def test_c2071_configuracion(self):
        e = entrada_de_libertadores(2071)
        obj = e["programa"][0]["objetivos_declaracion"][0]
        self.assertEqual(obj["filtro"], "oro_o_coste_2_o_menos")
        salida = e["programa"][1]
        self.assertTrue(salida["opcional"])
        self.assertEqual(salida["pasos"][0]["params"]["conversion"]["raza"],
                         "sombra")


if __name__ == "__main__":
    unittest.main()
