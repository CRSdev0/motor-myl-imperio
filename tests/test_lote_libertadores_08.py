"""Lote 8 de Libertadores: compleja 2116 y Aliados de soporte.

Cartas: 2116 Magia de Serpientes, 2124 Garrote Vil, 2129 Deñ, 2130 Beauchef y
2135 Lluhay.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, activar_libertadores, colocar_libertadores,
    entrada_de_libertadores, jugar_libertadores, partida_libertadores,
    poner_oro_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores08(unittest.TestCase):
    # ------------------------------------------------------------ 2116
    def test_c2116_convierte_aliado_y_destierra_dos_del_tope(self):
        g = partida_libertadores(1)
        magia = colocar_libertadores(g, P0, 2116, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2022, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(magia.uid))
        g.aplicar(Action.elegir_opcion("propio"))
        self.assertEqual(g.fuerza_efectiva(objetivo), 0)
        self.assertTrue(C.silenciada(g, objetivo))
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.DESTIERRO)), 2)

    def test_c2116_reduce_coste_destruyendo_carta_propia(self):
        g = partida_libertadores(1)
        magia = colocar_libertadores(g, P0, 2116, Zone.MANO)
        sacrificio = colocar_libertadores(g, P0, 2012, Zone.LINEA_APOYO)
        objetivo = colocar_libertadores(g, P1, 2022, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)  # coste 2 reducido a 1
        g.aplicar(Action.jugar(magia.uid))
        g.aplicar(Action.elegir_opcion("1"))
        g.aplicar(Action.elegir_opcion("propio"))
        self.assertIs(sacrificio.zona, Zone.CEMENTERIO)
        self.assertEqual(g.fuerza_efectiva(objetivo), 0)
        self.assertIs(magia.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------ 2124
    def test_c2124_etb_muestra_totem_y_oro(self):
        g = partida_libertadores(1)
        garrote = colocar_libertadores(g, P0, 2124, Zone.MANO)
        totem = colocar_libertadores(g, P0, 2034, Zone.CASTILLO)
        oro = colocar_libertadores(g, P0, 2036, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        poner_oro_libertadores(g, garrote)
        responder_libertadores(g)
        self.assertIs(totem.zona, Zone.MANO)
        self.assertIs(oro.zona, Zone.MANO)

    def test_c2124_activa_convierte_y_reparte(self):
        g = partida_libertadores(1)
        garrote = colocar_libertadores(g, P0, 2124, Zone.RESERVA_ORO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        self.assertTrue(activaciones_libertadores(g, garrote))
        activar_libertadores(g, garrote)
        self.assertTrue(C.silenciada(g, garrote))
        self.assertLess(
            len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 4)

    # ------------------------------------------------------------ 2129
    def test_c2129_etb_busca_aliado_al_cementerio(self):
        g = partida_libertadores(1)
        den = colocar_libertadores(g, P0, 2129, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, den)
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.CEMENTERIO)

    def test_c2129_activa_descarta_y_silencia(self):
        g = partida_libertadores(1)
        den = colocar_libertadores(g, P0, 2129, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P1, 2066, Zone.LINEA_DEFENSA)
        descarte = colocar_libertadores(g, P0, 2001, Zone.MANO)
        activar_libertadores(g, den, elegir=[objetivo.uid])
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertTrue(C.silenciada(g, objetivo))

    # ------------------------------------------------------------ 2130
    def test_c2130_al_jugar_arma_oponente_descarta_y_baraja(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2130, Zone.LINEA_DEFENSA)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2012, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        mano = [colocar_libertadores(g, P1, 2001, Zone.MANO)
                for _ in range(3)]
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, arma, objetivo=portador.uid)
        g.aplicar(Action.elegir_cartas((mano[0].uid,)))
        g.aplicar(Action.elegir_opcion("0"))
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.MANO)), 2)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 1)

    def test_c2130_dos_veces_por_turno(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2130, Zone.LINEA_DEFENSA)
        p1 = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        p2 = colocar_libertadores(g, P0, 2045, Zone.LINEA_DEFENSA)
        a1 = colocar_libertadores(g, P0, 2012, Zone.MANO)
        a2 = colocar_libertadores(g, P0, 2159, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(6):
            colocar_libertadores(g, P1, 2001, Zone.MANO)
        for arma, portador in ((a1, p1), (a2, p2)):
            g.state.oro_de_prueba(P0)
            jugar_libertadores(g, arma, objetivo=portador.uid)
            g.aplicar(Action.elegir_cartas(
                (g.elecciones[0].candidatos[0],)))
            g.aplicar(Action.elegir_opcion("0"))
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.MANO)), 4)
        e = entrada_de_libertadores(2130)
        self.assertEqual(e["programa"][0]["veces_por_turno"], 2)

    # ------------------------------------------------------------ 2135
    def test_c2135_no_puede_ser_afectado_por_aliados(self):
        g = partida_libertadores(1)
        lluhay = colocar_libertadores(g, P0, 2135, Zone.LINEA_DEFENSA)
        fuente = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        self.assertFalse(g.puede_ser_afectado(lluhay, fuente)[0])

    def test_c2135_dragon_entra_y_oponente_bota_su_fuerza(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2135, Zone.LINEA_DEFENSA)
        dragon = colocar_libertadores(g, P0, 2003, Zone.MANO)  # Fuerza 6
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(10):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        jugar_libertadores(g, dragon)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 4)


if __name__ == "__main__":
    unittest.main()
