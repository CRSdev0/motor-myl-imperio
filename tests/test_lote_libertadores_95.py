"""Lote 95 de Libertadores: Tapati (cierre de la parcial)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, jugar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores95(unittest.TestCase):
    def test_c2232_anulado_agrupa_y_busca(self):
        e = entrada_de_libertadores(2232)
        self.assertEqual([p["v"] for p in e["al_ser_anulado"]],
                         ["agrupar", "buscar"])

    def test_c2232_destierra_las_cartas_en_juego_que_no_sean_oro(self):
        g = partida_libertadores(1)
        tapati = colocar_libertadores(g, P0, 2232, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        rival = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        oro = colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        jugar_libertadores(g, tapati)
        responder_libertadores(g)
        self.assertIs(aliado.zona, Zone.DESTIERRO)
        self.assertIs(rival.zona, Zone.DESTIERRO)
        self.assertIn(oro.zona, (Zone.RESERVA_ORO, Zone.ORO_PAGADO))

    def test_c2232_reparte_barajar_y_desterrar(self):
        g = partida_libertadores(1)
        tapati = colocar_libertadores(g, P0, 2232, Zone.MANO)
        colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        barajada = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        desterrada = colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        jugar_libertadores(g, tapati)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas((barajada.uid,)))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((desterrada.uid,)))
        responder_libertadores(g)
        self.assertIs(barajada.zona, Zone.CASTILLO)
        self.assertIs(desterrada.zona, Zone.DESTIERRO)

    def test_c2232_configuracion(self):
        e = entrada_de_libertadores(2232)
        self.assertTrue(e["completo_carta"])
        repartir = next(p for p in e["resolucion_talisman"]["programa"]
                        if p.get("op") == "repartir")
        self.assertEqual(repartir["n"]["tipo"], "resultado_paso")
        self.assertEqual(repartir["n"]["multiplicador"], 2)
        self.assertEqual([v["v"] for v in repartir["verbos"]],
                         ["barajar", "desterrar"])


if __name__ == "__main__":
    unittest.main()
