"""F4 lote H: #223 Hem Hem Real.

Un test por cláusula:

* una vez por turno, un Aliado no hace daño de combate este turno (ya cubierta
  en ``test_cartas_oleada3_dano.py``);
* «Puedes subir este Oro a tu mano para Robar dos cartas y hacer que un Aliado
  gane 2 de Fuerza por el turno».

El coste es un AUTOCOSTE de Subir la propia fuente (D.AUTOCOSTE): el Oro deja
la Reserva y va a la mano de su dueño; no se cobra Oro. El objetivo del +2 se
declara en el Paso A y puede ser de cualquier controlador (el texto no dice
«tuyo»). Interpretación de IA (EDE), no ruling oficial: AMB-160.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    PlantillaCartas, Zone, colocar, partida, relleno,
)
from test_cartas_oleada3_fuerza import activaciones, responder  # noqa: E402

P0, P1 = 0, 1
HEM = 223
ALIADO = 158       # coste 1
ALIADO2 = 162      # Antipas, coste 2


def montar(seed, *, con_aliado=True, aliado=ALIADO, jugador_aliado=P0):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 6, permitir_conectadas=True)
    hem = colocar(g, P0, HEM, Zone.RESERVA_ORO)
    objetivo = (colocar(g, jugador_aliado, aliado, Zone.LINEA_DEFENSA)
                if con_aliado else None)
    return g, hem, objetivo


def subir_para_robar(g, hem, objetivo):
    acc = [a for a in activaciones(g, hem) if a.objetivo == 1]
    assert acc, [(a.objetivo, a.uids) for a in activaciones(g, hem)]
    g.aplicar(acc[0])
    responder(g, elegir=(objetivo.uid,))


class HemHemReal223(PlantillaCartas):
    def test_c223_entrada_del_catalogo(self):
        e = self.assert_entrada(HEM, completo_carta=True)
        activada = e["activadas"][1]
        self.assertEqual(activada["coste"],
                         {"tipo": "accion", "accion": "subir", "fuente": True})
        programa = activada["programa"]
        self.assertEqual(programa[0]["v"], "robar")
        self.assertEqual(programa[0]["params"]["n"], 2)
        self.assertEqual(programa[1]["v"], "modificar_fuerza")
        self.assertEqual(programa[1]["params"]["n"], 2)
        self.assertEqual(programa[1]["params"]["duracion"], "turno")

    def test_c223_subir_el_oro_lo_deja_en_la_mano_y_roba_dos(self):
        g, hem, aliado = montar(5201)
        castillo = len(g.state.jugadores[P0].castillo)
        subir_para_robar(g, hem, aliado)
        self.assertIs(hem.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)),
                         castillo - 2)
        self.assertIn(hem.uid, [c.uid for c in g.state.jugadores[P0].mano])

    def test_c223_no_paga_oro_por_el_autocoste(self):
        g, hem, aliado = montar(5202)
        pagados = len(g.state.jugadores[P0].zona(Zone.ORO_PAGADO))
        subir_para_robar(g, hem, aliado)
        self.assertIs(hem.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.ORO_PAGADO)),
                         pagados)
        self.assertEqual([e for e in g.state.log.events
                          if e.tipo == "coste_pagado"], [])

    def test_c223_el_aliado_gana_2_de_fuerza_por_el_turno(self):
        g, hem, aliado = montar(5203)
        base = g.fuerza_efectiva(aliado)
        subir_para_robar(g, hem, aliado)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)
        # «Por el turno»: caduca al acabar el turno (DAR 7.5).
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(aliado), base)

    def test_c223_el_objetivo_puede_ser_un_aliado_rival(self):
        g, hem, aliado = montar(5204, jugador_aliado=P1)
        base = g.fuerza_efectiva(aliado)
        subir_para_robar(g, hem, aliado)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)

    def test_c223_sin_aliado_en_juego_no_se_ofrece(self):
        g, hem, _ = montar(5205, con_aliado=False)
        self.assertEqual([a for a in activaciones(g, hem) if a.objetivo == 1],
                         [])

    def test_c223_una_vez_por_turno_y_copia_nueva(self):
        g, hem, aliado = montar(5207)
        subir_para_robar(g, hem, aliado)
        self.assertEqual(activaciones(g, hem), [])
        # DAR 8 «Copia»: al cambiar de zona es una copia nueva y puede volver a
        # usar la habilidad, pero debe volver a estar en juego.
        hem2 = colocar(g, P0, HEM, Zone.RESERVA_ORO)
        self.assertTrue([a for a in activaciones(g, hem2) if a.objetivo == 1])


if __name__ == "__main__":
    unittest.main()
