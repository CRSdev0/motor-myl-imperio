"""Lote 66 de Libertadores: Dinosaurio Chilesaurus."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores66(unittest.TestCase):
    def test_c2127_reduce_coste_por_fuerza_total_de_aliados(self):
        g = partida_libertadores(1)
        carta = colocar_libertadores(g, P0, 2127, Zone.MANO)
        colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        # 8 - (5 + 2) = 1.
        self.assertEqual(g.coste_efectivo(carta, jugador=P0), 1)

    def test_c2127_no_puede_portar_armas(self):
        g = partida_libertadores(1)
        dino = colocar_libertadores(g, P0, 2127, Zone.LINEA_DEFENSA)
        self.assertIsNotNone(g._prohibicion_portar_arma(dino))

    def test_c2127_solo_los_dinosaurios_pueden_atacar(self):
        g = partida_libertadores(1)
        dino = colocar_libertadores(g, P0, 2127, Zone.LINEA_DEFENSA)
        otro = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        copia = colocar_libertadores(g, P0, 2127, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        self.assertTrue(g.puede_atacar_aliado(dino)[0])
        self.assertTrue(g.puede_atacar_aliado(copia)[0])
        self.assertFalse(g.puede_atacar_aliado(otro)[0])

    def test_c2127_configuracion(self):
        e = entrada_de_libertadores(2127)
        self.assertEqual(e["coste_propio"][0]["por_cada"]["contar"],
                         "fuerza_total_aliados")
        self.assertEqual(e["restricciones"][0]["prohibe"], "portar_arma")
        self.assertEqual(e["restricciones"][1]["filtro"]["tipo"],
                         "aliado_no_dinosaurio")


if __name__ == "__main__":
    unittest.main()
