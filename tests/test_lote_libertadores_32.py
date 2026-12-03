"""Lote 32 de Libertadores: Arco Patagón y La Lola."""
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
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    eventos_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores32(unittest.TestCase):
    # ------------------------------------------------------------ 2211
    def test_c2211_portador_mas1_y_furia(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2211, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 5 + 1)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_FURIA)

    def test_c2211_salida_roba_dos(self):
        g = partida_libertadores(1)
        arma = colocar_libertadores(g, P0, 2211, Zone.LINEA_APOYO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.destruir_varias([arma], razon="destruida")
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 2])

    def test_c2211_destruye_aliado_y_baraja(self):
        g = partida_libertadores(1)
        arma = colocar_libertadores(g, P0, 2211, Zone.LINEA_APOYO)
        sacrificio = colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P1, 2022, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones_libertadores(g, arma)[0])
        responder_libertadores(g, elegir=[objetivo.uid, sacrificio.uid])
        self.assertIs(sacrificio.zona, Zone.CEMENTERIO)
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    # ------------------------------------------------------------ 2152
    def test_c2152_destierra_por_fuerza_de_dos_aliados(self):
        g = partida_libertadores(1)
        lola = colocar_libertadores(g, P0, 2152, Zone.LINEA_DEFENSA)
        a1 = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        a2 = colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        for _ in range(10):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.disparar_evento_lote("etb", (lola,))
        responder_libertadores(g, elegir=[a1.uid, a2.uid])
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 3)
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 2])

    def test_c2152_entrada_del_catalogo(self):
        e = entrada_de_libertadores(2152)
        self.assertEqual(e["programa"][0]["evento"], "etb")


if __name__ == "__main__":
    unittest.main()
