"""Lote 63 de la edicion Dracula: #1062 Los Szgany y #1114 Ghul Leal.

Clausulas de #1062:
1. Furia impresa.
2. Al atacar, elige un Aliado que bloquee y a que Aliado bloquea.
3. Una vez por turno, cuando uno de tus Aliados salga del juego, el oponente
   Bota tres cartas.

Clausulas de #1114:
1. Furia impresa.
2. Hasta tres veces por turno, cuando un Aliado que controles salga del juego,
   el oponente Bota una carta.
3. Tus Aliados con Furia no pueden ser convertidos ni cambiar de controlador.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, eventos_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
SZGANY = 1062
GHUL = 1114
ALIADO = 1152           # Duque Godofredo
ALIADO_FURIA = 1050     # Lobos de los Carpatos, Furia impresa


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def entra(g, numero, zona=Zone.LINEA_DEFENSA):
    carta = colocar_dracula(g, P0, numero, zona)
    g.registrar_habilidades_de(carta)
    return carta


def salir(g, carta):
    E.destruir(g, P0, carta=carta.uid, a="propio")
    responder_dracula(g)


class LosSzgany1062(PlantillaDracula):
    def test_c1062_entrada_del_catalogo(self):
        e = self.assert_entrada(SZGANY, completo_carta=True)
        ataque, salida = e["programa"]
        self.assertEqual(ataque["evento"], "ataque")
        claves = [o["clave"] for o in ataque["objetivos_declaracion"]]
        self.assertEqual(claves, ["bloqueador", "atacante"])
        self.assertEqual(salida["evento"], "salida_aliado")
        self.assertEqual(salida["cuando"],
                         {"jugador": "propio", "tipos": ["aliado"]})
        self.assertTrue(salida["una_vez_por_turno"])
        self.assertTrue(salida["opcional"])

    def test_c1062_ataque_fuerza_bloqueador_y_atacante(self):
        g = partida_dracula(1062001)
        szgany = entra(g, SZGANY, Zone.LINEA_ATAQUE)
        otro = poner(g, P0, ALIADO, Zone.LINEA_ATAQUE)
        bloqueador = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        poner(g, P1, ALIADO_FURIA, Zone.LINEA_DEFENSA)
        g.atacantes[:] = [szgany.uid, otro.uid]
        g.disparar_evento_lote("ataque", [szgany])
        responder_dracula(g, elegir=[bloqueador.uid, otro.uid])
        self.assertEqual(g.bloqueos, {bloqueador.uid: otro.uid})
        self.assertEqual(g.bloqueos_extra, {})

    def test_c1062_salida_bota_tres(self):
        g = partida_dracula(1062002)
        entra(g, SZGANY)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        salir(g, aliado)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 7)
        self.assertTrue(eventos_dracula(g, "salida_aliado_dispara"))

    def test_c1062_salida_una_vez_por_turno(self):
        g = partida_dracula(1062003)
        entra(g, SZGANY)
        uno = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        dos = poner(g, P0, ALIADO_FURIA, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        salir(g, uno)
        salir(g, dos)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 7)

    def test_c1062_salida_rival_no_dispara(self):
        g = partida_dracula(1062004)
        entra(g, SZGANY)
        rival = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        E.destruir(g, P1, carta=rival.uid, a="propio")
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 10)


class GhulLeal1114(PlantillaDracula):
    def test_c1114_entrada_del_catalogo(self):
        e = self.assert_entrada(GHUL, completo_carta=True)
        (salida,) = e["programa"]
        self.assertEqual(salida["evento"], "salida_aliado")
        self.assertEqual(salida["cuando"],
                         {"jugador": "propio", "tipos": ["aliado"]})
        self.assertEqual(salida["veces_por_turno"], 3)
        self.assertEqual(
            [r["prohibe"] for r in e["restricciones"]],
            ["ser_convertido", "ganar_control"])

    def test_c1114_salida_bota_uno(self):
        g = partida_dracula(1114001)
        entra(g, GHUL)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        salir(g, aliado)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 9)

    def test_c1114_hasta_tres_por_turno(self):
        g = partida_dracula(1114002)
        entra(g, GHUL)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        for numero in (ALIADO, ALIADO_FURIA, ALIADO, ALIADO_FURIA):
            salir(g, poner(g, P0, numero, Zone.LINEA_DEFENSA))
        self.assertEqual(len(g.state.jugadores[P1].castillo), 7)

    def test_c1114_salida_rival_no_dispara(self):
        g = partida_dracula(1114003)
        entra(g, GHUL)
        rival = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        E.destruir(g, P1, carta=rival.uid, a="propio")
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 10)

    def test_c1114_aliado_con_furia_no_se_convierte(self):
        g = partida_dracula(1114004)
        entra(g, GHUL)
        aliado = poner(g, P0, ALIADO_FURIA, Zone.LINEA_DEFENSA)
        self.assertEqual(
            E.convertir(g, P1, carta=aliado.uid, a="totem",
                        sin_habilidad=True), [])
        self.assertIs(g.state.tipo_efectivo(aliado), E.CardType.ALIADO)

    def test_c1114_aliado_con_furia_no_cambia_de_controlador(self):
        g = partida_dracula(1114005)
        entra(g, GHUL)
        aliado = poner(g, P0, ALIADO_FURIA, Zone.LINEA_DEFENSA)
        self.assertEqual(
            E.ganar_control(g, P1, carta=aliado.uid, nuevo=P1), [])
        self.assertEqual(aliado.controller, P0)

    def test_c1114_aliado_sin_furia_si_se_convierte(self):
        g = partida_dracula(1114006)
        entra(g, GHUL)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(
            E.convertir(g, P1, carta=aliado.uid, a="totem",
                        sin_habilidad=True), [aliado.uid])
        self.assertIs(g.state.tipo_efectivo(aliado), E.CardType.TOTEM)


if __name__ == "__main__":
    unittest.main()
