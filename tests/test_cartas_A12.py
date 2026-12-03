"""F4 lote A12 (Buscar y jugar): #095 Orden Restaurado y #081 Ezequiel.

Un test por clausula conectada (``test_cNNN_*``, ver ``plantilla_cartas.py``).
Clausulas conectadas:

* #095 Orden Restaurado: RETIRADA del catalogo de F4 (rompe el invariante R19
  de tests/test_robustez_f1.py con sin_pagar_coste_impreso). Ver
  Documentacion/jugabilidad/F4_lotes_A5_A14.md.
* #081 Ezequiel (activada, una vez por turno): «busca un Aliado en tu Castillo,
  juégalo pagando su coste y tu oponente Descarta una carta de su mano». Los
  modificadores de Fuerza ya estaban conectados en oleada 1 (ver
  ``datos/programas/oleada1_continuas.json``); esta activada se anade desde
  ``datos/programas/A12_buscar_jugar.json`` con ``extensiones``.

Ver ``Documentacion/jugabilidad/F4_lotes_A5_A14.md``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, PlantillaCartas, Zone, colocar, elegir_fixture, entrada_de,
    jugar_desde_mano, partida, relleno,
)


def numero_sin_programa(g, tipo, *, coste_min=0, coste_max=99):
    d = elegir_fixture(
        g, [d for d in DB.by_type(tipo)
            if coste_min <= (d.coste_oro or 0) <= coste_max],
        motivo="carta de fixture para ese coste")
    return d.numero


def pagar(g, jugador, cantidad):
    for _ in range(cantidad):
        g.state.oro_de_prueba(jugador)


class Ezequiel081(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        g.primer_turno = False
        eze = colocar(g, 0, 81, Zone.LINEA_DEFENSA)
        return g, eze

    def _activar(self, g, eze):
        return g.aplicar(Action.habilidad(eze.uid))

    def test_c081_entrada_del_catalogo(self):
        e = self.assert_entrada(81, completo_carta=True)
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["condiciones"],
                         [{"tipo": "carta_en_zona", "de": "aliado",
                           "zona": "castillo", "jugador": "propio", "n": 1}])
        pasos = act["programa"]
        self.assertEqual(pasos[0]["op"], "registro_pasos")
        self.assertEqual(pasos[1]["v"], "buscar")
        self.assertEqual(pasos[1]["params"]["destino"], "jugar")
        self.assertEqual(pasos[3]["op"], "si")
        self.assertEqual(pasos[3]["entonces"][0]["v"], "descartar")
        self.assertEqual(pasos[3]["entonces"][0]["params"]["a"], "rival")

    def test_c081_busca_aliado_lo_juega_pagando_y_rival_descarta(self):
        g, eze = self._montar(811)
        aliado = colocar(g, 0, numero_sin_programa(g, CardType.ALIADO, coste_min=2,
                                                   coste_max=2), Zone.CASTILLO)
        relleno(g, 0, Zone.CASTILLO, 1)
        rival_mano = relleno(g, 1, Zone.MANO, 2)
        pagar(g, 0, 2)
        self._activar(g, eze)
        if g.elecciones_para(0):
            g.aplicar(Action.elegir_cartas([aliado.uid]))
        if g.elecciones_para(1):
            g.aplicar(Action.elegir_cartas([rival_mano[0].uid]))
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[1].mano), 1)
        self.assertEqual(sum(1 for c in rival_mano if c.zona is Zone.CEMENTERIO), 1)
        # «jugarlo pagando su coste»: se pagaron los 2 Oros impresos del Aliado.
        self.assertEqual(len(g.state.jugadores[0].zona(Zone.ORO_PAGADO)), 2)

    def test_c081_sin_aliado_en_el_castillo_no_se_ofrece(self):
        g, eze = self._montar(813)
        colocar(g, 0, 24, Zone.CASTILLO)     # Talisman, no Aliado
        pagar(g, 0, 2)
        self.assertNotIn(Action.habilidad(eze.uid), g.acciones_legales(0))

    def test_c081_si_no_puede_pagar_el_aliado_no_hay_descarte(self):
        g, eze = self._montar(814)
        aliado = colocar(g, 0, numero_sin_programa(g, CardType.ALIADO, coste_min=2,
                                                   coste_max=2), Zone.CASTILLO)
        relleno(g, 0, Zone.CASTILLO, 2)
        rival_mano = relleno(g, 1, Zone.MANO, 2)
        self._activar(g, eze)
        if g.elecciones_para(0):
            g.aplicar(Action.elegir_cartas([aliado.uid]))
        # Sin Oro no se juega el Aliado y el efecto no alcanza el Descarte.
        self.assertIs(aliado.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[1].mano), 2)
        self.assertTrue(all(c.zona is Zone.MANO for c in rival_mano))

    def test_c081_una_vez_por_turno(self):
        g, eze = self._montar(812)
        relleno(g, 0, Zone.CASTILLO, 2)
        pagar(g, 0, 4)
        self._activar(g, eze)
        self.assertNotIn(Action.habilidad(eze.uid), g.acciones_legales(0))


if __name__ == "__main__":
    unittest.main()

