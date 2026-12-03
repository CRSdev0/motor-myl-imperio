"""Lote 42 de Libertadores: Corvo Campesino."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores42(unittest.TestCase):
    def test_c2078_portador_mas3_y_furia(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2078, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 5 + 3)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_FURIA)

    def test_c2078_busca_aliado_barato_y_lo_juega_sin_habilidad(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2045, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2078, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        aliado = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2047, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, arma)[0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_ataque_al_entrar(aliado))

    def test_c2078_entrada_del_catalogo(self):
        e = entrada_de_libertadores(2078)
        self.assertEqual(e["continuas"][0]["ambito"], "portador")
        self.assertEqual(e["continuas"][0]["ambito"], "portador")


if __name__ == "__main__":
    unittest.main()
