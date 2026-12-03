"""Lote 77 de Libertadores: Mocha Dick (dos impresiones)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activar_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores77(unittest.TestCase):
    # ------------------------------------------------------------ 2001
    def test_c2001_dos_aliados_del_cementerio_sin_habilidad(self):
        g = partida_libertadores(1)
        mocha = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        uno = colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P0, 2048, Zone.CEMENTERIO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.habilidad(mocha.uid, 0))
        if g.elecciones:
            responder_libertadores(g, elegir=[uno.uid, otro.uid])
        self.assertTrue(uno.zona.en_juego)
        self.assertTrue(otro.zona.en_juego)
        self.assertTrue(C.silenciada(g, uno))
        self.assertTrue(C.silenciada(g, otro))

    def test_c2001_destruye_aliado_y_bota_su_fuerza(self):
        g = partida_libertadores(1)
        aliado = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        mocha = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        for _ in range(6):
            colocar_libertadores(g, P1, 2018, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.habilidad(mocha.uid, 1))
        g.aplicar(Action.elegir_cartas((aliado.uid,)))
        g.aplicar(Action.elegir_opcion("rival"))
        self.assertIs(aliado.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 3)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 3)

    def test_c2001_descarta_aliado_y_bota_su_fuerza(self):
        g = partida_libertadores(1)
        mocha = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        descartado = colocar_libertadores(g, P0, 2048, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.habilidad(mocha.uid, 2))
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((descartado.uid,)))
        g.aplicar(Action.elegir_opcion("propio"))
        self.assertIs(descartado.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 3)

    def test_c2001_configuracion(self):
        e = entrada_de_libertadores(2001)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(len(e["activadas"]), 2)
        puesta = e["activadas"][0]["programa"][0]["params"]
        self.assertEqual(puesta["n"], 2)
        self.assertTrue(puesta["conversion"]["sin_habilidad"])

    # ------------------------------------------------------------ 2167
    def test_c2167_dos_aliados_del_cementerio(self):
        g = partida_libertadores(1)
        mocha = colocar_libertadores(g, P0, 2167, Zone.LINEA_DEFENSA)
        uno = colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P0, 2048, Zone.CEMENTERIO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.habilidad(mocha.uid, 0))
        if g.elecciones:
            responder_libertadores(g, elegir=[uno.uid, otro.uid])
        self.assertTrue(uno.zona.en_juego)
        self.assertTrue(otro.zona.en_juego)
        self.assertTrue(C.silenciada(g, uno))

    def test_c2167_destruye_y_bota(self):
        g = partida_libertadores(1)
        aliado = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        mocha = colocar_libertadores(g, P0, 2167, Zone.LINEA_DEFENSA)
        for _ in range(6):
            colocar_libertadores(g, P1, 2018, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.habilidad(mocha.uid, 1))
        g.aplicar(Action.elegir_cartas((aliado.uid,)))
        g.aplicar(Action.elegir_opcion("rival"))
        self.assertIs(aliado.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 3)

    def test_c2167_replica_la_misma_entrada(self):
        self.assertEqual(entrada_de_libertadores(2167)["activadas"],
                         entrada_de_libertadores(2001)["activadas"])


if __name__ == "__main__":
    unittest.main()
