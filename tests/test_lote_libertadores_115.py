"""Lote 115 de Libertadores: Rey de Amarillo (2243)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, relleno_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


def _base():
    g = partida_libertadores(1)
    relleno_libertadores(g, P0, Zone.CASTILLO, 8)
    relleno_libertadores(g, P1, Zone.CASTILLO, 8)
    rey = colocar_libertadores(g, P0, 2243, Zone.LINEA_DEFENSA)
    sac = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, rey, sac


class LoteLibertadores115(unittest.TestCase):
    def test_c2243_etb_busca_por_aliados_mas_uno(self):
        g = partida_libertadores(1)
        rey = colocar_libertadores(g, P0, 2243, Zone.MANO)
        colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        relleno_libertadores(g, P0, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(rey.uid))
        g.aplicar(Action.elegir_opcion("propio"))
        eleccion = g.elecciones[0]
        # Rey + dos Aliados = 3 Aliados, mas una = 4 cartas.
        self.assertEqual(eleccion.maximo, 4)
        g.aplicar(Action.elegir_cartas(tuple(eleccion.candidatos[:4])))
        self.assertEqual(len(g.state.jugadores[P0].destierro), 4)

    def test_c2243_sacrifica_para_silenciar_coste_3(self):
        g, rey, sac = _base()
        obj = colocar_libertadores(g, P1, 2003, Zone.LINEA_DEFENSA)
        acc = [a for a in activaciones_libertadores(g, rey)
               if a.uids == (sac.uid,) and a.objetivo == 0]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        g.aplicar(Action.elegir_cartas((obj.uid,)))
        self.assertIs(sac.zona, Zone.CEMENTERIO)
        self.assertIs(rey.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(C.silenciada(g, obj))

    def test_c2243_sacrifica_para_robar_dos(self):
        g, rey, sac = _base()
        mano_antes = len(g.state.jugadores[P0].mano)
        acc = [a for a in activaciones_libertadores(g, rey)
               if a.uids == (sac.uid,) and a.objetivo == 1]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        self.assertIs(sac.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)
        # El grupo de limite comparte el uso entre silenciar y robar.
        self.assertFalse([a for a in activaciones_libertadores(g, rey)
                          if a.objetivo in (0, 1)])

    def test_c2243_configuracion(self):
        e = entrada_de_libertadores(2243)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["programa"][0]["evento"], "etb")
        activadas = e["activadas"]
        self.assertEqual(activadas[0]["grupo_limite"],
                         activadas[1]["grupo_limite"])
        self.assertEqual(activadas[0]["coste"]["accion"], "destruir")


if __name__ == "__main__":
    unittest.main()
