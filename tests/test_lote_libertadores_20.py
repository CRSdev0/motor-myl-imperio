"""Lote 20 de Libertadores: Wayra Tata, Pucatrihuekeche, Ignacio de la Carrera,
Virreinato del Perú y Rosa Pinchera."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, eventos_libertadores,
    jugar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores20(unittest.TestCase):
    # ------------------------------------------------------------ 2097
    def test_c2097_etb_busca_totem(self):
        g = partida_libertadores(1)
        wayra = colocar_libertadores(g, P0, 2097, Zone.MANO)
        totem = colocar_libertadores(g, P0, 2013, Zone.CASTILLO)
        jugar_libertadores(g, wayra)
        responder_libertadores(g, elegir=[totem.uid])
        self.assertIs(totem.zona, Zone.MANO)

    def test_c2097_oros_oponentes_pierden_habilidad(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2097, Zone.LINEA_DEFENSA)
        oro = colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
        self.assertTrue(C.silenciada(g, oro))

    def test_c2097_salida_roba_una(self):
        g = partida_libertadores(1)
        wayra = colocar_libertadores(g, P0, 2097, Zone.LINEA_DEFENSA)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.desterrar_varias([wayra], razon="desterrada")
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 1])

    def test_c2097_indestructible_impresa(self):
        g = partida_libertadores(1)
        wayra = colocar_libertadores(g, P0, 2097, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, wayra) & KW_INDESTRUCTIBLE)

    # ------------------------------------------------------------ 2138
    def test_c2138_destruir_para_robar(self):
        g = partida_libertadores(1)
        puca = colocar_libertadores(g, P0, 2138, Zone.LINEA_DEFENSA)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        accs = activaciones_libertadores(g, puca)
        g.aplicar(accs[0])
        self.assertIs(puca.zona, Zone.CEMENTERIO)
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 1])

    def test_c2138_destruir_para_barajar_dos_cementerios(self):
        g = partida_libertadores(1)
        puca = colocar_libertadores(g, P0, 2138, Zone.LINEA_DEFENSA)
        uno = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)
        accs = activaciones_libertadores(g, puca)
        g.aplicar(accs[1])
        responder_libertadores(g, elegir=[uno.uid, otro.uid])
        self.assertIs(uno.zona, Zone.CASTILLO)
        self.assertIs(otro.zona, Zone.CASTILLO)

    # ------------------------------------------------------------ 2147
    def test_c2147_busca_carrera_y_genera_oro(self):
        g = partida_libertadores(1)
        ignacio = colocar_libertadores(g, P0, 2147, Zone.MANO)
        carrera = colocar_libertadores(g, P0, 2105, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, ignacio)
        responder_libertadores(g, elegir=[carrera.uid])
        self.assertIs(carrera.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c2147_sin_carrera_no_genera_oro(self):
        g = partida_libertadores(1)
        ignacio = colocar_libertadores(g, P0, 2147, Zone.MANO)
        otro = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, ignacio)
        responder_libertadores(g, elegir=[otro.uid])
        self.assertIs(otro.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    # ------------------------------------------------------------ 2122
    def test_c2122_etb_roba_dos_y_oponente_bota_cuatro(self):
        g = partida_libertadores(1)
        virreinato = colocar_libertadores(g, P0, 2122, Zone.MANO)
        for _ in range(6):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, virreinato)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 2)

    def test_c2122_destruir_roba_dos_y_descarta_una(self):
        g = partida_libertadores(1)
        virreinato = colocar_libertadores(g, P0, 2122, Zone.LINEA_APOYO)
        descarte = colocar_libertadores(g, P0, 2001, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        accs = activaciones_libertadores(g, virreinato)
        g.aplicar(accs[0])
        responder_libertadores(g, elegir=[descarte.uid])
        self.assertIs(virreinato.zona, Zone.CEMENTERIO)
        self.assertIs(descarte.zona, Zone.CEMENTERIO)

    def test_c2122_aliados_ganan_dos(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2122, Zone.LINEA_APOYO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(aliado), 5 + 2)

    # ------------------------------------------------------------ 2102
    def test_c2102_etb_busca_pincheira(self):
        g = partida_libertadores(1)
        rosa = colocar_libertadores(g, P0, 2102, Zone.MANO)
        pincheira = colocar_libertadores(g, P0, 2142, Zone.CASTILLO)
        jugar_libertadores(g, rosa)
        responder_libertadores(g, elegir=[pincheira.uid])
        self.assertIs(pincheira.zona, Zone.MANO)

    def test_c2102_activa_destierra_cementerio_y_bota_cuatro(self):
        g = partida_libertadores(1)
        rosa = colocar_libertadores(g, P0, 2102, Zone.LINEA_DEFENSA)
        carta = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        for _ in range(6):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, rosa)[0])
        responder_libertadores(g, elegir=[carta.uid])
        self.assertIs(carta.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 2)


if __name__ == "__main__":
    unittest.main()
