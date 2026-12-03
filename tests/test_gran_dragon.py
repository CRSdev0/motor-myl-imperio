"""#029 Gran Dragón: Furia, Baraja de coste agregado, Mirar Mano y Fuerza.

Cláusulas (todas las del texto impreso):

* Furia (keyword impresa).
* «Cuando entra en juego o ataca, Baraja hasta dos cartas cuyos costes sumen 3
  o menos».
* «Cuando entra en juego, mira la mano de tu oponente y puedes poner un Oro
  desde tu mano o Cementerio en tu Oro Pagado».
* «Gana Fuerza igual a los Oros en tu Oro Pagado».

AMB-182.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, def_de, eventos,
    jugar_desde_mano, neutralizar, partida, relleno,
)

from myl.engine.timing import TP  # noqa: E402
from myl.engine import GameError  # noqa: E402


def _oro(g, jugador, zona=Zone.ORO_PAGADO):
    d = def_de(26)
    neutralizar(g, d)
    return colocar(g, jugador, 26, zona)


def _jugary_resolver(g, gran, elegir=2):
    """Juega Gran Dragón y resuelve la elección de Barajar del Paso A."""
    jugar_desde_mano(g, gran)
    assert g.elecciones, "el Barajar con objetivos debe abrir elección"
    pend = g.elecciones[0]
    g.aplicar(Action.elegir_cartas(list(pend.candidatos[:elegir])))


class GranDragon(PlantillaCartas):
    def test_c029_furia_impresa(self):
        d = def_de(29)
        self.assert_entrada(29, completo_carta=True)
        self.assertIn("Furia.", d.palabras_clave)

    def test_c029_baraja_dos_suma_3_etb(self):
        g = partida(201)
        gran = colocar(g, 0, 29, Zone.MANO)
        g.state.oro_de_prueba(0)
        g.state.oro_de_prueba(0)
        relleno(g, 0, Zone.CASTILLO, 8)
        a = colocar(g, 0, -1, Zone.LINEA_DEFENSA)
        b = colocar(g, 0, -2, Zone.LINEA_APOYO)
        jugar_desde_mano(g, gran)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas([a.uid, b.uid]))
        self.assertEqual(a.zona, Zone.CASTILLO)
        self.assertEqual(b.zona, Zone.CASTILLO)
        self.assertTrue(any(e.datos.get("razon") == "barajada"
                            for e in eventos(g, "mover")))

    def test_c029_baraja_dos_suma_3_ataque(self):
        g = partida(202)
        gran = colocar(g, 0, 29, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(gran)
        gran.turno_entrada_juego = g.state.turno - 1
        relleno(g, 0, Zone.CASTILLO, 8)
        a = colocar(g, 0, -1, Zone.LINEA_DEFENSA)
        b = colocar(g, 0, -2, Zone.LINEA_APOYO)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([gran.uid])
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas([a.uid, b.uid]))
        self.assertEqual(a.zona, Zone.CASTILLO)
        self.assertEqual(b.zona, Zone.CASTILLO)

    def test_c029_mira_mano_rival(self):
        g = partida(203)
        gran = colocar(g, 0, 29, Zone.MANO)
        g.state.oro_de_prueba(0)
        g.state.oro_de_prueba(0)
        relleno(g, 0, Zone.CASTILLO, 8)
        colocar(g, 1, 0, Zone.MANO)
        colocar(g, 1, 0, Zone.MANO)
        _jugary_resolver(g, gran, elegir=0)
        mirado = [e for e in eventos(g, "mirar_resuelto")
                  if e.datos.get("zona") == "mano"]
        self.assertTrue(mirado)
        self.assertEqual(mirado[-1].datos.get("cantidad"), 2)
        self.assertEqual(mirado[-1].datos.get("destinatarios"), [0])

    def test_c029_pone_oro_de_la_mano_en_oro_pagado(self):
        g = partida(204)
        gran = colocar(g, 0, 29, Zone.MANO)
        oro = _oro(g, 0, Zone.MANO)
        g.state.oro_de_prueba(0)
        g.state.oro_de_prueba(0)
        relleno(g, 0, Zone.CASTILLO, 8)
        _jugary_resolver(g, gran, elegir=0)
        self.assertTrue(g.elecciones, "el Oro opcional debe pedir selección")
        pend = g.elecciones[0]
        self.assertIn(oro.uid, pend.candidatos)
        g.aplicar(Action.elegir_cartas([oro.uid]))
        self.assertEqual(oro.zona, Zone.ORO_PAGADO)

    def test_c029_pone_oro_del_cementerio_en_oro_pagado(self):
        g = partida(205)
        gran = colocar(g, 0, 29, Zone.MANO)
        oro = _oro(g, 0, Zone.CEMENTERIO)
        g.state.oro_de_prueba(0)
        g.state.oro_de_prueba(0)
        relleno(g, 0, Zone.CASTILLO, 8)
        _jugary_resolver(g, gran, elegir=0)
        self.assertTrue(g.elecciones)
        self.assertIn(oro.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas([oro.uid]))
        self.assertEqual(oro.zona, Zone.ORO_PAGADO)

    def test_c029_limite_suma_coste_3(self):
        g = partida(207)
        gran = colocar(g, 0, 29, Zone.MANO)
        g.state.oro_de_prueba(0)
        g.state.oro_de_prueba(0)
        relleno(g, 0, Zone.CASTILLO, 8)
        barato = colocar(g, 0, -1, Zone.LINEA_DEFENSA)
        neutralizar(g, def_de(11))
        caro = colocar(g, 0, 11, Zone.LINEA_APOYO)   # coste 4
        jugar_desde_mano(g, gran)
        self.assertTrue(g.elecciones)
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas([caro.uid, barato.uid]))
        # El limite no se aplica a una eleccion valida (1 + 2 = 3).
        g.aplicar(Action.elegir_cartas([barato.uid, gran.uid]))
        self.assertEqual(barato.zona, Zone.CASTILLO)
        self.assertEqual(gran.zona, Zone.CASTILLO)
        self.assertEqual(caro.zona, Zone.LINEA_APOYO)

    def test_c029_fuerza_igual_oros_pagados(self):
        g = partida(206)
        gran = colocar(g, 0, 29, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(gran), 3)
        _oro(g, 0)
        _oro(g, 0)
        self.assertEqual(g.fuerza_efectiva(gran), 5)
        # Los Oros del rival no cuentan: «TU Oro Pagado».
        _oro(g, 1)
        _oro(g, 1)
        self.assertEqual(g.fuerza_efectiva(gran), 5)


if __name__ == "__main__":
    unittest.main()
