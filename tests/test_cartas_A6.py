"""F4 lote A6 (Mostrar): #279 Activar Tenshi Z.

Un test por clausula conectada (``test_cNNN_*``, ver ``plantilla_cartas.py``).
Clausula conectada: «Muestra cartas del tope de tu Castillo hasta mostrar un
Oro y un Arma o Tótem; pon el Oro en tu Oro Pagado, la otra carta en tu mano y
Baraja el resto» (resolucion de Talisman). La clausula «Puedes Desterrarlo de tu
Cementerio para que una carta pierda su habilidad» NO esta conectada (ver
``Documentacion/jugabilidad/F4_lotes_A5_A14.md``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    CardType, PlantillaCartas, Zone, colocar, entrada_de, jugar_desde_mano,
    partida, relleno,
)


class ActivarTenshiZ279(PlantillaCartas):
    def test_c279_entrada_del_catalogo(self):
        self.assert_entrada(279, completo_carta=True)
        e = entrada_de(279)
        paso = e["resolucion_talisman"]["programa"][0]
        self.assertEqual(paso["v"], "mostrar")
        self.assertEqual(paso["params"]["requisitos"][0],
                         {"filtro": "oro", "destino": "oro_pagado"})

    def test_c279_oro_a_oro_pagado_y_arma_a_mano(self):
        g = partida(2791)
        g.primer_turno = False
        oro = relleno(g, 0, Zone.CASTILLO, 1, CardType.ORO)[0]
        arma = relleno(g, 0, Zone.CASTILLO, 1, CardType.ARMA)[0]
        resto = relleno(g, 0, Zone.CASTILLO, 2)
        t = colocar(g, 0, 279, Zone.MANO)
        jugar_desde_mano(g, t)
        p = g.state.jugadores[0]
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertEqual(len(p.mano), 1)
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in resto))
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_c279_tambien_acepta_totem_como_segunda_carta(self):
        g = partida(2792)
        g.primer_turno = False
        oro = relleno(g, 0, Zone.CASTILLO, 1, CardType.ORO)[0]
        totem = relleno(g, 0, Zone.CASTILLO, 1, CardType.TOTEM)[0]
        t = colocar(g, 0, 279, Zone.MANO)
        jugar_desde_mano(g, t)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertIs(totem.zona, Zone.MANO)


if __name__ == "__main__":
    unittest.main()
