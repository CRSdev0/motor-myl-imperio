"""Lote 88 de Libertadores: Manuel Rodríguez (dos impresiones)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores88(unittest.TestCase):
    def test_c2007_doble_dano_al_destierro(self):
        g = partida_libertadores(1)
        manuel = colocar_libertadores(g, P0, 2007, Zone.LINEA_ATAQUE)
        self.assertEqual(C.destino_dano_combate(g, manuel), "destierro")
        self.assertIn("doble", C.modos_dano_combate(
            g, manuel, bloqueado=True))

    def test_c2007_ataque_solo_roba_y_recarga_afectar(self):
        g = partida_libertadores(1)
        manuel = colocar_libertadores(g, P0, 2007, Zone.LINEA_DEFENSA)
        manuel.turno_entrada_juego = g.state.turno - 1
        for _ in range(3):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2018, Zone.CASTILLO)
        g.state.tp = TP.DECLARAR_ATAQUE
        ataque = Action.atacar((manuel.uid,))
        self.assertIn(ataque, g.acciones_legales())
        g.aplicar(ataque)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)
        self.assertEqual(g.recargo_afectar_max(P1), 1)

    def test_c2007_ataque_con_dos_no_dispara(self):
        g = partida_libertadores(1)
        manuel = colocar_libertadores(g, P0, 2007, Zone.LINEA_DEFENSA)
        otro = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        manuel.turno_entrada_juego = otro.turno_entrada_juego = g.state.turno - 1
        for _ in range(3):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2018, Zone.CASTILLO)
        g.state.tp = TP.DECLARAR_ATAQUE
        ataque = Action.atacar((manuel.uid, otro.uid))
        self.assertIn(ataque, g.acciones_legales())
        g.aplicar(ataque)
        responder_libertadores(g)
        self.assertFalse(g.state.jugadores[P0].zona(Zone.MANO))
        self.assertEqual(g.recargo_afectar_max(P1), 0)

    def test_otro_aliado_solo_no_es_manuel_solo(self):
        for n in (2007, 2173):
            with self.subTest(impresion=n):
                g = partida_libertadores(1)
                manuel = colocar_libertadores(g, P0, n, Zone.LINEA_DEFENSA)
                otro = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
                manuel.turno_entrada_juego = otro.turno_entrada_juego = g.state.turno - 1
                for _ in range(3):
                    colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
                    colocar_libertadores(g, P1, 2018, Zone.CASTILLO)
                g.state.tp = TP.DECLARAR_ATAQUE
                ataque = Action.atacar((otro.uid,))
                self.assertIn(ataque, g.acciones_legales())
                g.aplicar(ataque)
                responder_libertadores(g)
                self.assertFalse(g.state.jugadores[P0].zona(Zone.MANO))
                self.assertEqual(g.recargo_afectar_max(P1), 0)

    def test_c2007_comienzo_turno_genera_oro(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2007, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.INICIO_DE_TURNO
        g._disparar_ventana("comienzo_turno")
        responder_libertadores(g, opcion="oro")
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c2007_comienzo_turno_baraja_coste_3(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2007, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.INICIO_DE_TURNO
        g._disparar_ventana("comienzo_turno")
        responder_libertadores(g, opcion="barajar", elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    def test_c2007_configuracion(self):
        e = entrada_de_libertadores(2007)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["continuas"][0]["efectos"][0]["modo"], "doble")
        self.assertEqual(e["programa"][0]["cuando"]["n_atacantes"], 1)

    def test_c2173_replica_y_roba(self):
        e = entrada_de_libertadores(2173)
        self.assertEqual(e["programa"], entrada_de_libertadores(2007)["programa"])
        g = partida_libertadores(1)
        manuel = colocar_libertadores(g, P0, 2173, Zone.LINEA_DEFENSA)
        manuel.turno_entrada_juego = g.state.turno - 1
        for _ in range(3):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2018, Zone.CASTILLO)
        g.state.tp = TP.DECLARAR_ATAQUE
        ataque = Action.atacar((manuel.uid,))
        self.assertIn(ataque, g.acciones_legales())
        g.aplicar(ataque)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2173_doble_dano_al_destierro(self):
        g = partida_libertadores(1)
        manuel = colocar_libertadores(g, P0, 2173, Zone.LINEA_ATAQUE)
        self.assertEqual(C.destino_dano_combate(g, manuel), "destierro")
        self.assertIn("doble", C.modos_dano_combate(
            g, manuel, bloqueado=True))

    def test_c2173_comienzo_turno_genera_oro(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2173, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.INICIO_DE_TURNO
        g._disparar_ventana("comienzo_turno")
        responder_libertadores(g, opcion="oro")
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)


if __name__ == "__main__":
    unittest.main()
