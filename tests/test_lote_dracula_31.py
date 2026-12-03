"""Lote 30 de la edicion Dracula: #1094 Bandidos Szgany.

Clausulas:
* Furia (impresa);
* al entrar en juego o atacar, tu oponente Bota tres cartas;
* cuando tu oponente fuera a Botar solo una carta, en vez de eso Bota dos;
* tus Aliados Bandido ganan 1 de Fuerza.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)
from myl.engine import efectos  # noqa: E402

P0, P1 = 0, 1
BANDIDOS = 1094
ALIADO = 1152
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class BandidosSzgany1094(PlantillaDracula):
    def test_c1094_entrada_del_catalogo(self):
        e = self.assert_entrada(1094, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "ataque"])
        for p in e["programa"]:
            self.assertEqual(p["pasos"][0]["v"], "botar")
            self.assertEqual(p["pasos"][0]["params"]["n"], 3)
            self.assertEqual(p["pasos"][0]["params"]["a"], "rival")
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "aliados_propios")
        self.assertEqual(cont["filtro"], {"tipo": "nombre_bandido"})
        self.assertEqual(cont["efectos"], [{"tipo": "fuerza", "valor": 1}])
        restr = e["restricciones"][0]
        self.assertEqual(restr["prohibe"], "botar_uno")
        self.assertEqual(restr["alcance"], "oponente")
        self.assertEqual(restr["n"], 2)

    def test_c1094_etb_oponente_bota_tres(self):
        g = partida_dracula(109401)
        con_castillo(g, P1, 5)
        bandidos = colocar_dracula(g, P0, BANDIDOS, Zone.MANO)
        jugar_dracula(g, bandidos)
        responder_dracula(g)
        self.assertIs(bandidos.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[1].castillo), 2)

    def test_c1094_al_atacar_oponente_bota_tres(self):
        g = partida_dracula(109402)
        con_castillo(g, P1, 5)
        bandidos = colocar_dracula(g, P0, BANDIDOS, Zone.LINEA_DEFENSA)
        bandidos.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g.registrar_habilidades_de(bandidos)
        g._declarar_ataque([bandidos.uid])
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[1].castillo), 2)

    def test_c1094_reemplaza_botar_uno_del_oponente(self):
        g = partida_dracula(109403)
        colocar_dracula(g, P0, BANDIDOS, Zone.LINEA_DEFENSA)
        con_castillo(g, P1, 5)
        efectos.botar(g, P1, 1)
        self.assertEqual(len(g.state.jugadores[1].castillo), 3)

    def test_c1094_sin_bandidos_botar_uno_no_se_reemplaza(self):
        g = partida_dracula(109404)
        con_castillo(g, P1, 5)
        efectos.botar(g, P1, 1)
        self.assertEqual(len(g.state.jugadores[1].castillo), 4)

    def test_c1094_no_reemplaza_tu_botar_ni_botar_dos(self):
        g = partida_dracula(109405)
        colocar_dracula(g, P0, BANDIDOS, Zone.LINEA_DEFENSA)
        con_castillo(g, P0, 5, excluir=(BANDIDOS,))
        con_castillo(g, P1, 5)
        efectos.botar(g, P0, 1)
        self.assertEqual(len(g.state.jugadores[0].castillo), 4)
        efectos.botar(g, P1, 2)
        self.assertEqual(len(g.state.jugadores[1].castillo), 3)

    def test_c1094_bandido_gana_1(self):
        g = partida_dracula(109406)
        bandidos = colocar_dracula(g, P0, BANDIDOS, Zone.LINEA_DEFENSA)
        otro = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(bandidos),
                         g.db.get(bandidos.def_id).fuerza + 1)
        self.assertEqual(g.fuerza_efectiva(otro),
                         g.db.get(otro.def_id).fuerza)


if __name__ == "__main__":
    unittest.main()
