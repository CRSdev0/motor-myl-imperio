"""Lote 83 de Libertadores: Héroes de la Concepción."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores83(unittest.TestCase):
    def test_c2191_baraja_una_carta_de_coste_3_o_menos(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2191, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(talisman.uid))
        responder_libertadores(g, opcion="barajar", elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)

    def test_c2191_exhumar_impresa(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2191, Zone.CEMENTERIO)
        self.assertTrue(g._tiene_exhumar(talisman))

    def test_c2191_el_modo_redirigir_solo_ofrece_respuesta(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2191, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(talisman.uid))
        # Fuera de una ventana de respuesta, el unico modo legal es barajar.
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertFalse(any(e.tipo == "redirigir"
                             for e in g.state.log.events))

    def test_c2191_configuracion(self):
        e = entrada_de_libertadores(2191)
        self.assertTrue(e["completo_carta"])
        rt = e["resolucion_talisman"]
        self.assertEqual(rt["destino_final"], "cementerio")
        self.assertEqual([m["id"] for m in rt["modos_declaracion"]],
                         ["redirigir", "barajar"])
        self.assertEqual(rt["modos_declaracion"][0]["respuesta"]["categoria"],
                         "redirigir")


if __name__ == "__main__":
    unittest.main()
