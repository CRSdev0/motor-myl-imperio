"""Lote 55 de la edicion Dracula: #1098 TOQUE HELADO."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    entrada_de_dracula, eventos_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.game import GameError  # noqa: E402

P0, P1 = 0, 1
TOQUE = 1098
ALIADO2 = 1152


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def jugar_modo(g, modo, *, elegir=(), opcion=None):
    toque = colocar_dracula(g, P0, TOQUE, Zone.MANO)
    jugar_dracula(g, toque)
    responder_dracula(g, opcion=modo, elegir=elegir)
    if opcion is not None:
        responder_dracula(g, opcion=opcion)
    return toque


class ToqueHelado1098(PlantillaDracula):
    def test_c1098_entrada_del_catalogo(self):
        e = self.assert_entrada(TOQUE, completo_carta=True)
        modos = e["resolucion_talisman"]["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos],
                         ["habilidad", "nombrar", "no_atacar",
                          "habilidad_nombrar", "habilidad_no_atacar",
                          "nombrar_no_atacar"])
        claves = [r["clave"] for m in modos
                  for r in m.get("objetivos_declaracion", [])]
        self.assertEqual(len(claves), len(set(claves)))

    def test_c1098_habilidad_pierde_habilidad_y_no_actua(self):
        g = partida_dracula(1098001)
        victima = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        toque = jugar_modo(g, "habilidad", elegir=[victima.uid])
        self.assertTrue(C.silenciada(g, victima))
        self.assertTrue(g.es_no_atacable(victima))
        self.assertTrue(g.es_no_bloqueable(victima))
        self.assertIs(toque.zona, Zone.CEMENTERIO)
        g.state.turno_de = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        victima.turno_entrada_juego = 0
        with self.assertRaises(GameError):
            g._declarar_ataque([victima.uid])

    def test_c1098_no_atacar_global(self):
        g = partida_dracula(1098002)
        jugar_modo(g, "no_atacar")
        self.assertEqual(g.limite_atacantes(P0), 0)
        self.assertEqual(g.limite_atacantes(P1), 0)

    def test_c1098_nombrar_prohibe_jugar(self):
        g = partida_dracula(1098003)
        jugar_modo(g, "nombrar")
        self.assertTrue(eventos_dracula(g, "nombrar"))

    def test_c1098_habilidad_y_nombrar(self):
        g = partida_dracula(1098004)
        victima = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        jugar_modo(g, "habilidad_nombrar", elegir=[victima.uid])
        self.assertTrue(C.silenciada(g, victima))
        self.assertTrue(g.es_no_atacable(victima))
        self.assertTrue(eventos_dracula(g, "nombrar"))

    def test_c1098_habilidad_y_no_atacar(self):
        g = partida_dracula(1098005)
        victima = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        jugar_modo(g, "habilidad_no_atacar", elegir=[victima.uid])
        self.assertTrue(g.es_no_atacable(victima))
        self.assertEqual(g.limite_atacantes(P0), 0)
        self.assertEqual(g.limite_atacantes(P1), 0)

    def test_c1098_nombrar_y_no_atacar(self):
        g = partida_dracula(1098006)
        jugar_modo(g, "nombrar_no_atacar")
        self.assertTrue(eventos_dracula(g, "nombrar"))
        self.assertEqual(g.limite_atacantes(P0), 0)

    def test_c1098_no_permite_tres_efectos(self):
        e = entrada_de_dracula(TOQUE)
        self.assertEqual(len(e["resolucion_talisman"]["modos_declaracion"]), 6)


if __name__ == "__main__":
    unittest.main()
