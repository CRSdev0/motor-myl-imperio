"""Lote 14 de Libertadores: Huenchula e Invunche."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, jugar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores14(unittest.TestCase):
    # ------------------------------------------------------------ 2099
    def test_c2099_barajada_de_la_mano_roba_una(self):
        g = partida_libertadores(1)
        huenchula = colocar_libertadores(g, P0, 2099, Zone.MANO)
        fuente = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        E.barajar(g, P0, carta=huenchula.uid, fuente=fuente)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2099_etb_destierra_o_baraja_coste_3(self):
        g = partida_libertadores(1)
        huenchula = colocar_libertadores(g, P0, 2099, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2003, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, huenchula)
        responder_libertadores(g, opcion="desterrar", elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2099_oponentes_menos2(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2099, Zone.LINEA_DEFENSA)
        oponente = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(oponente), 5 - 2)

    # ------------------------------------------------------------ 2113
    def test_c2113_no_porta_armas(self):
        g = partida_libertadores(1)
        invunche = colocar_libertadores(g, P0, 2113, Zone.LINEA_DEFENSA)
        self.assertIsNotNone(g._prohibicion_portar_arma(invunche))

    def test_c2113_al_buscar_en_castillo_oponente_destierra_tope(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2113, Zone.LINEA_DEFENSA)
        mandinga = colocar_libertadores(g, P0, 2070, Zone.LINEA_DEFENSA)
        propio = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        ajeno = colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, mandinga)[0])
        responder_libertadores(g, elegir=[propio.uid, ajeno.uid])
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 1)


if __name__ == "__main__":
    unittest.main()
