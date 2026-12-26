"""Regresiones cruzadas del lote Bestia–Eterno 943117."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, ActionType, Zone
from myl.engine.game import GameError
from plantilla_dracula import colocar_dracula as D, responder_dracula
from plantilla_onyria import colocar_onyria as O
from test_cartera_compuestas import escena


def poner(g, fabrica, j, n, zona):
    carta = fabrica(g, j, n, zona)
    if zona.en_juego:
        g.registrar_habilidades_de(carta)
    return carta


def entrar_reparto(*, protege=False, bloquea_ambos=False, cupo=None):
    g = escena(turno=1)
    fuente = poner(g, O, 1, 3051, Zone.LINEA_DEFENSA)
    objetivo = poner(g, D, 1, 1152, Zone.CEMENTERIO)
    if protege:
        poner(g, D, 0, 1051, Zone.LINEA_DEFENSA)
    if bloquea_ambos:
        poner(g, D, 1, 1051, Zone.LINEA_DEFENSA)
    if cupo is not None:
        poner(g, D, 0, 1050, Zone.LINEA_DEFENSA)
        g.state.jugadores[1].barajadas_cementerio_este_turno = cupo
    accion = Action.habilidad(fuente.uid)
    assert accion in g.acciones_legales()
    g.aplicar(accion)
    while g.elecciones and not g.elecciones[0].clave.startswith("repartir:"):
        m = g.elecciones[0]
        if m.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        else:
            a = Action.elegir_cartas((fuente.uid,))
            assert a in g.acciones_legales()
            g.aplicar(a)
    assert g.elecciones
    return g, objetivo


class Recopia943117(unittest.TestCase):
    def test_muerte_roja_no_baraja_lo_protegido_y_si_destierra(self):
        for ambos in (False, True):
            with self.subTest(ambos=ambos):
                g, c = entrar_reparto(protege=True, bloquea_ambos=ambos)
                elegir = Action.elegir_cartas((c.uid,))
                if ambos:
                    self.assertTrue(g.elecciones[0].clave.endswith(":desterrar"))
                else:
                    self.assertTrue(g.elecciones[0].clave.endswith(":barajar"))
                    self.assertNotIn(elegir, g.acciones_legales())
                    g.aplicar(Action.elegir_cartas(()))
                self.assertIn(elegir, g.acciones_legales())
                responder_dracula(g, elegir=(c.uid,))
                self.assertIs(c.zona, Zone.DESTIERRO)

    def test_muerte_roja_conserva_barajar_sin_proteccion(self):
        g, c = entrar_reparto()
        self.assertIn(Action.elegir_cartas((c.uid,)), g.acciones_legales())
        responder_dracula(g, elegir=(c.uid,))
        self.assertIs(c.zona, Zone.CASTILLO)
        self.assertEqual(g.state.jugadores[1].barajadas_cementerio_este_turno, 1)

    def test_muerte_roja_respeta_cupo_de_lobos_y_conserva_destierro(self):
        for usadas in (2, 3):
            with self.subTest(usadas=usadas):
                g, c = entrar_reparto(cupo=usadas)
                self.assertEqual(g.elecciones[0].clave.endswith(":barajar"), usadas == 2)
                if usadas == 2:
                    self.assertEqual(g.elecciones[0].maximo, 1)
                    # Todavía quedan opciones para el presupuesto de Desterrar.
                    g.aplicar(Action.elegir_cartas((c.uid,)))
                    assert g.elecciones[0].clave.endswith(":desterrar")
                    g.aplicar(Action.elegir_cartas(()))
                else:
                    responder_dracula(g, elegir=(c.uid,))
                self.assertEqual(g.state.jugadores[1].barajadas_cementerio_este_turno, 3)
                self.assertIs(c.zona, Zone.CASTILLO if usadas == 2 else Zone.DESTIERRO)

    def test_jeremiel_no_ofrece_sacrificio_inutil_bajo_abu(self):
        for numero in (1004, 1023):
            for con_abu in (False, True):
                with self.subTest(numero=numero,con_abu=con_abu):
                    g = escena()
                    jer = poner(g, D, 0, numero, Zone.LINEA_DEFENSA)
                    totem = poner(g, D, 0, 1105, Zone.LINEA_APOYO)
                    rival = poner(g, D, 1, 1152, Zone.LINEA_DEFENSA)
                    if con_abu:
                        poner(g, D, 1, 1146, Zone.LINEA_APOYO)
                    act = Action.habilidad(jer.uid)
                    if con_abu:
                        self.assertNotIn(act, g.acciones_legales())
                        with self.assertRaises(GameError):
                            g.aplicar(act)
                        self.assertIs(totem.zona, Zone.LINEA_APOYO)
                        self.assertEqual(rival.controller, 1)
                    else:
                        self.assertIn(act, g.acciones_legales())
                        g.aplicar(act)
                        responder_dracula(g, elegir=(totem.uid, rival.uid))
                        self.assertIs(totem.zona, Zone.CEMENTERIO)
                        self.assertEqual(rival.controller, 0)


if __name__ == "__main__":
    unittest.main()
