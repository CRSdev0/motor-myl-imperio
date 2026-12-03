"""F4 lote I / D.CANT + D.COSTE + D.AURA2: #111 Monte Meguido.

Un test por cláusula:

* al entrar, busca un Tótem en tu Castillo y lo pone en tu Mano; si es un
  Monte, puedes Robar una;
* una vez por turno, Descarta una carta para jugar un Aliado de coste 3 o más
  de tu Cementerio reduciendo su coste en un Oro;
* tus Aliados ganan 1 de Fuerza e Indestructible.

La interpretación de los casos ambiguos está en AMB-165.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, definicion_libre,
    partida, relleno,
)

P0, P1 = 0, 1
MEGUIDO = 111
MONTE_HERMAN = 110
CLAVE = "activada:monte_meguido_descarta_juega_cementerio"


def montar(seed, castillo=8, cementerio=0, mano=0):
    g = partida(seed)
    meg = colocar(g, P0, MEGUIDO, Zone.LINEA_APOYO)
    g.registrar_habilidades_de(meg)
    relleno(g, P0, Zone.CASTILLO, castillo, permitir_conectadas=True)
    cem = relleno(g, P0, Zone.CEMENTERIO, cementerio,
                  permitir_conectadas=True)
    cartas_mano = [colocar(g, P0, 0, Zone.MANO) for _ in range(mano)]
    return g, meg, cem, cartas_mano


def activaciones(g, fuente, jugador=P0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


def responder(g, limite=40):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        elif e.tipo.value == "orden":
            g.aplicar(Action.elegir_orden(
                [c for c in e.candidatos if c not in e.eleccion_uids][0]))
        elif e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        else:
            elegir = tuple(e.candidatos[:max(e.minimo, min(1, e.maximo))])
            g.aplicar(Action.elegir_cartas(elegir))
    raise AssertionError("eleccion sin terminar")


class MonteMeguido111(PlantillaCartas):
    def test_c111_entrada_del_catalogo(self):
        e = self.assert_entrada(MEGUIDO, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "etb")
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["coste"]["accion"], "descartar")
        self.assertEqual(act["objetivos_declaracion"][0]["filtro"],
                         "aliado_coste_3_o_mas")
        self.assertEqual(act["programa"][0]["params"]["reduccion_coste"],
                         {"cantidad": 1, "minimo": 1})
        self.assertEqual(e["continuas"][0]["ambito"], "aliados_propios")

    def test_c111_etb_busca_un_totem_y_lo_pone_en_la_mano(self):
        g, meg, _, _ = montar(1)
        monte = colocar(g, P0, MONTE_HERMAN, Zone.CASTILLO)
        g._registrar_y_disparar_etb(meg)
        self.assertEqual(g.elecciones[0].candidatos, (monte.uid,))
        g.aplicar(Action.elegir_cartas((monte.uid,)))
        self.assertIs(monte.zona, Zone.MANO)

    def test_c111_etb_roba_si_es_un_monte(self):
        g, meg, _, _ = montar(2)
        monte = colocar(g, P0, MONTE_HERMAN, Zone.CASTILLO)
        mano = len(g.state.jugadores[P0].mano)
        g._registrar_y_disparar_etb(meg)
        g.aplicar(Action.elegir_cartas((monte.uid,)))
        self.assertEqual(g.elecciones[0].parametro, "elige")
        self.assertIn("robar", g.elecciones[0].opciones)
        g.aplicar(Action.elegir_opcion("robar"))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)

    def test_c111_etb_puede_no_robar(self):
        g, meg, _, _ = montar(3)
        monte = colocar(g, P0, MONTE_HERMAN, Zone.CASTILLO)
        mano = len(g.state.jugadores[P0].mano)
        g._registrar_y_disparar_etb(meg)
        g.aplicar(Action.elegir_cartas((monte.uid,)))
        g.aplicar(Action.elegir_opcion("no_robar"))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c111_etb_si_no_es_un_monte_no_ofrece_robar(self):
        g, meg, _, _ = montar(4)
        totem = colocar(g, P0, 200, Zone.CASTILLO)  # Stonehenge: Tótem, no Monte
        g._registrar_y_disparar_etb(meg)
        g.aplicar(Action.elegir_cartas((totem.uid,)))
        self.assertEqual(g.elecciones, [])

    def test_c111_activada_juega_un_aliado_de_coste_3_del_cementerio(self):
        g, meg, _, mano = montar(5, cementerio=0, mano=1)
        d3 = definicion_libre(g, CardType.ALIADO, coste=3)
        caro = colocar(g, P0, d3.numero, Zone.CEMENTERIO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.state.tp = TP.VIGILIA_LIBRE
        acc = activaciones(g, meg)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder(g)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        self.assertIs(mano[0].zona, Zone.CEMENTERIO)
        # 3 impresos - 1 = 2 Oros pagados.
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 2)

    def test_c111_activada_no_ofrece_un_aliado_de_coste_2(self):
        g, meg, _, _ = montar(6, cementerio=0, mano=1)
        d2 = definicion_libre(g, CardType.ALIADO, coste=2)
        colocar(g, P0, d2.numero, Zone.CEMENTERIO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones(g, meg), [])

    def test_c111_activada_sin_carta_en_la_mano_no_se_ofrece(self):
        g, meg, _, _ = montar(7, cementerio=0, mano=0)
        d3 = definicion_libre(g, CardType.ALIADO, coste=3)
        colocar(g, P0, d3.numero, Zone.CEMENTERIO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones(g, meg), [])

    def test_c111_activada_sin_oro_suficiente_no_se_ofrece(self):
        g, meg, _, _ = montar(10, cementerio=0, mano=1)
        d3 = definicion_libre(g, CardType.ALIADO, coste=3)
        colocar(g, P0, d3.numero, Zone.CEMENTERIO)
        # 3 impresos - 1 = 2 Oros: con uno solo, la copia no es pagable.
        g.state.oro_de_prueba(P0)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones(g, meg), [])

    def test_c111_activada_una_vez_por_turno(self):
        g, meg, _, mano = montar(8, cementerio=0, mano=2)
        d3 = definicion_libre(g, CardType.ALIADO, coste=3)
        colocar(g, P0, d3.numero, Zone.CEMENTERIO)
        for _ in range(4):
            g.state.oro_de_prueba(P0)
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(activaciones(g, meg)[0])
        responder(g)
        self.assertEqual(activaciones(g, meg), [])

    def test_c111_continua_fuerza_e_indestructible(self):
        g = partida(9)
        colocar(g, P0, MEGUIDO, Zone.LINEA_APOYO)
        d = definicion_libre(g, CardType.ALIADO)
        propio = colocar(g, P0, d.numero, Zone.LINEA_DEFENSA)
        d2 = definicion_libre(g, CardType.ALIADO, excluir={d.id})
        rival = colocar(g, P1, d2.numero, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(propio),
                         (g.db.get(propio.def_id).fuerza or 0) + 1)
        self.assertTrue(g.es_indestructible(propio))
        self.assertEqual(g.fuerza_efectiva(rival),
                         g.db.get(rival.def_id).fuerza or 0)
        self.assertFalse(g.es_indestructible(rival))


if __name__ == "__main__":
    unittest.main()
