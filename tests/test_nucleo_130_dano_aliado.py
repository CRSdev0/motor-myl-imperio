"""Regresion de nucleo: dos observadores de `dano_aliado` a la vez.

Descubierto al escribir las pruebas del lote 135: el evento
`habilidad_arma1_resuelta` (y `dano_aliado`) podia abrir la eleccion de orden
APNAP sin una clave de parametro registrada. Este test fija el contrato de
`dano_aliado` con dos copias de Urias.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_nucleo import (  # noqa: E402
    P0, P1, assert_invariantes, eventos, partida_nucleo, poner, resolver,
    viva,
)
from plantilla_dracula import Zone  # noqa: E402
from myl.engine import efectos as E  # noqa: E402

URIAS = 1064
ALIADO = 1152


def base(seed):
    g = partida_nucleo(seed)
    for _ in range(6):
        poner(g, P0, ALIADO, Zone.CASTILLO)
        poner(g, P1, ALIADO, Zone.CASTILLO)
    return g


class DanoAliadoOrden(unittest.TestCase):
    def test_dos_urias_abren_orden_sin_keyerror(self):
        g = base(130900)
        u1 = viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        viva(g, P0, URIAS, Zone.LINEA_DEFENSA)
        E.aplicar(g, ["botar"], P0, n=1, a="rival", fuente=u1)
        declaracion = [e for e in g.elecciones
                       if e.parametro == "declaracion_disparadores"]
        self.assertTrue(declaracion)
        resolver(g)  # acepta las dos copias de Urias y ordena el bloque
        # Antes del arreglo, el bloque APNAP lanzaba KeyError al buscar la
        # clave de `dano_aliado` en el mapa de parametros de orden.
        self.assertEqual([e for e in g.elecciones
                          if e.tipo.value == "orden"], [])
        resolver(g, elegir=())
        assert_invariantes(self, g)


if __name__ == "__main__":
    unittest.main()
