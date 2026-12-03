"""Lote 12 de Libertadores: 2139 Chuviño.

Presupuesto único de Barajar entre Cementerio y Mano, y anulación del daño de
los Aliados que bloquea.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class Chuvino2139(unittest.TestCase):
    def test_c2139_baraja_mezcla_mano_y_cementerio_y_roba(self):
        g = partida_libertadores(1)
        chuvino = colocar_libertadores(g, P0, 2139, Zone.LINEA_DEFENSA)
        mano = colocar_libertadores(g, P0, 2001, Zone.MANO)
        otra_mano = colocar_libertadores(g, P0, 2045, Zone.MANO)
        cementerio = colocar_libertadores(g, P0, 2022, Zone.CEMENTERIO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        self.assertTrue(activaciones_libertadores(g, chuvino))
        g.aplicar(activaciones_libertadores(g, chuvino)[0])
        eleccion = g.elecciones[0]
        self.assertEqual(eleccion.maximo, 3)
        self.assertIn(mano.uid, eleccion.candidatos)
        self.assertIn(cementerio.uid, eleccion.candidatos)
        responder_libertadores(g, elegir=[mano.uid, cementerio.uid])
        self.assertIs(cementerio.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)
        self.assertTrue(
            mano.zona in (Zone.CASTILLO, Zone.MANO),
            "la carta barajada puede volver a la Mano con el robo")

    def test_c2139_bloqueados_no_hacen_dano_de_combate(self):
        g = partida_libertadores(1)
        chuvino = colocar_libertadores(g, P0, 2139, Zone.LINEA_DEFENSA)
        self.assertTrue(C.anula_dano_de_bloqueados(g, chuvino))


if __name__ == "__main__":
    unittest.main()
