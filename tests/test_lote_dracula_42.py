"""Lote 42 de la edicion Dracula: permisos de juego (#1065 y #1090)."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, CardType, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula, responder_dracula,
)
from myl.engine import Action  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1
HARKER = 1065
HAWKINS = 1090


def entra(g, numero, zona=Zone.LINEA_DEFENSA, jugador=0, *, etb=False):
    c = colocar_dracula(g, jugador, numero, zona)
    g.registrar_habilidades_de(c)
    if etb:
        g._registrar_y_disparar_etb(c)
    return c


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona, controlador=controlador)


def relleno(g, jugador, zona, n, *, tipo=CardType.ALIADO):
    return relleno_dracula(g, jugador, zona, n, tipo=tipo)


def con_oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


class Harker1065(PlantillaDracula):
    def test_c1065_furia_impresa(self):
        self.assertTrue(def_de_dracula(HARKER).texto_flags & KW_FURIA)

    def test_c1065_vigilia_juega_arma_con_reduccion(self):
        g = partida_dracula(1065001)
        harker = entra(g, HARKER)
        arma = poner(g, P0, 1080, Zone.MANO)       # coste 1
        con_oro(g, P0, 1)
        activar_dracula(g, harker)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)

    def test_c1065_permite_jugar_aliado_al_comienzo_del_bloqueo(self):
        g = partida_dracula(1065002)
        entra(g, HARKER)
        atacante = poner(g, P1, 1156, Zone.LINEA_ATAQUE)
        g.atacantes.append(atacante.uid)
        aliado = poner(g, P0, 1089, Zone.MANO)
        con_oro(g, P0, 1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.INICIO_BLOQUEO
        g.auto_avanzar()
        acciones = [a for a in g.acciones_legales(P0)
                    if a.tipo.name == "JUGAR_CARTA" and a.uid == aliado.uid]
        self.assertTrue(acciones)
        g.aplicar(acciones[0])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c1065_sin_harker_no_hay_permiso(self):
        g = partida_dracula(1065003)
        atacante = poner(g, P1, 1156, Zone.LINEA_ATAQUE)
        g.atacantes.append(atacante.uid)
        aliado = poner(g, P0, 1089, Zone.MANO)
        con_oro(g, P0, 1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.INICIO_BLOQUEO
        g.auto_avanzar()
        self.assertFalse([a for a in g.acciones_legales(P0)
                          if a.tipo.name == "JUGAR_CARTA"
                          and a.uid == aliado.uid])


class Hawkins1090(PlantillaDracula):
    def test_c1090_furia_impresa(self):
        self.assertTrue(def_de_dracula(HAWKINS).texto_flags & KW_FURIA)

    def test_c1090_etb_roba_dos_y_descarta_una(self):
        g = partida_dracula(1090001)
        relleno(g, P0, Zone.CASTILLO, 4)
        entra(g, HAWKINS, etb=True)
        responder_dracula(g, opcion="robar")
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c1090_etb_busca_arma(self):
        g = partida_dracula(1090002)
        arma = relleno(g, P0, Zone.CASTILLO, 1, tipo=CardType.ARMA)[0]
        entra(g, HAWKINS, etb=True)
        responder_dracula(g, opcion="buscar")
        self.assertIs(arma.zona, Zone.MANO)

    def test_c1090_permite_jugar_arma_en_guerra(self):
        g = partida_dracula(1090003)
        entra(g, HAWKINS)
        arma = poner(g, P0, 1080, Zone.MANO)
        con_oro(g, P0, 1)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = P0
        acciones = [a for a in g.acciones_legales(P0)
                    if a.tipo.name == "JUGAR_CARTA" and a.uid == arma.uid]
        self.assertTrue(acciones)

    def test_c1090_sin_hawkins_no_juega_arma_en_guerra(self):
        g = partida_dracula(1090004)
        arma = poner(g, P0, 1080, Zone.MANO)
        con_oro(g, P0, 1)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = P0
        self.assertFalse([a for a in g.acciones_legales(P0)
                          if a.tipo.name == "JUGAR_CARTA"
                          and a.uid == arma.uid])


if __name__ == "__main__":
    unittest.main()
