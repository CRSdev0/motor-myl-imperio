"""Lote 60 de Libertadores: Cénuku."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, relleno_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores60(unittest.TestCase):
    def test_c2214_destierra_carta_coste_3_y_reparte_por_su_coste(self):
        g = partida_libertadores(1)
        cenuku = colocar_libertadores(g, P0, 2214, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P1, 2059, Zone.LINEA_DEFENSA)
        cementerio = [colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO),
                      colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO),
                      colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)]
        g.aplicar(next(a for a in activaciones_libertadores(g, cenuku)
                      if a.objetivo == 0))
        responder_libertadores(g, elegir=[objetivo.uid]
                               + [c.uid for c in cementerio])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertGreaterEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)
        restantes = (len(g.state.jugadores[P0].zona(Zone.CEMENTERIO))
                     + len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)))
        self.assertLessEqual(restantes, 1)

    def test_c2214_destierra_al_azar_de_la_mano_rival(self):
        g = partida_libertadores(1)
        cenuku = colocar_libertadores(g, P0, 2214, Zone.LINEA_DEFENSA)
        relleno_libertadores(g, P1, Zone.MANO, 3)
        relleno_libertadores(g, P0, Zone.CEMENTERIO, 3)
        g.aplicar(next(a for a in activaciones_libertadores(g, cenuku)
                      if a.objetivo == 1))
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.MANO)), 2)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2214_configuracion(self):
        e = entrada_de_libertadores(2214)
        self.assertTrue(e["activadas"][0]["una_vez_por_turno"])
        self.assertEqual(len(e["activadas"][0]["opciones"]), 2)
        repartir = e["activadas"][0]["opciones"][0]["programa"][3]
        self.assertEqual(repartir["op"], "repartir")
        self.assertEqual(repartir["n"]["medida"], "coste")


if __name__ == "__main__":
    unittest.main()
