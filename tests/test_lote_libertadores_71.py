"""Lote 71 de Libertadores: Plaza de Armas - SP y Mariano Osorio."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activar_libertadores, colocar_libertadores,
    entrada_de_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores71(unittest.TestCase):
    # ------------------------------------------------------------ 2184
    def test_c2184_no_anulado_ni_cancelado(self):
        g = partida_libertadores(1)
        plaza = colocar_libertadores(g, P0, 2184, Zone.LINEA_DEFENSA)
        self.assertTrue(C.prohibido_por_verbo(g, plaza, "ser_anulado"))
        # Nombre de prueba historico. Errata julio 2026 p16 item30,
        # LTD 175 SP: no puede ser Anulado, pero no inmuniza su ETB.
        self.assertFalse(C.prohibido_por_verbo(g, plaza, "ser_cancelado"))

    def test_c2184_no_puedes_controlar_mas_copias(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2184, Zone.LINEA_DEFENSA)
        otra = colocar_libertadores(g, P0, 2184, Zone.MANO)
        self.assertFalse(g.puede_jugar_carta(P0, otra)[0])
        self.assertTrue(g.puede_jugar_carta(P1, otra)[0])

    def test_c2184_nombra_tipo_y_lo_recarga_mientras_este_en_juego(self):
        g = partida_libertadores(1)
        plaza = colocar_libertadores(g, P0, 2184, Zone.LINEA_APOYO)
        arma = colocar_libertadores(g, P0, 2031, Zone.MANO)
        self.assertEqual(g.coste_adicional_total(arma, P0), 0)
        g.disparar_evento_lote("etb", (plaza,))
        responder_libertadores(g, opcion="Arma")
        self.assertEqual(g.coste_adicional_total(arma, P0), 1)
        self.assertEqual(g.coste_adicional_total(arma, P1), 1)
        plaza.zona = Zone.CEMENTERIO
        self.assertEqual(g.coste_adicional_total(arma, P0), 0)

    def test_c2184_solo_ofrece_tipos_que_no_sean_oro_ni_aliado(self):
        g = partida_libertadores(1)
        plaza = colocar_libertadores(g, P0, 2184, Zone.LINEA_APOYO)
        g.disparar_evento_lote("etb", (plaza,))
        e = g.elecciones[0]
        self.assertEqual(set(e.opciones), {"Tótem", "Arma", "Talismán"})

    def test_c2184_aliados_que_controlas_ganan_1(self):
        g = partida_libertadores(1)
        aliado = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        base = g.fuerza_efectiva(aliado)
        colocar_libertadores(g, P0, 2184, Zone.LINEA_APOYO)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 1)

    # ------------------------------------------------------------ 2023
    def test_c2023_etb_muestra_dos_y_convierte_un_oro(self):
        g = partida_libertadores(1)
        mariano = colocar_libertadores(g, P0, 2023, Zone.LINEA_DEFENSA)
        a = colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        b = colocar_libertadores(g, P0, 2031, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        oro = colocar_libertadores(g, P1, 2035, Zone.RESERVA_ORO)
        g.disparar_evento_lote("etb", (mariano,))
        responder_libertadores(g)
        mano = {c.uid for c in g.state.jugadores[P0].zona(Zone.MANO)}
        self.assertTrue({a.uid, b.uid} <= mano)
        self.assertTrue(C.silenciada(g, oro))

    def test_c2023_sin_aliado_ni_arma_no_convierte_oro(self):
        g = partida_libertadores(1)
        mariano = colocar_libertadores(g, P0, 2023, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2013, Zone.CASTILLO)   # Tótem
        colocar_libertadores(g, P0, 2010, Zone.CASTILLO)   # Talismán
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        oro = colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        g.disparar_evento_lote("etb", (mariano,))
        responder_libertadores(g)
        self.assertFalse(C.silenciada(g, oro))

    def test_c2023_activada_destierra_hasta_tres_del_cementerio_rival(self):
        g = partida_libertadores(1)
        mariano = colocar_libertadores(g, P0, 2023, Zone.LINEA_DEFENSA)
        cuerpo = [colocar_libertadores(g, P1, 2018, Zone.CEMENTERIO)
                  for _ in range(4)]
        activar_libertadores(g, mariano, 0, *[c.uid for c in cuerpo[:3]])
        self.assertEqual(
            len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 3)
        self.assertEqual(
            len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 1)

    def test_c2023_configuracion(self):
        e = entrada_de_libertadores(2023)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["programa"][0]["pasos"][0]["params"]["n"], 2)
        self.assertEqual(
            e["activadas"][0]["momentos"],
            ["vigilia_propia", "fase_final_propia"])
        e2184 = entrada_de_libertadores(2184)
        self.assertTrue(e2184["unica_en_juego"])
        self.assertEqual(
            e2184["programa"][0]["params"]["duracion"], "mientras_en_juego")


if __name__ == "__main__":
    unittest.main()
