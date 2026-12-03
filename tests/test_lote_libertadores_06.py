"""Lote 6 de Libertadores: Cementerios, control y conversiones.

Cartas: 2056 Kuyen, 2070 El Mandinga, 2074 Paso del Camahueto, 2079 Cueva de
Salamanca, 2083 Levisterio y 2089 Tuyango.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE, KW_INDESTRUCTIBLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, activar_libertadores, colocar_libertadores,
    jugar_libertadores, partida_libertadores, poner_oro_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores06(unittest.TestCase):
    # ------------------------------------------------------------ 2056
    def test_c2056_activa_baraja_tres_y_roba_dos(self):
        g = partida_libertadores(1)
        kuyen = colocar_libertadores(g, P0, 2056, Zone.LINEA_DEFENSA)
        for _ in range(5):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        cems = [colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
                for _ in range(3)]
        activar_libertadores(g, kuyen, opcion="2",
                             elegir=[cems[0].uid, cems[1].uid])
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2056_oponentes_pierden_imbloqueable_e_indestructible(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2056, Zone.LINEA_DEFENSA)
        imbloqueable = colocar_libertadores(g, P1, 2039, Zone.LINEA_DEFENSA)
        indestructible = colocar_libertadores(g, P1, 2136, Zone.LINEA_DEFENSA)
        self.assertFalse(
            C.keywords_con_auras(g, imbloqueable) & KW_IMBLOQUEABLE)
        self.assertFalse(
            C.keywords_con_auras(g, indestructible) & KW_INDESTRUCTIBLE)

    def test_c2056_recargo_de_cancelar(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2056, Zone.LINEA_DEFENSA)
        recargos = C.recargos_accion(g, P0)
        self.assertTrue(any(r["verbos"] == ("cancelar",) for r in recargos))

    # ------------------------------------------------------------ 2070
    def test_c2070_activa_busca_en_cada_castillo(self):
        g = partida_libertadores(1)
        mandinga = colocar_libertadores(g, P0, 2070, Zone.LINEA_DEFENSA)
        propio = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        ajeno = colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        activar_libertadores(g, mandinga, elegir=[propio.uid, ajeno.uid])
        self.assertIs(propio.zona, Zone.CEMENTERIO)
        self.assertIs(ajeno.zona, Zone.CEMENTERIO)

    def test_c2070_otro_exhumar_oponentes_menos1(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2070, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2016, Zone.LINEA_DEFENSA)  # Exhumar
        oponente = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(oponente), 5 - 1)

    # ------------------------------------------------------------ 2074
    def test_c2074_convierte_y_gana_control(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2074, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2022, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, talisman)
        responder_libertadores(g, opcion="convertir_y_ganar",
                               elegir=[objetivo.uid])
        self.assertEqual(objetivo.controller, P0)
        self.assertTrue(C.silenciada(g, objetivo))

    def test_c2074_silencia_y_destierra(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2074, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2022, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, talisman)
        responder_libertadores(g, opcion="silenciar_y_desterrar",
                               elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    # ------------------------------------------------------------ 2079
    def test_c2079_reduce_su_coste_con_aliado_coste_1(self):
        g = partida_libertadores(1)
        cueva = colocar_libertadores(g, P0, 2079, Zone.MANO)
        colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(cueva, jugador=P0), 2 - 1)

    def test_c2079_activa_mano_al_fondo_y_tope_a_mano(self):
        g = partida_libertadores(1)
        cueva = colocar_libertadores(g, P0, 2079, Zone.LINEA_APOYO)
        for _ in range(5):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        h1 = colocar_libertadores(g, P0, 2045, Zone.MANO)
        h2 = colocar_libertadores(g, P0, 2022, Zone.MANO)
        activar_libertadores(g, cueva, elegir=[h1.uid, h2.uid])
        self.assertIs(h1.zona, Zone.CASTILLO)
        self.assertIs(h2.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    # ------------------------------------------------------------ 2083
    def test_c2083_etb_roba_y_genera_oro_para_armas(self):
        g = partida_libertadores(1)
        levisterio = colocar_libertadores(g, P0, 2083, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        poner_oro_libertadores(g, levisterio)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c2083_aliados_portan_un_arma_adicional(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2083, Zone.LINEA_APOYO)
        aliado = colocar_libertadores(g, P0, 2066, Zone.LINEA_DEFENSA)
        self.assertEqual(g.capacidad_armas(aliado), 2)

    # ------------------------------------------------------------ 2089
    def test_c2089_etb_pone_aliado_del_cementerio_sin_habilidad(self):
        g = partida_libertadores(1)
        tuyango = colocar_libertadores(g, P0, 2089, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, tuyango)
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(C.silenciada(g, aliado))

    def test_c2089_activa_desde_cementerio_busca_fuerza_5(self):
        g = partida_libertadores(1)
        tuyango = colocar_libertadores(g, P0, 2089, Zone.CEMENTERIO)
        grande = colocar_libertadores(g, P0, 2051, Zone.CASTILLO)
        for _ in range(5):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        self.assertTrue(activaciones_libertadores(g, tuyango))
        activar_libertadores(g, tuyango)
        self.assertIs(tuyango.zona, Zone.DESTIERRO)
        self.assertIs(grande.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
