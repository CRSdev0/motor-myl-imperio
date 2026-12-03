"""Lote 37 de Libertadores: Bandido Neira."""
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
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores37(unittest.TestCase):
    def test_c2061_furia(self):
        g = partida_libertadores(1)
        neira = colocar_libertadores(g, P0, 2061, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, neira) & KW_FURIA)

    def test_c2061_destierra_dos_del_cementerio(self):
        g = partida_libertadores(1)
        neira = colocar_libertadores(g, P0, 2061, Zone.LINEA_DEFENSA)
        uno = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P1, 2057, Zone.CEMENTERIO)
        g.disparar_evento_lote("dano_combate", (neira,))
        responder_libertadores(g, elegir=[uno.uid, otro.uid])
        self.assertIs(uno.zona, Zone.DESTIERRO)
        self.assertIs(otro.zona, Zone.DESTIERRO)

    def test_c2061_con_dos_bandidos_pone_oro_en_pagado(self):
        g = partida_libertadores(1)
        neira = colocar_libertadores(g, P0, 2061, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2103, Zone.LINEA_DEFENSA)
        oro = colocar_libertadores(g, P0, 2035, Zone.CEMENTERIO)
        g.disparar_evento_lote("dano_combate", (neira,))
        responder_libertadores(g, opcion="oro", elegir=[oro.uid])
        self.assertIn(oro, g.state.jugadores[P0].zona(Zone.ORO_PAGADO))

    def test_c2061_condicion_dos_bandidos(self):
        e = entrada_de_libertadores(2061)
        cond = e["programa"][0]["condicion"]
        self.assertEqual(cond["filtro"], {"tipo": "nombre_bandido_impreso"})
        self.assertEqual(cond["n"], 2)


if __name__ == "__main__":
    unittest.main()
