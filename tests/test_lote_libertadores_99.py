"""Lote 99 de Libertadores: Camilo Henríquez."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores99(unittest.TestCase):
    def test_c2025_etb_destierra_y_reparte_tope(self):
        g = partida_libertadores(1)
        camilo = colocar_libertadores(g, P0, 2025, Zone.LINEA_DEFENSA)
        victima = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        mano_antes = len(g.state.jugadores[P0].mano)
        g.disparar_evento_lote("etb", (camilo,))
        responder_libertadores(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 2)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)

    def test_c2025_coste_0_pierde_habilidad(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2025, Zone.LINEA_DEFENSA)
        barato = colocar_libertadores(g, P0, 2090, Zone.LINEA_DEFENSA)
        normal = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        self.assertTrue(C.silenciada(g, barato))
        self.assertFalse(C.silenciada(g, normal))

    def test_c2025_coste_0_cuesta_un_oro_mas(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2025, Zone.LINEA_DEFENSA)
        barato = colocar_libertadores(g, P0, 2090, Zone.LINEA_DEFENSA)
        normal = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        self.assertEqual(C.recargos_jugar(g, barato, P0), 1)
        self.assertEqual(C.recargos_jugar(g, normal, P0), 0)

    def test_c2025_configuracion(self):
        e = entrada_de_libertadores(2025)
        self.assertTrue(e["completo_carta"])
        mirar = e["programa"][0]["pasos"][1]
        self.assertEqual(mirar["params"]["destinos"],
                         ["destierro", "destierro", "mano", "mano"])
        cont = e["continuas"][0]
        self.assertEqual(cont["filtro"], {"coste_max": 0})
        self.assertEqual(cont["efectos"][0]["tipo"], "silencia")


if __name__ == "__main__":
    unittest.main()
