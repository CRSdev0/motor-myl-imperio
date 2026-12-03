"""Lote 35 de la edicion Dracula: ataque al entrar (#1150, #1151, #1153).

Clausulas:
* los tres pueden atacar cuando entran en juego;
* #1150 Jaques de Molay: al atacar, busca dos Talismanes en el Castillo rival y
  los envia al Cementerio rival;
* #1151 Sir Galahad: al hacer dano al Castillo rival, descarta al azar una
  carta de la mano rival;
* #1153 Guardia Real: en tu Fase Final, si no ataco este turno, se destruye.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine.keywords import KW_ATAQUE_AL_ENTRAR  # noqa: E402

P0, P1 = 0, 1
MOLAY = 1150
GALAHAD = 1151
GUARDIA = 1153
TALISMAN1 = 1169
TALISMAN2 = 1171
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def entra(g, numero, zona=Zone.LINEA_DEFENSA):
    c = colocar_dracula(g, P0, numero, zona)
    g.registrar_habilidades_de(c)
    return c


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


def preparar_combate(g):
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.DECLARAR_ATAQUE


class AtaqueAlEntrar(PlantillaDracula):
    def test_ataque_al_entrar_en_el_catalogo(self):
        for numero in (MOLAY, GALAHAD, GUARDIA):
            d = def_de_dracula(numero)
            self.assertTrue(d.texto_flags & KW_ATAQUE_AL_ENTRAR, numero)

    def test_los_tres_pueden_atacar_recien_entrados(self):
        g = partida_dracula(115001)
        a = entra(g, MOLAY)
        b = entra(g, GALAHAD)
        c = entra(g, GUARDIA)
        for x in (a, b, c):
            x.turno_entrada_juego = g.state.turno
        preparar_combate(g)
        posibles = {x.uid for x in g.atacantes_posibles(P0)}
        self.assertEqual(posibles, {a.uid, b.uid, c.uid})


class JaquesDeMolay1150(PlantillaDracula):
    def test_c1150_al_atacar_busca_dos_talismanes_rivales(self):
        g = partida_dracula(115002)
        jaques = entra(g, MOLAY)
        jaques.turno_entrada_juego = g.state.turno - 1
        t1 = poner(g, P1, TALISMAN1, Zone.CASTILLO)
        t2 = poner(g, P1, TALISMAN2, Zone.CASTILLO)
        con_castillo(g, P1, 3, excluir=(TALISMAN1, TALISMAN2))
        preparar_combate(g)
        g._declarar_ataque([jaques.uid])
        responder_dracula(g, elegir=[t1.uid, t2.uid])
        self.assertIs(t1.zona, Zone.CEMENTERIO)
        self.assertIs(t2.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[1].castillo), 3)


class SirGalahad1151(PlantillaDracula):
    def test_c1151_al_hacer_dano_descarta_al_azar(self):
        g = partida_dracula(115003)
        galahad = entra(g, GALAHAD)
        galahad.turno_entrada_juego = g.state.turno - 1
        con_castillo(g, P1, 3)
        for _ in range(2):
            poner(g, P1, RELLENO, Zone.MANO)
        preparar_combate(g)
        g._declarar_ataque([galahad.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[1].mano), 1)


class GuardiaReal1153(PlantillaDracula):
    def test_c1153_sin_atacar_se_destruye_en_fase_final(self):
        g = partida_dracula(115004)
        guardia = entra(g, GUARDIA)
        guardia.turno_entrada_juego = g.state.turno - 1
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_dracula(g)
        self.assertIs(guardia.zona, Zone.CEMENTERIO)

    def test_c1153_si_ataco_sobrevive(self):
        g = partida_dracula(115005)
        guardia = entra(g, GUARDIA)
        guardia.turno_entrada_juego = g.state.turno - 1
        preparar_combate(g)
        g._declarar_ataque([guardia.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        g._declarar_bloqueo([])
        g._asignar_dano()
        responder_dracula(g)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_dracula(g)
        self.assertIs(guardia.zona, Zone.LINEA_ATAQUE)


if __name__ == "__main__":
    unittest.main()
