"""Lote 33 de Libertadores: Quicaví."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import KW_EXHUMAR  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    jugar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores33(unittest.TestCase):
    def test_c2034_etb_genera_oro(self):
        g = partida_libertadores(1)
        quicavi = colocar_libertadores(g, P0, 2034, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, quicavi)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c2034_etb_no_cancelable(self):
        e = entrada_de_libertadores(2034)
        self.assertEqual(e["programa"][0]["inmunidades"], ["cancelar"])

    def test_c2034_da_exhumar_a_carta_del_cementerio(self):
        g = partida_libertadores(1)
        quicavi = colocar_libertadores(g, P0, 2034, Zone.LINEA_DEFENSA)
        carta = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        g.aplicar(activaciones_libertadores(g, quicavi)[0])
        responder_libertadores(g, elegir=[carta.uid])
        self.assertTrue(keywords_efectivas(carta) & KW_EXHUMAR)

    def test_c2034_suprime_dano_de_combate(self):
        e = entrada_de_libertadores(2034)
        paso = e["activadas"][0]["programa"][1]
        self.assertEqual(paso["v"], "suprimir_dano")
        self.assertEqual(paso["params"]["via"], "combate")
        self.assertEqual(paso["params"]["vigencia"], "inicio_turno_propio")


if __name__ == "__main__":
    unittest.main()
