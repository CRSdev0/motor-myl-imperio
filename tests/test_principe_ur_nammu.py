"""F4 lote J: #182 Príncipe Ur Nammu.

Un test por cláusula:

* en tu Vigilia, 1/turno: muestra las cinco primeras cartas de tu Castillo,
  puedes jugar un Aliado de ahí con -1 Oro (mínimo 0) y Baraja el resto;
* en tu Vigilia, 1/turno: tu oponente Bota tantas cartas como Aliados controles.

Interpretación de IA (EDE), no ruling oficial: AMB-170.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, def_de,
    definicion_libre, eventos, neutralizar, partida, relleno,
)
from test_cartas_oleada3_fuerza import activaciones, responder  # noqa: E402

P0, P1 = 0, 1
UR = 182


def _aliado_fixture(g, coste):
    d = definicion_libre(g, CardType.ALIADO, coste=coste,
                         excluir=(def_de(UR).id,))
    neutralizar(g, d)
    return d


def _montar(seed, coste=2, oro=1):
    g = partida(seed)
    ur = colocar(g, P0, UR, Zone.LINEA_DEFENSA)
    d = _aliado_fixture(g, coste)
    aliado = colocar(g, P0, d.numero, Zone.CASTILLO)
    # Relleno NO Aliado: así el filtro "Aliado" de la cláusula es observable.
    relleno(g, P0, Zone.CASTILLO, 4, tipo=CardType.ARMA,
            excluir_numeros=(UR, 170))
    d2 = _aliado_fixture(g, coste)
    sexto = colocar(g, P0, d2.numero, Zone.CASTILLO)
    for _ in range(oro):
        g.state.oro_de_prueba(P0)
    g.state.turno_de = g.state.activo = P0
    g.state.tp = TP.VIGILIA_LIBRE
    return g, ur, aliado, sexto


def _activar_mostrar(g, ur, elegir=()):
    acc = [a for a in activaciones(g, ur) if a.objetivo == 0]
    assert acc, activaciones(g, ur)
    g.aplicar(acc[0])
    responder(g, elegir=elegir)


class PrincipeUrNammu182(PlantillaCartas):
    def test_c182_entrada_del_catalogo(self):
        e = self.assert_entrada(UR, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)
        buscar = e["activadas"][0]["programa"][0]["params"]
        self.assertEqual(buscar["tope"], 5)
        self.assertTrue(buscar["revelar"])
        self.assertEqual(buscar["destino"], "jugar")
        self.assertEqual(buscar["reduccion_coste"],
                         {"cantidad": 1, "minimo": 0})

    # -- Mostrar 5 y jugar un Aliado con descuento ---------------------
    def test_c182_muestra_las_cinco_primeras(self):
        g, ur, aliado, sexto = _montar(7301)
        _activar_mostrar(g, ur)
        reveladas = [e.datos["uid"] for e in eventos(g, "mostrar_carta")]
        castillo = [c.uid for c in g.state.jugadores[P0].castillo]
        self.assertEqual(len(reveladas), 5)
        self.assertNotIn(sexto.uid, reveladas)

    def test_c182_solo_ofrece_aliados_del_tope(self):
        g, ur, aliado, sexto = _montar(7302)
        acc = [a for a in activaciones(g, ur) if a.objetivo == 0]
        g.aplicar(acc[0])
        self.assertEqual(g.elecciones[0].candidatos, (aliado.uid,))
        self.assertNotIn(sexto.uid, g.elecciones[0].candidatos)
        responder(g, elegir=(aliado.uid,))
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c182_juega_con_un_oro_menos(self):
        g, ur, aliado, _ = _montar(7303, coste=2, oro=1)
        _activar_mostrar(g, ur, elegir=(aliado.uid,))
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        pagos = [e.datos["coste"] for e in eventos(g, "coste_pagado")]
        self.assertEqual(pagos, [1])

    def test_c182_el_descuento_no_baja_de_cero(self):
        g, ur, aliado, _ = _montar(7304, coste=1, oro=0)
        _activar_mostrar(g, ur, elegir=(aliado.uid,))
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        pagos = [e.datos["coste"] for e in eventos(g, "coste_pagado")]
        self.assertEqual(pagos, [0])

    def test_c182_es_opcional_y_baraja_el_resto(self):
        g, ur, aliado, _ = _montar(7305)
        _activar_mostrar(g, ur, elegir=())
        self.assertIs(aliado.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 6)

    # -- Segunda cláusula: el oponente Bota ----------------------------
    def test_c182_oponente_bota_tantos_como_aliados(self):
        g, ur, _aliado, _sexto = _montar(7306)
        relleno(g, P0, Zone.LINEA_DEFENSA, 1)
        relleno(g, P1, Zone.CASTILLO, 5)
        acc = [a for a in activaciones(g, ur) if a.objetivo == 1]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 3)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 2)

    def test_c182_cada_habilidad_una_vez_por_turno(self):
        g, ur, aliado, _ = _montar(7307)
        _activar_mostrar(g, ur, elegir=(aliado.uid,))
        self.assertFalse([a for a in activaciones(g, ur) if a.objetivo == 0])
        self.assertTrue([a for a in activaciones(g, ur) if a.objetivo == 1])

    def test_c182_no_se_ofrece_fuera_de_la_vigilia_propia(self):
        g, ur, _aliado, _sexto = _montar(7308)
        g.state.tp = TP.DECLARAR_ATAQUE
        self.assertEqual(activaciones(g, ur), [])
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.turno_de = g.state.activo = P1
        self.assertEqual(activaciones(g, ur), [])


if __name__ == "__main__":
    unittest.main()
