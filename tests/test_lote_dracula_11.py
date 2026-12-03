"""Lote 10 de la edicion Dracula: fuerza, control y tipos nombrados.

* #1239 SNAGOV — ETB +2 permanente a hasta dos Aliados; una vez por turno paga
  un Oro para silenciar una carta por el turno; en tu Fase Final, si no tienes
  Oros en Reserva, sube un Aliado del Cementerio.
* #1217 ATACAR AL VAMPIRO — Exhumar; convierte una carta en una del mismo tipo
  sin habilidad y gana el control de una carta oponente de coste 2 o menos.
* #1238 ORDEN DEL DRAGON — ETB convierte hasta una carta de coste 2 o menos sin
  habilidad por el turno, nombra Arma o Totem y muestra una de ese tipo.

Interpretacion conservadora (texto literal), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activar_dracula, colocar_dracula,
    def_de_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    poner_oro_dracula, relleno_dracula, responder_dracula, uids,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1

ALIADO = 1152          # coste 2 / Fuerza 2
ALIADO3 = 1149         # coste 3
ORO = 1129
ARMA = 1082
TOTEM = 1211
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class Snagov1239(PlantillaDracula):
    def test_c1239_entrada_del_catalogo(self):
        e = self.assert_entrada(1239, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "fase_final"])
        (act,) = e["activadas"]
        self.assertEqual(act["coste"], {"tipo": "oro", "n": 1})

    def test_c1239_etb_da_mas2_a_dos_aliados(self):
        g = partida_dracula(123901)
        a = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        b = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        base_a = g.db.get(a.def_id).fuerza
        base_b = g.db.get(b.def_id).fuerza
        snagov = colocar_dracula(g, P0, 1239, Zone.MANO)
        poner_oro_dracula(g, snagov)
        responder_dracula(g, elegir=[a.uid, b.uid])
        self.assertEqual(g.fuerza_efectiva(a), base_a + 2)
        self.assertEqual(g.fuerza_efectiva(b), base_b + 2)

    def test_c1239_paga_un_oro_y_silencia_una_carta(self):
        g = partida_dracula(123902)
        snagov = colocar_dracula(g, P0, 1239, Zone.RESERVA_ORO)
        victima = poner(g, P1, ALIADO3, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        activar_dracula(g, snagov, 0, victima.uid)
        self.assertTrue(C.silenciada(g, victima))
        self.assertEqual(len(g.state.jugadores[0].oro_pagado), 1)

    def test_c1239_fase_final_sin_oros_en_reserva_sube_un_aliado(self):
        g = partida_dracula(123903)
        snagov = colocar_dracula(g, P0, 1239, Zone.ORO_PAGADO)
        aliado = poner(g, P0, ALIADO, Zone.CEMENTERIO)
        g.registrar_habilidades_de(snagov)
        g._disparar_ventana("fase_final")
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c1239_fase_final_con_oro_en_reserva_no_sube(self):
        g = partida_dracula(123904)
        snagov = colocar_dracula(g, P0, 1239, Zone.ORO_PAGADO)
        aliado = poner(g, P0, ALIADO, Zone.CEMENTERIO)
        poner(g, P0, ORO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(snagov)
        g._disparar_ventana("fase_final")
        responder_dracula(g)
        self.assertIs(aliado.zona, Zone.CEMENTERIO)


class AtacarAlVampiro1217(PlantillaDracula):
    def test_c1217_entrada_del_catalogo(self):
        e = self.assert_entrada(1217, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual([r["clave"] for r in res["objetivos_declaracion"]],
                         ["convertir", "control"])
        self.assertEqual([p["v"] for p in res["programa"]],
                         ["convertir", "ganar_control"])

    def test_c1217_convierte_y_gana_el_control(self):
        g = partida_dracula(121701)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        t = colocar_dracula(g, P0, 1217, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g, elegir=[victima.uid, victima.uid])
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(victima.jugador_de_juego, P0)
        self.assertTrue(C.silenciada(g, victima))

    def test_c1217_no_se_juega_sin_carta_oponente_de_coste_2(self):
        g = partida_dracula(121702)
        poner(g, P1, ALIADO3, Zone.LINEA_DEFENSA)      # coste 3
        t = colocar_dracula(g, P0, 1217, Zone.MANO)
        from myl.engine import GameError
        with self.assertRaises(GameError):
            jugar_dracula(g, t)


class OrdenDelDragon1238(PlantillaDracula):
    def test_c1238_entrada_del_catalogo(self):
        e = self.assert_entrada(1238, completo_carta=True)
        (etb,) = e["programa"]
        tipos = etb["pasos"][1]["opciones"]
        self.assertEqual([o["clave"] for o in tipos], ["arma", "totem"])

    def test_c1238_convierte_y_muestra_un_arma(self):
        g = partida_dracula(123801)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)   # coste 2
        arma = poner(g, P0, ARMA, Zone.CASTILLO)
        con_castillo(g, P0, 4, excluir=(ARMA,))
        orden = colocar_dracula(g, P0, 1238, Zone.MANO)
        poner_oro_dracula(g, orden)
        responder_dracula(g, opcion="arma", elegir=[victima.uid])
        self.assertTrue(C.silenciada(g, victima))
        self.assertIs(arma.zona, Zone.MANO)

    def test_c1238_muestra_un_totem(self):
        g = partida_dracula(123802)
        totem = poner(g, P0, TOTEM, Zone.CASTILLO)
        con_castillo(g, P0, 3, excluir=(TOTEM,))
        orden = colocar_dracula(g, P0, 1238, Zone.MANO)
        poner_oro_dracula(g, orden)
        responder_dracula(g, opcion="totem")
        self.assertIs(totem.zona, Zone.MANO)


if __name__ == "__main__":
    unittest.main()
