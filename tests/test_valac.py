"""F4 D.COSTE/D.CANT: #122 Valac.

Un test por cláusula:

* Furia (impresa);
* reduce su coste en 1 por cada Oro SIN habilidad que controles, mínimo 1;
* al entrar, Destruye hasta tantas cartas oponentes de coste 2 o menos como
  Oros se hayan pagado por él, más uno.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from test_cartas_oleada3_fuerza import responder  # noqa: E402

from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1
VALAC = 122
ORO = 227            # Oro sin habilidad
ORO_CON_TEXTO = 213  # Oro con habilidad impresa
BARATO = -1         # relleno inerte coste 1
CARO = 33            # Aliado de coste 3


def montar(seed=2900):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def jugar_valac(g, *, oro_prueba=4):
    v = colocar(g, P0, VALAC, Zone.MANO)
    for _ in range(oro_prueba):
        g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(v.uid))
    return v


class Valac122(PlantillaCartas):
    def test_c122_entrada_del_catalogo(self):
        e = self.assert_entrada(VALAC, completo_carta=True)
        cp = e["coste_propio"][0]
        self.assertEqual(cp["efecto"], "reducir")
        self.assertEqual(cp["minimo"], 1)
        self.assertEqual(cp["por_cada"]["contar"], "controladas_filtro")
        self.assertEqual(cp["por_cada"]["filtro"], "oro_sin_habilidad")
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        destruir = etb["pasos"][0]
        self.assertEqual(destruir["v"], "destruir")
        self.assertEqual(destruir["params"]["filtro"], "coste_2_o_menos")
        self.assertEqual(destruir["params"]["a"], "rival")
        n = destruir["params"]["n"]
        self.assertEqual(n["tipo"], "oros_pagados")
        self.assertEqual(n["carta"], "fuente")
        self.assertEqual(n["sumar"], 1)

    def test_c122_tiene_furia(self):
        g = montar(2901)
        inst = colocar(g, P0, VALAC, Zone.MANO)
        self.assertTrue(keywords_efectivas(inst) & KW_FURIA)

    def test_c122_reduce_por_cada_oro_sin_habilidad_con_minimo_1(self):
        g = montar(2902)
        v = colocar(g, P0, VALAC, Zone.MANO)
        self.assertEqual(g.coste_efectivo(v), 4)
        colocar(g, P0, ORO, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_efectivo(v), 3)
        colocar(g, P0, ORO, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_efectivo(v), 2)
        colocar(g, P0, ORO, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_efectivo(v), 1)
        for _ in range(3):
            colocar(g, P0, ORO, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_efectivo(v), 1)

    def test_c122_un_oro_con_habilidad_no_reduce(self):
        g = montar(2903)
        v = colocar(g, P0, VALAC, Zone.MANO)
        colocar(g, P0, ORO_CON_TEXTO, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_efectivo(v), 4)

    def test_c122_destruye_oros_pagados_mas_uno(self):
        g = montar(2904)
        caro = colocar(g, P1, CARO, Zone.LINEA_DEFENSA)
        baratos = [colocar(g, P1, n, Zone.LINEA_DEFENSA)
                   for n in (BARATO, 24, 24, 24, 24)]
        # Sin Oros sin habilidad el coste es 4: paga 4 -> puede destruir 5.
        v = jugar_valac(g)
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].minimo, 0)
        self.assertEqual(g.elecciones[0].maximo, 5)
        g.aplicar(Action.elegir_cartas(
            tuple(g.elecciones[0].candidatos[:5])))
        responder(g)
        self.assertTrue(v.zona.en_juego)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in baratos))

    def test_c122_con_descuento_paga_menos_y_destruye_menos(self):
        g = montar(2905)
        for _ in range(3):
            colocar(g, P0, ORO, Zone.RESERVA_ORO)
        baratos = [colocar(g, P1, n, Zone.LINEA_DEFENSA)
                   for n in (BARATO, 24, 24, 24, 24)]
        # 3 Oros sin habilidad: coste 1 -> paga 1 -> destruye 2.
        v = jugar_valac(g, oro_prueba=1)
        self.assertTrue(v.zona.en_juego)
        self.assertTrue(g.elecciones)
        # ?hasta? = 0..N: el controlador decide cuantas destruye.
        self.assertEqual(g.elecciones[0].minimo, 0)
        self.assertEqual(g.elecciones[0].maximo, 2)
        g.aplicar(Action.elegir_cartas(
            tuple(g.elecciones[0].candidatos[:2])))
        responder(g)
        destruidos = [c for c in baratos if c.zona is Zone.CEMENTERIO]
        self.assertEqual(len(destruidos), 2)

    def test_c122_sin_objetivos_suficientes_destruye_los_que_haya(self):
        g = montar(2906)
        baratos = [colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
                   for _ in range(2)]
        jugar_valac(g)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas(
            tuple(g.elecciones[0].candidatos[:2])))
        responder(g)
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in baratos))

    def test_c122_puede_destruir_menos_que_el_maximo(self):
        g = montar(2907)
        baratos = [colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
                   for _ in range(2)]
        jugar_valac(g)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas((baratos[0].uid,)))
        # Confirmar menos de N: la segunda vez cierra la eleccion "hasta".
        g.aplicar(Action.elegir_cartas((baratos[0].uid,)))
        self.assertIs(baratos[0].zona, Zone.CEMENTERIO)
        self.assertIs(baratos[1].zona, Zone.LINEA_DEFENSA)


if __name__ == "__main__":
    unittest.main()
