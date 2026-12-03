"""Lote 92 de Libertadores: Ambrosio O'Higgins."""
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
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores92(unittest.TestCase):
    def _ventana_ataque(self, g):
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.INICIO_ATAQUE
        g.auto_avanzar()

    def test_c2092_busca_arma(self):
        g = partida_libertadores(1)
        ambrosio = colocar_libertadores(g, P0, 2092, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2159, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        acc = activaciones_libertadores(g, ambrosio)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g, elegir=[arma.uid])
        self.assertIs(arma.zona, Zone.MANO)

    def test_c2092_prohibe_atacante_desde_mano(self):
        g = partida_libertadores(1)
        ambrosio = colocar_libertadores(g, P0, 2092, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        self._ventana_ataque(g)
        acc = activaciones_libertadores(g, ambrosio)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(ambrosio.zona, Zone.DESTIERRO)
        self.assertFalse(C.puede_atacar_con(g, aliado)[0])
        self.assertNotIn(aliado.uid, [c.uid for c in g.atacantes_posibles(P0)])

    def test_c2092_prohibe_atacante_desde_cementerio(self):
        g = partida_libertadores(1)
        ambrosio = colocar_libertadores(g, P0, 2092, Zone.CEMENTERIO)
        aliado = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        self._ventana_ataque(g)
        acc = activaciones_libertadores(g, ambrosio)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(ambrosio.zona, Zone.DESTIERRO)
        self.assertFalse(C.puede_atacar_con(g, aliado)[0])

    def test_c2092_prohibicion_expira(self):
        g = partida_libertadores(1)
        ambrosio = colocar_libertadores(g, P0, 2092, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        self._ventana_ataque(g)
        g.aplicar(activaciones_libertadores(g, ambrosio)[0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertFalse(C.puede_atacar_con(g, aliado)[0])
        g.state.turno += 1
        self.assertTrue(C.puede_atacar_con(g, aliado)[0])

    def test_c2092_no_se_ofrece_en_vigilia(self):
        g = partida_libertadores(1)
        ambrosio = colocar_libertadores(g, P0, 2092, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones_libertadores(g, ambrosio), [])

    def test_c2092_configuracion(self):
        e = entrada_de_libertadores(2092)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["momentos_jugar"], ["vigilia_inicio"])
        act = e["activadas"][1]
        self.assertEqual(act["momentos"], ["ataque_inicio"])
        self.assertEqual(act["zona"], ["mano", "cementerio"])
        self.assertEqual(act["coste"]["accion"], "desterrar")
        self.assertEqual(act["programa"][0]["v"], "prohibir_atacar")


if __name__ == "__main__":
    unittest.main()
