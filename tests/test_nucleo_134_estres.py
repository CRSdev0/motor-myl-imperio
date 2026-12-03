"""Estres de nucleo del lote 134.

Escenarios encadenados de efecto posterior `afectado`, ataques y bloqueos.
Cada escenario termina con las invariantes comunes.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import Zone  # noqa: E402
from plantilla_nucleo import (  # noqa: E402
    P0, P1, Action, assert_invariantes, eventos, hash_log, huella_estado,
    partida_nucleo, poner, responder_dracula, viva,
)
from myl.engine import efectos as E  # noqa: E402

BATHORY = 1194
ALIADO = 1152
ALIADO_2 = 1039
NOMBRES = (1001, 1002, 1003, 1004, 1005, 1006)


def preparar(seed, *, ataque="este", bloqueos=0):
    g = partida_nucleo(seed)
    bathory = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
    for n in NOMBRES:
        poner(g, P0, n, Zone.CASTILLO)
        poner(g, P1, n, Zone.CASTILLO)
    if ataque == "este":
        g.state.registrar_historial(P0, "ataque", inst=bathory)
    elif ataque == "anterior":
        t = g.state.turno
        g.state.turno = t - 1
        g.state.registrar_historial(P0, "ataque", inst=bathory)
        g.state.turno = t
    bloqueadores = []
    for i in range(bloqueos):
        b = poner(g, P1, ALIADO if i == 0 else ALIADO_2,
                  Zone.LINEA_DEFENSA)
        g.state.registrar_historial(P0, "bloqueo", inst=b, objeto=bathory)
        bloqueadores.append(b)
    return g, bathory, bloqueadores


def resolver_bathory(g, *, bloqueador=None, castillo="propio"):
    for _ in range(30):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "cartas":
            elegido = (bloqueador if (bloqueador is not None
                                      and bloqueador in e.candidatos)
                       else e.candidatos[0])
            g.aplicar(Action.elegir_cartas((elegido,)))
        elif e.tipo.value == "opcion":
            if e.clave == "bathory_castillo":
                g.aplicar(Action.elegir_opcion(castillo))
            else:
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
        else:
            responder_dracula(g)


class Estres134(unittest.TestCase):
    def _cerrar(self, g):
        resolver_bathory(g)
        responder_dracula(g)
        assert_invariantes(self, g)

    def test_e01_efecto_ataque_y_bloqueos(self):
        for seed in range(134800, 134815):
            for ataque in ("este", "anterior", "ninguno"):
                for bloqueos in (0, 1):
                    with self.subTest(seed=seed, ataque=ataque,
                                      bloqueos=bloqueos):
                        g, bathory, _bs = preparar(
                            seed, ataque=ataque, bloqueos=bloqueos)
                        E.aplicar(g, ["modificar_fuerza"], P1,
                                  carta=bathory.uid, signo="pierde", n=1,
                                  duracion="turno")
                        self._cerrar(g)

    def test_e02_dos_bathory_efecto_global(self):
        for seed in range(134820, 134835):
            with self.subTest(seed=seed):
                g = partida_nucleo(seed)
                b1 = viva(g, P0, BATHORY, Zone.LINEA_DEFENSA)
                b2 = viva(g, P0, BATHORY, Zone.LINEA_ATAQUE)
                for n in NOMBRES:
                    poner(g, P0, n, Zone.CASTILLO)
                for b in (b1, b2):
                    g.state.registrar_historial(P0, "ataque", inst=b)
                E.aplicar(g, ["modificar_fuerza"], P1, todas=True,
                          de="rival", filtro="aliado", signo="pierde", n=1,
                          duracion="turno")
                self._cerrar(g)

    def test_e03_destruir_y_desterrar(self):
        for seed in range(134840, 134855):
            for verbo in ("destruir", "desterrar"):
                with self.subTest(seed=seed, verbo=verbo):
                    g, bathory, _bs = preparar(seed, bloqueos=1)
                    if verbo == "destruir":
                        E.aplicar(g, ["destruir"], P1, n=1,
                                  carta=bathory.uid, a="rival")
                    else:
                        E.aplicar(g, ["desterrar"], P1, n=1,
                                  carta=bathory.uid, a="ambos")
                    self._cerrar(g)

    def test_e04_repetibilidad(self):
        for seed in range(134860, 134875):
            with self.subTest(seed=seed):
                g1, b1, _ = preparar(seed, bloqueos=1)
                E.aplicar(g1, ["modificar_fuerza"], P1, carta=b1.uid,
                          signo="pierde", n=1, duracion="turno")
                resolver_bathory(g1)
                responder_dracula(g1)
                g2, b2, _ = preparar(seed, bloqueos=1)
                E.aplicar(g2, ["modificar_fuerza"], P1, carta=b2.uid,
                          signo="pierde", n=1, duracion="turno")
                resolver_bathory(g2)
                responder_dracula(g2)
                self.assertEqual(huella_estado(g1), huella_estado(g2))
                self.assertEqual(hash_log(g1), hash_log(g2))


if __name__ == "__main__":
    unittest.main()
