"""Lote 53 de Libertadores: Alicanto."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_INDESTERRABLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, jugar_libertadores,
    partida_libertadores, relleno_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores53(unittest.TestCase):
    # ------------------------------------------------------------ 2087
    def test_c2087_etb_destruye_aliado_oponente_de_fuerza_5_o_menos(self):
        g = partida_libertadores(1)
        alicanto = colocar_libertadores(g, P0, 2087, Zone.MANO)
        debil = colocar_libertadores(g, P1, 2057, Zone.LINEA_DEFENSA)
        otro = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        jugar_libertadores(g, alicanto)
        responder_libertadores(g, elegir=[debil.uid])
        self.assertIs(debil.zona, Zone.CEMENTERIO)
        self.assertIs(otro.zona, Zone.LINEA_DEFENSA)

    def test_c2087_descarta_hasta_cinco_y_gana_furia_e_indesterrable(self):
        g = partida_libertadores(1)
        alicanto = colocar_libertadores(g, P0, 2087, Zone.MANO)
        relleno = relleno_libertadores(g, P0, Zone.MANO, 6)
        enemigo = colocar_libertadores(g, P1, 2057, Zone.LINEA_DEFENSA)
        relleno_libertadores(g, P1, Zone.MANO, 8)
        jugar_libertadores(g, alicanto)
        responder_libertadores(g, elegir=[enemigo.uid] + [c.uid for c in relleno])
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 5)
        kws = C.keywords_con_auras(g, alicanto)
        self.assertTrue(kws & KW_FURIA)
        self.assertTrue(kws & KW_INDESTERRABLE)

    def test_c2087_configuracion(self):
        e = entrada_de_libertadores(2087)
        obj = e["programa"][0]["objetivos_declaracion"][0]
        self.assertEqual(obj["filtro"], "aliado_fuerza_5_o_menos")
        self.assertEqual(e["programa"][0]["pasos"][1]["params"]["hasta_tener"], 5)
        self.assertEqual(
            e["programa"][0]["pasos"][2]["condicion"]["tipo"],
            "mano_menos_que_rival")


if __name__ == "__main__":
    unittest.main()
