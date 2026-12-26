import unittest
from myl.engine.game import GameError
from tests.test_azi import (
    Action, CardType, P0, Zone, activar, con_azi, montar, relleno, resolver,
)


class AziTipoEfectivo(unittest.TestCase):
    def test_no_reactiva_como_oro_pagado_y_vuelve_como_aliado(self):
        g=montar(315223)
        azi=con_azi(g)
        pago, otra=relleno(g,P0,Zone.MANO,2)
        primera=Action.habilidad(azi.uid,objetivo=None,seleccion=(pago.uid,))
        self.assertIn(primera,activar(g,azi))
        g.aplicar(primera)
        resolver(g)
        self.assertIs(pago.zona,Zone.CEMENTERIO)
        self.assertIs(azi.zona,Zone.RESERVA_ORO)
        # Aisla el cambio de copia del pago; el replay valida el pago real.
        copia=azi.identidad_copia
        g.state.mover(azi,Zone.ORO_PAGADO,razon="fixture_pago")
        self.assertNotEqual(azi.identidad_copia,copia)
        self.assertIs(g.state.tipo_efectivo(azi),CardType.ORO)
        segunda=Action.habilidad(azi.uid,objetivo=None,seleccion=(otra.uid,))
        self.assertNotIn(segunda,activar(g,azi))
        antes=tuple(c.uid for c in g.state.jugadores[P0].mano)
        with self.assertRaises(GameError):
            g.aplicar(segunda)
        self.assertEqual(tuple(c.uid for c in g.state.jugadores[P0].mano),antes)
        self.assertIs(azi.zona,Zone.ORO_PAGADO)
        g.state.turno+=2
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertIs(g.state.tipo_efectivo(azi),CardType.ALIADO)
        self.assertTrue(activar(g,azi))
