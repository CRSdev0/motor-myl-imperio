"""Lote 81 de la edicion Dracula: #1001/#1020 EL LOBO.

Clausulas:
1. Reduce su coste en un Oro si controlas tres o mas Aliados con distinta
   Fuerza.
2. Cuando entra en juego, Roba hasta dos cartas.
3. Dos Aliados ganan 2 de Fuerza por el turno.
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
LOBO = 1001
LOBO_REIMPRESION = 1020
FUERZA_1 = 1039
FUERZA_2 = 1042
FUERZA_3 = 1005


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


class ElLobo1001(PlantillaDracula):
    def test_c1001_entrada_del_catalogo(self):
        for numero in (LOBO, LOBO_REIMPRESION):
            e = self.assert_entrada(numero, completo_carta=True)
            (coste,) = e["coste_propio"]
            self.assertEqual(coste["efecto"], "reducir")
            self.assertEqual(coste["condicion"],
                             {"tipo": "aliados_fuerzas_distintas", "n": 3})
            (etb,) = e["programa"]
            self.assertEqual(etb["evento"], "etb")
            self.assertEqual(etb["pasos"][0]["params"], {"n": 2, "hasta": True})
            self.assertEqual(etb["pasos"][1]["params"]["n"], 2)

    def test_c1001_reduce_coste_con_tres_fuerzas_distintas(self):
        g = partida_dracula(1001001)
        lobo = colocar_dracula(g, P0, LOBO, Zone.MANO)
        g.registrar_habilidades_de(lobo)
        for numero in (FUERZA_1, FUERZA_2, FUERZA_3):
            poner(g, P0, numero, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(lobo), 2)

    def test_c1001_no_reduce_si_solo_hay_dos_fuerzas(self):
        g = partida_dracula(1001002)
        lobo = colocar_dracula(g, P0, LOBO, Zone.MANO)
        g.registrar_habilidades_de(lobo)
        for numero in (FUERZA_2, FUERZA_2, FUERZA_3):
            poner(g, P0, numero, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(lobo), 3)

    def test_c1001_no_reduce_con_dos_aliados(self):
        g = partida_dracula(1001003)
        lobo = colocar_dracula(g, P0, LOBO, Zone.MANO)
        g.registrar_habilidades_de(lobo)
        for numero in (FUERZA_1, FUERZA_2):
            poner(g, P0, numero, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(lobo), 3)

    def test_c1001_etb_roba_dos_y_dos_aliados_ganan_dos(self):
        g = partida_dracula(1001004)
        lobo = colocar_dracula(g, P0, LOBO, Zone.MANO)
        g.registrar_habilidades_de(lobo)
        uno = poner(g, P0, FUERZA_1, Zone.LINEA_DEFENSA)
        dos = poner(g, P0, FUERZA_2, Zone.LINEA_DEFENSA)
        tres = poner(g, P0, FUERZA_3, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        base = {c.uid: g.fuerza_efectiva(c) for c in (uno, dos, tres)}
        jugar_dracula(g, lobo)
        responder_dracula(g, elegir=[uno.uid, dos.uid], opcion='2')
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertEqual(g.fuerza_efectiva(uno), base[uno.uid] + 2)
        self.assertEqual(g.fuerza_efectiva(dos), base[dos.uid] + 2)
        self.assertEqual(g.fuerza_efectiva(tres), base[tres.uid])

    def test_c1001_etb_con_un_aliado_le_da_dos(self):
        g = partida_dracula(1001005)
        lobo = colocar_dracula(g, P0, LOBO, Zone.MANO)
        g.registrar_habilidades_de(lobo)
        aliado = poner(g, P0, FUERZA_1, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        base = g.fuerza_efectiva(aliado)
        jugar_dracula(g, lobo)
        responder_dracula(g, elegir=[aliado.uid], opcion='2')
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1020_reimpresion_misma_reduccion_y_etb(self):
        g = partida_dracula(1020001)
        lobo = colocar_dracula(g, P0, LOBO_REIMPRESION, Zone.MANO)
        g.registrar_habilidades_de(lobo)
        aliados = [poner(g, P0, numero, Zone.LINEA_DEFENSA)
                   for numero in (FUERZA_1, FUERZA_2, FUERZA_3)]
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        self.assertEqual(g.coste_efectivo(lobo), 2)
        jugar_dracula(g, lobo)
        responder_dracula(g, elegir=[aliados[0].uid, aliados[1].uid], opcion='2')
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)


if __name__ == "__main__":
    unittest.main()
