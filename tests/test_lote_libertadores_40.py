"""Lote 40 de Libertadores: Juan Mackenna."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores40(unittest.TestCase):
    def test_c2091_reduce_coste_si_controlas_armas(self):
        g = partida_libertadores(1)
        mackenna = colocar_libertadores(g, P0, 2091, Zone.MANO)
        colocar_libertadores(g, P0, 2012, Zone.LINEA_APOYO)
        self.assertEqual(g.coste_efectivo(mackenna, jugador=P0), 2 - 1)

    def test_c2091_baraja_carta_nombrada_de_la_mano_rival(self):
        g = partida_libertadores(1)
        mackenna = colocar_libertadores(g, P0, 2091, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P1, 2001, Zone.MANO)
        g.aplicar(activaciones_libertadores(g, mackenna)[0])
        g.aplicar(Action.elegir_opcion("Mocha Dick"))
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    def test_c2091_prohibe_jugar_carta_nombrada(self):
        g = partida_libertadores(1)
        mackenna = colocar_libertadores(g, P0, 2091, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P1, 2001, Zone.MANO)
        g.aplicar(activaciones_libertadores(g, mackenna)[1])
        g.aplicar(Action.elegir_opcion("Mocha Dick"))
        self.assertFalse(g.puede_jugar_carta(P1, objetivo)[0])

    def test_c2091_configuracion(self):
        e = entrada_de_libertadores(2091)
        self.assertEqual(e["coste_propio"][0]["condicion"][0]["tipo"],
                         "controlas_al_menos")
        self.assertEqual(len(e["activadas"][0]["opciones"]), 2)


if __name__ == "__main__":
    unittest.main()
