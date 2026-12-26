"""Lote 113 de Libertadores: Ryujin el Atormentador (2238)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, relleno_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


def _base():
    g = partida_libertadores(1)
    relleno_libertadores(g, P0, Zone.CASTILLO, 10)
    relleno_libertadores(g, P1, Zone.CASTILLO, 6)
    ryujin = colocar_libertadores(g, P0, 2238, Zone.LINEA_DEFENSA)
    ryujin.turno_entrada_juego = g.state.turno - 1
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.DECLARAR_ATAQUE
    return g, ryujin


class LoteLibertadores113(unittest.TestCase):
    def test_c2238_bota_cuatro_para_reducir_un_oro(self):
        g = partida_libertadores(1)
        ryujin = colocar_libertadores(g, P0, 2238, Zone.MANO)
        relleno_libertadores(g, P0, Zone.CASTILLO, 8)
        relleno_libertadores(g, P1, Zone.CASTILLO, 4)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(ryujin.uid))
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_opcion("1"))
        self.assertIs(ryujin.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 4)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 0)

    def test_c2238_no_bota_ocho_para_pagar_un_oro(self):
        for exhuma in (False, True):
            with self.subTest(exhuma=exhuma):
                g = partida_libertadores(31)
                zona = Zone.CEMENTERIO if exhuma else Zone.MANO
                ryu = colocar_libertadores(g, P0, 2238, zona)
                relleno_libertadores(g, P0, Zone.CASTILLO, 12)
                relleno_libertadores(g, P1, Zone.CASTILLO, 7)
                g.state.tp = TP.VIGILIA_LIBRE
                oro_uno = g.state.oro_de_prueba(P0)
                a = Action.jugar(ryu.uid, via_exhumar=exhuma)
                self.assertNotIn(a, g.acciones_legales(P0))
                self.assertEqual(len(g.state.jugadores[P0].castillo), 12)
                g.state.oro_de_prueba(P0)
                self.assertIn(a, g.acciones_legales(P0))
                g.aplicar(a)
                self.assertEqual(tuple(g.elecciones[0].opciones), ("1",))
                self.assertNotIn(Action.elegir_opcion("2"), g.acciones_legales(P0))
                self.assertIs(oro_uno.zona, Zone.RESERVA_ORO)
                g.aplicar(Action.elegir_opcion("1"))
                self.assertIs(ryu.zona, Zone.LINEA_DEFENSA)
                self.assertEqual(len(g.state.jugadores[P0].castillo), 8)
                self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 2)

    def test_c2238_ataque_destierra_dos_cartas_suma_tres(self):
        g, ryujin = _base()
        c1 = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)  # coste 1
        c2 = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)  # coste 2
        g._declarar_ataque([ryujin.uid])
        responder_libertadores(g, elegir=[c1.uid, c2.uid])
        self.assertIs(c1.zona, Zone.DESTIERRO)
        self.assertIs(c2.zona, Zone.DESTIERRO)

    def test_c2238_baraja_tres_del_cementerio_y_roba_dos(self):
        g, ryujin = _base()
        g.state.tp = TP.VIGILIA_LIBRE
        cartas = [colocar_libertadores(g, P0, num, Zone.CEMENTERIO)
                  for num in (2001, 2018, 2036, 2081)]
        mano_antes = len(g.state.jugadores[P0].mano)
        acc = activaciones_libertadores(g, ryujin)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g, elegir=[c.uid for c in cartas[:3]])
        for carta in cartas[:3]:
            self.assertIn(carta.zona, (Zone.CASTILLO, Zone.MANO))
        self.assertIs(cartas[3].zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)

    def test_c2238_configuracion(self):
        e = entrada_de_libertadores(2238)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["reduccion_por_botar"],
                         {"minimo": 0, "por_oro": 4, "tope": 1})
        ataque = e["programa"][0]
        self.assertEqual(ataque["evento"], "ataque")
        self.assertTrue(ataque["opcional"])
        self.assertEqual(e["activadas"][0]["una_vez_por_turno"], True)

    def test_c2238_furia_impresa(self):
        g, ryujin = _base()
        self.assertTrue(C.keywords_con_auras(g, ryujin) & KW_FURIA)


if __name__ == "__main__":
    unittest.main()
