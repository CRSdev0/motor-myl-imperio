"""Lote 104 de Libertadores: Kultrung."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores104(unittest.TestCase):
    def test_c2125_paga_para_generar_dos_oros(self):
        g = partida_libertadores(1)
        kultrung = colocar_libertadores(g, P0, 2125, Zone.RESERVA_ORO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        acc = activaciones_libertadores(g, kultrung)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 2)
        self.assertIs(kultrung.zona, Zone.ORO_PAGADO)

    def test_c2125_puesto_en_cementerio_sube_a_la_mano(self):
        # La condicion impresa no es cualquier salida: es efecto o dano
        # oponente. La sonda antigua movia sin atribuir un actor.
        from myl.engine import efectos as FX
        for j in (P0, P1):
            for rival, aceptar in ((True, True), (True, False), (False, True)):
                with self.subTest(j=j, rival=rival, aceptar=aceptar):
                    actor = 1-j if rival else j
                    g = partida_libertadores(1)
                    kultrung = colocar_libertadores(g, j, 2125, Zone.RESERVA_ORO)
                    g.state.turno_de = g.state.activo = actor
                    g.state.inactivo = 1-actor
                    g.state.tp = TP.VIGILIA_LIBRE
                    FX.aplicar(g, ["destruir"], actor, carta=kultrung.uid,
                               a="rival" if rival else "propio")
                    self.assertIs(kultrung.zona, Zone.CEMENTERIO)
                    g.despachar_cementerio_pendientes()
                    if rival:
                        self.assertTrue(g.elecciones)
                        self.assertEqual(g.elecciones[0].jugador, j)
                        self.assertEqual(g.elecciones[0].parametro,
                                         "declaracion_disparadores")
                        self.assertEqual(g.elecciones[0].minimo, 0)
                    else:
                        self.assertFalse(g.elecciones)
                    responder_libertadores(g, aceptar=aceptar)
                    self.assertIs(kultrung.zona, Zone.MANO if rival and aceptar
                                  else Zone.CEMENTERIO)

    def test_c2125_configuracion(self):
        e = entrada_de_libertadores(2125)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["max_copias"], 1)
        self.assertEqual(e["activadas"][0]["coste"]["accion"], "pagar")
        self.assertEqual(
            e["activadas"][0]["programa"][0]["params"]["restriccion"]
            ["coste_impreso_min"], 4)


if __name__ == "__main__":
    unittest.main()
