"""Borrador (NO aplicado) de la suite de #196 Manipular Destino.

Se copia a tests/test_manipular_destino.py cuando termine el L4 del lote 1.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, def_de, partida, relleno,
)

P0, P1 = 0, 1
MANIPULAR = 196
COSTE2 = 33          # Enoc: Aliado de coste 3 (>=2)
BARATO = 158         # Aliado de coste 1 (<=2)
ALIADO = 32


def montar(seed=9100):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


class ManipularDestino196(PlantillaCartas):
    def test_c196_entrada_del_catalogo(self):
        e = self.assert_entrada(MANIPULAR, completo_carta=True)
        self.assertEqual(e["limites"], [{"tipo": "jugar_por_turno", "n": 1}])
        cp = e["coste_propio"][0]
        self.assertEqual(cp["efecto"], "reducir")
        self.assertEqual(cp["minimo"], 1)
        self.assertEqual(cp["por_cada"]["filtro"], "coste_2_o_mas")
        programa = e["resolucion_talisman"]["programa"]
        self.assertEqual([p["v"] for p in programa],
                         ["barajar", "robar", "recargo_afectar"])
        ranuras = e["resolucion_talisman"]["objetivos_declaracion"]
        self.assertEqual([r["clave"] for r in ranuras], ["carta"])
        self.assertEqual(programa[2]["params"]["duracion"], "proximo_turno")

    def test_c196_reduce_un_oro_por_cada_carta_de_coste_2_o_mas(self):
        g = montar(9101)
        t = colocar(g, P0, MANIPULAR, Zone.MANO)
        self.assertEqual(g.coste_efectivo(t), 3)
        colocar(g, P0, COSTE2, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(t), 2)
        colocar(g, P0, COSTE2, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(t), 1)
        colocar(g, P0, COSTE2, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(t), 1)

    def test_c196_no_cuenta_las_cartas_baratas(self):
        g = montar(9102)
        t = colocar(g, P0, MANIPULAR, Zone.MANO)
        colocar(g, P0, BARATO, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(t), 3)

    def test_c196_baraja_hasta_una_carta_de_coste_2_o_menos_y_roba_dos(self):
        g = montar(9103)
        t = colocar(g, P0, MANIPULAR, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        barata = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        cara = colocar(g, P1, COSTE2, Zone.LINEA_DEFENSA)
        mano = len(g.state.jugadores[P0].mano)
        # El objetivo se declara en el Paso A (auditoria 4b7af04).
        g.aplicar(Action.jugar(t.uid, barata.uid))
        self.assertFalse(g.elecciones)
        self.assertIs(barata.zona, Zone.CASTILLO)
        # -1 por jugar el Talisman, +2 por Robar dos.
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c196_el_recargo_se_cobra_al_oponente(self):
        g = montar(9104)
        t = colocar(g, P0, MANIPULAR, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        aliado = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(t.uid, aliado.uid))
        # El recargo se publica al resolver; la carta barajada ya no esta en
        # juego, asi que se consulta el registro del estado.
        self.assertEqual(len(g.state.recargos_afectar), 1)
        self.assertEqual(g.state.recargos_afectar[0]["n"], 1)
        self.assertEqual(g.state.recargos_afectar[0]["jugador"], P0)

    def test_c196_solo_una_por_turno(self):
        g = montar(9105)
        t = colocar(g, P0, MANIPULAR, Zone.MANO)
        otro = colocar(g, P0, MANIPULAR, Zone.MANO)
        for _ in range(6):
            g.state.oro_de_prueba(P0)
        objetivo = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(t.uid, objetivo.uid))
        ofrecidas = [a.uid for a in g.acciones_legales(P0)
                     if a.tipo.name == "JUGAR_CARTA"]
        self.assertNotIn(otro.uid, ofrecidas)


if __name__ == "__main__":
    unittest.main()
