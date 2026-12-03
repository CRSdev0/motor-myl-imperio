"""Lote 13 de Libertadores: Brujo Mendigo, Javiera Carrera y Sumpall.

2110 y 2107 completas; 2140 queda parcial por el observador global de
movimientos (solo se prueba su ETB).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, TP, Zone, cards  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, jugar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores13(unittest.TestCase):
    # ------------------------------------------------------------ 2110
    def test_c2110_no_puede_portar_armas(self):
        g = partida_libertadores(1)
        brujo = colocar_libertadores(g, P0, 2110, Zone.LINEA_DEFENSA)
        self.assertIsNotNone(g._prohibicion_portar_arma(brujo))

    def test_c2110_al_atacar_gana_fuerza_por_aliados_en_destierro(self):
        g = partida_libertadores(1)
        brujo = colocar_libertadores(g, P0, 2110, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2001, Zone.DESTIERRO)
        colocar_libertadores(g, P0, 2045, Zone.DESTIERRO)
        g.state.tp = TP.DECLARAR_ATAQUE
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.aplicar(Action.atacar([brujo.uid]))
        responder_libertadores(g)
        self.assertEqual(g.fuerza_efectiva(brujo), 1 + 2)

    # ------------------------------------------------------------ 2107
    def test_c2107_duplica_fuerza_de_un_aliado(self):
        g = partida_libertadores(1)
        javiera = colocar_libertadores(g, P0, 2107, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        self.assertIn(0, [a.objetivo for a in
                          activaciones_libertadores(g, javiera)])
        g.aplicar([a for a in activaciones_libertadores(g, javiera)
                   if a.objetivo == 0][0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertEqual(g.fuerza_efectiva(aliado), 5 * 2)

    def test_c2107_triplica_y_no_sale_si_es_carrera(self):
        g = partida_libertadores(1)
        javiera = colocar_libertadores(g, P0, 2107, Zone.LINEA_DEFENSA)
        carrera = colocar_libertadores(g, P0, 2024, Zone.LINEA_DEFENSA)
        g.aplicar([a for a in activaciones_libertadores(g, javiera)
                   if a.objetivo == 0][0])
        responder_libertadores(g, elegir=[carrera.uid])
        self.assertEqual(g.fuerza_efectiva(carrera), 4 * 3)
        self.assertTrue(cards.estado_temporal(carrera, "no_sale"))

    def test_c2107_vigilia_destierra_tres_y_roba(self):
        g = partida_libertadores(1)
        javiera = colocar_libertadores(g, P0, 2107, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.aplicar([a for a in activaciones_libertadores(g, javiera)
                   if a.objetivo == 1][0])
        g.aplicar(Action.elegir_opcion("propio"))
        g.aplicar(Action.elegir_opcion("2"))
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.DESTIERRO)), 2)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    # ------------------------------------------------------------ 2140
    def test_c2140_etb_dos_aliados_oponentes_fuerza_0(self):
        g = partida_libertadores(1)
        sumpall = colocar_libertadores(g, P0, 2140, Zone.MANO)
        a = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        b = colocar_libertadores(g, P1, 2045, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, sumpall)
        responder_libertadores(g, elegir=[a.uid, b.uid])
        self.assertEqual(g.fuerza_efectiva(a), 0)
        self.assertEqual(g.fuerza_efectiva(b), 0)

    def test_c2140_observa_aliado_barajado_de_la_mano(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2140, Zone.LINEA_DEFENSA)
        fuente = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        barajada = colocar_libertadores(g, P0, 2045, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        for _ in range(2):
            colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)
        E.barajar(g, P0, carta=barajada.uid, fuente=fuente)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_opcion("propio"))
        responder_libertadores(g)
        self.assertEqual(
            len(g.state.jugadores[P0].zona(Zone.DESTIERRO)), 2)
        self.assertEqual(
            len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 0)


if __name__ == "__main__":
    unittest.main()
