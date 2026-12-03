"""Lote 31 de Libertadores: Legión Paladín."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, eventos_libertadores,
    jugar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores31(unittest.TestCase):
    def test_c2255_etb_roba_oro_y_sube_carta(self):
        g = partida_libertadores(1)
        legion = colocar_libertadores(g, P0, 2255, Zone.MANO)
        subida = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, legion)
        responder_libertadores(g, elegir=[subida.uid])
        self.assertIs(subida.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 1])

    def test_c2255_oro_restringido_a_aliados_o_armas_caros(self):
        e = entrada_de_libertadores(2255)
        restriccion = e["programa"][0]["pasos"][1]["params"]["restriccion"]
        self.assertEqual(sorted(restriccion["tipos"]),
                         ["Aliados", "Armas"])
        self.assertEqual(restriccion["coste_impreso_min"], 2)

    def test_c2255_prevencion_configurada(self):
        e = entrada_de_libertadores(2255)
        act = e["activadas"][0]
        self.assertEqual(act["respuesta"]["categoria"], "prevenir")
        self.assertEqual(act["respuesta"]["evento"], "salir_del_juego")
        self.assertEqual(act["objetivos_declaracion"][0]["clase"],
                         "accion_prevenible")
        self.assertEqual(act["programa"][0]["v"], "prevenir")

    def test_c2255_entrada_del_catalogo(self):
        e = entrada_de_libertadores(2255)
        self.assertEqual(e["programa"][0]["evento"], "etb")


if __name__ == "__main__":
    unittest.main()
