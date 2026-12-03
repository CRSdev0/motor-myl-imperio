"""Lote 47 de Libertadores: Recta Provincia, Rosa Pincheira y Makemake."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    jugar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores47(unittest.TestCase):
    # ------------------------------------------------------------ 2026
    def test_c2026_etb_roba_dos(self):
        g = partida_libertadores(1)
        recta = colocar_libertadores(g, P0, 2026, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, recta)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2026_busqueda_oponente_destierra_dos_y_baraja_cementerios(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2026, Zone.LINEA_DEFENSA)
        voladora = colocar_libertadores(g, P0, 2027, Zone.CEMENTERIO)
        buscada = colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        otro = colocar_libertadores(g, P0, 2057, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        cementerio = [colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO),
                      colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)]
        g.state.oro_de_prueba(P0)
        g.aplicar(activaciones_libertadores(g, voladora)[0])
        responder_libertadores(g, aceptar=True,
                               elegir=[buscada.uid, otro.uid]
                               + [c.uid for c in cementerio])
        # 4 - 2 desterradas + 1 barajada desde su Cementerio.
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 3)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 0)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 0)

    def test_c2026_configuracion(self):
        e = entrada_de_libertadores(2026)
        self.assertEqual(e["programa"][0]["v"], "robar")
        self.assertEqual(e["programa"][1]["cuando"]["jugador"], "cualquiera")
        self.assertTrue(e["programa"][1]["opcional"])

    # ------------------------------------------------------------ 2102
    def test_c2102_etb_busca_pincheira(self):
        g = partida_libertadores(1)
        rosa = colocar_libertadores(g, P0, 2102, Zone.MANO)
        pincheira = colocar_libertadores(g, P0, 2142, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, rosa)
        responder_libertadores(g, elegir=[pincheira.uid])
        self.assertIs(pincheira.zona, Zone.MANO)

    def test_c2102_destierra_cementerio_y_oponente_bota_cuatro(self):
        g = partida_libertadores(1)
        rosa = colocar_libertadores(g, P0, 2102, Zone.LINEA_DEFENSA)
        desterrada = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        for _ in range(6):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, rosa)[0])
        responder_libertadores(g, elegir=[desterrada.uid])
        self.assertIs(desterrada.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 2)

    def test_c2102_configuracion(self):
        e = entrada_de_libertadores(2102)
        self.assertEqual(e["programa"][0]["params"]["filtro"],
                         "nombre_pincheira")
        self.assertEqual(e["activadas"][0]["coste"]["accion"], "desterrar")


    # ------------------------------------------------------------ 2228
    def test_c2228_etb_baraja_oponentes_no_oro_y_roba_dos(self):
        g = partida_libertadores(1)
        makemake = colocar_libertadores(g, P0, 2228, Zone.MANO)
        aliado = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        totem = colocar_libertadores(g, P1, 2162, Zone.LINEA_APOYO)
        oro = colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, makemake)
        self.assertIs(aliado.zona, Zone.CASTILLO)
        self.assertIs(totem.zona, Zone.CASTILLO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2228_comienzo_turno_baraja_mano_genera_oro_y_baraja_cementerios(self):
        g = partida_libertadores(1)
        makemake = colocar_libertadores(g, P0, 2228, Zone.LINEA_DEFENSA)
        en_mano = colocar_libertadores(g, P0, 2001, Zone.MANO)
        cementerio = [colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO),
                      colocar_libertadores(g, P1, 2057, Zone.CEMENTERIO),
                      colocar_libertadores(g, P0, 2035, Zone.CEMENTERIO)]
        g.disparar_evento_lote("comienzo_turno", (makemake,))
        responder_libertadores(g, aceptar=True, opcion="barajar",
                               elegir=[en_mano.uid]
                               + [c.uid for c in cementerio])
        self.assertIs(en_mano.zona, Zone.CASTILLO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 0)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 0)

    def test_c2228_configuracion(self):
        e = entrada_de_libertadores(2228)
        self.assertEqual(e["programa"][0]["pasos"][0]["params"]["filtro"],
                         "no_oro")
        self.assertEqual(e["programa"][1]["turno"], "ambos")
        self.assertEqual(len(e["programa"][1]["modos_declaracion"]), 2)


if __name__ == "__main__":
    unittest.main()
