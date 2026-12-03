"""Lote 55 de Libertadores: Tesoro del Santiaguillo."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    poner_oro_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores55(unittest.TestCase):
    def test_c2126_etb_busca_aliado_en_castillo_y_lo_manda_al_cementerio(self):
        g = partida_libertadores(1)
        tesoro = colocar_libertadores(g, P0, 2126, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        poner_oro_libertadores(g, tesoro)
        responder_libertadores(g, opcion="propio", elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.CEMENTERIO)

    def test_c2126_al_ser_destruido_se_convierte_en_aliado_1_con_furia(self):
        g = partida_libertadores(1)
        tesoro = colocar_libertadores(g, P0, 2126, Zone.RESERVA_ORO)
        g.destruir_varias([tesoro], razon="destruida")
        responder_libertadores(g, aceptar=True)
        self.assertTrue(tesoro.zona.en_juego)
        self.assertEqual(g.state.tipo_efectivo(tesoro).value, "Aliado")
        self.assertEqual(g.fuerza_efectiva(tesoro), 1)
        self.assertTrue(C.keywords_con_auras(g, tesoro) & KW_FURIA)

    def test_c2126_ataque_del_aliado_busca_en_castillo_y_destierra(self):
        g = partida_libertadores(1)
        tesoro = colocar_libertadores(g, P0, 2126, Zone.RESERVA_ORO)
        victima = colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        colocar_libertadores(g, P1, 2035, Zone.CASTILLO)
        g.destruir_varias([tesoro], razon="destruida")
        responder_libertadores(g, aceptar=True)
        g.disparar_evento_lote("ataque", (tesoro,))
        responder_libertadores(g, opcion="rival", elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.DESTIERRO)

    def test_c2126_configuracion(self):
        e = entrada_de_libertadores(2126)
        self.assertEqual(len(e["programa"][0]["modos_declaracion"]), 2)
        self.assertEqual(e["programa"][1]["cuando"]["causa"], "destruida")
        self.assertIn("tesoro_santiaguillo_aliado", e["concedidas"])


if __name__ == "__main__":
    unittest.main()
