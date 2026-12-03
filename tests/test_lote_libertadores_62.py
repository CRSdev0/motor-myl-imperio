"""Lote 62 de Libertadores: Casa Colorada."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    jugar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores62(unittest.TestCase):
    def test_c2121_etb_destierra_carta_coste_2(self):
        g = partida_libertadores(1)
        casa = colocar_libertadores(g, P0, 2121, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2059, Zone.LINEA_DEFENSA)
        jugar_libertadores(g, casa)
        responder_libertadores(g, aceptar=True, opcion="desterrar",
                               elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c2121_vigilia_baraja_cementerios_y_roba(self):
        g = partida_libertadores(1)
        casa = colocar_libertadores(g, P0, 2121, Zone.LINEA_APOYO)
        cementerio = [colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO),
                      colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO),
                      colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)]
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.aplicar(next(a for a in activaciones_libertadores(g, casa)
                      if a.objetivo == 0))
        responder_libertadores(g, elegir=[c.uid for c in cementerio])
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 0)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 0)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2121_fase_final_oponente_destierra_y_roba(self):
        g = partida_libertadores(1)
        casa = colocar_libertadores(g, P0, 2121, Zone.LINEA_APOYO)
        cementerio = [colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO),
                      colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)]
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.disparar_evento_lote("fase_final", (casa,))
        responder_libertadores(g, aceptar=True, opcion="desterrar",
                               elegir=[c.uid for c in cementerio])
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 0)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 0)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2121_configuracion(self):
        e = entrada_de_libertadores(2121)
        self.assertEqual(len(e["programa"][0]["modos_declaracion"]), 2)
        self.assertEqual(e["programa"][1]["turno"], "oponente")
        self.assertEqual(e["activadas"][0]["momentos"], ["vigilia_propia"])
        self.assertEqual(len(e["activadas"][0]["opciones"]), 2)


if __name__ == "__main__":
    unittest.main()
