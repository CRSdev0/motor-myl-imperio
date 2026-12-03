"""Lote 89 de Libertadores: Patria Vieja."""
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
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, poner_oro_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores89(unittest.TestCase):
    def test_c2206_vigilia_mira_tope_y_pone_oro_en_reserva(self):
        g = partida_libertadores(1)
        patria = colocar_libertadores(g, P0, 2206, Zone.RESERVA_ORO)
        objetivo = colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        for _ in range(5):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertTrue(activaciones_libertadores(g, patria))
        self.assertTrue(activaciones_libertadores(g, patria))
        g.aplicar(activaciones_libertadores(g, patria)[0])
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.RESERVA_ORO)

    def test_c2206_no_se_ofrece_si_ya_puso_oro(self):
        g = partida_libertadores(1)
        patria = colocar_libertadores(g, P0, 2206, Zone.RESERVA_ORO)
        oro = colocar_libertadores(g, P0, 2035, Zone.MANO)
        poner_oro_libertadores(g, oro)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones_libertadores(g, patria), [])

    def test_c2206_no_toma_oro_fuera_del_tope(self):
        g = partida_libertadores(1)
        patria = colocar_libertadores(g, P0, 2206, Zone.RESERVA_ORO)
        for _ in range(6):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        fuera = colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        if activaciones_libertadores(g, patria):
            g.aplicar(activaciones_libertadores(g, patria)[0])
            responder_libertadores(g)
        self.assertIs(fuera.zona, Zone.CASTILLO)

    def test_c2206_aliados_coste_1_o_mas_mas_fuerza(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2206, Zone.RESERVA_ORO)
        caro = colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        barato = colocar_libertadores(g, P0, 2090, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(caro), 3)
        self.assertEqual(g.fuerza_efectiva(barato), 1)

    def test_c2206_bloqueador_no_es_destruido(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2206, Zone.RESERVA_ORO)
        bloqueador = colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        atacante = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g._declarar_ataque([atacante.uid])
        g._declarar_bloqueo([(bloqueador.uid, atacante.uid)])
        plan = g._plan_dano_combate(registrar=False)
        destruidos = {c.uid for c in plan["plan_destruir"]}
        self.assertNotIn(bloqueador.uid, destruidos)
        self.assertTrue(C.no_destruido_al_bloquear(g, bloqueador))

    def test_c2206_configuracion(self):
        e = entrada_de_libertadores(2206)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["activadas"][0]["momentos"], ["vigilia_propia"])
        self.assertEqual(e["activadas"][0]["programa"][0]["params"]["tope"], 6)
        self.assertEqual(e["continuas"][0]["filtro"], {"coste_min": 1})
        self.assertEqual(e["restricciones"][0]["prohibe"], "ser_cancelado")


if __name__ == "__main__":
    unittest.main()
