"""Lote 67 de Libertadores: Manu Tara."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores67(unittest.TestCase):
    def test_c2224_silencia_otros_oros_solo_desde_reserva(self):
        g = partida_libertadores(1)
        manu = colocar_libertadores(g, P0, 2224, Zone.RESERVA_ORO)
        colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        otro = colocar_libertadores(g, P0, 2207, Zone.RESERVA_ORO)
        self.assertTrue(C.silenciada(g, otro))
        self.assertFalse(C.silenciada(g, manu))
        manu.zona = Zone.LINEA_DEFENSA
        self.assertFalse(C.silenciada(g, otro))

    def test_c2224_carta_propia_al_cementerio_se_baraja(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2224, Zone.LINEA_APOYO)
        victima = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.destruir_varias([victima], razon="destruida")
        g.despachar_cementerio_pendientes()
        responder_libertadores(g, aceptar=True)
        self.assertIs(victima.zona, Zone.CASTILLO)

    def test_c2224_carta_rival_al_cementerio_no_se_baraja(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2224, Zone.LINEA_APOYO)
        victima = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.destruir_varias([victima], razon="destruida")
        g.despachar_cementerio_pendientes()
        responder_libertadores(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c2224_no_agrupable(self):
        g = partida_libertadores(1)
        manu = colocar_libertadores(g, P0, 2224, Zone.ORO_PAGADO)
        self.assertTrue(C.restricciones_sobre(g, manu, "agrupar"))

    def test_c2224_configuracion(self):
        e = entrada_de_libertadores(2224)
        self.assertEqual(e["continuas"][0]["zona"], "reserva_oro")
        self.assertEqual(e["restricciones"][0]["prohibe"], "agrupar")
        self.assertEqual(e["programa"][0]["cuando"]["dueno"], "propio")
        self.assertTrue(e["programa"][0]["una_vez_por_turno"])


if __name__ == "__main__":
    unittest.main()
