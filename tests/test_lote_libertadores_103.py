"""Lote 103 de Libertadores: Moraleda."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores103(unittest.TestCase):
    def test_c2068_talismanes_mas1_con_tres_tipos_desterrados(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2068, Zone.LINEA_DEFENSA)
        for n in (2018, 2202, 2035):
            colocar_libertadores(g, P0, n, Zone.DESTIERRO)
        talisman = colocar_libertadores(g, P0, 2072, Zone.MANO)
        self.assertEqual(C.recargos_jugar(g, talisman, P0), 1)

    def test_c2068_sin_tres_tipos_no_recarga(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2068, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2018, Zone.DESTIERRO)
        colocar_libertadores(g, P0, 2001, Zone.DESTIERRO)
        talisman = colocar_libertadores(g, P0, 2072, Zone.MANO)
        self.assertEqual(C.recargos_jugar(g, talisman, P0), 0)

    def test_c2068_salida_roba_una(self):
        g = partida_libertadores(1)
        moraleda = colocar_libertadores(g, P0, 2068, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        antes = len(g.state.jugadores[P0].mano)
        g.disparar_evento_lote("salida", (moraleda,))
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), antes + 1)

    def test_c2068_configuracion(self):
        e = entrada_de_libertadores(2068)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["continuas"][0]["condiciones"][0]["n"], 3)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["salida", "movida"])


if __name__ == "__main__":
    unittest.main()
