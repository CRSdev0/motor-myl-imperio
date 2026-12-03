"""Lote 104 de Libertadores: Kultrung."""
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


class LoteLibertadores104(unittest.TestCase):
    def test_c2125_paga_para_generar_dos_oros(self):
        g = partida_libertadores(1)
        kultrung = colocar_libertadores(g, P0, 2125, Zone.RESERVA_ORO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        acc = activaciones_libertadores(g, kultrung)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 2)
        self.assertIs(kultrung.zona, Zone.ORO_PAGADO)

    def test_c2125_puesto_en_cementerio_sube_a_la_mano(self):
        g = partida_libertadores(1)
        kultrung = colocar_libertadores(g, P0, 2125, Zone.RESERVA_ORO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.mover(kultrung, Zone.CEMENTERIO, razon="destruida")
        g.disparar_salida_del_juego(kultrung, "destruida")
        responder_libertadores(g)
        self.assertIs(kultrung.zona, Zone.MANO)

    def test_c2125_configuracion(self):
        e = entrada_de_libertadores(2125)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["max_copias"], 1)
        self.assertEqual(e["activadas"][0]["coste"]["accion"], "pagar")
        self.assertEqual(
            e["activadas"][0]["programa"][0]["params"]["restriccion"]
            ["coste_impreso_min"], 4)


if __name__ == "__main__":
    unittest.main()
