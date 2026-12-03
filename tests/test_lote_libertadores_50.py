"""Lote 50 de Libertadores: Cañón Naval."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores50(unittest.TestCase):
    def _canon(self, g, jugador=P0):
        portador = colocar_libertadores(g, jugador, 2001, Zone.LINEA_DEFENSA)
        canon = colocar_libertadores(g, jugador, 2200, Zone.LINEA_APOYO)
        portador.armas.append(canon.uid)
        return portador, canon

    # ------------------------------------------------------------ 2200
    def test_c2200_portador_mas2_e_imbloqueable(self):
        g = partida_libertadores(1)
        portador, _ = self._canon(g)
        self.assertEqual(g.fuerza_efectiva(portador), 5 + 2)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_IMBLOQUEABLE)

    def test_c2200_activada_bota_cinco_y_destierra_tres(self):
        g = partida_libertadores(1)
        _, canon = self._canon(g)
        for _ in range(8):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        cementerio = [colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
                      for _ in range(4)]
        for _ in range(3):
            colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)
        accion = next(a for a in activaciones_libertadores(g, canon)
                      if a.objetivo == 0)
        g.aplicar(accion)
        responder_libertadores(g, elegir=[c.uid for c in cementerio])
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 3)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 1)
        # 3 iniciales + 5 Botadas del Castillo.
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 8)

    def test_c2200_salida_tambien_bota_y_destierra(self):
        g = partida_libertadores(1)
        _, canon = self._canon(g)
        for _ in range(8):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        otro = colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)
        g.destruir_varias([canon], razon="destruida")
        responder_libertadores(g, opcion="rival", elegir=[otro.uid])
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 3)
        self.assertIs(otro.zona, Zone.DESTIERRO)

    def test_c2200_fase_final_bota_dos_y_agrupa_un_oro(self):
        g = partida_libertadores(1)
        _, canon = self._canon(g)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        oro = colocar_libertadores(g, P0, 2035, Zone.ORO_PAGADO)
        g.disparar_evento_lote("fase_final", (canon,))
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 2)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c2200_configuracion(self):
        e = entrada_de_libertadores(2200)
        self.assertEqual(e["continuas"][0]["ambito"], "portador")
        self.assertEqual(len(e["activadas"][0]["opciones"]), 2)
        self.assertEqual(e["programa"][1]["evento"], "fase_final")


if __name__ == "__main__":
    unittest.main()
