"""Lote 38 de Libertadores: Palacio de la Real Audiencia."""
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


class LoteLibertadores38(unittest.TestCase):
    def test_c2033_etb_baraja_oponentes_suma_3(self):
        g = partida_libertadores(1)
        palacio = colocar_libertadores(g, P0, 2033, Zone.LINEA_APOYO)
        a = colocar_libertadores(g, P1, 2057, Zone.LINEA_DEFENSA)
        b = colocar_libertadores(g, P1, 2022, Zone.LINEA_DEFENSA)
        caro = colocar_libertadores(g, P1, 2047, Zone.LINEA_DEFENSA)
        g.disparar_evento_lote("etb", (palacio,))
        responder_libertadores(g, elegir=[a.uid, b.uid])
        self.assertIs(a.zona, Zone.CASTILLO)
        self.assertIs(b.zona, Zone.CASTILLO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def test_c2033_jugar_aliado_baraja_cementerio_y_roba(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2033, Zone.LINEA_APOYO)
        aliado = colocar_libertadores(g, P0, 2132, Zone.MANO)
        uno = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P0, 2057, Zone.CEMENTERIO)
        ajeno = colocar_libertadores(g, P1, 2057, Zone.CEMENTERIO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, aliado)
        # «de un Cementerio»: se elige uno y las dos cartas salen de él.
        responder_libertadores(g, opcion="cementerio_propio",
                               elegir=[uno.uid, otro.uid, ajeno.uid])
        self.assertIsNot(uno.zona, Zone.CEMENTERIO)
        self.assertIsNot(otro.zona, Zone.CEMENTERIO)
        self.assertIs(ajeno.zona, Zone.CEMENTERIO)
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 1])

    def test_c2033_no_desterrada_del_cementerio(self):
        e = entrada_de_libertadores(2033)
        r = e["restricciones"][0]
        self.assertEqual(r["prohibe"], "ser_desterrado")
        self.assertEqual(r["zona"], "cementerio")

    def test_c2033_tres_disparos_por_turno(self):
        e = entrada_de_libertadores(2033)
        paso = next(p for p in e["programa"] if p["evento"] == "jugada")
        self.assertEqual(paso["veces_por_turno"], 3)


if __name__ == "__main__":
    unittest.main()
