"""Lote 82 de la edicion Dracula: #1122 LEGUA MUERTA.

Clausulas:
1. Solo se juega pagando su coste.
2. Reduce su coste en un Oro por cada Oro con habilidad que controles, minimo 1.
3. Baraja todos los Aliados en juego.
4. Por cada Aliado oponente barajado, el oponente Bota una carta de su Castillo.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)

P0, P1 = 0, 1
LEGUA = 1122
ORO_1 = 1019
ORO_2 = 1107
ORO_3 = 1014
ALIADO_1 = 1042
ALIADO_2 = 1043
ALIADO_3 = 1005


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


class LeguaMuerta1122(PlantillaDracula):
    def test_c1122_entrada_del_catalogo(self):
        e = self.assert_entrada(LEGUA, completo_carta=True)
        (coste,) = e["coste_propio"]
        self.assertEqual(coste["efecto"], "reducir")
        self.assertEqual(coste["minimo"], 1)
        self.assertEqual(coste["por_cada"],
                         {"contar": "controladas_filtro",
                          "filtro": "oro_con_habilidad"})
        self.assertTrue(e["no_jugar_sin_coste"])
        programa = e["resolucion_talisman"]["programa"]
        self.assertEqual(programa[0]["op"], "registro_pasos")
        self.assertEqual(programa[1]["params"],
                         {"filtro": "aliado", "de": "rival"})
        self.assertEqual(programa[3]["params"],
                         {"filtro": "aliado", "de": "propio"})
        self.assertEqual(programa[4]["params"]["a"], "rival")

    def _con_oros(self, seed, n, numero=ORO_1):
        g = partida_dracula(seed)
        legua = colocar_dracula(g, P0, LEGUA, Zone.MANO)
        g.registrar_habilidades_de(legua)
        for _ in range(n):
            poner(g, P0, numero, Zone.RESERVA_ORO)
        return g, legua

    def test_c1122_reduce_un_oro_por_oro_con_habilidad(self):
        g, legua = self._con_oros(1122001, 3, ORO_1)
        self.assertEqual(g.coste_efectivo(legua), 4)

    def test_c1122_minimo_uno(self):
        g, legua = self._con_oros(1122002, 10, ORO_1)
        self.assertEqual(g.coste_efectivo(legua), 1)

    def test_c1122_sin_oros_con_habilidad_no_reduce(self):
        g = partida_dracula(1122003)
        legua = colocar_dracula(g, P0, LEGUA, Zone.MANO)
        g.registrar_habilidades_de(legua)
        for _ in range(4):
            g.state.oro_de_prueba(P0)
        self.assertEqual(g.coste_efectivo(legua), 7)

    def test_c1122_solo_se_juega_pagando_su_coste(self):
        g = partida_dracula(1122004)
        legua = colocar_dracula(g, P0, LEGUA, Zone.MANO)
        g.registrar_habilidades_de(legua)
        puede, motivo = g.puede_jugar_por_efecto(
            P0, legua, sin_pagar_coste_impreso=True)
        self.assertFalse(puede)
        self.assertIn("pagando", motivo)

    def test_c1122_baraja_aliados_y_bota_por_los_rivales(self):
        g = partida_dracula(1122005)
        legua = colocar_dracula(g, P0, LEGUA, Zone.MANO)
        g.registrar_habilidades_de(legua)
        for numero in (ORO_1, ORO_2, ORO_3):
            poner(g, P0, numero, Zone.RESERVA_ORO)
        propio = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        rival_1 = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        rival_2 = poner(g, P1, ALIADO_3, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        relleno_dracula(g, P1, Zone.CASTILLO, 1)
        jugar_dracula(g, legua)
        responder_dracula(g)
        self.assertIs(legua.zona, Zone.CEMENTERIO)
        self.assertIs(propio.zona, Zone.CASTILLO)
        self.assertIn(rival_1.zona, (Zone.CASTILLO, Zone.CEMENTERIO))
        self.assertIn(rival_2.zona, (Zone.CASTILLO, Zone.CEMENTERIO))
        self.assertEqual(len(g.state.jugadores[P1].castillo), 1)

    def test_c1122_sin_aliados_rivales_no_bota(self):
        g = partida_dracula(1122006)
        legua = colocar_dracula(g, P0, LEGUA, Zone.MANO)
        g.registrar_habilidades_de(legua)
        for numero in (ORO_1, ORO_2, ORO_3):
            poner(g, P0, numero, Zone.RESERVA_ORO)
        propio = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        relleno_dracula(g, P1, Zone.CASTILLO, 5)
        jugar_dracula(g, legua)
        responder_dracula(g)
        self.assertIs(propio.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 5)


if __name__ == "__main__":
    unittest.main()
