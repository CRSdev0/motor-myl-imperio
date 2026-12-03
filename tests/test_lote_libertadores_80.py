"""Lote 80 de Libertadores: Rey del Disfraz y Águeda Monasterio."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores,
    jugar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores80(unittest.TestCase):
    # ------------------------------------------------------------ 2041
    def test_c2041_gratis_si_el_rival_jugo_un_aliado_de_coste_0(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2041, Zone.MANO)
        g.state.turno = 5
        g.state.turno_de = g.state.activo = P0
        g.state.registrar_historial(P1, "jugada", tipo_carta="aliado", coste=0)
        self.assertEqual(g.coste_efectivo(talisman, jugador=P0), 0)

    def test_c2041_gratis_si_el_rival_jugo_un_aliado_sin_pagar(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2041, Zone.MANO)
        g.state.turno = 5
        g.state.turno_de = g.state.activo = P0
        g.state.registrar_historial(
            P1, "jugada_sin_coste", tipo_carta="aliado")
        self.assertEqual(g.coste_efectivo(talisman, jugador=P0), 0)

    def test_c2041_sin_historial_cuesta_su_coste(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2041, Zone.MANO)
        g.state.turno = 5
        g.state.turno_de = g.state.activo = P0
        self.assertEqual(g.coste_efectivo(talisman, jugador=P0), 1)

    def test_c2041_destruye_todas_las_cartas_de_coste_0(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2041, Zone.MANO)
        mio = colocar_libertadores(g, P0, 2077, Zone.LINEA_APOYO)
        suyo = colocar_libertadores(g, P1, 2077, Zone.LINEA_APOYO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(talisman.uid))
        responder_libertadores(g, opcion="destruir_coste_0")
        self.assertIs(mio.zona, Zone.CEMENTERIO)
        self.assertIs(suyo.zona, Zone.CEMENTERIO)

    def test_c2041_destierra_una_carta_de_coste_3_o_mas(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2041, Zone.MANO)
        victima = colocar_libertadores(g, P1, 2003, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(talisman.uid))
        responder_libertadores(g, opcion="desterrar", elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.DESTIERRO)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)

    def test_c2041_configuracion(self):
        e = entrada_de_libertadores(2041)
        self.assertTrue(e["completo_carta"])
        self.assertIn("fase_final_propia",
                      e["resolucion_talisman"]["momentos"])
        self.assertEqual([m["id"] for m in
                          e["resolucion_talisman"]["modos_declaracion"]],
                         ["desterrar", "destruir_coste_0"])
        self.assertEqual(e["coste_propio"][0]["efecto"], "reducir")

if __name__ == "__main__":
    unittest.main()
