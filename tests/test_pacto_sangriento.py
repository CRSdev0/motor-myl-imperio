"""#097 Pacto Sangriento: conversión, robo y toma de control.

Cláusula única (resolución del Talismán):

* El oponente convierte Aliados que controla en Tótem sin habilidad hasta
  tener la misma cantidad de Aliados que el controlador (elige el propio
  oponente).
* Roba dos cartas.
* Si se convierten tres o menos cartas de esa manera, el controlador gana su
  control.

AMB-184: el control se aplica dentro del mismo paso de conversión, antes del
robo; el resultado observable (Tótems sin habilidad bajo el controlador) es el
que fija el texto.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, eventos,
    jugar_desde_mano, partida, relleno,
)

from myl.engine import continuas as C  # noqa: E402

P0, P1 = 0, 1


def _aliados(g, jugador, n, zona=Zone.LINEA_DEFENSA):
    return [colocar(g, jugador, -1, zona) for _ in range(n)]


def _montar(seed, propios, rivales):
    g = partida(seed)
    pacto = colocar(g, P0, 97, Zone.MANO)
    _aliados(g, P0, propios)
    rival = _aliados(g, P1, rivales)
    relleno(g, P0, Zone.CASTILLO, 10)
    relleno(g, P1, Zone.CASTILLO, 10)
    return g, pacto, rival


class PactoSangriento(PlantillaCartas):
    def test_c097_convierte_hasta_igualar_y_gana_control(self):
        g, pacto, rivales = _montar(401, 3, 5)
        self.assert_entrada(97, completo_carta=True)
        mano_antes = len(g.state.jugadores[P0].mano)
        jugar_desde_mano(g, pacto)
        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertEqual(pend.jugador, P1, "elige el oponente, no el controlador")
        elegidas = list(pend.candidatos[:2])
        g.aplicar(Action.elegir_cartas(elegidas))
        self.assertFalse(g.elecciones)
        for uid in elegidas:
            inst = g._buscar_instancia(uid)
            self.assertIs(g.state.tipo_efectivo(inst), CardType.TOTEM)
            self.assertTrue(C.silenciada(g, inst))
            self.assertEqual(inst.controller, P0)
        self.assertTrue(eventos(g, "convertir_ganar_control"))
        self.assertEqual(
            eventos(g, "convertir_ganar_control")[-1].datos["cartas"],
            elegidas,
        )
        # Roba dos (el Pacto salió de la Mano al jugarse).
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1 + 2)
        self.assertEqual(pacto.zona, Zone.CEMENTERIO)

    def test_c097_sin_exceso_no_convierte(self):
        g, pacto, rivales = _montar(402, 5, 3)
        mano_antes = len(g.state.jugadores[P0].mano)
        jugar_desde_mano(g, pacto)
        self.assertFalse(g.elecciones)
        self.assertEqual([c.zona for c in rivales],
                         [Zone.LINEA_DEFENSA] * 3)
        self.assertFalse(eventos(g, "convertir_ganar_control"))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1 + 2)
        self.assertEqual(pacto.zona, Zone.CEMENTERIO)

    def test_c097_cuatro_o_mas_no_gana_control(self):
        g, pacto, rivales = _montar(403, 1, 5)
        jugar_desde_mano(g, pacto)
        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertEqual(pend.n, 4)
        elegidas = list(pend.candidatos[:4])
        g.aplicar(Action.elegir_cartas(elegidas))
        self.assertFalse(eventos(g, "convertir_ganar_control"))
        for uid in elegidas:
            inst = g._buscar_instancia(uid)
            self.assertIs(g.state.tipo_efectivo(inst), CardType.TOTEM)
            self.assertEqual(inst.controller, P1)

    def test_c097_una_conversion_tambien_gana_control(self):
        g, pacto, rivales = _montar(404, 3, 4)
        jugar_desde_mano(g, pacto)
        self.assertTrue(g.elecciones)
        elegida = g.elecciones[0].candidatos[0]
        g.aplicar(Action.elegir_cartas([elegida]))
        inst = g._buscar_instancia(elegida)
        self.assertIs(g.state.tipo_efectivo(inst), CardType.TOTEM)
        self.assertEqual(inst.controller, P0)
        self.assertEqual(
            eventos(g, "convertir_ganar_control")[-1].datos["cartas"],
            [elegida],
        )


if __name__ == "__main__":
    unittest.main()
