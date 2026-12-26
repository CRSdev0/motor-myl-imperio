"""Lote 48 de la edicion Dracula: #1102 HIJA DEL CAOS."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    responder_dracula,
)

P0, P1 = 0, 1
HIJA = 1102
COSTE2 = 1152          # Duque Godofredo, coste 2
COSTE3 = 1156          # Cathach, coste 3
ORO = 1129


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def llenar_castillo(g, jugador, numero, n):
    for _ in range(n):
        poner(g, jugador, numero, Zone.CASTILLO)


class HijaDelCaos1102(PlantillaDracula):
    def test_c1102_entrada_del_catalogo(self):
        e = self.assert_entrada(HIJA, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(def_de_dracula(HIJA).tipo.value, "Talismán")
        self.assertEqual(res["programa"][0]["pasos"][0]["v"],
                         "barajar_castillo")
        self.assertEqual(res["programa"][0]["pasos"][1]["v"], "mostrar")

    def test_c1102_baraja_el_castillo(self):
        g = partida_dracula(1102001)
        hija = colocar_dracula(g, P0, HIJA, Zone.MANO)
        llenar_castillo(g, P0, COSTE2, 4)
        jugar_dracula(g, hija)
        responder_dracula(g)
        self.assertEqual(len(eventos_dracula(g, "barajar_castillo_efecto")), 1)

    def test_c1102_coste_2_o_menos_roba_tantas(self):
        g = partida_dracula(1102002)
        hija = colocar_dracula(g, P0, HIJA, Zone.MANO)
        llenar_castillo(g, P0, COSTE2, 4)
        jugar_dracula(g, hija)
        responder_dracula(g)
        # 1 mostrada a la mano + 2 robadas (coste 2); queda 1 en el Castillo.
        self.assertEqual(len(g.state.jugadores[P0].mano), 3)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 1)
        self.assertIs(hija.zona, Zone.CEMENTERIO)

    def test_c1102_coste_3_o_mas_oponente_destierra(self):
        g = partida_dracula(1102003)
        hija = colocar_dracula(g, P0, HIJA, Zone.MANO)
        llenar_castillo(g, P0, COSTE3, 4)
        llenar_castillo(g, P1, COSTE2, 4)
        jugar_dracula(g, hija)
        responder_dracula(g)
        # La carta mostrada (coste 3) a la mano; P1 destierra 3 del tope.
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 3)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 1)

    def test_c1102_si_es_oro_va_a_oro_pagado(self):
        g = partida_dracula(1102004)
        hija = colocar_dracula(g, P0, HIJA, Zone.MANO)
        llenar_castillo(g, P0, ORO, 3)
        llenar_castillo(g, P1, COSTE2, 3)
        jugar_dracula(g, hija)
        responder_dracula(g)
        # El Oro mostrado va a Oro Pagado (ademas del Oro virtual del coste).
        pagados = list(g.state.jugadores[P0].zona(Zone.ORO_PAGADO))
        self.assertEqual(len([c for c in pagados if c.def_id == def_de_dracula(
            ORO).id]), 1)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 2)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 3)


    def test_c1102_roba_y_recien_despues_baraja_por_mostrar(self):
        g = partida_dracula(1102010)
        rellenar = [colocar_dracula(g, P0, 1050, Zone.CASTILLO) for _ in range(6)]
        carta = colocar_dracula(g, P0, HIJA, Zone.MANO)
        jugar_dracula(g,carta)
        responder_dracula(g)
        tipos = [e.tipo for e in g.log.events if e.jugador == P0
                 and e.tipo in ("barajar_castillo","mostrar_carta","robar")]
        self.assertEqual(tipos, ["barajar_castillo","mostrar_carta","robar","barajar_castillo"])
        self.assertEqual(sum(c.zona is Zone.MANO for c in rellenar), 2)

    def test_c1102_oro_no_roba_ni_destierra(self):
        g = partida_dracula(1102005)
        hija = colocar_dracula(g, P0, HIJA, Zone.MANO)
        llenar_castillo(g, P0, ORO, 2)
        llenar_castillo(g, P1, COSTE2, 3)
        jugar_dracula(g, hija)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 3)
        self.assertIs(hija.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
