"""Lote 82 de Libertadores: Águeda Monasterio (cierre del parcial)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores82(unittest.TestCase):
    def test_c2108_desterrar_de_la_mano_como_coste(self):
        g = partida_libertadores(1)
        agueda = colocar_libertadores(g, P0, 2108, Zone.LINEA_DEFENSA)
        pago = colocar_libertadores(g, P0, 2018, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.habilidad(agueda.uid, 0, seleccion=[pago.uid]))
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertIs(pago.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c2108_desterrar_de_la_mesa_como_coste(self):
        g = partida_libertadores(1)
        agueda = colocar_libertadores(g, P0, 2108, Zone.LINEA_DEFENSA)
        pago = colocar_libertadores(g, P0, 2048, Zone.LINEA_APOYO)
        objetivo = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.habilidad(agueda.uid, 0, seleccion=[pago.uid]))
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertIs(pago.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c2108_desterrada_por_aliado_baraja_y_destierra(self):
        g = partida_libertadores(1)
        agueda = colocar_libertadores(g, P0, 2108, Zone.LINEA_DEFENSA)
        causa = colocar_libertadores(g, P0, 2048, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        g.state.tp = TP.VIGILIA_LIBRE
        E.desterrar(g, P0, carta=agueda.uid, fuente=causa)
        responder_libertadores(g)
        self.assertIs(agueda.zona, Zone.DESTIERRO)
        movidas = [e for e in g.state.log.events
                   if e.tipo == "mover"
                   and e.datos.get("razon") in ("barajada", "desterrada")]
        self.assertTrue(movidas)

    def test_c2108_no_dispara_si_la_causa_no_es_aliado(self):
        g = partida_libertadores(1)
        agueda = colocar_libertadores(g, P0, 2108, Zone.LINEA_DEFENSA)
        causa = colocar_libertadores(g, P0, 2013, Zone.LINEA_APOYO)  # Tótem
        for _ in range(3):
            colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        E.desterrar(g, P0, carta=agueda.uid, fuente=causa)
        responder_libertadores(g)
        self.assertIs(agueda.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 3)

    def test_c2108_configuracion(self):
        e = entrada_de_libertadores(2108)
        self.assertTrue(e["completo_carta"])
        coste = e["activadas"][0]["coste"]
        self.assertEqual(coste["accion"], "desterrar")
        self.assertTrue(coste["o_en_juego"])
        self.assertEqual(e["programa"][0]["cuando"]["fuente_tipo"], "aliado")


if __name__ == "__main__":
    unittest.main()
