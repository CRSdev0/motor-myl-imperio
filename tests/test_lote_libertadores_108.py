"""Lote 108 de Libertadores: Tierra del Fuego (2219)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    relleno_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


def _partida_tierra(oros=4):
    g = partida_libertadores(1)
    relleno_libertadores(g, P0, Zone.CASTILLO, 8)
    relleno_libertadores(g, P1, Zone.CASTILLO, 4)
    tierra = colocar_libertadores(g, P0, 2219, Zone.MANO)
    propio = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
    rival = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
    arma = colocar_libertadores(g, P0, 2159, Zone.LINEA_DEFENSA)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    for _ in range(oros):
        g.state.oro_de_prueba(P0)
    return g, tierra, propio, rival, arma


def _oros(g, jugador=P0):
    p = g.state.jugadores[jugador]
    return len(p.zona(Zone.RESERVA_ORO)) + p.oro_virtual


def _jugar_y_elegir(g, tierra, opcion, *, elegir=()):
    g.aplicar(Action.jugar(tierra.uid))
    g.aplicar(Action.elegir_opcion(opcion))
    responder_libertadores(g, elegir=elegir)


class LoteLibertadores108(unittest.TestCase):
    def test_c2219_baraja_un_aliado_de_cada_jugador(self):
        g, tierra, propio, rival, _arma = _partida_tierra()
        _jugar_y_elegir(g, tierra, "barajar_aliados")
        self.assertIs(propio.zona, Zone.CASTILLO)
        self.assertIs(rival.zona, Zone.CASTILLO)
        self.assertIs(tierra.zona, Zone.DESTIERRO)

    def test_c2219_roba_tres_pagando_un_oro(self):
        g, tierra, *_ = _partida_tierra()
        mano_antes = len(g.state.jugadores[P0].mano)
        oro_antes = _oros(g)
        _jugar_y_elegir(g, tierra, "robar_tres")
        self.assertEqual(_oros(g), oro_antes - 1)
        # Tierra sale de la Mano; el resto del cambio son las tres robadas.
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1 + 3)
        self.assertIs(tierra.zona, Zone.DESTIERRO)

    def test_c2219_destierra_arma_o_totem_pagando_un_oro(self):
        g, tierra, _propio, _rival, arma = _partida_tierra()
        oro_antes = _oros(g)
        _jugar_y_elegir(g, tierra, "desterrar_arma_totem",
                        elegir=[arma.uid])
        self.assertIs(arma.zona, Zone.DESTIERRO)
        self.assertEqual(_oros(g), oro_antes - 1)
        self.assertIs(tierra.zona, Zone.DESTIERRO)

    def test_c2219_combina_efectos(self):
        g, tierra, propio, rival, _arma = _partida_tierra()
        mano_antes = len(g.state.jugadores[P0].mano)
        oro_antes = _oros(g)
        _jugar_y_elegir(g, tierra, "barajar_aliados+robar_tres")
        self.assertIs(propio.zona, Zone.CASTILLO)
        self.assertIs(rival.zona, Zone.CASTILLO)
        self.assertEqual(_oros(g), oro_antes - 1)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1 + 3)
        self.assertIs(tierra.zona, Zone.DESTIERRO)

    def test_c2219_los_modos_con_oro_no_se_ofrecen_sin_oro(self):
        g, tierra, propio, rival, _arma = _partida_tierra(oros=0)
        g.aplicar(Action.jugar(tierra.uid))
        # Solo queda el modo gratuito y se resuelve sin preguntar.
        self.assertFalse(g.elecciones)
        self.assertIs(propio.zona, Zone.CASTILLO)
        self.assertIs(rival.zona, Zone.CASTILLO)
        self.assertIs(tierra.zona, Zone.DESTIERRO)

    def test_c2219_configuracion(self):
        e = entrada_de_libertadores(2219)
        self.assertTrue(e["completo_carta"])
        r = e["resolucion_talisman"]
        self.assertEqual(r["destino_final"], "destierro")
        self.assertEqual(r["elige"], {"min": 1, "max": 3})
        self.assertEqual([m["id"] for m in r["modos_declaracion"]],
                         ["barajar_aliados", "desterrar_arma_totem",
                          "robar_tres"])


if __name__ == "__main__":
    unittest.main()
