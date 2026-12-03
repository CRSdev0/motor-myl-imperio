"""Lote 39 de Libertadores: Juan José Carrera y Justo Estay."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores39(unittest.TestCase):
    # ------------------------------------------------------------ 2064
    def test_c2064_etb_da_fuerza_y_destino_al_destierro(self):
        g = partida_libertadores(1)
        carrera = colocar_libertadores(g, P0, 2064, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        g.disparar_evento_lote("etb", (carrera,))
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertEqual(g.fuerza_efectiva(aliado), 5 + 3)

    def test_c2064_ataque_con_un_solo_aliado(self):
        e = entrada_de_libertadores(2064)
        paso = next(p for p in e["programa"]
                    if p["evento"] == "ataque_declarado")
        self.assertEqual(paso["cuando"], {"jugador": "propio", "n_atacantes": 1})

    def test_c2064_indestructible_e_inmune_a_anular(self):
        g = partida_libertadores(1)
        carrera = colocar_libertadores(g, P0, 2064, Zone.LINEA_DEFENSA)
        self.assertTrue(
            C.keywords_con_auras(g, carrera) & KW_INDESTRUCTIBLE)
        e = entrada_de_libertadores(2064)
        self.assertEqual(e["inmunidades"], ["anular"])
        self.assertEqual(e["momentos_jugar"], ["bloqueo"])

    # ------------------------------------------------------------ 2065
    def test_c2065_etb_oro_al_pagado(self):
        g = partida_libertadores(1)
        justo = colocar_libertadores(g, P0, 2065, Zone.LINEA_DEFENSA)
        oro = colocar_libertadores(g, P0, 2035, Zone.MANO)
        g.disparar_evento_lote("etb", (justo,))
        responder_libertadores(g, elegir=[oro.uid])
        self.assertIn(oro, g.state.jugadores[P0].zona(Zone.ORO_PAGADO))

    def test_c2065_ataque_baraja_y_busca_aliado(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2065, Zone.LINEA_DEFENSA)
        carta = colocar_libertadores(g, P0, 2001, Zone.MANO)
        spare = colocar_libertadores(g, P0, 2045, Zone.MANO)
        buscado = colocar_libertadores(g, P0, 2057, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2045, Zone.CASTILLO)
        g.disparar_ataque_declarado(1)
        g.aplicar(Action.elegir_cartas((spare.uid,)))
        g.aplicar(Action.elegir_cartas((buscado.uid,)))
        self.assertIs(spare.zona, Zone.CASTILLO)
        self.assertIs(buscado.zona, Zone.MANO)

    def test_c2065_indestructible(self):
        g = partida_libertadores(1)
        justo = colocar_libertadores(g, P0, 2065, Zone.LINEA_DEFENSA)
        self.assertTrue(
            C.keywords_con_auras(g, justo) & KW_INDESTRUCTIBLE)


if __name__ == "__main__":
    unittest.main()
