"""Lote 35 de Libertadores: Chinivilu."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    eventos_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores35(unittest.TestCase):
    def test_c2095_paga_oro_y_roba_dos(self):
        g = partida_libertadores(1)
        chinivilu = colocar_libertadores(g, P0, 2095, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, chinivilu)[0])
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 2])

    def test_c2095_destruye_oro_y_roba_dos(self):
        g = partida_libertadores(1)
        chinivilu = colocar_libertadores(g, P0, 2095, Zone.LINEA_DEFENSA)
        oro = colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, chinivilu)[1])
        responder_libertadores(g, elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.CEMENTERIO)

    def test_c2095_salida_busca_copia_y_la_juega_gratis(self):
        g = partida_libertadores(1)
        chinivilu = colocar_libertadores(g, P0, 2095, Zone.LINEA_DEFENSA)
        copia = colocar_libertadores(g, P0, 2095, Zone.CASTILLO)
        g.destruir_varias([chinivilu], razon="destruida")
        responder_libertadores(g, elegir=[copia.uid])
        self.assertIs(copia.zona, Zone.LINEA_DEFENSA)

    def test_c2095_limite_tres_usos(self):
        e = entrada_de_libertadores(2095)
        self.assertEqual(e["activadas"][0]["veces_por_turno"], 3)
        self.assertEqual(
            [op["id"] for op in e["activadas"][0]["opciones"]],
            ["pagar", "destruir"])


if __name__ == "__main__":
    unittest.main()
