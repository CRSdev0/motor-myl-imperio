"""Lote 75 de Libertadores: Escarapela Nacional y Viuda de Negro."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores75(unittest.TestCase):
    # ------------------------------------------------------------ 2014/2180
    def test_c2014_en_vigilia_rival_entra_y_prohibe_proximo_turno(self):
        g = partida_libertadores(1)
        escarapela = colocar_libertadores(g, P0, 2014, Zone.MANO)
        colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._disparar_ventana("comienzo_vigilia")
        responder_libertadores(g, opcion="robar")
        self.assertIs(escarapela.zona, Zone.RESERVA_ORO)
        # En el turno siguiente del controlador no puede poner Oros.
        previo = g.state.turno
        g._avanzar_turno()
        self.assertEqual(g.state.turno, previo + 1)
        self.assertEqual(g.state.turno_de, P0)
        self.assertTrue(g.prohibe_poner_oro(P0))
        self.assertFalse(g.prohibe_poner_oro(P1))

    def test_c2014_no_entra_si_controla_mas_oros_que_el_rival(self):
        g = partida_libertadores(1)
        escarapela = colocar_libertadores(g, P0, 2014, Zone.MANO)
        colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._disparar_ventana("comienzo_vigilia")
        responder_libertadores(g)
        self.assertIs(escarapela.zona, Zone.MANO)

    def test_c2014_etb_roba_dos(self):
        g = partida_libertadores(1)
        escarapela = colocar_libertadores(g, P0, 2014, Zone.RESERVA_ORO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (escarapela,))
        responder_libertadores(g, opcion="robar")
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2014_etb_busca_aliado_u_oro(self):
        g = partida_libertadores(1)
        escarapela = colocar_libertadores(g, P0, 2014, Zone.RESERVA_ORO)
        objetivo = colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (escarapela,))
        responder_libertadores(g, opcion="buscar", elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.MANO)

    def test_c2180_replica_la_misma_entrada(self):
        e14 = entrada_de_libertadores(2014)
        e80 = entrada_de_libertadores(2180)
        self.assertTrue(e80["completo_carta"])
        self.assertEqual(e80["programa"], e14["programa"])

    def test_c2180_en_vigilia_rival_entra_en_juego(self):
        g = partida_libertadores(1)
        escarapela = colocar_libertadores(g, P0, 2180, Zone.MANO)
        colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._disparar_ventana("comienzo_vigilia")
        responder_libertadores(g, opcion="robar")
        self.assertIs(escarapela.zona, Zone.RESERVA_ORO)

    def test_c2180_etb_roba_dos(self):
        g = partida_libertadores(1)
        escarapela = colocar_libertadores(g, P0, 2180, Zone.RESERVA_ORO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (escarapela,))
        responder_libertadores(g, opcion="robar")
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    # ------------------------------------------------------------ 2151
    def test_c2151_reduce_si_busco_en_castillo_rival_turno_anterior(self):
        g = partida_libertadores(1)
        viuda = colocar_libertadores(g, P0, 2151, Zone.MANO)
        g.state.turno = 5
        g.state.turno_de = g.state.activo = P0
        self.assertEqual(g.coste_efectivo(viuda, jugador=P0), 2)
        g.state.busquedas_historial.append(
            {"jugador": P0, "castillo": P1, "numero": 1, "turno": 3})
        self.assertEqual(g.coste_efectivo(viuda, jugador=P0), 1)

    def test_c2151_no_reduce_por_una_busqueda_de_este_turno(self):
        g = partida_libertadores(1)
        viuda = colocar_libertadores(g, P0, 2151, Zone.MANO)
        g.state.turno = 5
        g.state.turno_de = g.state.activo = P0
        g.state.busquedas_historial.append(
            {"jugador": P0, "castillo": P1, "numero": 1, "turno": 5})
        self.assertEqual(g.coste_efectivo(viuda, jugador=P0), 2)

    def test_c2151_etb_juega_aliado_coste_2_desde_la_mano_reducido(self):
        g = partida_libertadores(1)
        viuda = colocar_libertadores(g, P0, 2151, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2001, Zone.MANO)  # coste 2
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P0)
        g.disparar_evento_lote("etb", (viuda,))
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertNotIn(aliado.zona, (Zone.MANO, Zone.CASTILLO))
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.LINEA_DEFENSA)), 2)

    def test_c2151_etb_juega_aliado_desde_el_cementerio(self):
        g = partida_libertadores(1)
        viuda = colocar_libertadores(g, P0, 2151, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2048, Zone.CEMENTERIO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (viuda,))
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertNotIn(aliado.zona, (Zone.CEMENTERIO, Zone.MANO))

    def test_c2151_configuracion(self):
        e = entrada_de_libertadores(2151)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["coste_propio"][0]["condicion"]["tipo"],
                         "busco_en_castillo_rival_turno_anterior")
        self.assertEqual(
            e["programa"][0]["params"]["reduccion_coste"],
            {"cantidad": 1, "minimo": 0})


if __name__ == "__main__":
    unittest.main()
