"""Lote 109 de Libertadores: El Cuero (2047)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, relleno_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


def _partida_cuero(*, mano=True, aliado=True):
    g = partida_libertadores(1)
    relleno_libertadores(g, P0, Zone.CASTILLO, 8)
    relleno_libertadores(g, P1, Zone.CASTILLO, 12)
    cuero = colocar_libertadores(g, P0, 2047, Zone.MANO)
    sacrificable = colocar_libertadores(g, P0, 2001, Zone.MANO) if mano else None
    presa = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA) if aliado else None
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    g.state.oro_de_prueba(P0)
    return g, cuero, sacrificable, presa


class LoteLibertadores109(unittest.TestCase):
    def test_c2047_descuenta_descartando_una_carta(self):
        g, cuero, sacrificable, _presa = _partida_cuero()
        g.aplicar(Action.jugar(cuero.uid))
        self.assertTrue(g.elecciones)
        self.assertEqual((g.elecciones[0].minimo, g.elecciones[0].maximo),
                         (0, 1))
        g.aplicar(Action.elegir_cartas((sacrificable.uid,)))
        responder_libertadores(g)
        self.assertIs(cuero.zona, Zone.LINEA_DEFENSA)
        self.assertIs(sacrificable.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 0)

    def test_c2047_descuenta_destruyendo_una_carta(self):
        g, cuero, _sacrificable, presa = _partida_cuero(mano=False)
        g.aplicar(Action.jugar(cuero.uid))
        # Sin cartas en la Mano, la unica via es Destruir; solo una carta.
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].opciones, ("1",))
        g.aplicar(Action.elegir_opcion("1"))
        responder_libertadores(g)
        self.assertIs(cuero.zona, Zone.LINEA_DEFENSA)
        self.assertIs(presa.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 0)

    def test_c2047_bota_por_fuerza_al_jugador_elegido(self):
        for indice, victima in ((0, P0), (1, P1)):
            g = partida_libertadores(1)
            cuero = colocar_libertadores(g, P0, 2047, Zone.LINEA_DEFENSA)
            fuerte = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
            colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
            relleno_libertadores(g, P0, Zone.CASTILLO, 8)
            relleno_libertadores(g, P1, Zone.CASTILLO, 12)
            g.state.turno_de = g.state.activo = P0
            g.state.inactivo = P1
            g.state.tp = TP.VIGILIA_LIBRE
            antes = len(g.state.jugadores[victima].castillo)
            acc = activaciones_libertadores(g, cuero)
            g.aplicar(acc[indice])
            responder_libertadores(g, elegir=[fuerte.uid])
            self.assertEqual(len(g.state.jugadores[victima].castillo),
                             antes - g.fuerza_efectiva(fuerte))

    def test_c2047_demas_aliados_son_imbloqueables(self):
        g = partida_libertadores(1)
        cuero = colocar_libertadores(g, P0, 2047, Zone.LINEA_DEFENSA)
        otro = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, otro) & KW_IMBLOQUEABLE)
        self.assertFalse(C.keywords_con_auras(g, cuero) & KW_IMBLOQUEABLE)

    def test_c2047_configuracion(self):
        e = entrada_de_libertadores(2047)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["reduccion_por_descarte"],
                         {"n": 1, "por_carta": 2})
        self.assertEqual(e["reduccion_por_destruir"]["n"], 1)
        self.assertEqual(e["reduccion_por_destruir"]["por_carta"], 2)
        self.assertEqual(e["continuas"][0]["excluye_fuente"], True)
        self.assertTrue(e["activadas"][0]["una_vez_por_turno"])


if __name__ == "__main__":
    unittest.main()
