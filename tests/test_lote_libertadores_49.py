"""Lote 49 de Libertadores: Depredar."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import estado_temporal  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, jugar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores49(unittest.TestCase):
    # ------------------------------------------------------------ 2240
    def test_c2240_reduce_coste_por_cada_aliado_en_juego(self):
        g = partida_libertadores(1)
        depredar = colocar_libertadores(g, P0, 2240, Zone.MANO)
        colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(depredar, jugador=P0), 3 - 2)

    def test_c2240_resolucion_tres_aliados_suma_3(self):
        g = partida_libertadores(1)
        depredar = colocar_libertadores(g, P0, 2240, Zone.MANO)
        uno = colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        dos = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        libre = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        jugar_libertadores(g, depredar)
        responder_libertadores(g, elegir=[uno.uid, dos.uid])
        for aliado in (uno, dos):
            self.assertTrue(C.silenciada(g, aliado))
            self.assertEqual(g.fuerza_efectiva(aliado), 0)
            # Texto: no pueden ser Destruidos, no prohibicion de toda salida.
            self.assertTrue(g.es_indestructible(aliado))
            self.assertFalse(estado_temporal(aliado, "no_sale"))
        self.assertFalse(C.silenciada(g, libre))
        self.assertEqual(g.fuerza_efectiva(libre), 3)
        self.assertFalse(estado_temporal(libre, "no_sale"))

    def test_c2240_configuracion(self):
        e = entrada_de_libertadores(2240)
        self.assertEqual(e["coste_propio"][0]["por_cada"]["contar"],
                         "aliados_en_juego")
        self.assertEqual(e["resolucion_talisman"]["inmunidades"], ["anular"])
        self.assertEqual(
            e["resolucion_talisman"]["objetivos_declaracion"][0]["suma_coste_max"],
            3)


if __name__ == "__main__":
    unittest.main()
