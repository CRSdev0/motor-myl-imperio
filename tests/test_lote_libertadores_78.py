"""Lote 78 de Libertadores: Ngenechén y Basilisco Chilote."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activar_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores78(unittest.TestCase):
    # ------------------------------------------------------------ 2004/2170
    def test_c2004_etb_destierra_suma_6(self):
        g = partida_libertadores(1)
        ng = colocar_libertadores(g, P0, 2004, Zone.LINEA_DEFENSA)
        a = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)  # coste 1
        b = colocar_libertadores(g, P1, 2003, Zone.LINEA_DEFENSA)  # coste 3
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (ng,))
        responder_libertadores(g, elegir=[a.uid, b.uid])
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIs(b.zona, Zone.DESTIERRO)

    def test_c2004_comienzo_turno_oponente_oro_y_roba(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2004, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.INICIO_DE_TURNO
        g._disparar_ventana("comienzo_turno")
        responder_libertadores(g)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2004_baraja_para_prevenir_configuracion(self):
        e = entrada_de_libertadores(2004)
        self.assertTrue(e["completo_carta"])
        activada = e["activadas"][0]
        self.assertEqual(activada["coste"]["accion"], "barajar")
        self.assertEqual([o["id"] for o in activada["opciones"]],
                         ["carta", "jugador"])
        for opcion in activada["opciones"]:
            self.assertEqual(opcion["respuesta"]["categoria"], "prevenir")
            self.assertEqual(opcion["programa"][0]["v"], "prevenir")

    def test_c2170_replica_y_previene(self):
        e = entrada_de_libertadores(2170)
        self.assertEqual(e["programa"], entrada_de_libertadores(2004)["programa"])
        g = partida_libertadores(1)
        ng = colocar_libertadores(g, P0, 2170, Zone.LINEA_DEFENSA)
        a = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (ng,))
        responder_libertadores(g, elegir=[a.uid])
        self.assertIs(a.zona, Zone.DESTIERRO)

    def test_c2170_comienzo_turno_oponente_oro_y_roba(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2170, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.INICIO_DE_TURNO
        g._disparar_ventana("comienzo_turno")
        responder_libertadores(g)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2170_baraja_para_prevenir_configuracion(self):
        e = entrada_de_libertadores(2170)
        activada = e["activadas"][0]
        self.assertEqual(activada["coste"]["accion"], "barajar")
        for opcion in activada["opciones"]:
            self.assertEqual(opcion["respuesta"]["categoria"], "prevenir")

    # ------------------------------------------------------------ 2094
    def test_c2094_desde_la_mano_se_convierte_en_oro_pagado(self):
        g = partida_libertadores(1)
        basilisco = colocar_libertadores(g, P0, 2094, Zone.MANO)
        otro = colocar_libertadores(g, P0, 2003, Zone.MANO)  # coste 3
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.habilidad(basilisco.uid, 0, seleccion=[otro.uid]))
        responder_libertadores(g)
        self.assertIs(basilisco.zona, Zone.ORO_PAGADO)
        self.assertEqual(g.state.tipo_efectivo(basilisco).value, "Oro")
        self.assertTrue(C.silenciada(g, basilisco))
        self.assertIs(otro.zona, Zone.CASTILLO)

    def test_c2094_baraja_hasta_dos_del_cementerio(self):
        g = partida_libertadores(1)
        basilisco = colocar_libertadores(g, P0, 2094, Zone.LINEA_DEFENSA)
        cartas = [colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
                  for _ in range(3)]
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, basilisco, 1)
        en_cementerio = len(g.state.jugadores[P0].zona(Zone.CEMENTERIO))
        self.assertLess(en_cementerio, 3)

    def test_c2094_configuracion(self):
        e = entrada_de_libertadores(2094)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["activadas"][0]["zona"], "mano")
        coste = e["activadas"][0]["coste"]
        self.assertEqual(coste["posicion"], "tope")
        self.assertEqual(coste["oro"], 1)


if __name__ == "__main__":
    unittest.main()
