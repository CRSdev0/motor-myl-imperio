"""F4 D.CANT/D.COSTE: #270 Adán.

Un test por cláusula:

* cuando entra en juego, busca a Eva en tu Castillo y la pone en tu Mano;
* si no controlas más Aliados, la juega sin pagar su coste;
* una vez por turno, pone hasta dos cartas de tu Mano en el fondo de tu
  Castillo y Roba esa misma cantidad.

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
from test_cartas_oleada3_fuerza import activaciones  # noqa: E402

P0, P1 = 0, 1
ADAN = 270
EVA = 271
OTRO_ALIADO = -1


def montar(seed=7100):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True,
            excluir_numeros=(EVA,))
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True,
            excluir_numeros=(EVA,))
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver(g, limite=12):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        if e.tipo.value == "orden":
            libres = [u for u in e.candidatos if u not in e.eleccion_uids]
            g.aplicar(Action.elegir_orden(libres[0]))
            continue
        # Las busquedas filtradas abren 0..1: el test toma la carta.
        cuantas = e.minimo
        if cuantas == 0 and e.clave.startswith("buscar"):
            cuantas = 1
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:cuantas])))


def entrar_adan(g, *, otros=0):
    for _ in range(otros):
        colocar(g, P0, OTRO_ALIADO, Zone.LINEA_DEFENSA)
    adan = colocar(g, P0, ADAN, Zone.MANO)
    g.state.oro_de_prueba(P0)
    eva = colocar(g, P0, EVA, Zone.CASTILLO)
    g.aplicar(Action.jugar(adan.uid))
    return adan, eva


class Adan270(PlantillaCartas):
    def test_c270_entrada_del_catalogo(self):
        e = self.assert_entrada(ADAN, completo_carta=True)
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        buscar = etb["pasos"][1]
        self.assertEqual(buscar["v"], "buscar")
        self.assertEqual(buscar["params"]["filtro"], "nombre_eva")
        self.assertEqual(buscar["params"]["destino"], "mano")
        cond = etb["pasos"][3]
        self.assertEqual(cond["op"], "si")
        self.assertEqual(cond["condicion"],
                         {"tipo": "controlas_como_maximo", "de": "aliado",
                          "n": 1})
        jugar = cond["entonces"][0]["entonces"][0]
        self.assertEqual(jugar["v"], "jugar")
        self.assertTrue(jugar["params"]["sin_coste"])
        self.assertEqual(jugar["params"]["filtro"], "nombre_eva")
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        pasos = act["programa"]
        self.assertEqual(pasos[1]["v"], "poner_en_castillo")
        self.assertEqual(pasos[1]["params"]["n"], 2)
        self.assertEqual(pasos[1]["params"]["origen"], "mano")
        self.assertEqual(pasos[1]["params"]["posicion"], "fondo")
        self.assertTrue(pasos[1]["params"]["hasta"])
        self.assertEqual(pasos[3]["v"], "robar")
        self.assertEqual(pasos[3]["params"]["n"]["tipo"], "resultado_paso")

    def test_c270_etb_busca_a_eva_y_la_pone_en_la_mano(self):
        g = montar(7101)
        adan = colocar(g, P0, ADAN, Zone.MANO)
        g.state.oro_de_prueba(P0)
        eva = colocar(g, P0, EVA, Zone.CASTILLO)
        otro = colocar(g, P0, OTRO_ALIADO, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(adan.uid))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].candidatos, (eva.uid,))
        g.aplicar(Action.elegir_cartas((eva.uid,)))
        resolver(g)
        # Con otro Aliado no se juega: queda en la Mano.
        self.assertIs(eva.zona, Zone.MANO)
        self.assertIs(otro.zona, Zone.LINEA_DEFENSA)

    def test_c270_sin_otros_aliados_juega_a_eva_sin_pagar(self):
        g = montar(7102)
        adan, eva = entrar_adan(g)
        resolver(g)
        self.assertTrue(adan.zona.en_juego)
        self.assertIs(eva.zona, Zone.LINEA_DEFENSA)
        pagos = [e for e in g.state.log.events if e.tipo == "coste_pagado"]
        self.assertEqual(len(pagos), 1)          # solo el coste de Adán
        self.assertEqual(pagos[0].datos["coste"], 1)

    def test_c270_con_otro_aliado_no_juega_a_eva(self):
        g = montar(7103)
        _, eva = entrar_adan(g, otros=1)
        resolver(g)
        self.assertIs(eva.zona, Zone.MANO)

    def test_c270_sin_eva_en_el_castillo_no_hace_nada(self):
        g = montar(7104)
        adan = colocar(g, P0, ADAN, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(adan.uid))
        self.assertFalse(g.elecciones)
        self.assertTrue(adan.zona.en_juego)

    def test_c270_la_activada_pone_dos_en_el_fondo_y_roba_dos(self):
        g = montar(7105)
        adan = colocar(g, P0, ADAN, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(adan)
        c1 = colocar(g, P0, OTRO_ALIADO, Zone.MANO)
        c2 = colocar(g, P0, OTRO_ALIADO, Zone.MANO)
        c3 = colocar(g, P0, OTRO_ALIADO, Zone.MANO)
        mano = len(g.state.jugadores[P0].mano)
        acc = activaciones(g, adan, P0)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].minimo, 0)
        self.assertEqual(g.elecciones[0].maximo, 2)
        g.aplicar(Action.elegir_cartas((c1.uid, c2.uid)))
        resolver(g)
        self.assertIs(c1.zona, Zone.CASTILLO)
        self.assertIs(c2.zona, Zone.CASTILLO)
        self.assertIs(c3.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano)
        fondo = [c.uid for c in list(g.state.jugadores[P0].castillo)[-2:]]
        self.assertEqual(set(fondo), {c1.uid, c2.uid})

    def test_c270_la_activada_permite_no_poner_ninguna(self):
        g = montar(7106)
        adan = colocar(g, P0, ADAN, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(adan)
        c1 = colocar(g, P0, OTRO_ALIADO, Zone.MANO)
        mano = len(g.state.jugadores[P0].mano)
        g.aplicar(activaciones(g, adan, P0)[0])
        g.aplicar(Action.elegir_cartas(()))
        resolver(g)
        self.assertIs(c1.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano)

    def test_c270_es_una_vez_por_turno(self):
        g = montar(7107)
        adan = colocar(g, P0, ADAN, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(adan)
        colocar(g, P0, OTRO_ALIADO, Zone.MANO)
        g.aplicar(activaciones(g, adan, P0)[0])
        g.aplicar(Action.elegir_cartas(()))
        resolver(g)
        self.assertEqual(activaciones(g, adan, P0), [])


if __name__ == "__main__":
    unittest.main()
