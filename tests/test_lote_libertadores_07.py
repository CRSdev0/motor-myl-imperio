"""Lote 7 de Libertadores: Oros, búsquedas, miradas y portadores.

Cartas: 2097 Wayra Tata, 2098 Ángel del Desierto, 2102 Rosa Pincheira,
2103 Bandido Liberona, 2120 Mosquete Charleville y 2122 Virreinato del Perú.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activar_libertadores, colocar_libertadores, entrada_de_libertadores,
    jugar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores07(unittest.TestCase):
    # ------------------------------------------------------------ 2097
    def test_c2097_etb_busca_totem(self):
        g = partida_libertadores(1)
        wayra = colocar_libertadores(g, P0, 2097, Zone.MANO)
        totem = colocar_libertadores(g, P0, 2034, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, wayra)
        responder_libertadores(g, elegir=[totem.uid])
        self.assertIs(totem.zona, Zone.MANO)

    def test_c2097_oros_oponentes_pierden_habilidad(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2097, Zone.LINEA_DEFENSA)
        oro = colocar_libertadores(g, P1, 2036, Zone.RESERVA_ORO)
        self.assertTrue(C.silenciada(g, oro))

    def test_c2097_al_salir_roba_una(self):
        g = partida_libertadores(1)
        wayra = colocar_libertadores(g, P0, 2097, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        E.desterrar(g, P0, carta=wayra.uid)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    # ------------------------------------------------------------ 2098
    def test_c2098_etb_busca_angel(self):
        g = partida_libertadores(1)
        angel = colocar_libertadores(g, P0, 2098, Zone.MANO)
        copia = colocar_libertadores(g, P0, 2098, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, angel)
        responder_libertadores(g, elegir=[copia.uid])
        self.assertIs(copia.zona, Zone.MANO)

    def test_c2098_activa_baraja_carta_no_oro(self):
        g = partida_libertadores(1)
        angel = colocar_libertadores(g, P0, 2098, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        activar_libertadores(g, angel, elegir=[objetivo.uid])
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    def test_c2098_reduce_coste_destruyendo_carta(self):
        e = entrada_de_libertadores(2098)
        self.assertEqual(e["reduccion_por_destruir"],
                         {"minimo": 0, "por_carta": 2,
                          "filtro": "cualquier_carta", "n": 1})

    # ------------------------------------------------------------ 2102
    def test_c2102_etb_busca_pincheira(self):
        g = partida_libertadores(1)
        rosa = colocar_libertadores(g, P0, 2102, Zone.MANO)
        pincheira = colocar_libertadores(g, P0, 2006, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, rosa)
        responder_libertadores(g, elegir=[pincheira.uid])
        self.assertIs(pincheira.zona, Zone.MANO)

    def test_c2102_activa_desterrar_cementerio_bota_cuatro(self):
        g = partida_libertadores(1)
        rosa = colocar_libertadores(g, P0, 2102, Zone.LINEA_DEFENSA)
        carta = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        for _ in range(6):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        activar_libertadores(g, rosa)
        self.assertIs(carta.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 2)

    # ------------------------------------------------------------ 2103
    def test_c2103_etb_mira_cuatro_y_pone_una(self):
        g = partida_libertadores(1)
        liberona = colocar_libertadores(g, P0, 2103, Zone.MANO)
        for _ in range(6):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, liberona)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2103_con_dos_bandidos_pone_dos(self):
        g = partida_libertadores(1)
        liberona = colocar_libertadores(g, P0, 2103, Zone.MANO)
        colocar_libertadores(g, P0, 2103, Zone.LINEA_DEFENSA)
        for _ in range(6):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, liberona)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    # ------------------------------------------------------------ 2120
    def test_c2120_etb_baraja_mano_y_roba_una_mas(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2120, Zone.MANO)
        for _ in range(6):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        h1 = colocar_libertadores(g, P0, 2045, Zone.MANO)
        h2 = colocar_libertadores(g, P0, 2022, Zone.MANO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, arma, objetivo=portador.uid)
        responder_libertadores(g, elegir=[h1.uid, h2.uid])
        # Las dos cartas puestas en el tope son las primeras que se roban:
        # vuelven a la Mano junto con la carta adicional.
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 3)
        self.assertIn(h1.uid, [c.uid for c in g.state.jugadores[P0].zona(Zone.MANO)])
        self.assertIn(h2.uid, [c.uid for c in g.state.jugadores[P0].zona(Zone.MANO)])

    def test_c2120_portador_gana_dos(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2120, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 5 + 2)

    # ------------------------------------------------------------ 2122
    def test_c2122_etb_roba_dos_y_oponente_bota_cuatro(self):
        g = partida_libertadores(1)
        virreinato = colocar_libertadores(g, P0, 2122, Zone.MANO)
        for _ in range(5):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(6):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, virreinato)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 2)

    def test_c2122_activa_destruirlo_roba_dos_y_descarta(self):
        g = partida_libertadores(1)
        virreinato = colocar_libertadores(g, P0, 2122, Zone.LINEA_APOYO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        descarte = colocar_libertadores(g, P0, 2045, Zone.MANO)
        activar_libertadores(g, virreinato)
        responder_libertadores(g)
        self.assertIs(virreinato.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2122_aliados_mas2(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2122, Zone.LINEA_APOYO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(aliado), 5 + 2)


if __name__ == "__main__":
    unittest.main()
