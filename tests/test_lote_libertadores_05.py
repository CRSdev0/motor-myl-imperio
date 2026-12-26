"""Lote 5 de Libertadores: disparadores de mesa, costes desde la Mano y
Talismanes de modificación.

Cartas: 2037 Rey del Camino, 2048 Ramón Freire, 2073 Oriflama y 2086 Princesa
Tamaya.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, TP, Zone, cards  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, activar_libertadores, colocar_libertadores,
    entrada_de_libertadores, jugar_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores05(unittest.TestCase):
    # ------------------------------------------------------------ 2037
    def test_c2037_etb_destruye_coste_1_y_baraja_por_destruida(self):
        g = partida_libertadores(1)
        rey = colocar_libertadores(g, P0, 2037, Zone.MANO)
        barata = colocar_libertadores(g, P1, 2025, Zone.LINEA_DEFENSA)
        cara = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, rey)
        responder_libertadores(g, opcion="2", elegir=[barata.uid])
        self.assertIs(barata.zona, Zone.CASTILLO)
        self.assertIs(cara.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 1)

    def test_c2037_ataque_repite_el_barrido(self):
        e = entrada_de_libertadores(2037)
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["etb", "ataque"])

    def test_c2037_activa_roba_una(self):
        g = partida_libertadores(1)
        rey = colocar_libertadores(g, P0, 2037, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        activar_libertadores(g, rey)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    # ------------------------------------------------------------ 2048
    def test_c2048_etb_roba_dos(self):
        g = partida_libertadores(1)
        ramon = colocar_libertadores(g, P0, 2048, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, ramon)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2048_se_destierra_desde_la_mano_para_oro_de_armas(self):
        g = partida_libertadores(1)
        ramon = colocar_libertadores(g, P0, 2048, Zone.MANO)
        colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        self.assertTrue(activaciones_libertadores(g, ramon))
        activar_libertadores(g, ramon)
        self.assertIs(ramon.zona, Zone.DESTIERRO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    # ------------------------------------------------------------ 2073
    def test_c2073_aliados_armados_ganan_furia_fuerza_y_no_salen(self):
        g = partida_libertadores(1)
        oriflama = colocar_libertadores(g, P0, 2073, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2066, Zone.LINEA_DEFENSA)
        w1 = colocar_libertadores(g, P0, 2012, Zone.LINEA_APOYO)
        w2 = colocar_libertadores(g, P0, 2159, Zone.LINEA_APOYO)
        aliado.armas = [w1.uid, w2.uid]
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, oriflama)
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertEqual(g.fuerza_efectiva(aliado), 2 + 1 + 2)
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_FURIA)
        self.assertTrue(cards.estado_temporal(aliado, "no_sale"))

    # ------------------------------------------------------------ 2086
    def test_c2086_etb_busca_aliado_en_castillo_o_cementerio(self):
        g = partida_libertadores(1)
        tamaya = colocar_libertadores(g, P0, 2086, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, tamaya)
        responder_libertadores(g, opcion="cementerio_propio")
        self.assertIs(aliado.zona, Zone.MANO)
        e = entrada_de_libertadores(2086)
        cond = e["programa"][0]["pasos"][3]["condicion"]
        # El nombre impreso Dinosaurio (no raza) identifica la familia.
        # Controles multi-edicion de Dinosaurio real se ejecutan en Tamaya-Fuerte.
        self.assertEqual(cond["filtro"], "nombre_dinosaurio")


if __name__ == "__main__":
    unittest.main()
