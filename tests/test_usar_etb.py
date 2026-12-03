"""Nucleo: verbo `usar_etb` (lote 100 de Dracula, #1069 Monjes Ortodoxos).

Contrato: vuelve a disparar el ETB PROPIO de una carta EN JUEGO sin moverla, sin
registrarla de nuevo y sin abrir los observadores `entrada` de otras cartas.
Respeta el limite por defecto de DAR 7.5 (una vez por turno por copia).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Zone, colocar_dracula, eventos_dracula, partida_dracula, relleno_dracula,
)
from myl.engine import efectos as E  # noqa: E402

P0 = 0
BAYOU = 1188        # Totem coste 1: ETB «Roba dos cartas».
KARNSTEIN = 1205    # Totem con observador `entrada` y ETB propio.


def entrar(g, numero, zona=Zone.LINEA_APOYO):
    inst = colocar_dracula(g, P0, numero, zona)
    g.registrar_habilidades_de(inst)
    return inst


class UsarEtb(unittest.TestCase):
    def test_repite_el_etb_sin_mover_la_carta(self):
        g = partida_dracula(1069101)
        bayou = entrar(g, BAYOU)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        mano0 = len(g.state.jugadores[P0].mano)
        r = E.usar_etb(g, P0, carta=bayou.uid)
        self.assertEqual(r["hecho"]["usar_etb"], [bayou.uid])
        self.assertIs(bayou.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 2)
        self.assertIn(bayou.uid, [ev.datos.get("carta")
                                  for ev in eventos_dracula(g, "etb_dispara")])

    def test_respeta_el_limite_por_turno(self):
        g = partida_dracula(1069102)
        bayou = entrar(g, BAYOU)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        E.usar_etb(g, P0, carta=bayou.uid)
        mano1 = len(g.state.jugadores[P0].mano)
        E.usar_etb(g, P0, carta=bayou.uid)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano1)

    def test_no_dispara_los_observadores_entrada(self):
        g = partida_dracula(1069103)
        bayou = entrar(g, BAYOU)
        karn = entrar(g, KARNSTEIN)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        E.usar_etb(g, P0, carta=bayou.uid)
        disparadas = [ev.datos.get("carta")
                      for ev in eventos_dracula(g, "etb_dispara")]
        self.assertIn(bayou.uid, disparadas)
        self.assertNotIn(karn.uid, disparadas)
        self.assertEqual(g.elecciones, [])

    def test_rechaza_un_uid_no_entero(self):
        g = partida_dracula(1069104)
        with self.assertRaises(E.ErrorDeEfecto):
            E.usar_etb(g, P0, carta="1188")

    def test_fuera_de_juego_no_hace_nada(self):
        g = partida_dracula(1069105)
        bayou = colocar_dracula(g, P0, BAYOU, Zone.MANO)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        mano0 = len(g.state.jugadores[P0].mano)
        r = E.usar_etb(g, P0, carta=bayou.uid)
        self.assertEqual(r["hecho"], {})
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0)
        self.assertIs(bayou.zona, Zone.MANO)


if __name__ == "__main__":
    unittest.main()
