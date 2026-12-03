"""Lote 94 de Libertadores: Brown Bess."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone, efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores94(unittest.TestCase):
    def _partida(self):
        g = partida_libertadores(1)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        return g

    def test_c2119_portador_gana_dos(self):
        g = self._partida()
        portador = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        brown = colocar_libertadores(g, P0, 2119, Zone.LINEA_DEFENSA)
        portador.armas.append(brown.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 5)

    def test_c2119_al_jugarlo_dispara_fuerza_permanente(self):
        g = self._partida()
        aliado = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        brown = colocar_libertadores(g, P0, 2119, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(brown.uid, aliado.uid))
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(brown.zona, Zone.LINEA_APOYO)
        self.assertEqual(g.fuerza_efectiva(aliado), 6)

    def test_c2119_otra_arma_jugada_dispara(self):
        g = self._partida()
        portador = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        brown = colocar_libertadores(g, P0, 2119, Zone.LINEA_DEFENSA)
        portador.armas.append(brown.uid)
        otro_portador = colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        otra = colocar_libertadores(g, P0, 2159, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(otra.uid, otro_portador.uid))
        responder_libertadores(g, elegir=[portador.uid])
        self.assertEqual(g.fuerza_efectiva(portador), 6)

    def test_c2119_cambio_de_portador_dispara(self):
        g = self._partida()
        portador = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        nuevo = colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        brown = colocar_libertadores(g, P0, 2119, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2159, Zone.LINEA_DEFENSA)
        portador.armas.extend([brown.uid, arma.uid])
        self.assertEqual(E.cambiar_portador(
            g, P0, carta=arma.uid, portador=nuevo.uid), [arma.uid])
        responder_libertadores(g, elegir=[portador.uid])
        self.assertEqual(g.fuerza_efectiva(portador), 6)

    def test_c2119_configuracion(self):
        e = entrada_de_libertadores(2119)
        self.assertTrue(e["completo_carta"])
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["entrada", "cambio_portador"])
        self.assertEqual(e["continuas"][0]["efectos"][0]["valor"], 2)


if __name__ == "__main__":
    unittest.main()
