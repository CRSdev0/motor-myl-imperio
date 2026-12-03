"""F4 D.REST/D.COSTE: #069 Mamón y su reimpresión #012.

Un test por cláusula:

* Furia (impresa);
* al entrar en juego, Destruye todos los Aliados oponentes de coste 2 o menos
  (respeta Indestructible y no alcanza a los Aliados propios);
* una vez en tu turno, puedes jugar un Aliado Bestia de tu Mano o Cementerio
  reduciendo su coste en un Oro, hasta un mínimo de 0.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, def_de, entrada_de,
    jugar_desde_mano, neutralizar, partida, relleno,
)
from test_cartas_oleada3_fuerza import activaciones, responder  # noqa: E402

from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1
MAMMON = 69
MAMMON_REIMPRESION = 12
BESTIA2 = 9          # Satanás, Aliado Bestia de coste 2
BESTIA1 = 67         # Behemot Colosal, Aliado Bestia de coste 1
BESTIA0 = 118        # Furfur, Aliado Bestia de coste 0
NO_BESTIA2 = 3       # Rafael, Aliado no Bestia de coste 2
NO_BESTIA3 = 1       # Miguel, Aliado no Bestia de coste 3
INDESTRUCTIBLE = 124  # Castiel, Aliado de coste 2 con Indestructible


def montar(seed=6100):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    for numero in (BESTIA2, BESTIA1, BESTIA0, NO_BESTIA2, NO_BESTIA3):
        neutralizar(g, def_de(numero))
    return g


def mammon_en_juego(g, zona=Zone.LINEA_DEFENSA):
    m = colocar(g, P0, MAMMON, zona)
    g.registrar_habilidades_de(m)
    return m


def activacion_de(g, m, opcion):
    return next((a for a in activaciones(g, m, P0) if a.objetivo == opcion),
                None)


def pagos_de(g, carta):
    return [e for e in g.state.log.events
            if e.tipo == "coste_pagado"
            and e.datos.get("carta") == carta.uid]


class Mammon069(PlantillaCartas):
    def test_c069_entrada_del_catalogo(self):
        e = self.assert_entrada(MAMMON, completo_carta=True)
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        destruir = etb["pasos"][0]
        self.assertEqual(destruir["op"], "destruir_en")
        self.assertEqual(destruir["params"]["a"], "rival")
        self.assertEqual(destruir["params"]["filtro"],
                         "aliado_coste_2_o_menos")
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual([o["id"] for o in act["opciones"]],
                         ["mano", "cementerio"])
        for opcion in act["opciones"]:
            self.assertEqual(
                opcion["programa"][0]["params"]["reduccion_coste"],
                {"cantidad": 1, "minimo": 0})
            self.assertTrue(opcion["condiciones"])
        self.assertEqual(
            act["opciones"][1]["objetivos_declaracion"][0]["zonas"],
            ["cementerio"])
        self.assertEqual(
            act["opciones"][1]["objetivos_declaracion"][0]["jugable"]
            ["reduccion_coste"], {"cantidad": 1, "minimo": 0})

    def test_c012_es_la_misma_carta_que_069(self):
        self.assertEqual(entrada_de(MAMMON_REIMPRESION), entrada_de(MAMMON))
        self.assertEqual(def_de(MAMMON_REIMPRESION).habilidad,
                         def_de(MAMMON).habilidad)

    def test_c069_tiene_furia(self):
        g = montar(6101)
        m = colocar(g, P0, MAMMON, Zone.MANO)
        self.assertTrue(keywords_efectivas(m) & KW_FURIA)

    def test_c069_etb_destruye_los_aliados_oponentes_baratos(self):
        g = montar(6102)
        m = colocar(g, P0, MAMMON, Zone.MANO)
        barato2 = colocar(g, P1, BESTIA2, Zone.LINEA_DEFENSA)
        barato1 = colocar(g, P1, BESTIA1, Zone.LINEA_DEFENSA)
        caro = colocar(g, P1, NO_BESTIA3, Zone.LINEA_DEFENSA)
        propio = colocar(g, P0, BESTIA2, Zone.LINEA_DEFENSA)
        jugar_desde_mano(g, m)
        responder(g)
        self.assertTrue(m.zona.en_juego)
        self.assertIs(barato2.zona, Zone.CEMENTERIO)
        self.assertIs(barato1.zona, Zone.CEMENTERIO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)

    def test_c069_etb_sin_objetivos_baratos_no_destruye(self):
        g = montar(6103)
        m = colocar(g, P0, MAMMON, Zone.MANO)
        caro = colocar(g, P1, NO_BESTIA3, Zone.LINEA_DEFENSA)
        jugar_desde_mano(g, m)
        responder(g)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        self.assertIs(m.zona, Zone.LINEA_DEFENSA)

    def test_c069_etb_respeta_indestructible(self):
        g = montar(6104)
        m = colocar(g, P0, MAMMON, Zone.MANO)
        ind = colocar(g, P1, INDESTRUCTIBLE, Zone.LINEA_DEFENSA)
        jugar_desde_mano(g, m)
        responder(g)
        self.assertIs(ind.zona, Zone.LINEA_DEFENSA)

    def test_c069_activa_juega_una_bestia_de_la_mano_con_descuento(self):
        g = montar(6105)
        m = mammon_en_juego(g)
        bestia = colocar(g, P0, BESTIA2, Zone.MANO)
        otra = colocar(g, P0, BESTIA1, Zone.MANO)
        no_bestia = colocar(g, P0, NO_BESTIA2, Zone.MANO)
        g.state.oro_de_prueba(P0)          # 1 Oro: 2 - 1 = 1
        act = activacion_de(g, m, 0)
        self.assertIsNotNone(act)
        g.aplicar(act)
        # La Mano es privada: la carta se elige al resolver.
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].candidatos,
                         (bestia.uid, otra.uid))
        g.aplicar(Action.elegir_cartas((bestia.uid,)))
        responder(g)
        self.assertIs(bestia.zona, Zone.LINEA_DEFENSA)
        self.assertIs(otra.zona, Zone.MANO)
        self.assertIs(no_bestia.zona, Zone.MANO)
        self.assertEqual(pagos_de(g, bestia)[-1].datos["coste"], 1)

    def test_c069_activa_no_se_ofrece_sin_bestia_en_la_mano(self):
        g = montar(6106)
        m = mammon_en_juego(g)
        no_bestia = colocar(g, P0, NO_BESTIA2, Zone.MANO)
        g.state.oro_de_prueba(P0)
        self.assertIsNone(activacion_de(g, m, 0))
        self.assertIs(no_bestia.zona, Zone.MANO)

    def test_c069_activa_juega_una_bestia_del_cementerio_con_descuento(self):
        g = montar(6107)
        m = mammon_en_juego(g)
        bestia = colocar(g, P0, BESTIA2, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        act = activacion_de(g, m, 1)
        self.assertIsNotNone(act)
        g.aplicar(act)
        # Origen publico: la carta es objetivo del Paso A.
        self.assertEqual(g.elecciones[0].candidatos, (bestia.uid,))
        g.aplicar(Action.elegir_cartas((bestia.uid,)))
        responder(g)
        self.assertIs(bestia.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(pagos_de(g, bestia)[-1].datos["coste"], 1)

    def test_c069_activa_no_se_ofrece_sin_bestia_en_el_cementerio(self):
        g = montar(6108)
        m = mammon_en_juego(g)
        no_bestia = colocar(g, P0, NO_BESTIA2, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        self.assertIsNone(activacion_de(g, m, 1))
        self.assertIs(no_bestia.zona, Zone.CEMENTERIO)

    def test_c069_el_descuento_no_baja_de_cero(self):
        g = montar(6109)
        m = mammon_en_juego(g)
        bestia = colocar(g, P0, BESTIA0, Zone.CEMENTERIO)   # coste 0
        act = activacion_de(g, m, 1)
        g.aplicar(act)
        g.aplicar(Action.elegir_cartas((bestia.uid,)))
        responder(g)
        self.assertIs(bestia.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(pagos_de(g, bestia)[-1].datos["coste"], 0)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    def test_c069_es_una_vez_por_turno(self):
        g = montar(6110)
        m = mammon_en_juego(g)
        bestia = colocar(g, P0, BESTIA1, Zone.CEMENTERIO)
        otra = colocar(g, P0, BESTIA1, Zone.CEMENTERIO)
        act = activacion_de(g, m, 1)
        g.aplicar(act)
        g.aplicar(Action.elegir_cartas((bestia.uid,)))
        responder(g)
        self.assertIs(bestia.zona, Zone.LINEA_DEFENSA)
        self.assertIsNone(activacion_de(g, m, 0))
        self.assertIsNone(activacion_de(g, m, 1))
        # En un turno posterior vuelve a estar disponible.
        g.state.turno += 1
        g.state.turno_de = g.state.activo = P0
        self.assertIsNotNone(activacion_de(g, m, 1))
        self.assertIs(otra.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()

class MammonReprint012(PlantillaCartas):
    def test_c012_reimpresion_completa(self):
        e = self.assert_entrada(12, completo_carta=True)
        self.assertIn("activadas", e)

    def test_c012_reimpresion_comparte_diseno(self):
        self.assertEqual(self.assert_entrada(12)["texto"],
                         self.assert_entrada(69)["texto"])

