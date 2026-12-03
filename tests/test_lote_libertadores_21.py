"""Lote 21 de Libertadores: Luis Carrera, Deñ, Hipólito Villegas y Ataque
Bandido."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    eventos_libertadores, jugar_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores21(unittest.TestCase):
    # ------------------------------------------------------------ 2105
    def test_c2105_reduce_coste_en_bloqueo(self):
        g = partida_libertadores(1)
        luis = colocar_libertadores(g, P0, 2105, Zone.MANO)
        g.state.ventana_fase = "bloqueo"
        self.assertEqual(g.coste_efectivo(luis, jugador=P0), 2 - 1)

    def test_c2105_etb_indestructible_y_roba_por_aliados_y_carreras(self):
        g = partida_libertadores(1)
        luis = colocar_libertadores(g, P0, 2105, Zone.MANO)
        objetivo = colocar_libertadores(g, P0, 2045, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2147, Zone.LINEA_DEFENSA)
        for _ in range(8):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, luis)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertTrue(
            C.keywords_con_auras(g, objetivo) & KW_INDESTRUCTIBLE)
        ns = [e.datos.get("n") for e in eventos_libertadores(g, "robar")
              if type(e.datos.get("n")) is int]
        self.assertEqual(sum(ns), 5)
        self.assertIn(2, ns)

    # ------------------------------------------------------------ 2129
    def test_c2129_etb_busca_aliado_al_cementerio(self):
        g = partida_libertadores(1)
        den = colocar_libertadores(g, P0, 2129, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, den)
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.CEMENTERIO)

    def test_c2129_descarta_y_quita_habilidad(self):
        g = partida_libertadores(1)
        den = colocar_libertadores(g, P0, 2129, Zone.LINEA_DEFENSA)
        descarte = colocar_libertadores(g, P0, 2001, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2045, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones_libertadores(g, den)[0])
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        responder_libertadores(g, elegir=[descarte.uid])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertTrue(C.silenciada(g, objetivo))

    # ------------------------------------------------------------ 2145
    def test_c2145_reduce_coste_en_bloqueo(self):
        g = partida_libertadores(1)
        hipolito = colocar_libertadores(g, P0, 2145, Zone.MANO)
        g.state.ventana_fase = "bloqueo"
        self.assertEqual(g.coste_efectivo(hipolito, jugador=P0), 3 - 1)

    def test_c2145_etb_destruye_hasta_dos_coste_2(self):
        g = partida_libertadores(1)
        hipolito = colocar_libertadores(g, P0, 2145, Zone.MANO)
        propio = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        rival = colocar_libertadores(g, P1, 2022, Zone.LINEA_DEFENSA)
        jugar_libertadores(g, hipolito)
        responder_libertadores(g, elegir=[propio.uid, rival.uid])
        self.assertIs(propio.zona, Zone.CEMENTERIO)
        self.assertIs(rival.zona, Zone.CEMENTERIO)

    def test_c2145_indestructible_y_disparo_al_atacar_solo(self):
        g = partida_libertadores(1)
        hipolito = colocar_libertadores(g, P0, 2145, Zone.LINEA_DEFENSA)
        self.assertTrue(
            C.keywords_con_auras(g, hipolito) & KW_INDESTRUCTIBLE)
        e = entrada_de_libertadores(2145)
        ataque = [p for p in e["programa"]
                  if p.get("evento") == "ataque_declarado"][0]
        self.assertEqual(ataque["cuando"], {"jugador": "propio",
                                            "n_atacantes": 1})

    # ------------------------------------------------------------ 2114
    def test_c2114_busca_bandido(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2114, Zone.MANO)
        bandido = colocar_libertadores(g, P0, 2103, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, talisman)
        responder_libertadores(g, opcion="buscar_bandido",
                               elegir=[bandido.uid])
        self.assertIs(bandido.zona, Zone.MANO)

    def test_c2114_juega_arma_del_cementerio_pagando_coste(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2114, Zone.MANO)
        arma = colocar_libertadores(g, P0, 2012, Zone.CEMENTERIO)
        colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, talisman)
        responder_libertadores(g, opcion="jugar_arma_o_totem",
                               elegir=[arma.uid])
        self.assertIs(arma.zona, Zone.LINEA_APOYO)

    def test_c2114_cementerio_paga_oro_y_destruye_arma_o_totem_barato(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2114, Zone.CEMENTERIO)
        totem = colocar_libertadores(g, P1, 2013, Zone.LINEA_APOYO)
        g.state.oro_de_prueba(P0)
        g.aplicar(activaciones_libertadores(g, talisman)[0])
        responder_libertadores(g, elegir=[totem.uid])
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertIs(totem.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
