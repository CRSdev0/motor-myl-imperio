"""Lote 24 de la edicion Dracula: #1226 Fortaleza Hoshi.

Clausulas:
* al entrar, muestra del tope de tu Castillo hasta dos Totems de coste 2 o
  menos de distinto nombre y los juega sin pagar su coste;
* una vez por turno, Destierra del tope de un Castillo tantas cartas como
  Totems controles.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activar_dracula, colocar_dracula, def_de_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)

P0, P1 = 0, 1
FORTALEZA = 1226
TOTEM_A = 1211       # Totem de coste 2
TOTEM_B = 1085       # Totem de coste 2, distinto nombre
TOTEM_C = 1126       # Totem de coste 3 (no debe seleccionarse)
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


def en_apoyo(g, jugador, numero):
    return [c for c in g.state.jugadores[jugador].linea_apoyo
            if c.def_id == def_de_dracula(numero).id]


class FortalezaHoshi1226(PlantillaDracula):
    def test_c1226_entrada_del_catalogo(self):
        e = self.assert_entrada(1226, completo_carta=True)
        etb = e["programa"][0]
        mostrar = etb["pasos"][0]
        self.assertEqual(mostrar["v"], "mostrar")
        self.assertEqual(mostrar["params"]["destino"], "castillo")
        self.assertTrue(mostrar["params"]["deja_referencia_conjunto"])
        req = mostrar["params"]["requisitos"][0]
        self.assertEqual(req["n"], 2)
        self.assertEqual(req["filtro"], "totem_coste_2_o_menos")
        self.assertEqual(req["distinto"], "nombre")
        self.assertEqual(req["destino"], "castillo")
        buscar = etb["pasos"][1]
        self.assertEqual(buscar["v"], "buscar")
        self.assertEqual(buscar["params"]["destino"], "jugar")
        self.assertTrue(buscar["params"]["de_mostradas"])
        self.assertTrue(buscar["params"]["sin_pagar_coste_impreso"])
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        opciones = act["programa"][0]["opciones"]
        self.assertEqual([o["clave"] for o in opciones], ["propio", "rival"])

    def test_c1226_juega_dos_totems_distintos_sin_coste(self):
        g = partida_dracula(122601)
        a = colocar_dracula(g, P0, TOTEM_A, Zone.CASTILLO)
        b = colocar_dracula(g, P0, TOTEM_B, Zone.CASTILLO)
        con_castillo(g, P0, 5, excluir=(FORTALEZA, TOTEM_A, TOTEM_B))
        fortaleza = colocar_dracula(g, P0, FORTALEZA, Zone.MANO)
        jugar_dracula(g, fortaleza)
        responder_dracula(g)
        self.assertIs(a.zona, Zone.LINEA_APOYO)
        self.assertIs(b.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(en_apoyo(g, P0, TOTEM_A)), 1)
        self.assertEqual(len(en_apoyo(g, P0, TOTEM_B)), 1)
        pagos = [e.datos["coste"] for e in g.state.log.events
                 if e.tipo == "coste_pagado"]
        self.assertEqual(pagos, [3])
        self.assertEqual(len(g.state.jugadores[0].reserva_oro), 0)

    def test_c1226_omite_duplicados_y_costes_altos(self):
        g = partida_dracula(122602)
        a1 = colocar_dracula(g, P0, TOTEM_A, Zone.CASTILLO)
        a2 = colocar_dracula(g, P0, TOTEM_A, Zone.CASTILLO)
        c = colocar_dracula(g, P0, TOTEM_C, Zone.CASTILLO)
        b = colocar_dracula(g, P0, TOTEM_B, Zone.CASTILLO)
        con_castillo(g, P0, 5, excluir=(
            FORTALEZA, TOTEM_A, TOTEM_B, TOTEM_C))
        fortaleza = colocar_dracula(g, P0, FORTALEZA, Zone.MANO)
        jugar_dracula(g, fortaleza)
        responder_dracula(g)
        self.assertIs(a1.zona, Zone.LINEA_APOYO)
        self.assertIs(b.zona, Zone.LINEA_APOYO)
        self.assertIsNot(a2.zona, Zone.LINEA_APOYO)
        self.assertIsNot(c.zona, Zone.LINEA_APOYO)

    def test_c1226_sin_totems_no_falla(self):
        g = partida_dracula(122603)
        con_castillo(g, P0, 6, excluir=(FORTALEZA,))
        fortaleza = colocar_dracula(g, P0, FORTALEZA, Zone.MANO)
        jugar_dracula(g, fortaleza)
        responder_dracula(g)
        self.assertIs(fortaleza.zona, Zone.LINEA_APOYO)

    def test_c1226_activada_destierra_tantas_como_totems(self):
        g = partida_dracula(122604)
        fortaleza = colocar_dracula(g, P0, FORTALEZA, Zone.LINEA_APOYO)
        poner(g, P0, TOTEM_A, Zone.LINEA_APOYO)
        con_castillo(g, P1, 5)
        activar_dracula(g, fortaleza, 0, opcion="rival")
        self.assertEqual(len(g.state.jugadores[1].destierro), 2)
        self.assertEqual(len(g.state.jugadores[1].castillo), 3)

    def test_c1226_activada_con_un_solo_totem(self):
        g = partida_dracula(122605)
        fortaleza = colocar_dracula(g, P0, FORTALEZA, Zone.LINEA_APOYO)
        con_castillo(g, P0, 5, excluir=(FORTALEZA,))
        activar_dracula(g, fortaleza, 0, opcion="propio")
        self.assertEqual(len(g.state.jugadores[0].destierro), 1)
        self.assertEqual(len(g.state.jugadores[0].castillo), 4)


if __name__ == "__main__":
    unittest.main()
