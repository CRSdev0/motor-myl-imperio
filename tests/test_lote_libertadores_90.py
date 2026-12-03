"""Lote 90 de Libertadores: Cruz de Borgoña (peaje de Barajar)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone, efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores90(unittest.TestCase):
    def _base(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2205, Zone.RESERVA_ORO)
        objetivo = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        fuente = colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        return g, objetivo, fuente

    def test_c2205_oponente_paga_una_carta_de_su_mano(self):
        g, objetivo, fuente = self._base()
        pago = colocar_libertadores(g, P1, 2001, Zone.MANO)
        E.barajar(g, P1, n=1, objetivo="en_juego", filtro="aliado",
                  controlador="oponente", fuente=fuente)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertIs(pago.zona, Zone.CASTILLO)
        self.assertTrue(any(e.tipo == "peaje_barajar"
                            for e in g.state.log.events))

    def test_c2205_sin_cartas_no_puede_barajar(self):
        g, objetivo, fuente = self._base()
        E.barajar(g, P1, n=1, objetivo="en_juego", filtro="aliado",
                  controlador="oponente", fuente=fuente)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(any(e.tipo == "barajar_protegida"
                            for e in g.state.log.events))

    def test_c2205_el_dueno_baraja_sin_peaje(self):
        g, objetivo, _fuente = self._base()
        propio = colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        mano = list(g.state.jugadores[P0].mano)
        E._barajar_una(g, objetivo, "propia", fuente=propio, jugador=P0)
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(list(g.state.jugadores[P0].mano), mano)

    def test_c2205_configuracion(self):
        e = entrada_de_libertadores(2205)
        self.assertTrue(e["completo_carta"])
        restr = e["restricciones"][0]
        self.assertEqual(restr["alcance"], "propio")
        self.assertEqual(restr["fuentes_bloqueadas"], "oponente")
        self.assertEqual(restr["escape"]["accion"], "barajar")


if __name__ == "__main__":
    unittest.main()
