"""Lote 68 de Libertadores: Salitre."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    poner_oro_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores68(unittest.TestCase):
    def test_c2194_etb_roba_dos_y_baraja_una(self):
        g = partida_libertadores(1)
        salitre = colocar_libertadores(g, P0, 2194, Zone.MANO)
        colocar_libertadores(g, P0, 2018, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        poner_oro_libertadores(g, salitre)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2194_permite_poner_oro_desde_cementerio(self):
        g = partida_libertadores(1)
        oro = colocar_libertadores(g, P0, 2035, Zone.CEMENTERIO)
        self.assertFalse(g._puede_poner_oro_desde_cementerio(oro, P0))
        colocar_libertadores(g, P0, 2194, Zone.LINEA_APOYO)
        self.assertTrue(g._puede_poner_oro_desde_cementerio(oro, P0))

    def test_c2194_oro_destruido_se_baraja(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2194, Zone.LINEA_APOYO)
        oro = colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
        g.destruir_varias([oro], razon="destruida")
        g.despachar_cementerio_pendientes()
        responder_libertadores(g)
        self.assertIs(oro.zona, Zone.CASTILLO)
        self.assertEqual(oro.owner, P1)

    def test_c2194_oros_indesterrables(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2194, Zone.LINEA_APOYO)
        oro = colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
        self.assertTrue(C.prohibido_por_verbo(g, oro, "ser_desterrado"))

    def test_c2194_configuracion(self):
        e = entrada_de_libertadores(2194)
        self.assertEqual(e["programa"][1]["cuando"]["tipos"], ["oro"])
        self.assertEqual(e["programa"][1]["cuando"]["causa"], "destruida")
        self.assertEqual(e["continuas"][0]["efectos"][0]["tipo"],
                         "permite_oro_cementerio")
        self.assertEqual(e["restricciones"][0]["prohibe"], "ser_desterrado")


if __name__ == "__main__":
    unittest.main()
