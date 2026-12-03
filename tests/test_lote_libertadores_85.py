"""Lote 85 de Libertadores: Antonio Pincheira (dos impresiones)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activar_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores85(unittest.TestCase):
    def _castillo_con_oros(self, g):
        # FAQ Antonio Pincheira (pág. 2): el Oro objetivo debe estar ya en el
        # Cementerio rival antes del botar(6); los Oros botados no son legales.
        colocar_libertadores(g, P1, 2035, Zone.CEMENTERIO)
        for _ in range(7):
            colocar_libertadores(g, P1, 2018, Zone.CASTILLO)

    def test_c2006_etb_bota_seis_y_toma_un_oro(self):
        g = partida_libertadores(1)
        antonio = colocar_libertadores(g, P0, 2006, Zone.LINEA_DEFENSA)
        self._castillo_con_oros(g)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (antonio,))
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 6)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 1)

    def test_c2006_ataque_bota_seis_y_toma_un_oro(self):
        g = partida_libertadores(1)
        antonio = colocar_libertadores(g, P0, 2006, Zone.LINEA_ATAQUE)
        self._castillo_con_oros(g)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("ataque", (antonio,))
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 6)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 1)

    def test_c2006_roba_dos_una_vez_por_turno(self):
        g = partida_libertadores(1)
        antonio = colocar_libertadores(g, P0, 2006, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, antonio, 0)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)
        self.assertEqual(
            [a for a in g.acciones_legales(P0)
             if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == antonio.uid],
            [])

    def test_c2006_fase_final_agrupa_dos(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2006, Zone.LINEA_DEFENSA)
        aliados = [colocar_libertadores(g, P0, 2018, Zone.LINEA_ATAQUE)
                   for _ in range(3)]
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_libertadores(g, elegir=[aliados[0].uid, aliados[1].uid])
        en_defensa = [c for c in aliados if c.zona is Zone.LINEA_DEFENSA]
        self.assertEqual(len(en_defensa), 2)

    def test_c2006_talismanes_mas_un_oro(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2006, Zone.LINEA_DEFENSA)
        talisman = colocar_libertadores(g, P0, 2011, Zone.MANO)
        self.assertEqual(g.coste_adicional_total(talisman, P0), 1)

    def test_c2006_configuracion(self):
        e = entrada_de_libertadores(2006)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["programa"][0]["pasos"][1]["params"]["desde"],
                         "cementerio_rival")
        self.assertTrue(e["activadas"][0]["una_vez_por_turno"])

    def test_c2172_replica_y_roba(self):
        e = entrada_de_libertadores(2172)
        self.assertEqual(e["programa"], entrada_de_libertadores(2006)["programa"])
        g = partida_libertadores(1)
        antonio = colocar_libertadores(g, P0, 2172, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, antonio, 0)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2172_etb_bota_y_toma_oro(self):
        g = partida_libertadores(1)
        antonio = colocar_libertadores(g, P0, 2172, Zone.LINEA_DEFENSA)
        self._castillo_con_oros(g)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (antonio,))
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 6)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 1)

    def test_c2172_ataque_bota_y_toma_oro(self):
        g = partida_libertadores(1)
        antonio = colocar_libertadores(g, P0, 2172, Zone.LINEA_ATAQUE)
        self._castillo_con_oros(g)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("ataque", (antonio,))
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 6)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 1)

    def test_c2172_fase_final_agrupa_dos(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2172, Zone.LINEA_DEFENSA)
        aliados = [colocar_libertadores(g, P0, 2018, Zone.LINEA_ATAQUE)
                   for _ in range(3)]
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_libertadores(g, elegir=[aliados[0].uid, aliados[1].uid])
        self.assertEqual(
            len([c for c in aliados if c.zona is Zone.LINEA_DEFENSA]), 2)

    def test_c2172_talismanes_mas_un_oro(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2172, Zone.LINEA_DEFENSA)
        talisman = colocar_libertadores(g, P0, 2011, Zone.MANO)
        self.assertEqual(g.coste_adicional_total(talisman, P0), 1)


if __name__ == "__main__":
    unittest.main()
