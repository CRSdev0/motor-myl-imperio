"""F4 D.COSTE/D.COND: #098 Clamor de los Justos.

Un test por cláusula. La carta elige uno o más efectos según las Razas que
controles (`modos_declaracion` con `condicion`):

* Caballero: genera 1 Oro virtual para Armas y/o Caballeros de coste 2 o más;
* Guerrero: tus Aliados ganan 2 de Fuerza;
* Héroe: los Talismanes cuestan un Oro adicional por el turno (AMB-056);
* sin esas Razas no hay modo aplicable y la carta no se puede jugar.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from test_cartas_oleada3_fuerza import responder  # noqa: E402

from myl.engine import GameError  # noqa: E402

P0, P1 = 0, 1
CLAMOR = 98
CABALLERO = 71     # Camael
GUERRERO = 32      # Cain
HEROE = 183        # Heracles


def montar(seed=1500):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def preparar(g):
    t = colocar(g, P0, CLAMOR, Zone.MANO)
    g.state.oro_de_prueba(P0)
    return t


def jugar(g, t, modo=None):
    g.aplicar(Action.jugar(t.uid))
    if modo is not None and g.elecciones:
        g.aplicar(Action.elegir_opcion(modo))
    responder(g)


class ClamorDeLosJustos098(PlantillaCartas):
    def test_c098_entrada_del_catalogo(self):
        e = self.assert_entrada(CLAMOR, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["elige"], {"min": 1, "max": 3})
        modos = {m["id"]: m for m in res["modos_declaracion"]}
        self.assertEqual(set(modos), {"caballero", "guerrero", "heroe"})
        self.assertEqual(modos["caballero"]["condicion"]["raza"], "Caballero")
        self.assertEqual(modos["guerrero"]["condicion"]["raza"], "Guerrero")
        self.assertEqual(modos["heroe"]["condicion"]["raza"], "Heroe")
        oro = modos["caballero"]["programa"][0]
        self.assertEqual(oro["v"], "generar_oro")
        restr = oro["params"]["restriccion"]
        self.assertEqual(restr["coste_impreso_min"], 2)
        self.assertIn({"tipo": "Armas"}, restr["cualquiera_de"])
        self.assertIn({"raza": "Caballero"}, restr["cualquiera_de"])
        fuerza = modos["guerrero"]["programa"][0]
        self.assertEqual(fuerza["v"], "modificar_fuerza")
        self.assertTrue(fuerza["params"]["todas"])
        self.assertEqual(fuerza["params"]["n"], 2)
        coste = modos["heroe"]["programa"][0]
        self.assertEqual(coste["v"], "modificar_coste")
        self.assertEqual(coste["params"]["tipo"], "Talisman")

    def test_c098_caballero_genera_oro_solo_para_armas_o_caballeros_caros(self):
        g = montar(1501)
        colocar(g, P0, CABALLERO, Zone.LINEA_DEFENSA)
        t = preparar(g)
        jugar(g, t)
        p = g.state.jugadores[P0]
        self.assertEqual(p.oro_virtual_disponible("Armas", coste_impreso=2), 1)
        self.assertEqual(p.oro_virtual_disponible("Armas", coste_impreso=1), 0)
        self.assertEqual(
            p.oro_virtual_disponible("Aliados", coste_impreso=2,
                                     razas_carta=("caballero",)), 1)
        self.assertEqual(
            p.oro_virtual_disponible("Aliados", coste_impreso=2,
                                     razas_carta=("guerrero",)), 0)
        self.assertEqual(
            p.oro_virtual_disponible("Talismanes", coste_impreso=2), 0)

    def test_c098_guerrero_da_2_de_fuerza_a_tus_aliados(self):
        g = montar(1502)
        gue = colocar(g, P0, GUERRERO, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        fuerza_gue = g.fuerza_efectiva(gue)
        fuerza_rival = g.fuerza_efectiva(rival)
        t = preparar(g)
        jugar(g, t)
        self.assertEqual(g.fuerza_efectiva(gue), fuerza_gue + 2)
        self.assertEqual(g.fuerza_efectiva(rival), fuerza_rival)

    def test_c098_heroe_encarece_los_talismanes_por_el_turno(self):
        g = montar(1503)
        colocar(g, P0, HEROE, Zone.LINEA_DEFENSA)
        otro = colocar(g, P0, 24, Zone.MANO)
        antes = g.coste_efectivo(otro)
        t = preparar(g)
        jugar(g, t)
        self.assertEqual(g.coste_efectivo(otro), antes + 1)
        g._concluir_efectos_de_turno()
        self.assertEqual(g.coste_efectivo(otro), antes)

    def test_c098_dos_razas_elige_los_dos_efectos(self):
        g = montar(1504)
        cab = colocar(g, P0, CABALLERO, Zone.LINEA_DEFENSA)
        colocar(g, P0, GUERRERO, Zone.LINEA_DEFENSA)
        fuerza = g.fuerza_efectiva(cab)
        t = preparar(g)
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(g.elecciones[0].parametro, "_modo_talisman")
        self.assertIn("caballero+guerrero", g.elecciones[0].opciones)
        g.aplicar(Action.elegir_opcion("caballero+guerrero"))
        responder(g)
        self.assertEqual(
            g.state.jugadores[P0].oro_virtual_disponible(
                "Armas", coste_impreso=2), 1)
        self.assertEqual(g.fuerza_efectiva(cab), fuerza + 2)

    def test_c098_sin_esas_razas_no_es_jugable(self):
        g = montar(1505)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA)   # Eterno
        otro = colocar(g, P0, 24, Zone.MANO)
        fuerza = g.fuerza_efectiva(aliado)
        coste = g.coste_efectivo(otro)
        t = preparar(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.MANO)
        self.assertEqual(g.fuerza_efectiva(aliado), fuerza)
        self.assertEqual(g.coste_efectivo(otro), coste)


if __name__ == "__main__":
    unittest.main()
