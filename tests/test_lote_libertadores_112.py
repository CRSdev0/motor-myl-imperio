"""Lote 112 de Libertadores: Arturo Prat (2192)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    relleno_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


def _base():
    g = partida_libertadores(1)
    relleno_libertadores(g, P0, Zone.CASTILLO, 8)
    relleno_libertadores(g, P1, Zone.CASTILLO, 8)
    arturo = colocar_libertadores(g, P0, 2192, Zone.LINEA_DEFENSA)
    arturo.turno_entrada_juego = g.state.turno - 1
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.DECLARAR_ATAQUE
    return g, arturo


class LoteLibertadores112(unittest.TestCase):
    def test_c2192_ataque_solo_duplica_y_muere_en_fase_final(self):
        g, arturo = _base()
        self.assertTrue(C.keywords_con_auras(g, arturo) & KW_FURIA)
        g._declarar_ataque([arturo.uid])
        self.assertEqual(g.fuerza_efectiva(arturo), 8)
        g._disparar_ventana("fase_final")
        self.assertIs(arturo.zona, Zone.CEMENTERIO)

    def test_c2192_no_duplica_si_no_ataca_solo(self):
        g, arturo = _base()
        otro = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        otro.turno_entrada_juego = g.state.turno - 1
        g._declarar_ataque([arturo.uid, otro.uid])
        self.assertEqual(g.fuerza_efectiva(arturo), 4)

    def test_c2192_salida_de_otro_aliado_baraja_coste_3(self):
        g, _arturo = _base()
        otro = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.destruir(otro)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    def test_c2192_dano_de_aliado_baraja_coste_3(self):
        g, _arturo = _base()
        objetivo = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.disparar_observadores_dano_aliado(P0)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    def test_c2192_una_vez_por_turno_entre_salida_y_dano(self):
        g, _arturo = _base()
        otro = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.destruir(otro)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        antes = len(g.state.log.events)
        g.disparar_observadores_dano_aliado(P0)
        self.assertFalse(g.elecciones)
        self.assertFalse(any(e.tipo == "dano_aliado_dispara"
                             for e in g.state.log.events[antes:]))

    def test_c2192_configuracion(self):
        e = entrada_de_libertadores(2192)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["programa"][0]["condiciones"][0]["tipo"],
                         "ataca_solo")
        claves = [p["clave"] for p in e["programa"][1:]]
        self.assertEqual(len(set(claves)), 1)


if __name__ == "__main__":
    unittest.main()
