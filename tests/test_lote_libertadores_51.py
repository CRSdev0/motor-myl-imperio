"""Lote 51 de Libertadores: Ánimas de Cucao."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores51(unittest.TestCase):
    def _barajar_y_nombrar(self, g, animas, fuente, tipo="Aliado"):
        E.barajar(g, P0, carta=animas.uid, fuente=fuente)
        responder_libertadores(g, aceptar=True, opcion=tipo)

    def test_c2072_barajado_de_mano_lo_juega_reducido_y_nombra(self):
        g = partida_libertadores(1)
        animas = colocar_libertadores(g, P0, 2072, Zone.MANO)
        fuente = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        totem = colocar_libertadores(g, P0, 2162, Zone.LINEA_APOYO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        self._barajar_y_nombrar(g, animas, fuente)
        self.assertIs(animas.zona, Zone.CEMENTERIO)
        self.assertTrue(C.silenciada(g, aliado))
        self.assertFalse(C.silenciada(g, totem))

    def test_c2072_no_puedes_botar_pero_el_rival_si(self):
        g = partida_libertadores(1)
        animas = colocar_libertadores(g, P0, 2072, Zone.MANO)
        fuente = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        self._barajar_y_nombrar(g, animas, fuente)
        E.botar(g, P0, n=2)
        E.botar(g, P1, n=2)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 4)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 2)
        self.assertTrue(any(e.tipo == "botar_prohibido"
                            for e in g.state.log.events))

    def test_c2072_configuracion(self):
        e = entrada_de_libertadores(2072)
        movida = e["programa"][0]
        self.assertTrue(movida["cuando"]["propia"])
        self.assertEqual(movida["params"]["reduccion_coste"],
                         {"cantidad": 1, "minimo": 0})
        efecto = e["resolucion_talisman"]["programa"][0]["params"]
        self.assertTrue(efecto["sin_habilidad"])
        self.assertTrue(efecto["prohibe_botar"])
        self.assertIn("Aliado", efecto["tipos"])


if __name__ == "__main__":
    unittest.main()
