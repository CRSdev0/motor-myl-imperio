"""Lote 65 de Libertadores: Hiva."""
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


class LoteLibertadores65(unittest.TestCase):
    def test_c2234_destruye_aliado(self):
        g = partida_libertadores(1)
        hiva = colocar_libertadores(g, P0, 2234, Zone.LINEA_APOYO)
        aliado = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones_libertadores(g, hiva)[0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.CEMENTERIO)

    def test_c2234_silencia_otros_totems_si_controla_aliados(self):
        g = partida_libertadores(1)
        hiva = colocar_libertadores(g, P0, 2234, Zone.LINEA_APOYO)
        colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        totem = colocar_libertadores(g, P0, 2162, Zone.LINEA_APOYO)
        self.assertTrue(C.silenciada(g, totem))
        self.assertFalse(C.silenciada(g, hiva))

    def test_c2234_oros_no_disparan_si_no_controla_aliados(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2234, Zone.LINEA_APOYO)
        oro = colocar_libertadores(g, P0, 2207, Zone.RESERVA_ORO)
        self.assertFalse(C.puede_disparar_habilidades(g, oro)[0])
        colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        self.assertTrue(C.puede_disparar_habilidades(g, oro)[0])

    def test_c2234_configuracion(self):
        e = entrada_de_libertadores(2234)
        self.assertEqual(len(e["continuas"]), 2)
        self.assertEqual(e["continuas"][0]["efectos"][0]["tipo"], "silencia")
        self.assertEqual(e["continuas"][1]["efectos"][0]["tipo"],
                         "prohibe_oros_sin_aliados")


if __name__ == "__main__":
    unittest.main()
