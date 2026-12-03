"""Lote 69 de Libertadores: Ava Rei Púa."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores69(unittest.TestCase):
    def test_c2230_no_puede_ser_barajado(self):
        g = partida_libertadores(1)
        ava = colocar_libertadores(g, P0, 2230, Zone.LINEA_DEFENSA)
        self.assertTrue(C.prohibido_por_verbo(g, ava, "ser_barajado"))

    def test_c2230_roba_lo_mismo_que_el_oponente(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2230, Zone.LINEA_DEFENSA)
        for _ in range(5):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        E.robar(g, P1, n=2)
        responder_libertadores(g, aceptar=True)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2230_etb_muestra_la_mano(self):
        g = partida_libertadores(1)
        ava = colocar_libertadores(g, P0, 2230, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2018, Zone.MANO)
        g.disparar_evento_lote("etb", (ava,))
        responder_libertadores(g)
        self.assertTrue(any(e.tipo == "mostrar_carta"
                            for e in g.state.log.events))

    def test_c2230_configuracion(self):
        e = entrada_de_libertadores(2230)
        self.assertEqual(e["restricciones"][0]["prohibe"], "ser_barajado")
        self.assertEqual(e["programa"][0]["params"]["todas"], True)
        self.assertEqual(e["programa"][1]["cuando"]["jugador"], "rival")
        self.assertEqual(e["programa"][1]["params"]["n"]["tipo"],
                         "cantidad_evento")


if __name__ == "__main__":
    unittest.main()
