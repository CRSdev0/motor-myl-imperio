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
        for j in (0, 1):
            for aceptar in (True, False):
                with self.subTest(j=j, aceptar=aceptar):
                    from myl.engine import Action
                    g = partida_libertadores(1)
                    tuk = colocar_libertadores(g, j, 2235, Zone.RESERVA_ORO)
                    rival = colocar_libertadores(g, 1-j, 2081, Zone.RESERVA_ORO)
                    # Real response: Espíritu Desafiante can cancel an Oro ability.
                    cancelar = colocar_libertadores(g, 1-j, 2257, Zone.LINEA_DEFENSA)
                    g.modo_ventana_respuesta="siempre"
                    otro = colocar_libertadores(g, j, 2081, Zone.RESERVA_ORO)
                    relleno_libertadores(g, j, Zone.CASTILLO, 6)
                    relleno_libertadores(g, 1-j, Zone.CASTILLO, 6)
                    g.state.turno_de = g.state.activo = 1-j
                    g.state.inactivo = j
                    g.state.tp = TP.VIGILIA_LIBRE
                    E.robar(g, j, n=1, a="rival", fuente=rival)
                    self.assertTrue(g.elecciones)
                    p = g.elecciones[0]
                    self.assertEqual(p.parametro, "declaracion_disparadores")
                    self.assertFalse(tuk.conversion)
                    opciones = [a for a in g.acciones_legales() if a.tipo == Action.elegir_cartas(()).tipo]
                    accion = max(opciones, key=lambda a:len(a.uids)) if aceptar else next(a for a in opciones if not a.uids)
                    g.aplicar(accion)
                    self.assertEqual(bool(tuk.conversion), aceptar)
                    if aceptar:
                        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
                        self.assertFalse(C.silenciada(g, otro))
                        self.assertTrue(any(a.uid==cancelar.uid for a in g.acciones_legales()))
                        self.assertEqual(len(g.state.jugadores[j].mano), 0)
                    responder_libertadores(g)
                    self.assertEqual(C.silenciada(g, otro), aceptar)
                    self.assertEqual(len(g.state.jugadores[j].mano), 2 if aceptar else 0)


if __name__ == "__main__":
    unittest.main()
