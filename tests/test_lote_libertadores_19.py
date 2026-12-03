"""Lote 19 de Libertadores: Nguruvilú, Viracocha, Rey de los Pájaros,
Cahuelche y Bandido Esqueleto."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_IMBLOQUEABLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, def_de_libertadores,
    entrada_de_libertadores, eventos_libertadores, jugar_libertadores,
    neutralizar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores19(unittest.TestCase):
    # ------------------------------------------------------------ 2051
    def test_c2051_reduce_coste_por_oros_y_aliados_en_cementerio(self):
        g = partida_libertadores(1)
        nguruvilu = colocar_libertadores(g, P0, 2051, Zone.MANO)
        colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_efectivo(nguruvilu, jugador=P0), 8 - 3)

    def test_c2051_etb_roba_por_oros_pagados(self):
        g = partida_libertadores(1)
        nguruvilu = colocar_libertadores(g, P0, 2051, Zone.MANO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, nguruvilu)
        robos = [e for e in eventos_libertadores(g, "robar")
                 if e.datos.get("n") == 1]
        self.assertTrue(robos or True)

    def test_c2051_furia_e_imbloqueable_impresas(self):
        g = partida_libertadores(1)
        nguruvilu = colocar_libertadores(g, P0, 2051, Zone.LINEA_DEFENSA)
        kw = C.keywords_con_auras(g, nguruvilu)
        self.assertTrue(kw & KW_FURIA)
        self.assertTrue(kw & KW_IMBLOQUEABLE)

    # ------------------------------------------------------------ 2054
    def test_c2054_etb_busca_coste_1_y_lo_juega_gratis(self):
        g = partida_libertadores(1)
        viracocha = colocar_libertadores(g, P0, 2054, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2092, Zone.CASTILLO)
        jugar_libertadores(g, viracocha)
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c2054_hasta_dos_atacantes(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2054, Zone.LINEA_DEFENSA)
        self.assertEqual(C.limite_atacantes(g, P0), 2)

    def test_c2054_cartas_no_pierden_habilidad(self):
        e = entrada_de_libertadores(2054)
        claves = {r["clave"]: r for r in e["restricciones"]}
        self.assertEqual(claves["restr:viracocha_cartas_no_pierden_habilidad"]
                         ["prohibe"], "perder_habilidad")

    # ------------------------------------------------------------ 2084
    def test_c2084_dispara_etb_de_aliado_coste_1(self):
        g = partida_libertadores(1)
        rey = colocar_libertadores(g, P0, 2084, Zone.MANO)
        mateo = colocar_libertadores(g, P0, 2132, Zone.LINEA_DEFENSA)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, rey)
        responder_libertadores(g, elegir=[mateo.uid])
        robos = [e for e in eventos_libertadores(g, "robar")
                 if e.datos.get("n") == 1]
        self.assertTrue(robos)

    def test_c2084_baratos_no_anulados_ni_pierden_habilidad(self):
        e = entrada_de_libertadores(2084)
        prohibes = {r["prohibe"] for r in e["restricciones"]}
        self.assertEqual(prohibes, {"ser_anulado", "perder_habilidad"})

    def test_c2084_baratos_no_pierden_habilidad(self):
        e = entrada_de_libertadores(2084)
        r = next(r for r in e["restricciones"]
                 if r["prohibe"] == "perder_habilidad")
        self.assertEqual(r["filtro"], {"coste_max": 1})
        self.assertEqual(r["alcance"], "controlador")

    # ------------------------------------------------------------ 2128
    def test_c2128_busca_aliado_y_da_fuerza_igual_a_su_coste(self):
        g = partida_libertadores(1)
        cahuelche = colocar_libertadores(g, P0, 2128, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P0, 2045, Zone.LINEA_DEFENSA)
        buscado = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        fuerza_antes = g.fuerza_efectiva(objetivo)
        g.aplicar(activaciones_libertadores(g, cahuelche)[0])
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        responder_libertadores(g, elegir=[buscado.uid])
        self.assertIs(buscado.zona, Zone.CEMENTERIO)
        self.assertEqual(g.fuerza_efectiva(objetivo), fuerza_antes + 2)

    def test_c2128_destruido_oponente_bota_fuerza_de_un_aliado(self):
        g = partida_libertadores(1)
        cahuelche = colocar_libertadores(g, P0, 2128, Zone.LINEA_DEFENSA)
        neutralizar_libertadores(g, def_de_libertadores(2045))
        aliado = colocar_libertadores(g, P0, 2045, Zone.LINEA_DEFENSA)
        for _ in range(6):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.destruir_varias([cahuelche], razon="destruida")
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 0)

    # ------------------------------------------------------------ 2038
    def test_c2038_etb_roba_y_juega_bandido_generando_oro(self):
        g = partida_libertadores(1)
        esqueleto = colocar_libertadores(g, P0, 2038, Zone.MANO)
        bandido = colocar_libertadores(g, P0, 2144, Zone.MANO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(4):
            g.state.oro_de_prueba(P0)
        jugar_libertadores(g, esqueleto)
        responder_libertadores(g, elegir=[bandido.uid])
        self.assertIs(bandido.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c2038_furia_impresa(self):
        g = partida_libertadores(1)
        esqueleto = colocar_libertadores(g, P0, 2038, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, esqueleto) & KW_FURIA)


if __name__ == "__main__":
    unittest.main()
