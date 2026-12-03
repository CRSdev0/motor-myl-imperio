"""Lote 107 de Libertadores: Caicai Vilu (2020)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    jugar_libertadores, partida_libertadores, relleno_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


def _partida_caicai():
    g = partida_libertadores(1)
    relleno_libertadores(g, P0, Zone.CASTILLO, 8)
    relleno_libertadores(g, P1, Zone.CASTILLO, 4)
    caicai = colocar_libertadores(g, P0, 2020, Zone.LINEA_DEFENSA)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, caicai


class LoteLibertadores107(unittest.TestCase):
    def test_c2020_no_controla_mas_copias(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2020, Zone.LINEA_DEFENSA)
        segunda = colocar_libertadores(g, P0, 2020, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        with self.assertRaises(Exception):
            g.aplicar(Action.jugar(segunda.uid))
        self.assertIs(segunda.zona, Zone.MANO)

    def test_c2020_peaje_de_talismanes(self):
        g, _caicai = _partida_caicai()
        talisman = colocar_libertadores(g, P0, 2114, Zone.MANO)
        with self.assertRaises(Exception):
            g.aplicar(Action.jugar(talisman.uid))
        self.assertIs(talisman.zona, Zone.MANO)
        # Con una carta en la Mano, el peaje la baraja y el Talisman se juega.
        carta = colocar_libertadores(g, P0, 2001, Zone.MANO)
        g.aplicar(Action.jugar(talisman.uid))
        responder_libertadores(g)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertIn(carta, list(g.state.jugadores[P0].castillo))
        self.assertTrue(any(e.tipo == "peaje_jugar_mismo_tipo"
                            for e in g.state.log.events))

    def test_c2020_juega_desde_cementerio_botando_cuatro_y_oro(self):
        g = partida_libertadores(1)
        relleno_libertadores(g, P0, Zone.CASTILLO, 8)
        relleno_libertadores(g, P1, Zone.CASTILLO, 4)
        caicai = colocar_libertadores(g, P0, 2020, Zone.CEMENTERIO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P0)
        castillo_antes = len(g.state.jugadores[P0].castillo)
        acc = activaciones_libertadores(g, caicai)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g)
        self.assertIs(caicai.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)
        self.assertEqual(len(g.state.jugadores[P0].castillo),
                         castillo_antes - 4)

    def test_c2020_no_activa_sin_recursos_suficientes(self):
        g, _caicai = _partida_caicai()
        caicai = colocar_libertadores(g, P0, 2020, Zone.CEMENTERIO)
        g.state.jugadores[P0].castillo.clear()
        relleno_libertadores(g, P0, Zone.CASTILLO, 3)
        g.state.oro_de_prueba(P0)
        self.assertFalse(activaciones_libertadores(g, caicai))

    def test_c2020_destruido_sube_a_la_mano(self):
        g, caicai = _partida_caicai()
        self.assertTrue(g.destruir(caicai))
        self.assertIs(caicai.zona, Zone.MANO)

    def test_c2020_configuracion(self):
        e = entrada_de_libertadores(2020)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["limites"][0]["tipo"], "controlar_copias")
        self.assertEqual(e["restricciones"][0]["prohibe"],
                         "jugar_mismo_tipo")
        self.assertEqual(e["restricciones"][0]["filtro"],
                         {"tipo": "talisman"})
        self.assertEqual(e["activadas"][0]["zona"], "cementerio")


if __name__ == "__main__":
    unittest.main()
