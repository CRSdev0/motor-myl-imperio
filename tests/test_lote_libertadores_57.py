"""Lote 57 de Libertadores: Pablo Pincheira."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    jugar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores57(unittest.TestCase):
    def test_c2142_etb_roba_una(self):
        g = partida_libertadores(1)
        pablo = colocar_libertadores(g, P0, 2142, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, pablo)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2142_desterrarlo_para_jugar_pincheira(self):
        g = partida_libertadores(1)
        pablo = colocar_libertadores(g, P0, 2142, Zone.MANO)
        copia = colocar_libertadores(g, P0, 2142, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        accion = next(a for a in activaciones_libertadores(g, pablo)
                      if a.objetivo == 0)
        g.aplicar(accion)
        responder_libertadores(g, elegir=[copia.uid])
        self.assertIs(pablo.zona, Zone.DESTIERRO)
        self.assertIs(copia.zona, Zone.LINEA_DEFENSA)

    def test_c2142_desterrarlo_para_jugar_no_pincheira(self):
        g = partida_libertadores(1)
        pablo = colocar_libertadores(g, P0, 2142, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2018, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        accion = next(a for a in activaciones_libertadores(g, pablo)
                      if a.objetivo == 1)
        g.aplicar(accion)
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(pablo.zona, Zone.DESTIERRO)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c2142_configuracion(self):
        e = entrada_de_libertadores(2142)
        self.assertEqual(e["programa"][0]["v"], "robar")
        opciones = e["activadas"][0]["opciones"]
        self.assertEqual([o["id"] for o in opciones], ["pincheira", "otro"])
        pincheira = opciones[0]["programa"][0]["params"]
        self.assertTrue(pincheira["no_anulable"])
        self.assertTrue(pincheira["no_cancelable"])


if __name__ == "__main__":
    unittest.main()
