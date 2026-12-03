"""#025/#065 Trono del Cielo: ETB de Mirar y Oro que cuenta como dos.

Clausulas:
  * ETB «mira tres cartas del tope de tu Castillo, pon una en tu mano, otra en
    el fondo y ordena el resto» (probado ademas en ``test_mirar_trono.py``).
  * «Si en su turno anterior tu oponente genero o puso en juego mas de un Oro,
    cuenta como dos Oros para pagar el coste de una carta».

La unidad doble se prueba en el punto real de cobro (``pagar_accion``), no solo
en la consulta: un Oro que vale dos debe mover UNA carta a Oro Pagado.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    def_de, definicion_libre, elegir_fixture, eventos, partida, colocar,
)
from myl.engine import Action, CardType, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.costes import Coste, pagar_accion  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


def _preparar_turno(g, turno=3, activo=0):
    g.state.turno = turno
    g.state.turno_de = activo
    g.state.activo = activo
    g.state.inactivo = 1 - activo
    g.state.tp = TP.VIGILIA_LIBRE


def _historial_rival(g, *, generados=0, puestos=0, turno=None):
    """Anota hechos del turno anterior del rival (P1 si juega P0)."""
    turno_hecho = g.state.turno - 1 if turno is None else turno
    anterior = g.state.turno
    g.state.turno = turno_hecho
    if generados:
        g.state.registrar_historial(
            1, "genero", tipo_carta="oro", cantidad=generados)
    for _ in range(puestos):
        g.state.registrar_historial(1, "entrada", tipo_carta="oro")
    g.state.turno = anterior


class TronoOroComoDos(unittest.TestCase):
    def test_c025_oro_como_dos_con_dos_generados(self):
        g = partida(101)
        _preparar_turno(g)
        trono = colocar(g, 0, 25, Zone.RESERVA_ORO)
        _historial_rival(g, generados=2)
        self.assertEqual(C.unidades_oro(g, trono), 2)

    def test_c025_oro_como_dos_con_generado_y_puesto(self):
        g = partida(102)
        _preparar_turno(g)
        trono = colocar(g, 0, 25, Zone.RESERVA_ORO)
        _historial_rival(g, generados=1, puestos=1)
        self.assertEqual(C.unidades_oro(g, trono), 2)

    def test_c025_limite_un_solo_oro_en_el_turno_anterior(self):
        g = partida(103)
        _preparar_turno(g)
        trono = colocar(g, 0, 25, Zone.RESERVA_ORO)
        _historial_rival(g, generados=1)
        self.assertEqual(C.unidades_oro(g, trono), 1)
        # Un hecho del turno EN CURSO no vale: el texto dice «su turno anterior».
        g.state.registrar_historial(1, "genero", tipo_carta="oro", cantidad=2)
        self.assertEqual(C.unidades_oro(g, trono), 1)

    def test_c025_paga_dos_moviendo_un_solo_oro(self):
        g = partida(104)
        _preparar_turno(g)
        trono = colocar(g, 0, 25, Zone.RESERVA_ORO)
        _historial_rival(g, generados=2)
        self.assertEqual(len(g.state.jugadores[0].reserva_oro), 1)
        pagado = pagar_accion(g, 0, Coste(oro=2, texto="prueba"))
        self.assertEqual(pagado.oro, 2)
        self.assertIs(trono.zona, Zone.ORO_PAGADO)
        self.assertFalse(g.state.jugadores[0].reserva_oro)

    def test_c025_sin_historial_no_paga_dos(self):
        g = partida(105)
        _preparar_turno(g)
        trono = colocar(g, 0, 25, Zone.RESERVA_ORO)
        self.assertEqual(C.unidades_oro(g, trono), 1)
        with self.assertRaises(Exception):
            pagar_accion(g, 0, Coste(oro=2, texto="prueba"))
        self.assertIs(trono.zona, Zone.RESERVA_ORO)

    def test_c065_la_reimpresion_comparte_la_clausula(self):
        g = partida(106)
        _preparar_turno(g)
        trono = colocar(g, 0, 65, Zone.RESERVA_ORO)
        _historial_rival(g, puestos=2)
        self.assertEqual(C.unidades_oro(g, trono), 2)
        pagar_accion(g, 0, Coste(oro=2, texto="prueba"))
        self.assertIs(trono.zona, Zone.ORO_PAGADO)


class TronoEtb(unittest.TestCase):
    def _lanzar(self, numero: int):
        g = partida(110 + numero)
        _preparar_turno(g)
        g.state.tp = TP.PONER_ORO
        g.state.jugadores[0].oro_puesto_este_turno = False
        g.state.jugadores[0].ha_hecho_accion_en_vigilia = False
        fuente = colocar(g, 0, numero, Zone.MANO)
        mazo = [colocar(g, 0, n, Zone.CASTILLO) for n in (53, 234, 56, 277, 64)]
        self.assertIn(Action.oro(fuente.uid), g.acciones_legales(0))
        g.aplicar(Action.oro(fuente.uid))
        return g, fuente, mazo

    def _comprobar_etb(self, numero: int):
        g, fuente, mazo = self._lanzar(numero)
        self.assertIs(fuente.zona, Zone.RESERVA_ORO)
        self.assertTrue(g.elecciones, "el ETB debe abrir la eleccion de 3 cartas")
        miradas = mazo[:3]
        elegida = miradas[0]
        g.aplicar(Action.elegir_cartas([elegida.uid]))
        restantes = [c for c in miradas if c is not elegida]
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([restantes[0].uid]))
        self.assertFalse(g.elecciones)
        self.assertIn(elegida, g.state.jugadores[0].mano)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        # Una va a la mano, otra al fondo y la tercera se ordena: las tres
        # siguen en el Castillo salvo la elegida.
        castillo = list(g.state.jugadores[0].castillo)
        self.assertEqual(len(castillo), 4)
        self.assertIn(restantes[1], castillo)
        self.assertIs(castillo[-1], restantes[0])

    def test_c025_etb_mano_fondo_y_orden(self):
        self._comprobar_etb(25)

    def test_c065_etb_mano_fondo_y_orden(self):
        self._comprobar_etb(65)


if __name__ == "__main__":
    unittest.main(verbosity=2)
