"""Lote 44 de Libertadores: Kanillu y Tres Pascualas."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, jugar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores44(unittest.TestCase):
    # ------------------------------------------------------------ 2059
    def test_c2059_barajado_desde_mano_lo_juega_sin_coste(self):
        g = partida_libertadores(1)
        kanillu = colocar_libertadores(g, P0, 2059, Zone.MANO)
        fuente = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        E.barajar(g, P0, carta=kanillu.uid, fuente=fuente)
        responder_libertadores(g, aceptar=True)
        self.assertIs(kanillu.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    def test_c2059_etb_busca_talisman_coste_2_y_baraja_una_de_la_mano(self):
        g = partida_libertadores(1)
        kanillu = colocar_libertadores(g, P0, 2059, Zone.MANO)
        talisman = colocar_libertadores(g, P0, 2155, Zone.CASTILLO)
        descartable = colocar_libertadores(g, P0, 2001, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, kanillu)
        from myl.engine import Action
        g.aplicar(Action.elegir_cartas((talisman.uid,)))
        g.aplicar(Action.elegir_cartas((descartable.uid,)))
        responder_libertadores(g)
        self.assertIs(talisman.zona, Zone.MANO)
        self.assertIs(descartable.zona, Zone.CASTILLO)

    def test_c2059_configuracion(self):
        e = entrada_de_libertadores(2059)
        movida = e["programa"][0]
        self.assertEqual(movida["evento"], "movida")
        self.assertEqual(movida["cuando"]["fuente_tipo"], "aliado")
        self.assertTrue(e["programa"][1]["pasos"][0]["params"]["filtro"])

    # ------------------------------------------------------------ 2141
    def test_c2141_barajado_desde_mano_lo_juega_reduciendo_uno(self):
        g = partida_libertadores(1)
        tres = colocar_libertadores(g, P0, 2141, Zone.MANO)
        fuente = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        E.barajar(g, P0, carta=tres.uid, fuente=fuente)
        responder_libertadores(g, aceptar=True)
        self.assertIs(tres.zona, Zone.LINEA_DEFENSA)
        # Coste 2 reducido en 1: solo se paga un Oro.
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 1)

    def test_c2141_etb_convierte_oro_oponente_aliados_menos1(self):
        g = partida_libertadores(1)
        tres = colocar_libertadores(g, P0, 2141, Zone.MANO)
        oro = colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
        oponente = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        propio = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        jugar_libertadores(g, tres)
        responder_libertadores(g, elegir=[oro.uid])
        self.assertIs(tres.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(oponente), 5 - 1)
        self.assertEqual(g.fuerza_efectiva(propio), 5)

    def test_c2141_configuracion(self):
        e = entrada_de_libertadores(2141)
        self.assertEqual(e["programa"][0]["params"]["reduccion_coste"],
                         {"cantidad": 1, "minimo": 0})
        self.assertIn("tres_pascualas_oro", e["concedidas"])


if __name__ == "__main__":
    unittest.main()
