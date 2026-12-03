"""Lote 30 de Libertadores: Anticucho."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores30(unittest.TestCase):
    def test_c2252_portador_mas2(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2252, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 5 + 2)

    def test_c2252_ataque_pone_oro_en_pagado(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2252, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        oro = colocar_libertadores(g, P0, 2035, Zone.CEMENTERIO)
        g.disparar_ataque(arma)
        responder_libertadores(g, elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_c2252_con_pebre_oro_a_reserva_y_no_sale(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2252, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        colocar_libertadores(g, P0, 2254, Zone.RESERVA_ORO)
        oro = colocar_libertadores(g, P0, 2035, Zone.CEMENTERIO)
        g.disparar_ataque(arma)
        responder_libertadores(g, elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertFalse(g.state.puede_salir_del_juego(portador))

    def test_c2252_entrada_del_catalogo(self):
        e = entrada_de_libertadores(2252)
        self.assertEqual(e["continuas"][0]["ambito"], "portador")


if __name__ == "__main__":
    unittest.main()
