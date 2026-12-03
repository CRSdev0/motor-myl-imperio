"""Lote 46 de Libertadores: Illapa y Piedra de la Iglesia."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import estado_temporal  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    jugar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores46(unittest.TestCase):
    # ------------------------------------------------------------ 2096
    def test_c2096_etb_dos_aliados_suma_2_sin_habilidad_ni_combate(self):
        g = partida_libertadores(1)
        illapa = colocar_libertadores(g, P0, 2096, Zone.MANO)
        uno = colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        dos = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        caro = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        jugar_libertadores(g, illapa)
        responder_libertadores(g, elegir=[uno.uid, dos.uid])
        for aliado in (uno, dos):
            self.assertTrue(C.silenciada(g, aliado))
            self.assertTrue(estado_temporal(aliado, "no_ataque"))
            self.assertTrue(estado_temporal(aliado, "no_bloquea"))
        self.assertFalse(C.silenciada(g, caro))
        self.assertFalse(estado_temporal(caro, "no_ataque"))

    def test_c2096_barajarse_genera_oro_restringido(self):
        g = partida_libertadores(1)
        illapa = colocar_libertadores(g, P0, 2096, Zone.LINEA_DEFENSA)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, illapa)[0])
        self.assertNotIn(illapa, g.state.jugadores[P0].linea_defensa)
        creditos = g.state.jugadores[P0].creditos_oro_virtual
        self.assertEqual(sum(c.cantidad for c in creditos), 1)
        r = creditos[-1].restriccion
        self.assertEqual(r.accion, "jugar_carta")
        self.assertEqual(set(r.tipos), {"Aliados", "Tótems"})
        self.assertEqual(r.coste_impreso_min, 3)

    def test_c2096_configuracion(self):
        e = entrada_de_libertadores(2096)
        obj = e["programa"][0]["objetivos_declaracion"][0]
        self.assertEqual(obj["suma_coste_max"], 2)
        self.assertEqual(e["activadas"][0]["coste"]["accion"], "barajar")

    # ------------------------------------------------------------ 2162
    def test_c2162_indestructible(self):
        g = partida_libertadores(1)
        piedra = colocar_libertadores(g, P0, 2162, Zone.LINEA_APOYO)
        self.assertTrue(C.keywords_con_auras(g, piedra) & KW_INDESTRUCTIBLE)

    def test_c2162_vigilia_mira_tres_y_una_al_cementerio(self):
        g = partida_libertadores(1)
        piedra = colocar_libertadores(g, P0, 2162, Zone.LINEA_APOYO)
        tope = [colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
                for _ in range(3)]
        g.disparar_evento_lote("comienzo_vigilia", (piedra,))
        responder_libertadores(g, opcion="propio", elegir=[tope[0].uid])
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 2)

    def test_c2162_destruye_carta_propia_para_robar(self):
        g = partida_libertadores(1)
        piedra = colocar_libertadores(g, P0, 2162, Zone.LINEA_APOYO)
        victima = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        mano_antes = len(g.state.jugadores[P0].zona(Zone.MANO))
        g.aplicar(activaciones_libertadores(g, piedra)[0])
        responder_libertadores(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)),
                         mano_antes + 1)

    def test_c2162_configuracion(self):
        e = entrada_de_libertadores(2162)
        self.assertEqual(e["programa"][0]["turno"], "ambos")
        self.assertEqual(e["activadas"][0]["coste"]["accion"], "destruir")


if __name__ == "__main__":
    unittest.main()
