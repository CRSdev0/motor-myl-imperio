"""Lote 33 de la edicion Dracula: #1018 Armas Campesinas.

Clausulas:
* puedes jugarla en Guerra de Talismanes;
* el portador gana 2 de Fuerza e Indestructible;
* al entrar, un Aliado oponente tiene Fuerza 0 por el turno, tu oponente Bota
  tantas cartas como Fuerza haya perdido y tu Robas dos cartas.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402

P0, P1 = 0, 1
ARMAS = 1018
PORTADOR = 1152
VICTIMA = 1054       # Aliado de coste 3, Fuerza 5
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class ArmasCampesinas1018(PlantillaDracula):
    def test_c1018_entrada_del_catalogo(self):
        e = self.assert_entrada(1018, completo_carta=True)
        self.assertEqual(e["momentos_jugar"], ["guerra"])
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "portador")
        self.assertEqual(cont["efectos"], [
            {"tipo": "fuerza", "valor": 2},
            {"tipo": "keyword", "keyword": "indestructible"},
        ])
        cero, robar = e["programa"]
        self.assertEqual(cero["evento"], "etb")
        self.assertEqual(cero["objetivos_declaracion"][0]["de"], "rival")
        botar, fijar = cero["pasos"]
        self.assertEqual(botar["v"], "botar")
        self.assertEqual(botar["params"]["n"],
                         {"tipo": "fuerza_carta",
                          "carta": {"ref": "aliado"}})
        self.assertEqual(fijar["v"], "modificar_fuerza")
        self.assertEqual(fijar["params"]["signo"], "fijar")
        self.assertEqual(fijar["params"]["n"], 0)
        self.assertEqual(robar["pasos"][0]["v"], "robar")
        self.assertEqual(robar["pasos"][0]["params"]["n"], 2)

    def test_c1018_portador_gana_2_e_indestructible(self):
        g = partida_dracula(101801)
        arma = colocar_dracula(g, P0, ARMAS, Zone.LINEA_APOYO)
        portador = poner(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador),
                         g.db.get(portador.def_id).fuerza + 2)
        self.assertTrue(
            C.keywords_con_auras(g, portador, registrar=False)
            & KW_INDESTRUCTIBLE)

    def test_c1018_fuerza_cero_bota_y_roba(self):
        g = partida_dracula(101802)
        portador = poner(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, VICTIMA, Zone.LINEA_DEFENSA)
        con_castillo(g, P1, 8)
        con_castillo(g, P0, 4, excluir=(ARMAS,))
        arma = colocar_dracula(g, P0, ARMAS, Zone.MANO)
        jugar_dracula(g, arma, objetivo=portador.uid)
        responder_dracula(g, elegir=[victima.uid])
        self.assertEqual(g.fuerza_efectiva(victima), 0)
        self.assertEqual(len(g.state.jugadores[1].castillo), 3)
        self.assertEqual(len(g.state.jugadores[0].castillo), 2)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c1018_sin_aliado_oponente_igual_roba(self):
        g = partida_dracula(101803)
        portador = poner(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        con_castillo(g, P0, 4, excluir=(ARMAS,))
        arma = colocar_dracula(g, P0, ARMAS, Zone.MANO)
        jugar_dracula(g, arma, objetivo=portador.uid)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[0].castillo), 2)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)


if __name__ == "__main__":
    unittest.main()
