"""#046 Libro de Revelaciones: ETB y continua de la Reserva.

Clausulas:
  * «Cuando entra en juego, mira las primeras tres cartas de tu Castillo, pon
    una carta de ahi en tu mano y Baraja el resto».
  * «Si esta en tu Reserva, no puede perder su habilidad y los demas Oros no
    pueden ser convertidos».
  * «Solo puedes controlar una copia de esta carta» (carta Unica de la DB).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    colocar, def_de, eventos, partida,
)
from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.efectos import _puede_convertirse, perder_habilidad  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

PARAMS_CONVERTIR = {
    "a": "aliado", "sin_habilidad": False, "duracion": "permanente",
    "fuerza": None, "raza": None,
}


def _preparar_turno(g, activo=0):
    g.state.turno_de = activo
    g.state.activo = activo
    g.state.inactivo = 1 - activo
    g.state.tp = TP.VIGILIA_LIBRE


class LibroEtb(unittest.TestCase):
    def test_c046_etb_mira_tres_una_a_la_mano_y_baraja_el_resto(self):
        g = partida(201)
        _preparar_turno(g)
        g.state.tp = TP.PONER_ORO
        libro = colocar(g, 0, 46, Zone.MANO)
        mazo = [colocar(g, 0, n, Zone.CASTILLO) for n in (53, 234, 56, 277)]
        self.assertIn(Action.oro(libro.uid), g.acciones_legales(0))
        g.aplicar(Action.oro(libro.uid))
        self.assertIs(libro.zona, Zone.RESERVA_ORO)
        self.assertTrue(g.elecciones, "mirar 3 debe abrir su eleccion")
        miradas = mazo[:3]
        self.assertEqual(set(g.elecciones[0].candidatos),
                         {c.uid for c in miradas})
        elegida = miradas[1]
        g.aplicar(Action.elegir_cartas([elegida.uid]))
        self.assertFalse(g.elecciones)
        self.assertEqual(g.state.jugadores[0].mano, [elegida])
        self.assertTrue(eventos(g, "barajar_castillo"),
                        "el resto debe barajarse en el Castillo")
        castillo = list(g.state.jugadores[0].castillo)
        self.assertIn(mazo[3], castillo)
        self.assertIn(miradas[0], castillo)
        self.assertIn(miradas[2], castillo)
        self.assertNotIn(elegida, castillo)


class LibroReserva(unittest.TestCase):
    def test_c046_no_pierde_habilidad_en_la_reserva(self):
        g = partida(202)
        libro = colocar(g, 0, 46, Zone.RESERVA_ORO)
        fuente = colocar(g, 1, 199, Zone.MANO)     # oponente de coste 1
        perder_habilidad(g, 1, carta=libro.uid, fuente=fuente)
        self.assertFalse(C.silenciada(g, libro))
        self.assertTrue(any(
            e.tipo == "perder_habilidad_omitida"
            and e.datos.get("motivo") == "no_puede_perder_su_habilidad"
            for e in g.state.log.events), "debe registrar la proteccion")
        # Fuera de la Reserva la proteccion no esta: el texto la acota.
        g.state.mover(libro, Zone.CEMENTERIO, razon="prueba")
        perder_habilidad(g, 1, carta=libro.uid, fuente=fuente)
        self.assertTrue(C.silenciada(g, libro))

    def test_c046_los_demas_oros_no_pueden_ser_convertidos(self):
        g = partida(203)
        libro = colocar(g, 0, 46, Zone.RESERVA_ORO)
        otro = colocar(g, 0, 25, Zone.RESERVA_ORO)
        self.assertFalse(
            _puede_convertirse(g, otro, None, PARAMS_CONVERTIR),
            "los demas Oros quedan protegidos")
        self.assertTrue(
            _puede_convertirse(g, libro, None, PARAMS_CONVERTIR),
            "«los demas» excluye a la propia fuente")
        # En el Oro Pagado tambien es un Oro en juego y queda alcanzado.
        g.state.mover(otro, Zone.ORO_PAGADO, razon="prueba")
        self.assertFalse(_puede_convertirse(g, otro, None, PARAMS_CONVERTIR))
        # Al salir de la Reserva cesa la restriccion.
        g.state.mover(libro, Zone.MANO, razon="prueba")
        self.assertTrue(_puede_convertirse(g, otro, None, PARAMS_CONVERTIR))

    def test_c046_carta_unica(self):
        self.assertTrue(def_de(46).es_unica)


if __name__ == "__main__":
    unittest.main(verbosity=2)
