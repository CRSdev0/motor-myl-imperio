"""Lote 128 de la edicion Dracula: #1055 PALADÍN ARTHUR HOLMWOOD y
#1112 VÂLVA BAILOR.

Clausulas de #1055:
1. Cuando entra en juego, tu oponente muestra una carta al azar de su mano y
   no la puede jugar hasta tu proximo turno.
2. Si esta en juego o en tu Cementerio, hasta dos veces por turno, cuando una
   de tus Armas sea Destruida puedes subirla a tu Mano.

Clausulas de #1112:
1. Indestructible.
2. Cuando entra en juego convierte hasta dos cartas de coste 2 o menos y/o
   cartas de los Cementerios en Totem sin habilidad de coste 5 y ponlos en tu
   Linea de Apoyo.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    CardType, PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    responder_dracula,
)
from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
HOLMWOOD = 1055
VALVA = 1112
ALIADO = 1152
ARMA = 1080
ARMA_2 = 1081
ALTO = 1111          # Gusano Rojo: coste 7
ALTO_2 = 1116        # Monjas de Budapest: coste 4


def base(seed: int):
    g = partida_dracula(seed)
    for j in (P0, P1):
        for z in Zone:
            g.state.jugadores[j].zona(z).clear()
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    return g


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona,
                           controlador=controlador)


def holmwood_en(g, zona=Zone.LINEA_DEFENSA):
    h = colocar_dracula(g, P0, HOLMWOOD, zona)
    g.registrar_habilidades_de(h)
    return h


def valva_en_mano(g):
    return colocar_dracula(g, P0, VALVA, Zone.MANO)


class ArthurHolmwood1055(PlantillaDracula):
    # --- catalogo / clausula 1 ---------------------------------------
    def test_c1055_entrada_del_catalogo(self):
        e = self.assert_entrada(HOLMWOOD, completo_carta=True)
        etb, salida = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        self.assertEqual(etb["pasos"][0]["v"], "mostrar")
        self.assertEqual(etb["pasos"][0]["params"]["n"], 1)
        self.assertTrue(etb["pasos"][0]["params"]["al_azar"])
        self.assertEqual(etb["pasos"][1]["v"], "prohibir_jugar_mostradas")
        self.assertEqual(salida["evento"], "salida_aliado")
        self.assertEqual(salida["cuando"],
                         {"jugador": "propio", "tipos": ["arma"],
                          "causa": "destruida"})
        self.assertEqual(salida["desde_zonas"], ["cementerio"])
        self.assertEqual(salida["veces_por_turno"], 2)
        self.assertTrue(salida["opcional"])
        self.assertEqual(salida["pasos"][0]["params"]["carta"], "evento")

    def test_c1055_etb_muestra_una_y_la_prohibe(self):
        g = base(128001)
        carta = poner(g, P1, ALIADO, Zone.MANO)
        h = colocar_dracula(g, P0, HOLMWOOD, Zone.MANO)
        jugar_dracula(g, h)
        responder_dracula(g)
        self.assertIs(h.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.prohibiciones_jugar_por_nombre), 1)
        self.assertEqual(
            g.state.prohibiciones_jugar_por_nombre[0]["nombre"],
            g.state.nombre_de(carta))
        self.assertFalse(g.puede_jugar_carta(P1, carta)[0])
        self.assertTrue(eventos_dracula(g, "mostrar_carta"))

    def test_c1055_etb_sin_mano_rival_no_prohibe(self):
        g = base(128002)
        h = colocar_dracula(g, P0, HOLMWOOD, Zone.MANO)
        jugar_dracula(g, h)
        responder_dracula(g)
        self.assertEqual(g.state.prohibiciones_jugar_por_nombre, [])
        self.assertEqual(g.elecciones, [])

    def test_c1055_etb_muestra_solo_una_de_varias(self):
        g = base(128010)
        poner(g, P1, ALIADO, Zone.MANO)
        poner(g, P1, ARMA, Zone.MANO)
        h = colocar_dracula(g, P0, HOLMWOOD, Zone.MANO)
        jugar_dracula(g, h)
        responder_dracula(g)
        self.assertEqual(len(g.state.prohibiciones_jugar_por_nombre), 1)
        self.assertEqual(len(eventos_dracula(g, "mostrar_carta")), 1)

    # --- clausula 2: Arma destruida --------------------------------
    def test_c1055_arma_destruida_en_juego_sube_a_la_mano(self):
        g = base(128003)
        holmwood_en(g)
        arma = poner(g, P0, ARMA, Zone.LINEA_DEFENSA)
        self.assertEqual(E.destruir(g, P1, carta=arma.uid), [arma.uid])
        self.assertTrue(g.elecciones)
        responder_dracula(g)
        self.assertIs(arma.zona, Zone.MANO)

    def test_c1055_desde_el_cementerio_tambien_dispara(self):
        g = base(128004)
        holmwood_en(g, Zone.CEMENTERIO)
        arma = poner(g, P0, ARMA, Zone.LINEA_DEFENSA)
        E.destruir(g, P1, carta=arma.uid)
        self.assertTrue(g.elecciones)
        responder_dracula(g)
        self.assertIs(arma.zona, Zone.MANO)

    def test_c1055_arma_desterrada_no_dispara(self):
        g = base(128005)
        holmwood_en(g)
        arma = poner(g, P0, ARMA, Zone.LINEA_DEFENSA)
        E.desterrar(g, P1, carta=arma.uid, a="rival")
        self.assertFalse(g.elecciones)
        self.assertIs(arma.zona, Zone.DESTIERRO)

    def test_c1055_aliado_destruido_no_dispara(self):
        g = base(128006)
        holmwood_en(g)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        E.destruir(g, P1, carta=aliado.uid)
        self.assertFalse(g.elecciones)

    def test_c1055_arma_del_rival_no_dispara(self):
        g = base(128007)
        holmwood_en(g)
        arma = poner(g, P1, ARMA, Zone.LINEA_DEFENSA)
        E.destruir(g, P0, carta=arma.uid)
        self.assertFalse(g.elecciones)

    def test_c1055_hasta_dos_veces_por_turno(self):
        g = base(128008)
        holmwood_en(g)
        armas = [poner(g, P0, ARMA, Zone.LINEA_DEFENSA) for _ in range(3)]
        E.destruir(g, P1, carta=armas[0].uid)
        responder_dracula(g)
        E.destruir(g, P1, carta=armas[1].uid)
        responder_dracula(g)
        E.destruir(g, P1, carta=armas[2].uid)
        self.assertFalse(g.elecciones)
        self.assertEqual(len(eventos_dracula(g, "salida_aliado_efecto")), 2)
        self.assertIs(armas[2].zona, Zone.CEMENTERIO)

    def test_c1055_se_puede_declinar(self):
        g = base(128009)
        holmwood_en(g)
        arma = poner(g, P0, ARMA, Zone.LINEA_DEFENSA)
        E.destruir(g, P1, carta=arma.uid)
        responder_dracula(g, aceptar=False)
        self.assertIs(arma.zona, Zone.CEMENTERIO)


class ValvaBailor1112(PlantillaDracula):
    # --- catalogo / clausula 1 ---------------------------------------
    def test_c1112_entrada_del_catalogo(self):
        e = self.assert_entrada(VALVA, completo_carta=True)
        self.assertIn("Indestructible", def_de_dracula(VALVA).palabras_clave)
        (etb,) = e["programa"]
        paso = etb["pasos"][0]
        self.assertEqual(paso["v"], "poner_en_juego")
        self.assertEqual(paso["params"]["n"], 2)
        self.assertTrue(paso["params"]["hasta"])
        self.assertEqual(paso["params"]["filtro"],
                         "coste_2_o_menos_o_cementerio")
        self.assertEqual(paso["params"]["conversion"],
                         {"a": "totem", "sin_habilidad": True, "coste": 5,
                          "entrada_como": "convertido"})

    def test_c1112_es_indestructible(self):
        g = base(128100)
        v = poner(g, P0, VALVA, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_indestructible(v))

    # --- clausula 2: conversion mixta --------------------------------
    def test_c1112_convierte_coste2_en_juego_y_cementerio_alto(self):
        g = base(128101)
        en_juego = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        cementerio = poner(g, P0, ALTO, Zone.CEMENTERIO)
        v = valva_en_mano(g)
        jugar_dracula(g, v)
        responder_dracula(g, elegir=[en_juego.uid, cementerio.uid])
        for c in (en_juego, cementerio):
            self.assertIs(c.zona, Zone.LINEA_APOYO)
            self.assertIs(g.state.tipo_efectivo(c), CardType.TOTEM)
            self.assertEqual(g.state.definicion_efectiva(c).coste_oro, 5)
            self.assertEqual(g.state.definicion_efectiva(c).habilidad, "")

    def test_c1112_admite_los_dos_cementerios(self):
        g = base(128102)
        propio = poner(g, P0, ALTO, Zone.CEMENTERIO)
        rival = poner(g, P1, ALTO_2, Zone.CEMENTERIO)
        v = valva_en_mano(g)
        jugar_dracula(g, v)
        responder_dracula(g, elegir=[propio.uid, rival.uid])
        self.assertIs(propio.zona, Zone.LINEA_APOYO)
        self.assertIs(rival.zona, Zone.LINEA_APOYO)
        self.assertEqual(g.state.definicion_efectiva(propio).coste_oro, 5)

    def test_c1112_no_admite_cartas_de_mano_ni_destierro(self):
        g = base(128103)
        mano = poner(g, P0, ALIADO, Zone.MANO)
        destierro = poner(g, P0, ALIADO, Zone.DESTIERRO)
        v = valva_en_mano(g)
        jugar_dracula(g, v)
        self.assertFalse(g.elecciones)
        self.assertIs(mano.zona, Zone.MANO)
        self.assertIs(destierro.zona, Zone.DESTIERRO)

    def test_c1112_carta_en_juego_de_coste_alto_no_es_candidata(self):
        g = base(128104)
        bajo = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        alto = poner(g, P0, ALTO, Zone.LINEA_DEFENSA)
        v = valva_en_mano(g)
        jugar_dracula(g, v)
        (eleccion,) = g.elecciones
        self.assertIn(bajo.uid, eleccion.candidatos)
        self.assertNotIn(alto.uid, eleccion.candidatos)

    def test_c1112_hasta_dos_y_el_tercero_queda(self):
        g = base(128105)
        cartas = [poner(g, P0, ALIADO, Zone.LINEA_DEFENSA) for _ in range(3)]
        v = valva_en_mano(g)
        jugar_dracula(g, v)
        responder_dracula(g, elegir=[cartas[0].uid, cartas[1].uid])
        self.assertIs(cartas[0].zona, Zone.LINEA_APOYO)
        self.assertIs(cartas[1].zona, Zone.LINEA_APOYO)
        self.assertIs(cartas[2].zona, Zone.LINEA_DEFENSA)

    def test_c1112_puede_no_convertir_ninguna(self):
        g = base(128106)
        carta = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        v = valva_en_mano(g)
        jugar_dracula(g, v)
        responder_dracula(g, vaciar=True)
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertIs(g.state.tipo_efectivo(carta), CardType.ALIADO)


if __name__ == "__main__":
    unittest.main()
