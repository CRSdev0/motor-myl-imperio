"""Lote 9 de Libertadores: 2042 Desafiar la Autoridad (compleja).

La carta usa una referencia viva: el Aliado con habilidad elegido fija el
coste y el nombre que debe cumplir el Aliado buscado en el Castillo oponente.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, jugar_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class DesafiarAutoridad2042(unittest.TestCase):
    def test_c2042_juega_aliado_del_mismo_coste_y_distinto_nombre(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2042, Zone.MANO)
        elegido = colocar_libertadores(g, P0, 2066, Zone.LINEA_DEFENSA)
        buscado = colocar_libertadores(g, P1, 2022, Zone.CASTILLO)
        colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(talisman.uid))
        responder_libertadores(g, elegir=[elegido.uid, buscado.uid])
        self.assertIs(buscado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(buscado.controller, P0)
        self.assertIs(elegido.zona, Zone.CASTILLO)
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2042_sin_candidato_solo_roba_baraja_y_se_destierra(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2042, Zone.MANO)
        elegido = colocar_libertadores(g, P0, 2066, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P1, 2003, Zone.CASTILLO)  # coste 3
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(talisman.uid))
        responder_libertadores(g, elegir=[elegido.uid])
        self.assertIs(elegido.zona, Zone.CASTILLO)
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)


if __name__ == "__main__":
    unittest.main()
