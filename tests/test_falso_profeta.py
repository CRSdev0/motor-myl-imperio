"""F4 D.MOSTRAR: #165 Falso Profeta.

Un test por clausula:

* revela la primera carta del Castillo;
* si es Aliado va al Cementerio y el oponente Bota dos;
* si no es Aliado va a la mano y el efecto termina;
* se repite mientras sea Aliado, con maximo tres revelaciones.

Interpretacion de IA (EDE), no ruling oficial. AMB-113.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, candidatas_fixture, colocar,
    jugar_desde_mano, partida, relleno,
)

P0, P1 = 0, 1
FALSO = 165


def montar(seed):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    for j in (P0, P1):
        g.state.jugadores[j].castillo.clear()
        # El relleno debe ser NO-Alidado: si el Castillo de abajo fuese de
        # Aliados, el bucle de #165 seguiria revelando y el test mediria de
        # mas. Los Aliados concretos se apilan arriba en cada caso.
        relleno(g, j, Zone.CASTILLO, 8, CardType.ORO,
                permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def apilar(g, jugador, tipos):
    """Pone en el TOPE las cartas de ``tipos``, en ese orden (la 1.a es la 1.a)."""
    cartas = []
    for tipo in reversed(tipos):
        d = candidatas_fixture(tipo, g=g)[0]
        c = colocar(g, jugador, d.numero, Zone.CASTILLO)
        g.state.jugadores[jugador].castillo.remove(c)
        g.state.jugadores[jugador].castillo.appendleft(c)
        cartas.append(c)
    return list(reversed(cartas))


def jugar(g):
    t = colocar(g, P0, FALSO, Zone.MANO)
    g.state.oro_de_prueba(P0)
    jugar_desde_mano(g, t)
    cerrar(g)
    return t


def cerrar(g, limite=20):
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
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.maximo])))
    raise AssertionError("elecciones sin cerrar")


class FalsoProfeta165(PlantillaCartas):
    def test_c165_entrada_del_catalogo(self):
        e = self.assert_entrada(FALSO, completo_carta=True)
        paso = e["resolucion_talisman"]["programa"][0]
        self.assertEqual(paso["op"], "revelar_hasta")
        self.assertEqual(paso["n"], 3)
        self.assertEqual(paso["continuar"], "aliado")
        self.assertEqual(paso["destino"], "cementerio")
        self.assertEqual(paso["destino_final"], "mano")

    def test_c165_aliado_arriba_va_al_cementerio_y_bota_dos(self):
        g = montar(16501)
        aliado, = apilar(g, P0, [CardType.ALIADO])
        antes_rival = len(g.state.jugadores[P1].castillo)
        jugar(g)
        self.assertIs(aliado.zona, Zone.CEMENTERIO)
        self.assertEqual(
            len(g.state.jugadores[P1].castillo), antes_rival - 2)

    def test_c165_carta_que_no_es_aliado_va_a_la_mano(self):
        g = montar(16502)
        oro, = apilar(g, P0, [CardType.ORO])
        antes_rival = len(g.state.jugadores[P1].castillo)
        jugar(g)
        self.assertIs(oro.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes_rival)

    def test_c165_se_detiene_en_la_primera_que_no_es_aliado(self):
        g = montar(16503)
        primero, segundo, tercero = apilar(
            g, P0, [CardType.ALIADO, CardType.ORO, CardType.ALIADO])
        antes_rival = len(g.state.jugadores[P1].castillo)
        jugar(g)
        self.assertIs(primero.zona, Zone.CEMENTERIO)
        self.assertIs(segundo.zona, Zone.MANO)
        self.assertIs(tercero.zona, Zone.CASTILLO)
        self.assertEqual(
            len(g.state.jugadores[P1].castillo), antes_rival - 2)

    def test_c165_maximo_tres_revelaciones(self):
        g = montar(16504)
        aliados = apilar(g, P0, [CardType.ALIADO] * 4)
        antes_rival = len(g.state.jugadores[P1].castillo)
        jugar(g)
        # Se apilan al tope en orden inverso: la ultima creada es la primera.
        for c in aliados[:3]:
            self.assertIs(c.zona, Zone.CEMENTERIO)
        self.assertIs(aliados[3].zona, Zone.CASTILLO)
        self.assertEqual(
            len(g.state.jugadores[P1].castillo), antes_rival - 6)

    def test_c165_castillo_vacio_no_revela(self):
        g = montar(16505)
        g.state.jugadores[P0].castillo.clear()
        jugar(g)
        self.assertTrue(any(
            ev.tipo == "revelar_hasta_castillo_vacio"
            for ev in g.state.log.events))


if __name__ == "__main__":
    unittest.main()
