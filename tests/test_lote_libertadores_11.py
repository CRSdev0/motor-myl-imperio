"""Lote 11 de Libertadores: 2076 Duelo Mágico (compleja).

Muestra ambas Manos, marca al jugador de mayor coste total y le impone dos
límites por el resto de la partida: Botar máximo 10 por turno y mover de la
Mano (Descartar y/o Desterrar) máximo 1 por turno.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import GameError, Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, jugar_libertadores, partida_libertadores,
)

P0, P1 = 0, 1


def _preparar(seed):
    g = partida_libertadores(seed)
    talisman = colocar_libertadores(g, P0, 2076, Zone.MANO)
    mano0 = [
        colocar_libertadores(g, P0, 2001, Zone.MANO),
        colocar_libertadores(g, P0, 2045, Zone.MANO),
        colocar_libertadores(g, P0, 2022, Zone.MANO),
    ]
    mano1 = [
        colocar_libertadores(g, P1, 2025, Zone.MANO),
        colocar_libertadores(g, P1, 2040, Zone.MANO),
    ]
    for _ in range(20):
        colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
    for _ in range(20):
        colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
    g.state.oro_de_prueba(P0)
    jugar_libertadores(g, talisman)
    return g, talisman, mano0, mano1


class DueloMagico2076(unittest.TestCase):
    def test_c2076_muestra_manos_y_marca_al_de_mayor_coste(self):
        g, talisman, _mano0, _mano1 = _preparar(1)
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        reglas = [r for r in g.state.reglas_globales_temporales
                  if r.get("tipo") in ("limite_botar", "limite_mano")]
        self.assertEqual({r["jugador"] for r in reglas}, {P0})
        self.assertEqual(
            len([e for e in g.state.log.events
                 if e.tipo == "mostrar_resuelto"]), 2)

    def test_c2076_limita_botar_a_diez_por_turno(self):
        g, _talisman, _mano0, _mano1 = _preparar(2)
        self.assertEqual(g.state.botar_castillo(P0, 15), 10)
        self.assertEqual(g.state.botar_castillo(P0, 5), 0)

    def test_c2076_limita_descartar_y_desterrar_una_carta_de_mano(self):
        g, _talisman, mano0, _mano1 = _preparar(3)
        with self.assertRaises(GameError):
            g.descartar_varias(P0, [mano0[0], mano0[1]])
        self.assertEqual(g.descartar_varias(P0, [mano0[0]]), [mano0[0].uid])
        with self.assertRaises(GameError):
            g.desterrar_varias([mano0[1]])

    def test_c2076_no_limita_al_jugador_de_menor_coste(self):
        g, _talisman, _mano0, mano1 = _preparar(4)
        self.assertEqual(g.state.botar_castillo(P1, 15), 15)
        self.assertEqual(
            len(g.descartar_varias(P1, [mano1[0], mano1[1]])), 2)


if __name__ == "__main__":
    unittest.main()
