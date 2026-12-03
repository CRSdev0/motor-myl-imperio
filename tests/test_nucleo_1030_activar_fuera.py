"""Regresion de #1030: permiso de activar fuera del juego con objetivos.

La simulacion de cartas compuestas (semilla 100001) detecto que, tras abrir
la eleccion de objetivos de una habilidad activada desde el Cementerio, la
reanudacion perdia el permiso de #1030 y rechazaba la activacion ya ofrecida.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import Zone, colocar_dracula  # noqa: E402
from plantilla_nucleo import (  # noqa: E402
    P0, P1, assert_invariantes, eventos, partida_nucleo, poner,
    responder_dracula,
)
from myl.engine import Action  # noqa: E402

MONJES = 1069          # activada desde Cementerio con objetivos
TOTEM = 1048           # objetivo legal (Totem propio en Cementerio)


class PermisoActivarFuera(unittest.TestCase):
    def test_activacion_con_objetivos_conserva_el_permiso(self):
        g = partida_nucleo(103000)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        monjes = colocar_dracula(g, P1, MONJES, Zone.CEMENTERIO)
        poner(g, P1, TOTEM, Zone.CEMENTERIO)
        for _ in range(8):
            poner(g, P0, TOTEM, Zone.CASTILLO)
            poner(g, P1, TOTEM, Zone.CASTILLO)
        g.state.permisos_activar_fuera.append({
            "jugador": P1, "zonas": ("Cementerio", "Destierro"),
            "coste_max": 2, "n": 1, "usadas": 0,
            "hasta_turno": g.state.turno + 1, "fuente": None,
        })
        acc = [a for a in g.acciones_legales(P1)
               if a.tipo.name == "ACTIVAR_HABILIDAD"
               and a.uid == monjes.uid]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_dracula(g)
        self.assertFalse([e for e in eventos(g, "habilidad_no_activada")
                          if e.datos.get("carta") == monjes.uid])
        self.assertTrue(eventos(g, "robar"))
        self.assertIs(monjes.zona, Zone.CEMENTERIO)
        assert_invariantes(self, g)


if __name__ == "__main__":
    unittest.main()
