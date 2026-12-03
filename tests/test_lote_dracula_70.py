"""Lote 70 de la edicion Dracula: #1218 VAMPIRO ETERNO.

Clausulas:
1. Unica y Exhumar impresas; solo se juega pagando su coste impreso.
2. No puede ser Anulado.
3. El oponente Bota la mitad de su Castillo, redondeado hacia arriba.
4. Si Bota menos de diez cartas, genera un Oro por el turno.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, jugar_dracula,
    partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine.keywords import KW_EXHUMAR  # noqa: E402

P0, P1 = 0, 1
VAMPIRO = 1218


class VampiroEterno1218(PlantillaDracula):
    def test_c1218_entrada_del_catalogo(self):
        e = self.assert_entrada(VAMPIRO, completo_carta=True)
        self.assertTrue(e["solo_coste_impreso"])
        self.assertEqual(e["inmunidades"], ["anular"])
        programa = e["resolucion_talisman"]["programa"]
        self.assertEqual(programa[0]["op"], "registro_pasos")
        botar = programa[1]["params"]
        self.assertEqual(botar["a"], "rival")
        self.assertEqual(botar["n"]["zona"], "castillo")
        self.assertEqual(botar["n"]["a"], "rival")
        self.assertEqual(botar["n"]["dividir"], 2)
        self.assertEqual(botar["n"]["redondeo"], "arriba")
        cond = programa[3]["condicion"]
        self.assertEqual(cond["medida"], "cartas")
        self.assertEqual(cond["cmp"], "<")
        self.assertEqual(cond["n"], 10)
        self.assertEqual(cond["sin_movimientos"], 0)

    def test_c1218_exhumar_impreso(self):
        self.assertTrue(
            def_de_dracula(VAMPIRO).texto_flags & KW_EXHUMAR)

    def test_c1218_bota_la_mitad_redondeada_hacia_arriba(self):
        g = partida_dracula(1218001)
        vampiro = colocar_dracula(g, P0, VAMPIRO, Zone.MANO)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        jugar_dracula(g, vampiro)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 5)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c1218_diez_o_mas_no_genera_oro(self):
        g = partida_dracula(1218002)
        vampiro = colocar_dracula(g, P0, VAMPIRO, Zone.MANO)
        relleno_dracula(g, P1, Zone.CASTILLO, 20)
        jugar_dracula(g, vampiro)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 10)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    def test_c1218_menos_de_diez_genera_un_oro(self):
        for castillo, seed in ((7, 1218003), (0, 1218004)):
            g = partida_dracula(seed)
            vampiro = colocar_dracula(g, P0, VAMPIRO, Zone.MANO)
            if castillo:
                relleno_dracula(g, P1, Zone.CASTILLO, castillo)
            jugar_dracula(g, vampiro)
            responder_dracula(g)
            self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c1218_solo_se_juega_pagando_coste_impreso(self):
        g = partida_dracula(1218005)
        vampiro = colocar_dracula(g, P0, VAMPIRO, Zone.MANO)
        self.assertFalse(g.puede_jugar_por_efecto(
            P0, vampiro, sin_pagar_coste_impreso=True)[0])
        for _ in range(4):
            g.state.oro_de_prueba(P0)
            g.state.oro_de_prueba(P1)
        vampiro2 = colocar_dracula(g, P1, VAMPIRO, Zone.CEMENTERIO)
        self.assertTrue(g.puede_jugar_por_efecto(
            P1, vampiro2, sin_pagar_coste_impreso=False)[0])


if __name__ == "__main__":
    unittest.main()
