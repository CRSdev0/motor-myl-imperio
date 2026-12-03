"""Lote 97 de Libertadores: Humberstone."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores97(unittest.TestCase):
    def _base(self):
        g = partida_libertadores(1)
        hum = colocar_libertadores(g, P0, 2202, Zone.LINEA_APOYO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        return g, hum

    def test_c2202_inmune_tras_dos_activaciones_rivales(self):
        g, hum = self._base()
        g.registrar_activacion(P1, fuera_del_juego=False)
        g.registrar_activacion(P1, fuera_del_juego=False)
        self.assertEqual(g.inmunidades_condicionales_de(hum, P0),
                         frozenset({"anular", "cancelar"}))

    def test_c2202_inmune_tras_dos_talismanes_rivales(self):
        g, hum = self._base()
        for _ in range(2):
            g.state.registrar_historial(
                P1, "jugada", tipo_carta="talisman", cantidad=1)
        self.assertEqual(g.inmunidades_condicionales_de(hum, P0),
                         frozenset({"anular", "cancelar"}))

    def test_c2202_no_inmune_sin_condicion(self):
        g, hum = self._base()
        self.assertEqual(g.inmunidades_condicionales_de(hum, P0), frozenset())

    def test_c2202_juega_aliado_desde_mano_con_descuento(self):
        g, hum = self._base()
        aliado = colocar_libertadores(g, P0, 2001, Zone.MANO)
        g.state.oro_de_prueba(P0)
        acc = activaciones_libertadores(g, hum)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    def test_c2202_juega_aliado_desde_cementerio(self):
        g, hum = self._base()
        aliado = colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        g.aplicar(activaciones_libertadores(g, hum)[0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c2202_configuracion(self):
        e = entrada_de_libertadores(2202)
        self.assertTrue(e["completo_carta"])
        inm = e["inmunidades_condicionales"][0]
        self.assertEqual(inm["inmunidades"], ["anular", "cancelar"])
        self.assertEqual(inm["condicion"]["tipo"], "alguna")
        act = e["activadas"][0]
        self.assertEqual(act["limite"], "en_tu_turno")
        self.assertEqual(act["programa"][0]["params"]["reduccion_coste"],
                         {"cantidad": 1, "minimo": 1})


if __name__ == "__main__":
    unittest.main()
