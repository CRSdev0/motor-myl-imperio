"""Lote 100 de Libertadores: Paula Jaraquemada."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores100(unittest.TestCase):
    def test_c2063_coste_reducido_al_comienzo_del_bloqueo(self):
        g = partida_libertadores(1)
        paula = colocar_libertadores(g, P0, 2063, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(g.coste_efectivo(paula, jugador=P0), 2)
        g.state.ventana_fase = "bloqueo"
        self.assertEqual(g.coste_efectivo(paula, jugador=P0), 1)

    def test_c2063_no_aliado_ni_arma_cuesta_mas(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2063, Zone.LINEA_DEFENSA)
        totem = colocar_libertadores(g, P0, 2202, Zone.LINEA_APOYO)
        aliado = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        self.assertEqual(C.recargos_jugar(g, totem, P0), 1)
        self.assertEqual(C.recargos_jugar(g, aliado, P0), 0)

    def test_c2063_oponente_en_tu_vigilia_cuesta_mas(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2063, Zone.LINEA_DEFENSA)
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.turno_de = P0
        self.assertEqual(g.recargo_por_fase(P1, "jugar"), 1)
        g.state.turno_de = P1
        self.assertEqual(g.recargo_por_fase(P1, "jugar"), 0)

    def test_c2063_configuracion(self):
        e = entrada_de_libertadores(2063)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["momentos_jugar"], ["bloqueo_defensor"])
        coste = e["coste_propio"][0]
        self.assertEqual(coste["condicion"],
                         {"tipo": "en_ventana", "ventana": "bloqueo"})
        self.assertEqual(len(e["continuas"]), 2)


if __name__ == "__main__":
    unittest.main()
