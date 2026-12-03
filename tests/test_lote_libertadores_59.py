"""Lote 59 de Libertadores: Toma del Morro."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, jugar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores59(unittest.TestCase):
    def _preparar(self):
        g = partida_libertadores(1)
        toma = colocar_libertadores(g, P0, 2190, Zone.MANO)
        rival = colocar_libertadores(g, P1, 2057, Zone.LINEA_DEFENSA)
        buscada = colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        colocar_libertadores(g, P0, 2101, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        return g, toma, rival, buscada

    def test_c2190_destierra_rival_y_juega_carta_de_igual_o_menor_coste(self):
        g, toma, rival, buscada = self._preparar()
        jugar_libertadores(g, toma)
        responder_libertadores(g, opcion="jugar",
                               elegir=[rival.uid, buscada.uid])
        self.assertIs(rival.zona, Zone.DESTIERRO)
        self.assertIs(buscada.zona, Zone.LINEA_DEFENSA)

    def test_c2190_destierra_rival_y_pone_carta_en_la_mano(self):
        g, toma, rival, buscada = self._preparar()
        jugar_libertadores(g, toma)
        responder_libertadores(g, opcion="mano",
                               elegir=[rival.uid, buscada.uid])
        self.assertIs(rival.zona, Zone.DESTIERRO)
        self.assertIs(buscada.zona, Zone.MANO)

    def test_c2190_configuracion(self):
        e = entrada_de_libertadores(2190)
        res = e["resolucion_talisman"]
        self.assertEqual(res["inmunidades"], ["anular"])
        self.assertEqual(len(res["modos_declaracion"]), 2)
        params = res["modos_declaracion"][0]["programa"][3]["params"]
        self.assertEqual(params["coste_no_mayor_que"]["clave"],
                         "toma_morro_jugar")
        self.assertEqual(params["reduccion_coste"],
                         {"cantidad": 1, "minimo": 0})


if __name__ == "__main__":
    unittest.main()
