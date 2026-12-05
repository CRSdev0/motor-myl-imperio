"""Núcleo: respuesta a que un Aliado propio sea Destruido (ventana #3175).

Fija la primitiva general `respuesta.evento = "destruir_aliado_propio"`:

* se ofrece el Talismán con coste alternativo gratuito cuando el efecto
  respondido prevé Destruir una copia EN JUEGO controlada por el respondedor;
* NO se ofrece cuando el efecto afecta pero no Destruye (p. ej. fuerza 0);
* `puede_jugar_carta` rechaza el Talismán fuera de la ventana y lo admite con
  `como_respuesta=True` (consulta y ejecución comparten la misma regla).

Cada caso usa cartas reales de Onyria para abrir el Paso D.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.datos import costes_alternativos as CA  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    colocar_onyria, def_de_onyria, partida_onyria,
)

P0, P1 = 0, 1
ALIADO = 3052          # Nodens, Aliado 2/2 sin programa
ESPECTRO = 3175        # Espectro del Padre
DANZA = 3111           # Destruye un Aliado oponente de coste 3 o menos
DE_RODILLAS = 3281     # Fuerza 0, sin Destruir
OBJETIVO = 3040        # Devil Owl, Aliado rival para el Destruye


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _activo(g, jugador):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


class RespuestaAliadoDestruido(unittest.TestCase):
    def test_coste_alternativo_declarado(self):
        alt = CA.alternativo_de(def_de_onyria(ESPECTRO))
        self.assertEqual(alt.get("oro"), 0)
        self.assertEqual(
            CA.condicion_ventana_de(def_de_onyria(ESPECTRO)),
            ("aliado_propio_destruido",))

    def test_ofrece_3175_cuando_van_a_destruir_un_aliado_propio(self):
        g = partida_onyria(1)
        g.modo_ventana_respuesta = "siempre"
        victima = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        espectro = colocar_onyria(g, P0, ESPECTRO, Zone.MANO)
        colocar_onyria(g, P1, OBJETIVO, Zone.LINEA_DEFENSA)
        danza = colocar_onyria(g, P1, DANZA, Zone.MANO)
        _oro(g, P1, 6)
        _activo(g, P1)
        g.aplicar(Action.jugar(danza.uid))
        marco = g.en_curso[-1]
        libres = [a for a in g.respuestas_legales(P0, marco)
                  if a.uid == espectro.uid]
        self.assertTrue(libres)
        self.assertTrue(all(a.sin_coste for a in libres))
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)

    def test_no_ofrece_3175_si_el_efecto_no_destruye(self):
        g = partida_onyria(1)
        g.modo_ventana_respuesta = "siempre"
        victima = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        espectro = colocar_onyria(g, P0, ESPECTRO, Zone.MANO)
        colocar_onyria(g, P1, OBJETIVO, Zone.LINEA_DEFENSA)
        de_rodillas = colocar_onyria(g, P1, DE_RODILLAS, Zone.MANO)
        _oro(g, P1, 6)
        _activo(g, P1)
        g.aplicar(Action.jugar(de_rodillas.uid))
        g.aplicar(Action.elegir_cartas((victima.uid,)))
        marco = g.en_curso[-1]
        self.assertEqual(
            [a for a in g.respuestas_legales(P0, marco)
             if a.uid == espectro.uid], [])

    def test_puede_jugar_solo_como_respuesta(self):
        g = partida_onyria(1)
        espectro = colocar_onyria(g, P0, ESPECTRO, Zone.MANO)
        colocar_onyria(g, P1, OBJETIVO, Zone.LINEA_DEFENSA)
        _oro(g, P0, 2)
        _activo(g, P0)
        self.assertFalse(g.puede_jugar_carta(P0, espectro)[0])
        self.assertTrue(
            g.puede_jugar_carta(P0, espectro, como_respuesta=True)[0])
        with self.assertRaises(Exception):
            g.aplicar(Action.jugar(espectro.uid))


if __name__ == "__main__":
    unittest.main()
