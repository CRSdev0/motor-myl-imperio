"""Cartas conectadas en F4 oleada 3 que no dependen de una pieza mayor.

#283 Quantum Megumi (D.COSTE/D.MOMENTOS): activada de una vez por turno y
Fase Final propia.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    PlantillaCartas, Zone, colocar, eventos, partida, relleno,
)
from test_cartas_oleada3_fuerza import activar  # noqa: E402

P0, P1 = 0, 1


class C283QuantumMegumi(PlantillaCartas):
    def test_c283_entrada_del_catalogo(self):
        e = self.assert_entrada(283, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 1)
        self.assertEqual(e["programa"][0]["evento"], "fase_final")

    def test_c283_activada_baraja_tres_del_cementerio_y_roba(self):
        g = partida(701)
        megumi = colocar(g, P0, 283, Zone.RESERVA_ORO)
        colocar(g, P0, 218, Zone.MANO)          # carta para pagar Barajar
        cementerio = relleno(g, P0, Zone.CEMENTERIO, 3)
        relleno(g, P0, Zone.CASTILLO, 6)
        antes = len(g.state.jugadores[P0].cementerio)
        activar(g, megumi, 0, *[c.uid for c in cementerio])
        self.assertTrue(eventos(g, "robar"))
        self.assertLess(len(g.state.jugadores[P0].cementerio), antes)

    def test_c283_fase_final_destierra_hasta_dos_de_los_cementerios(self):
        g = partida(702)
        megumi = colocar(g, P0, 283, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(megumi)
        c1 = relleno(g, P0, Zone.CEMENTERIO, 1)[0]
        c2 = relleno(g, P1, Zone.CEMENTERIO, 1)[0]
        g.disparar_evento_lote("fase_final", [megumi])
        from test_cartas_oleada3_fuerza import responder
        responder(g, opcion="2")
        self.assertIs(c1.zona, Zone.DESTIERRO)
        self.assertIs(c2.zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
