"""Lote 63 de Libertadores: Cristo de Mayo."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores63(unittest.TestCase):
    def test_c2236_descarta_oro_y_busca_aliado_coste_2(self):
        g = partida_libertadores(1)
        cristo = colocar_libertadores(g, P0, 2236, Zone.RESERVA_ORO)
        descarte = colocar_libertadores(g, P0, 2035, Zone.MANO)
        buscado = colocar_libertadores(g, P0, 2059, Zone.CASTILLO)
        colocar_libertadores(g, P0, 2101, Zone.CASTILLO)
        g.aplicar(next(a for a in activaciones_libertadores(g, cristo)
                      if a.objetivo == 0))
        responder_libertadores(g, elegir=[buscado.uid])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(buscado.zona, Zone.MANO)

    def test_c2236_paga_convierte_baraja_y_descarta_si_coste_4(self):
        g = partida_libertadores(1)
        cristo = colocar_libertadores(g, P0, 2236, Zone.RESERVA_ORO)
        caro = colocar_libertadores(g, P1, 2052, Zone.LINEA_DEFENSA)
        descarte = colocar_libertadores(g, P0, 2035, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.aplicar(next(a for a in activaciones_libertadores(g, cristo)
                      if a.objetivo == 1))
        responder_libertadores(g, elegir=[caro.uid, descarte.uid])
        self.assertIs(caro.zona, Zone.CASTILLO)
        self.assertIs(cristo.zona, Zone.ORO_PAGADO)
        self.assertTrue(C.silenciada(g, cristo))
        self.assertIs(descarte.zona, Zone.CEMENTERIO)

    def test_c2236_configuracion(self):
        e = entrada_de_libertadores(2236)
        self.assertEqual(e["restricciones"][0]["prohibe"], "perder_habilidad")
        self.assertEqual(e["activadas"][0]["coste"]["filtro"],
                         "oro_o_talisman")
        self.assertEqual(e["activadas"][1]["coste"]["accion"], "pagar")
        self.assertEqual(e["activadas"][1]["programa"][4]["condicion"]["n"], 4)


if __name__ == "__main__":
    unittest.main()
