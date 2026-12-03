"""Lote 45 de Libertadores: Pincoy y Laftrache."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, jugar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores45(unittest.TestCase):
    # ------------------------------------------------------------ 2057
    def test_c2057_barajado_desde_mano_lo_juega_pagando(self):
        g = partida_libertadores(1)
        pincoy = colocar_libertadores(g, P0, 2057, Zone.MANO)
        fuente = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        E.barajar(g, P0, carta=pincoy.uid, fuente=fuente)
        responder_libertadores(g, aceptar=True)
        self.assertIs(pincoy.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 0)

    def test_c2057_etb_baraja_coste_2_cementerios_y_roba(self):
        g = partida_libertadores(1)
        pincoy = colocar_libertadores(g, P0, 2057, Zone.MANO)
        victima = colocar_libertadores(g, P1, 2059, Zone.LINEA_DEFENSA)
        cementerio = []
        for _ in range(3):
            cementerio.append(
                colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO))
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, pincoy)
        from myl.engine import Action
        g.aplicar(Action.elegir_cartas((victima.uid,)))
        g.aplicar(Action.elegir_cartas(tuple(c.uid for c in cementerio)))
        responder_libertadores(g)
        self.assertIs(victima.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 0)
        self.assertGreaterEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2057_configuracion(self):
        e = entrada_de_libertadores(2057)
        self.assertEqual(e["programa"][0]["evento"], "movida")
        self.assertTrue(e["programa"][0]["cuando"]["propia"])
        self.assertNotIn("sin_pagar_coste_impreso",
                         e["programa"][0]["params"])

    # ------------------------------------------------------------ 2101
    def test_c2101_barajado_desde_mano_lo_juega_reduciendo_uno(self):
        g = partida_libertadores(1)
        laftrache = colocar_libertadores(g, P0, 2101, Zone.MANO)
        fuente = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        E.barajar(g, P0, carta=laftrache.uid, fuente=fuente)
        responder_libertadores(g, aceptar=True)
        self.assertIs(laftrache.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 1)

    def test_c2101_etb_baraja_menores_y_oponentes_menos1(self):
        g = partida_libertadores(1)
        laftrache = colocar_libertadores(g, P0, 2101, Zone.MANO)
        debil = colocar_libertadores(g, P1, 2059, Zone.LINEA_DEFENSA)
        fuerte = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        propio = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        jugar_libertadores(g, laftrache)
        responder_libertadores(g)
        self.assertIs(debil.zona, Zone.CASTILLO)
        self.assertIs(fuerte.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(fuerte), 5 - 1)
        self.assertEqual(g.fuerza_efectiva(propio), 5)

    def test_c2101_configuracion(self):
        e = entrada_de_libertadores(2101)
        self.assertEqual(e["programa"][1]["params"]["filtro"],
                         "aliado_fuerza_menor_que_fuente")
        self.assertEqual(e["continuas"][0]["ambito"], "aliados_oponentes")


if __name__ == "__main__":
    unittest.main()
