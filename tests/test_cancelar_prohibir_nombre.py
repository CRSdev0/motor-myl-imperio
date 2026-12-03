"""Nucleo: `cancelar(prohibe_activar_nombre, prohibe_activar_alcance)`.

F4 lote 101 (#1208 Culto a la Muerte). La prohibicion por nombre se registra
SOLO si la cancelacion se aplica; `alcance="rival"` excluye al jugador que
lanza el efecto y `alcance="ambos"` conserva la prohibicion global de #1046.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, TP, Zone, colocar_dracula, def_de_dracula, partida_dracula,
    relleno_dracula,
)
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
FIXTURE = 1152


def montar(seed):
    g = partida_dracula(seed)
    d = def_de_dracula(FIXTURE)
    g.habilidades[d.id] = {"activadas": [{
        "clave": "t:act", "texto": "prueba",
        "programa": [{"v": "robar", "params": {"n": 1}}],
    }]}
    instancias = []
    for jugador in (P0, P0, P1):
        inst = colocar_dracula(g, jugador, FIXTURE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(inst)
        instancias.append(inst)
    relleno_dracula(g, P0, Zone.CASTILLO, 8)
    relleno_dracula(g, P1, Zone.CASTILLO, 8)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    # La ventana de respuesta se abre aunque el rival no tenga respuestas:
    # el test aisla el VERBO, no la oferta de la carta.
    g.modo_ventana_respuesta = "siempre"
    return g, instancias


def activar(g, inst):
    acc = [a for a in g.acciones_legales(P0)
           if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == inst.uid]
    if not acc:
        raise AssertionError(inst.uid)
    g.aplicar(acc[0])


def cerrar(g, limite=12):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        elif e.tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
        else:
            return


class CancelarProhibirNombre(unittest.TestCase):
    def test_no_registra_si_no_hay_cancelacion(self):
        g, (a, _b, _c) = montar(1208101)
        self.assertEqual(E.cancelar(
            g, P1, carta=a.uid, prohibe_activar_nombre=True), [])
        self.assertEqual(g.state.activaciones_prohibidas_por_nombre, [])

    def test_registra_al_cancelar_con_alcance_rival(self):
        g, (a, b, c) = montar(1208102)
        activar(g, a)
        self.assertEqual(E.cancelar(
            g, P1, carta=a.uid, fuente=c, prohibe_activar_nombre=True,
            prohibe_activar_alcance="rival"), [a.uid])
        (regla,) = g.state.activaciones_prohibidas_por_nombre
        self.assertEqual(regla["alcance"], "rival")
        self.assertEqual(regla["jugador"], P1)
        self.assertTrue(g.activacion_prohibida_por_nombre(b)[0])
        self.assertFalse(g.activacion_prohibida_por_nombre(c)[0])
        cerrar(g)

    def test_alcance_ambos_es_global(self):
        g, (a, b, c) = montar(1208103)
        activar(g, a)
        E.cancelar(g, P1, carta=a.uid, fuente=c,
                   prohibe_activar_nombre=True,
                   prohibe_activar_alcance="ambos")
        (regla,) = g.state.activaciones_prohibidas_por_nombre
        self.assertNotIn("alcance", regla)
        self.assertTrue(g.activacion_prohibida_por_nombre(b)[0])
        self.assertTrue(g.activacion_prohibida_por_nombre(c)[0])
        cerrar(g)

    def test_valida_booleano_y_alcance(self):
        g, (a, _b, _c) = montar(1208104)
        with self.assertRaises(E.ErrorDeEfecto):
            E.cancelar(g, P1, carta=a.uid, prohibe_activar_nombre=1)
        with self.assertRaises(E.ErrorDeEfecto):
            E.cancelar(g, P1, carta=a.uid, prohibe_activar_nombre=True,
                       prohibe_activar_alcance="todos")

    def test_convive_con_no_reutilizable(self):
        g, (a, b, _c) = montar(1208105)
        activar(g, a)
        E.cancelar(g, P1, carta=a.uid, fuente=_c, no_reutilizable=True,
                   prohibe_activar_nombre=True)
        self.assertTrue(g.activacion_prohibida_por_nombre(b)[0])
        self.assertEqual(len(g.state.activaciones_prohibidas_por_nombre), 1)
        cerrar(g)


if __name__ == "__main__":
    unittest.main()
