"""F4 D.REST/D.COSTE: #258 Ciudad de los Césares (Tótem).

Un test por cláusula:

* cuando entra o sale del juego, Baraja hasta una carta oponente de coste 3 o
  menos y Roba dos cartas;
* una vez por turno, Barajar una carta de tu Mano para Anular o Desterrar una
  carta de coste 1 o menos;
* o pagar un Oro para Anular una carta de coste 2 o más;
* la selección del coste es SÍNCRONA: la acción legal lleva los UID elegidos.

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

from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
CESARES = 258
COSTE1 = 169        # Primer Sello (Talismán de coste 1, con resolución)
COSTE2 = 37         # Juicio de Vigilantes (Talismán de coste 2)
BARATO = 158        # Aliado de coste 1
CARO = 33           # Aliado de coste 3
ORO = 227


def montar(seed=6000):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def cesares(g, zona=Zone.LINEA_APOYO):
    t = colocar(g, P0, CESARES, zona)
    g.registrar_habilidades_de(t)
    return t


def resolver(g, limite=12):
    """Contesta ventanas de respuesta con NO_RESPONDER y elecciones al mínimo."""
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
            g.aplicar(Action.elegir_orden(tuple(e.candidatos)))
            continue
        g.aplicar(Action.elegir_cartas(
            tuple(e.candidatos[:max(0, e.minimo)])))


class CiudadDeLosCesares258(PlantillaCartas):
    def test_c258_entrada_del_catalogo(self):
        e = self.assert_entrada(CESARES, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "salida"])
        for p in e["programa"]:
            barajar, robar = p["pasos"]
            self.assertEqual(barajar["v"], "barajar")
            ranura = p["objetivos_declaracion"][0]
            self.assertEqual((ranura["minimo"], ranura["n"]), (0, 1))
            self.assertEqual(ranura["filtro"], "coste_3_o_menos")
            self.assertEqual(ranura["de"], "rival")
            self.assertEqual(robar["params"]["n"], 2)
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        opciones = {o["id"]: o for o in act["opciones"]}
        self.assertEqual(set(opciones),
                         {"barajar_y_anular", "barajar_y_desterrar",
                          "oro_y_anular"})
        self.assertEqual(opciones["barajar_y_anular"]["coste"]["accion"],
                         "barajar")
        self.assertEqual(opciones["barajar_y_anular"]["respuesta"],
                         {"categoria": "anular"})
        self.assertEqual(
            opciones["barajar_y_anular"]["objetivos_declaracion"][0]["filtro"],
            "coste_1_o_menos")
        self.assertEqual(
            opciones["barajar_y_desterrar"]["programa"][0]["v"], "desterrar")
        self.assertEqual(opciones["oro_y_anular"]["coste"],
                         {"tipo": "oro", "n": 1})
        self.assertEqual(
            opciones["oro_y_anular"]["objetivos_declaracion"][0]["filtro"],
            "coste_2_o_mas")

    def test_c258_etb_baraja_una_carta_oponente_de_coste_3_o_menos(self):
        g = montar(6001)
        t = cesares(g)
        barato = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        caro = colocar(g, P1, CARO, Zone.LINEA_DEFENSA)
        mano = len(g.state.jugadores[P0].mano)
        g._registrar_y_disparar_etb(t)
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].parametro, "objetivo")
        self.assertIn(barato.uid, g.elecciones[0].candidatos)
        self.assertIn(caro.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((barato.uid,)))
        self.assertIs(barato.zona, Zone.CASTILLO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)

    def test_c258_el_hasta_del_etb_permite_no_barajar(self):
        g = montar(6002)
        t = cesares(g)
        barato = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        mano = len(g.state.jugadores[P0].mano)
        g._registrar_y_disparar_etb(t)
        self.assertEqual(g.elecciones[0].minimo, 0)
        g.aplicar(Action.elegir_cartas(()))
        self.assertIs(barato.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)

    def test_c258_al_salir_baraja_y_roba(self):
        g = montar(6003)
        t = cesares(g)
        barato = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        mano = len(g.state.jugadores[P0].mano)
        g.disparar_salida_del_juego(t, "test_c258")
        self.assertTrue(g.elecciones)
        self.assertIn(barato.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((barato.uid,)))
        self.assertIs(barato.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)

    def _respuesta_con(self, seed, carta_rival, *, oro_p0=0, n_mano=1):
        g = montar(seed)
        g.modo_ventana_respuesta = "siempre"
        t = cesares(g)
        mano = [colocar(g, P0, ORO, Zone.MANO) for _ in range(n_mano)]
        for _ in range(oro_p0):
            g.state.oro_de_prueba(P0)
        jugada = colocar(g, P1, carta_rival, Zone.MANO)
        for _ in range(4):
            g.state.oro_de_prueba(P1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.aplicar(Action.jugar(jugada.uid))
        while g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas(()))     # «hasta»: sin objetivo
        return g, t, jugada, mano

    def test_c258_barajar_de_la_mano_anula_una_carta_de_coste_1(self):
        g, t, jugada, mano = self._respuesta_con(6004, COSTE1)
        acciones = [a for a in g.acciones_legales(P0) if a.uid == t.uid]
        self.assertTrue(acciones)
        self.assertEqual(acciones[0].objetivo, 0)   # barajar_y_anular
        g.aplicar(acciones[0])
        resolver(g)
        self.assertIs(jugada.zona, Zone.CEMENTERIO)
        self.assertIs(mano[0].zona, Zone.CASTILLO)

    def test_c258_barajar_de_la_mano_destierra_una_carta_de_coste_1(self):
        g = montar(6005)
        t = cesares(g)
        mano = colocar(g, P0, ORO, Zone.MANO)
        objetivo = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        acciones = [a for a in g.acciones_legales(P0)
                    if a.uid == t.uid and a.objetivo == 1]
        self.assertTrue(acciones)
        g.aplicar(acciones[0])
        # Un ?nico candidato legal se autocaptura en el Paso A.
        if g.elecciones:
            self.assertIn(objetivo.uid, g.elecciones[0].candidatos)
            g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        resolver(g)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(mano.zona, Zone.CASTILLO)

    def test_c258_pagar_un_oro_anula_una_carta_de_coste_2(self):
        g, t, jugada, _ = self._respuesta_con(6006, COSTE2, oro_p0=1)
        acciones = [a for a in g.acciones_legales(P0) if a.uid == t.uid]
        self.assertEqual([a.objetivo for a in acciones], [2])
        g.aplicar(acciones[0])
        resolver(g)
        self.assertIs(jugada.zona, Zone.CEMENTERIO)
        pagos = [e for e in g.state.log.events
                 if e.tipo == "coste_pagado" and e.datos.get("carta") == t.uid]
        self.assertTrue(pagos)
        self.assertEqual(pagos[-1].datos["coste"], 1)

    def test_c258_sin_oro_no_se_ofrece_anular_una_carta_de_coste_2(self):
        g, t, jugada, _ = self._respuesta_con(6007, COSTE2, oro_p0=0)
        acciones = [a for a in g.acciones_legales(P0) if a.uid == t.uid]
        self.assertEqual(acciones, [])

    def test_c258_la_seleccion_del_coste_es_sincrona(self):
        g, t, jugada, mano = self._respuesta_con(6008, COSTE1, n_mano=2)
        acciones = [a for a in g.acciones_legales(P0) if a.uid == t.uid]
        self.assertEqual(len(acciones), 2)
        self.assertEqual(len({a.uids for a in acciones}), 2)
        elegida = acciones[0]
        g.aplicar(elegida)
        resolver(g)
        # Solo la carta elegida paga el coste; la otra sigue en la Mano.
        barajadas = [c for c in mano if c.zona is Zone.CASTILLO]
        self.assertEqual([c.uid for c in barajadas], [elegida.uids[0]])
        self.assertIs(jugada.zona, Zone.CEMENTERIO)

    def test_c258_es_una_vez_por_turno(self):
        g = montar(6009)
        t = cesares(g)
        colocar(g, P0, ORO, Zone.MANO)
        objetivo = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        acciones = [a for a in g.acciones_legales(P0)
                    if a.uid == t.uid and a.objetivo == 1]
        g.aplicar(acciones[0])
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        resolver(g)
        restantes = [a for a in g.acciones_legales(P0) if a.uid == t.uid]
        self.assertEqual(restantes, [])


if __name__ == "__main__":
    unittest.main()
