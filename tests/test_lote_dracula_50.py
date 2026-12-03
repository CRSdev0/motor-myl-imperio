"""Lote 49 de la edicion Dracula: #1123 ZWEIHANDER BRUTAL."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    neutralizar_dracula, partida_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1
ZWEIHANDER = 1123
ALIADO2 = 1152


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def montar(seed, aliados=1, zona_portador=Zone.LINEA_DEFENSA):
    g = partida_dracula(seed)
    arma = colocar_dracula(g, P0, ZWEIHANDER, Zone.LINEA_APOYO)
    g.registrar_habilidades_de(arma)
    portador = poner(g, P0, ALIADO2, zona_portador)
    portador.armas.append(arma.uid)
    for _ in range(max(0, aliados - 1)):
        poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
    return g, arma, portador


class Zweihander1123(PlantillaDracula):
    def test_c1123_entrada_del_catalogo(self):
        e = self.assert_entrada(ZWEIHANDER, completo_carta=True)
        coste = e["coste_propio"][0]
        self.assertEqual(coste["por_cada"], {"contar": "aliados_controlados"})
        self.assertEqual(coste["minimo"], 1)
        recargo = e["continuas"][1]["efectos"][0]
        self.assertTrue(recargo["solo_portador"])
        self.assertEqual(recargo["zona"], "linea_ataque")

    def test_c1123_reduce_un_oro_por_aliado(self):
        g, arma, _ = montar(1123001, aliados=1)
        self.assertEqual(g.coste_efectivo(arma, jugador=P0), 2)

    def test_c1123_no_baja_del_minimo_uno(self):
        g, arma, _ = montar(1123002, aliados=5)
        self.assertEqual(g.coste_efectivo(arma, jugador=P0), 1)

    def test_c1123_sin_aliados_cuesta_tres(self):
        g = partida_dracula(1123003)
        arma = colocar_dracula(g, P0, ZWEIHANDER, Zone.LINEA_APOYO)
        self.assertEqual(g.coste_efectivo(arma, jugador=P0), 3)

    def test_c1123_portador_gana_fuerza_y_furia(self):
        g, _, portador = montar(1123004, aliados=1)
        self.assertEqual(g.fuerza_efectiva(portador), 4)
        self.assertTrue(
            C.keywords_con_auras(g, portador, registrar=False) & KW_FURIA)

    def test_c1123_recargo_solo_al_portador_en_ataque(self):
        g, _, portador = montar(
            1123005, aliados=1, zona_portador=Zone.LINEA_ATAQUE)
        otro = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        self.assertEqual(g.recargo_por_afectar(P1, [portador.uid]), 1)
        self.assertEqual(g.recargo_por_afectar(P1, [otro.uid]), 0)
        self.assertEqual(g.recargo_afectar_max(P1), 1)

    def test_c1123_sin_ataque_no_hay_recargo(self):
        g, _, portador = montar(
            1123006, aliados=1, zona_portador=Zone.LINEA_DEFENSA)
        self.assertEqual(g.recargo_por_afectar(P1, [portador.uid]), 0)
        self.assertEqual(g.recargo_afectar_max(P1), 0)


if __name__ == "__main__":
    unittest.main()
