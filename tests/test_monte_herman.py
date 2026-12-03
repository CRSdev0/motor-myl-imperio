"""F4 D.CANT/D.AURA2: #110 Monte Hermán.

Un test por cláusula:

* al entrar, busca un Tótem en tu Castillo y lo pone en tu Mano;
* si la carta buscada es un Monte, puedes Robar una;
* una vez por turno, Descarta un Aliado o Tótem para Mostrar desde el tope
  hasta un Talismán y ponerlo en tu Mano;
* los Aliados oponentes pierden 1 de Fuerza.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, def_de, partida, relleno,
)
from test_cartas_oleada3_fuerza import activaciones  # noqa: E402

P0, P1 = 0, 1
MONTE = 110
MONTE_MEGUIDO = 111
STONEHENGE = 200
ALIADO = 32
TALISMAN = 24


def montar(seed=3300):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


class MonteHerman110(PlantillaCartas):
    def test_c110_entrada_del_catalogo(self):
        e = self.assert_entrada(MONTE, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "etb")
        pasos = e["programa"][0]["pasos"]
        self.assertEqual(pasos[1]["v"], "buscar")
        self.assertEqual(pasos[1]["params"]["filtro"], "totem")
        cond = pasos[3]["condicion"]
        self.assertEqual(cond["tipo"], "carta_cumple")
        self.assertEqual(cond["filtro"], "totem_monte")
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["coste"]["accion"], "descartar")
        self.assertEqual(act["coste"]["filtro"], "aliado_o_totem")
        mostrar = act["programa"][0]
        self.assertEqual(mostrar["v"], "mostrar")
        self.assertEqual(mostrar["params"]["requisitos"][0]["filtro"],
                         "talisman")
        self.assertEqual(mostrar["params"]["requisitos"][0]["destino"], "mano")
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "aliados_oponentes")
        self.assertEqual(cont["efectos"], [{"tipo": "fuerza", "valor": -1}])

    def test_c110_etb_busca_un_totem_y_lo_pone_en_la_mano(self):
        g = montar(3301)
        m = colocar(g, P0, MONTE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        totem = colocar(g, P0, STONEHENGE, Zone.CASTILLO)
        g._registrar_y_disparar_etb(m)
        self.assertEqual(g.elecciones[0].candidatos, (totem.uid,))
        g.aplicar(Action.elegir_cartas((totem.uid,)))
        self.assertIs(totem.zona, Zone.MANO)

    def test_c110_si_es_un_monte_puede_robar(self):
        g = montar(3302)
        m = colocar(g, P0, MONTE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        monte = colocar(g, P0, MONTE_MEGUIDO, Zone.CASTILLO)
        mano = len(g.state.jugadores[P0].mano)
        g._registrar_y_disparar_etb(m)
        g.aplicar(Action.elegir_cartas((monte.uid,)))
        self.assertEqual(g.elecciones[0].parametro, "elige")
        self.assertIn("robar", g.elecciones[0].opciones)
        g.aplicar(Action.elegir_opcion("robar"))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)

    def test_c110_si_es_un_monte_puede_no_robar(self):
        g = montar(3303)
        m = colocar(g, P0, MONTE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        monte = colocar(g, P0, MONTE_MEGUIDO, Zone.CASTILLO)
        mano = len(g.state.jugadores[P0].mano)
        g._registrar_y_disparar_etb(m)
        g.aplicar(Action.elegir_cartas((monte.uid,)))
        g.aplicar(Action.elegir_opcion("no_robar"))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c110_si_no_es_un_monte_no_ofrece_robar(self):
        g = montar(3304)
        m = colocar(g, P0, MONTE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        totem = colocar(g, P0, STONEHENGE, Zone.CASTILLO)
        g._registrar_y_disparar_etb(m)
        g.aplicar(Action.elegir_cartas((totem.uid,)))
        self.assertFalse(g.elecciones)

    def test_c110_activada_descarta_y_muestra_hasta_un_talisman(self):
        g = montar(3305)
        m = colocar(g, P0, MONTE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        descarte = colocar(g, P0, ALIADO, Zone.MANO)
        talisman = colocar(g, P0, TALISMAN, Zone.CASTILLO)
        acc = activaciones(g, m)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((descarte.uid,)))
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(talisman.zona, Zone.MANO)

    def test_c110_un_talisman_no_paga_el_coste_de_descarte(self):
        g = montar(3306)
        m = colocar(g, P0, MONTE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        colocar(g, P0, TALISMAN, Zone.MANO)
        self.assertEqual(activaciones(g, m), [])

    def test_c110_los_aliados_oponentes_pierden_1_de_fuerza(self):
        g = montar(3307)
        colocar(g, P0, MONTE, Zone.LINEA_DEFENSA)
        propio = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        base = def_de(ALIADO).fuerza
        self.assertEqual(g.fuerza_efectiva(propio), base)
        self.assertEqual(g.fuerza_efectiva(rival), base - 1)


if __name__ == "__main__":
    unittest.main()
