"""Lote 17 de la edicion Dracula: umbrales de Fuerza.

* #1157 DRAGON NIVAL — al entrar Destruye todos los Aliados en juego de Fuerza
  2 o menos.
* #1160 FLECHA ACIDA — Destruye un Aliado oponente de Fuerza 2 o menos y Roba.
* #1118 MURCIELAGOS DEL CAOS — coste -1 por Aliado de Fuerza 4 o más (mínimo 1);
  mira seis del Castillo, pone dos en la mano y deja el resto.

Requiere los filtros de motor `aliado_fuerza_2_o_menos` y
`aliado_fuerza_4_o_mas`. Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula, uids,
)
from myl.engine import GameError  # noqa: E402

P0, P1 = 0, 1

BAJA = 1152            # Fuerza 2
ALTA = 1097            # Moroi, Fuerza 4
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class DragonNival1157(PlantillaDracula):
    def test_c1157_entrada_del_catalogo(self):
        e = self.assert_entrada(1157, completo_carta=True)
        paso = e["programa"][0]["pasos"][0]
        self.assertEqual(paso["v"], "destruir")
        self.assertTrue(paso["params"]["todas"])
        self.assertEqual(paso["params"]["filtro"],
                         "aliado_fuerza_2_o_menos")

    def test_c1157_destruye_los_de_fuerza_2_o_menos_de_ambos(self):
        g = partida_dracula(115701)
        propio = poner(g, P0, BAJA, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, BAJA, Zone.LINEA_DEFENSA)
        alto = poner(g, P1, ALTA, Zone.LINEA_DEFENSA)
        dragon = colocar_dracula(g, P0, 1157, Zone.MANO)
        jugar_dracula(g, dragon)
        responder_dracula(g)
        self.assertIs(propio.zona, Zone.CEMENTERIO)
        self.assertIs(rival.zona, Zone.CEMENTERIO)
        self.assertIs(alto.zona, Zone.LINEA_DEFENSA)

    def test_c1157_sin_aliados_pequenos_no_hace_nada(self):
        g = partida_dracula(115702)
        alto = poner(g, P1, ALTA, Zone.LINEA_DEFENSA)
        dragon = colocar_dracula(g, P0, 1157, Zone.MANO)
        jugar_dracula(g, dragon)
        responder_dracula(g)
        self.assertIs(alto.zona, Zone.LINEA_DEFENSA)


class FlechaAcida1160(PlantillaDracula):
    def test_c1160_entrada_del_catalogo(self):
        e = self.assert_entrada(1160, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["objetivos_declaracion"][0]["filtro"],
                         "aliado_fuerza_2_o_menos")
        (primero,) = res["programa"]
        self.assertEqual(primero["v"], "destruir")
        self.assertIs(primero["flecha_acida_luego_roba"], True)

    def test_c1160_destruye_y_roba(self):
        g = partida_dracula(116001)
        con_castillo(g, P0, 4, excluir=(1160,))
        victima = poner(g, P1, BAJA, Zone.LINEA_DEFENSA)
        t = colocar_dracula(g, P0, 1160, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c1160_no_se_juega_sin_aliado_pequeno(self):
        g = partida_dracula(116002)
        poner(g, P1, ALTA, Zone.LINEA_DEFENSA)
        t = colocar_dracula(g, P0, 1160, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        with self.assertRaises(GameError):
            jugar_dracula(g, t)


class MurcielagosDelCaos1118(PlantillaDracula):
    def test_c1118_entrada_del_catalogo(self):
        e = self.assert_entrada(1118, completo_carta=True)
        coste = e["coste_propio"][0]
        self.assertEqual(coste["por_cada"]["filtro"],
                         "aliado_fuerza_4_o_mas")
        self.assertEqual(coste["minimo"], 1)
        mirar = e["resolucion_talisman"]["programa"][0]["params"]
        self.assertEqual(mirar["n"], 6)
        self.assertEqual(mirar["destinos"], ["mano", "mano"])

    def test_c1118_reduce_un_oro_por_aliado_de_fuerza_4(self):
        g = partida_dracula(111801)
        poner(g, P0, ALTA, Zone.LINEA_DEFENSA)
        poner(g, P0, ALTA, Zone.LINEA_DEFENSA)
        t = colocar_dracula(g, P0, 1118, Zone.MANO)
        self.assertEqual(g.coste_efectivo(t), 1)

    def test_c1118_mira_seis_y_pone_dos_en_la_mano(self):
        g = partida_dracula(111802)
        castillo = con_castillo(g, P0, 6, excluir=(1118,))
        t = colocar_dracula(g, P0, 1118, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, elegir=uids(castillo[:2]))
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertEqual(len(g.state.jugadores[0].castillo), 4)


if __name__ == "__main__":
    unittest.main()
