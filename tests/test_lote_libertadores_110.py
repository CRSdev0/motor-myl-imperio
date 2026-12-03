"""Lote 110 de Libertadores: Tukuturi (2235)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone, efectos as E  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    poner_oro_libertadores, relleno_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores110(unittest.TestCase):
    def test_c2235_etb_silencia_los_demas_oros(self):
        g = partida_libertadores(1)
        tukuturi = colocar_libertadores(g, P0, 2235, Zone.MANO)
        otro = colocar_libertadores(g, P0, 2081, Zone.RESERVA_ORO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        poner_oro_libertadores(g, tukuturi)
        responder_libertadores(g)
        self.assertTrue(C.silenciada(g, otro))
        self.assertFalse(C.silenciada(g, tukuturi))

    def test_c2235_dispara_si_el_oponente_roba_por_un_oro(self):
        g = partida_libertadores(1)
        tukuturi = colocar_libertadores(g, P0, 2235, Zone.RESERVA_ORO)
        oro_rival = colocar_libertadores(g, P1, 2081, Zone.RESERVA_ORO)
        otro = colocar_libertadores(g, P0, 2081, Zone.RESERVA_ORO)
        relleno_libertadores(g, P0, Zone.CASTILLO, 6)
        relleno_libertadores(g, P1, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        mano_antes = len(g.state.jugadores[P0].mano)
        E.robar(g, P0, n=1, a="rival", fuente=oro_rival)
        responder_libertadores(g)
        self.assertTrue(C.silenciada(g, tukuturi))
        self.assertTrue(C.silenciada(g, otro))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)

    def test_c2235_no_dispara_si_el_robo_no_es_de_un_oro(self):
        g = partida_libertadores(1)
        tukuturi = colocar_libertadores(g, P0, 2235, Zone.RESERVA_ORO)
        aliado = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        relleno_libertadores(g, P1, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        E.robar(g, P0, n=1, a="rival", fuente=aliado)
        self.assertFalse(g.elecciones)
        self.assertFalse(C.silenciada(g, tukuturi))

    def test_c2235_configuracion(self):
        e = entrada_de_libertadores(2235)
        self.assertTrue(e["completo_carta"])
        trigger = e["programa"][1]
        self.assertEqual(trigger["evento"], "robo")
        self.assertEqual(trigger["cuando"]["fuente_tipo"], ["oro"])
        self.assertTrue(trigger["opcional"])
        self.assertEqual(trigger["pasos"][0]["v"], "convertir")


if __name__ == "__main__":
    unittest.main()
