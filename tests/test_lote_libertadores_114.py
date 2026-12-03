"""Lote 114 de Libertadores: Shoki (2241)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    relleno_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


def _base():
    g = partida_libertadores(1)
    relleno_libertadores(g, P0, Zone.CASTILLO, 8)
    relleno_libertadores(g, P1, Zone.CASTILLO, 8)
    shoki = colocar_libertadores(g, P0, 2241, Zone.LINEA_DEFENSA)
    shoki.turno_entrada_juego = g.state.turno - 1
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.DECLARAR_ATAQUE
    return g, shoki


class LoteLibertadores114(unittest.TestCase):
    def test_c2241_ataque_solo_recarga_habilidades_coste_3(self):
        g, shoki = _base()
        c1 = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)  # coste 1
        c3 = colocar_libertadores(g, P1, 2003, Zone.LINEA_DEFENSA)  # coste 3
        c4 = colocar_libertadores(g, P1, 2004, Zone.LINEA_DEFENSA)  # coste 4
        g._declarar_ataque([shoki.uid])
        responder_libertadores(g, elegir=[c1.uid])
        self.assertIs(c1.zona, Zone.CEMENTERIO)
        self.assertEqual(g.recargo_disparar(P1, c3), 1)
        self.assertEqual(g.recargo_disparar(P1, c4), 0)

    def test_c2241_fase_final_destierra_dos_y_roba(self):
        g, shoki = _base()
        g.state.tp = TP.INICIO_FASE_FINAL
        cartas = [colocar_libertadores(g, P0, num, Zone.CEMENTERIO)
                  for num in (2001, 2018, 2036)]
        mano_antes = len(g.state.jugadores[P0].mano)
        g._disparar_ventana("fase_final")
        responder_libertadores(g)
        self.assertEqual(
            sorted(c.zona for c in cartas),
            sorted([Zone.DESTIERRO, Zone.DESTIERRO, Zone.CEMENTERIO]))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 1)

    def test_c2241_furia_impresa(self):
        g, shoki = _base()
        self.assertTrue(C.keywords_con_auras(g, shoki) & KW_FURIA)

    def test_c2241_configuracion(self):
        e = entrada_de_libertadores(2241)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["programa"][0]["condiciones"][0]["tipo"],
                         "ataca_solo")
        recargo = e["programa"][0]["pasos"][0]["params"]
        self.assertEqual(recargo["aplica"], "disparar")
        self.assertEqual(recargo["filtro"], "coste_3_o_menos")
        self.assertEqual(e["programa"][1]["evento"], "fase_final")


if __name__ == "__main__":
    unittest.main()
