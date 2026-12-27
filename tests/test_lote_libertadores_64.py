"""Lote 64 de Libertadores: Culebrón y Cuchivilu."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, jugar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores64(unittest.TestCase):
    # ------------------------------------------------------------ 2093
    def test_c2093_reduce_coste_por_oros(self):
        g = partida_libertadores(1)
        carta = colocar_libertadores(g, P0, 2093, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_efectivo(carta, jugador=P0), 2)

    def test_c2093_paga_dos_y_oponente_descarta_dos(self):
        g = partida_libertadores(1)
        carta = colocar_libertadores(g, P0, 2093, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P1, 2001, Zone.MANO)
        jugar_libertadores(g, carta)
        oros = list(g.state.jugadores[P0].zona(Zone.RESERVA_ORO))[:2]
        responder_libertadores(g, elegir=[c.uid for c in oros])
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.MANO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.ORO_PAGADO)), 4)

    # ------------------------------------------------------------ 2133
    def test_c2133_reduce_coste_por_oros(self):
        g = partida_libertadores(1)
        carta = colocar_libertadores(g, P0, 2133, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_efectivo(carta, jugador=P0), 1)

    def test_c2133_paga_dos_y_destruye_dos_cartas_baratas(self):
        g = partida_libertadores(1)
        carta = colocar_libertadores(g, P0, 2133, Zone.MANO)
        debil = colocar_libertadores(g, P1, 2059, Zone.LINEA_DEFENSA)
        debil2 = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        caro = colocar_libertadores(g, P1, 2101, Zone.LINEA_DEFENSA)
        jugar_libertadores(g, carta)
        responder_libertadores(g, opcion="pagar_2",
                               elegir=[debil.uid, debil2.uid])
        self.assertIs(debil.zona, Zone.CEMENTERIO)
        self.assertIs(debil2.zona, Zone.CEMENTERIO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def test_c2093_c2133_configuracion(self):
        e = entrada_de_libertadores(2093)
        self.assertEqual(e["coste_propio"][0]["minimo"], 2)
        self.assertEqual(e["programa"][0]["pasos"][1]["v"], "pagar_hasta")
        self.assertEqual(e["programa"][0]["pasos"][3]["params"]["n"]["tipo"],
                         "resultado_paso")
        # #2133 paga y elige objetivos al declarar, antes de las respuestas.
        e = entrada_de_libertadores(2133)
        self.assertEqual(e["coste_propio"][0]["minimo"], 1)
        self.assertEqual([m["id"] for m in e["programa"][0]["modos_declaracion"]],
                         ["pagar_1", "pagar_2", "pagar_3"])


if __name__ == "__main__":
    unittest.main()
