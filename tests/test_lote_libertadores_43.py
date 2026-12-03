"""Lote 43 de Libertadores: Tesoro de la Marquesa."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores43(unittest.TestCase):
    def test_c2081_destruye_oro_y_busca_oro_a_reserva(self):
        g = partida_libertadores(1)
        tesoro = colocar_libertadores(g, P0, 2081, Zone.RESERVA_ORO)
        sacrificio = colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        buscado = colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        accion = next(a for a in activaciones_libertadores(g, tesoro)
                      if a.uids == (sacrificio.uid,))
        g.aplicar(accion)
        g.aplicar(Action.elegir_cartas((buscado.uid,)))
        g.despachar_cementerio_pendientes()
        responder_libertadores(g, aceptar=False)
        self.assertIs(sacrificio.zona, Zone.CEMENTERIO)
        self.assertIs(buscado.zona, Zone.RESERVA_ORO)

    def test_c2081_carta_a_cementerio_se_destierra(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2081, Zone.RESERVA_ORO)
        victima = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        g.destruir_varias([victima], razon="destruida")
        g.despachar_cementerio_pendientes()
        responder_libertadores(g, aceptar=True)
        self.assertIs(victima.zona, Zone.DESTIERRO)

    def test_c2081_configuracion(self):
        e = entrada_de_libertadores(2081)
        self.assertEqual(e["activadas"][0]["limite"], "en_tu_turno")
        self.assertEqual(e["programa"][0]["evento"], "carta_a_cementerio")


if __name__ == "__main__":
    unittest.main()
