"""Sancho Panza: autor de C2 distinto del dueño de los bloqueadores."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from myl.engine import Action, ActionType, GameError, TP, Zone
from myl.engine import efectos as E
from plantilla_cartas import colocar
from plantilla_onyria import colocar_onyria
from plantilla_dracula import colocar_dracula, responder_dracula
from test_cartera_compuestas import escena

SANCHO, ELIAS, DUQUE = 3362, 86, 1152


def preparar(atacante=0, *, elias=False, n=2, sancho_ataca=False, defensor_vacio=False):
    g = escena(atacante)
    g.modo_ventana_respuesta = "solo_si_hay_respuesta"
    g.primer_turno = False
    rival = 1 - atacante
    sancho = colocar_onyria(g, atacante, SANCHO, Zone.MANO)
    for _ in range(4):
        g.state.oro_de_prueba(atacante)
    g.aplicar(Action.jugar(sancho.uid))
    responder_dracula(g, aceptar=False)
    declarados = [colocar_dracula(g, atacante, DUQUE, Zone.LINEA_DEFENSA)
                  for _ in range(n - int(sancho_ataca))]
    if sancho_ataca:
        declarados.append(sancho)
    for a in declarados:
        if a is not sancho:
            a.turno_entrada_juego = 1
    bloqueadores = []
    if not defensor_vacio:
        if elias:
            bloqueadores.append(colocar(g, rival, ELIAS, Zone.LINEA_DEFENSA))
        else:
            bloqueadores.extend(colocar_dracula(g, rival, DUQUE, Zone.LINEA_DEFENSA)
                                for _ in range(2))
    for c in (*declarados, *bloqueadores):
        g.registrar_habilidades_de(c)
    return g, sancho, declarados, bloqueadores


def abrir(g, declarados):
    assert g.state.tp is TP.VIGILIA_LIBRE
    g.aplicar(Action(ActionType.OMITIR_BATALLA))
    g.auto_avanzar()
    a = Action.atacar([c.uid for c in declarados])
    assert a in g.acciones_legales()
    g.aplicar(a)
    responder_dracula(g, aceptar=False)
    g.auto_avanzar()
    assert g.state.tp is TP.DECLARAR_BLOQUEO


class SanchoBloqueo(unittest.TestCase):
    def test_c3362_transfiere_decision_sin_cambiar_los_bloqueadores(self):
        for atacante in (0, 1):
            for participa in (False, True):
                with self.subTest(atacante=atacante, sancho_ataca=participa):
                    g, _, ataques, defensores = preparar(atacante, sancho_ataca=participa)
                    abrir(g, ataques)
                    a, b = [c.uid for c in ataques]
                    x, y = [c.uid for c in defensores]
                    self.assertEqual(g.quien_decide(), atacante)
                    self.assertEqual(g.acciones_legales(1-atacante), [])
                    self.assertEqual(list(g.iterar_bloqueos_legales(1-atacante)), [])
                    exp = {Action.bloquear(v) for v in (
                        (), ((x,a),), ((x,b),), ((y,a),), ((y,b),),
                        ((x,a),(y,b)), ((x,b),(y,a)))}
                    self.assertSetEqual(set(g.acciones_legales(atacante)), exp)
                    self.assertSetEqual(set(g.iterar_bloqueos_legales()), exp)
                    self.assertSetEqual(set(g.iterar_bloqueos_legales(atacante)), exp)
                    g.aplicar(Action.bloquear(((x,a),(y,b))))
                    self.assertCountEqual(g.pares_de_bloqueo(), ((x,a),(y,b)))
                    self.assertTrue(all(c.controller == 1-atacante for c in defensores))
                    g.auto_avanzar()
                    self.assertEqual(g.state.tp, TP.GUERRA_TALISMANES)
                    self.assertEqual(g.quien_decide(), 1-atacante)

    def test_c3362_puede_pasar_con_o_sin_defensor_disponible(self):
        for vacio in (False, True):
            with self.subTest(vacio=vacio):
                g, _, ataques, _ = preparar(0, defensor_vacio=vacio)
                abrir(g, ataques)
                self.assertIn(Action.bloquear([]), g.acciones_legales())
                if vacio:
                    self.assertEqual(g.acciones_legales(), [Action.bloquear([])])
                g.aplicar(Action.bloquear([]))
                self.assertEqual(g.pares_de_bloqueo(), [])

    def test_c3362_sin_continua_defensor_vuelve_a_decidir(self):
        g, sancho, ataques, defensores = preparar(0)
        # Fixture para comprobar el retiro de la continua: no se inventa
        # un modo para silenciarlo ni se sustituye su copia.
        E.perder_habilidad(g, 1, carta=sancho.uid, duracion="turno")
        abrir(g, ataques)
        self.assertEqual(g.quien_decide(), 1)
        self.assertEqual(g.acciones_legales(0), [])
        self.assertEqual(list(g.iterar_bloqueos_legales(0)), [])
        jugada = Action.bloquear((defensores[0].uid, ataques[0].uid))
        self.assertIn(jugada, g.acciones_legales(1))
        g.aplicar(jugada)

    def test_c3362_preserva_elias_y_no_permite_bloquear_con_sus_aliados(self):
        g, sancho, ataques, (elias,) = preparar(0, elias=True)
        abrir(g, ataques)
        pares = tuple((elias.uid, c.uid) for c in ataques)
        a = Action.bloquear(pares, max_por_bloqueador={elias.uid:2})
        error = Action.bloquear((sancho.uid, ataques[0].uid))
        self.assertNotIn(error, g.acciones_legales())
        with self.assertRaises(GameError):
            g.aplicar(error)
        self.assertEqual(g.pares_de_bloqueo(), [])
        self.assertIn(a, g.acciones_legales())
        g.aplicar(a)
        self.assertCountEqual(g.pares_de_bloqueo(), pares)


if __name__ == "__main__":
    unittest.main()
