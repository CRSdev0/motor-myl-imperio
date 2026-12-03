"""Lote 105 de Libertadores: Fuerte de Niebla."""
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
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores105(unittest.TestCase):
    def test_c2123_portadores_ganan_furia(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2123, Zone.LINEA_APOYO)
        portador = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2159, Zone.LINEA_DEFENSA)
        portador.armas.append(arma.uid)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_FURIA)

    def test_c2123_genera_oro_y_busca_arma(self):
        g = partida_libertadores(1)
        fuerte = colocar_libertadores(g, P0, 2123, Zone.LINEA_APOYO)
        arma = colocar_libertadores(g, P0, 2159, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        acc = activaciones_libertadores(g, fuerte)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g, elegir=[arma.uid])
        self.assertIs(arma.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c2123_opciones_de_prevencion(self):
        e = entrada_de_libertadores(2123)
        opciones = e["activadas"][0]["opciones"]
        self.assertEqual([o["id"] for o in opciones], ["descartar", "destruir"])
        for op in opciones:
            self.assertEqual(op["respuesta"]["categoria"], "prevenir")
            self.assertEqual(op["objetivos_declaracion"][0]["filtro"],
                             "copia_de_fuerte_de_niebla")

    def test_c2123_configuracion(self):
        e = entrada_de_libertadores(2123)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["continuas"][0]["filtro"], {"portando_arma": True})
        self.assertTrue(e["activadas"][1]["una_vez_por_turno"])


if __name__ == "__main__":
    unittest.main()
