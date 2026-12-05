"""Núcleo: pago voluntario sin tope y cantidad «Oros pagados + N».

Fija las primitivas generales usadas por un Talismán que paga «cualquier
cantidad» y luego Destierra una cantidad dinámica:

* ``pagar_hasta(n="todas")`` abre la elección 0..Reserva disponible y deja el
  evento ``pagar_hasta`` atribuido a la fuente;
* la fórmula ``oros_pagados_hasta`` lee ese evento (no el coste impreso);
* ``desterrar_tope`` acepta una cantidad dinámica con ``sumar``.

No depende de la carta concreta: usa una fuente real solo como identidad.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    colocar_onyria, partida_onyria, relleno_onyria,
)

P0, P1 = 0, 1


class PagarHastaDinamico(unittest.TestCase):
    def test_pagar_todas_usa_la_reserva_disponible(self):
        g = partida_onyria(1)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        r = E.pagar_hasta(g, P0, n="todas")
        self.assertEqual(len(r["pendientes"]), 1)
        self.assertEqual(r["pendientes"][0].maximo, 3)
        self.assertEqual(r["pendientes"][0].minimo, 0)

    def test_oros_pagados_hasta_mas_dos(self):
        g = partida_onyria(1)
        fuente = colocar_onyria(g, P0, 3330, Zone.MANO)
        g.state.log.add("pagar_hasta", P0, cartas=[1, 2], fuente=fuente.uid)
        n = E._resolver_cantidad_dinamica(
            g, P0, {"tipo": "oros_pagados_hasta", "sumar": 2},
            {"fuente": fuente})
        self.assertEqual(n, 4)

    def test_desterrar_tope_acepta_cantidad_dinamica(self):
        g = partida_onyria(1)
        fuente = colocar_onyria(g, P0, 3330, Zone.MANO)
        relleno_onyria(g, P1, Zone.CASTILLO, 6)
        g.state.log.add("pagar_hasta", P0, cartas=[1], fuente=fuente.uid)
        movidas = E.desterrar_tope(
            g, P0, n={"tipo": "oros_pagados_hasta", "sumar": 2},
            a="rival", fuente=fuente)
        self.assertEqual(len(movidas), 3)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 3)


if __name__ == "__main__":
    unittest.main()
