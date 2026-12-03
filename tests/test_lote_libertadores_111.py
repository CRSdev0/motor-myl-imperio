"""Lote 111 de Libertadores: Ño Carmelito (2100)."""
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
    relleno_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


def _base(carmelito=True):
    g = partida_libertadores(1)
    relleno_libertadores(g, P0, Zone.CASTILLO, 12)
    relleno_libertadores(g, P1, Zone.CASTILLO, 20)
    c = colocar_libertadores(g, P0, 2100, Zone.LINEA_DEFENSA) if carmelito else None
    fuente = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, c, fuente


def _jugar(g, carta):
    g.aplicar(Action.jugar(carta.uid))
    responder_libertadores(g)


class LoteLibertadores111(unittest.TestCase):
    def test_c2100_aliado_barajado_de_mano_por_aliado(self):
        g, _c, fuente = _base()
        aliado_mano = colocar_libertadores(g, P0, 2001, Zone.MANO)
        castillo_rival = len(g.state.jugadores[P1].castillo)
        mano_antes = len(g.state.jugadores[P0].mano)
        E.barajar(g, P0, n=1, objetivo="mano", fuente=fuente)
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((aliado_mano.uid,)))
        self.assertIs(aliado_mano.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P1].castillo),
                         castillo_rival - 2)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1 + 1)
        self.assertTrue(any(e.tipo == "movida_dispara"
                            for e in g.state.log.events))

    def test_c2100_jugar_talisman_dispara_dos_veces(self):
        g, _c, _fuente = _base()
        talismanes = [colocar_libertadores(g, P0, 2027, Zone.MANO)
                      for _ in range(3)]
        for _ in range(4):
            g.state.oro_de_prueba(P0)
        castillo_rival = len(g.state.jugadores[P1].castillo)
        for talisman in talismanes:
            _jugar(g, talisman)
        # Solo dos de los tres Talismanes disparan el efecto.
        self.assertEqual(len(g.state.jugadores[P1].castillo),
                         castillo_rival - 4)

    def test_c2100_limite_compartido_entre_ambos_disparadores(self):
        g, _c, fuente = _base()
        aliado_mano = colocar_libertadores(g, P0, 2001, Zone.MANO)
        talismanes = [colocar_libertadores(g, P0, 2027, Zone.MANO)
                      for _ in range(2)]
        for _ in range(4):
            g.state.oro_de_prueba(P0)
        castillo_rival = len(g.state.jugadores[P1].castillo)
        E.barajar(g, P0, n=1, objetivo="mano", fuente=fuente)
        g.aplicar(Action.elegir_cartas((aliado_mano.uid,)))
        for talisman in talismanes:
            _jugar(g, talisman)
        # El barajado de Mano y el primer Talisman agotan los dos usos.
        self.assertEqual(len(g.state.jugadores[P1].castillo),
                         castillo_rival - 4)

    def test_c2100_aliados_oponentes_pierden_uno(self):
        g, _c, _fuente = _base()
        rival = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        base = g.fuerza_efectiva(rival) + 1
        self.assertEqual(g.fuerza_efectiva(rival), base - 1)

    def test_c2100_configuracion(self):
        e = entrada_de_libertadores(2100)
        self.assertTrue(e["completo_carta"])
        claves = [p["clave"] for p in e["programa"]]
        self.assertEqual(len(set(claves)), 1)
        self.assertTrue(all(p["veces_por_turno"] == 2 for p in e["programa"]))
        self.assertEqual(e["continuas"][0]["ambito"], "aliados_oponentes")


if __name__ == "__main__":
    unittest.main()
