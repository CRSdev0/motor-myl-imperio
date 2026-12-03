"""Lote 98 de Libertadores: Santos Pincheira."""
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


class LoteLibertadores98(unittest.TestCase):
    def _base(self):
        g = partida_libertadores(1)
        santos = colocar_libertadores(g, P0, 2060, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        return g, santos, aliado

    def test_c2060_habilidad_cancelada_da_dos_permanente(self):
        g, santos, aliado = self._base()
        g.disparar_evento_lote("habilidad_cancelada", (santos,))
        responder_libertadores(g)
        self.assertEqual(g.fuerza_efectiva(aliado), 5)

    def test_c2060_anulado_da_dos_permanente(self):
        e = entrada_de_libertadores(2060)
        efecto = e["al_ser_anulado"][0]
        self.assertEqual(efecto["v"], "modificar_fuerza")
        self.assertEqual(efecto["params"]["n"], 2)
        self.assertEqual(efecto["params"]["duracion"], "permanente")

    def test_c2060_destierra_y_gana_fuerza_por_coste(self):
        g, santos, aliado = self._base()
        carta = colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)
        acc = activaciones_libertadores(g, santos)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g, elegir=[carta.uid])
        self.assertIs(carta.zona, Zone.DESTIERRO)
        self.assertEqual(g.fuerza_efectiva(aliado), 5)

    def test_c2060_configuracion(self):
        e = entrada_de_libertadores(2060)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["programa"][0]["evento"], "habilidad_cancelada")
        act = e["activadas"][0]
        self.assertEqual(act["limite"], "en_tu_turno")
        self.assertEqual(act["programa"][-1]["params"]["n"]["tipo"],
                         "coste_carta")


if __name__ == "__main__":
    unittest.main()
