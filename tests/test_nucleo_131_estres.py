"""Estres de nucleo del lote 131.

Cuatro bloques de escenarios encadenados sobre la ventana de respuesta, el
pago extra, Anular y la entrada en juego. Cada escenario termina con las
invariantes comunes de `plantilla_nucleo`.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import Zone  # noqa: E402
from plantilla_nucleo import (  # noqa: E402
    P0, P1, Action, assert_invariantes, eventos, hash_log, huella_estado,
    oro, partida_nucleo, poner, responder_dracula, viva,
)
from myl.engine import GameError  # noqa: E402

PSICO = 1186
CALEUCHE = 1196
VISION = 1222
ALIADO = 1152
ALIADO_1 = 1039
TOTEM = 1048


def preparar(seed, *, oro_p0=3, vision=True, caleuche=False):
    g = partida_nucleo(seed)
    psico = viva(g, P0, PSICO, Zone.MANO)
    objetivo = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
    for _ in range(10):
        poner(g, P0, ALIADO_1, Zone.CASTILLO)
        poner(g, P1, ALIADO_1, Zone.CASTILLO)
    if vision:
        viva(g, P1, VISION, Zone.MANO)
    if caleuche:
        viva(g, P1, CALEUCHE, Zone.MANO)
    oro(g, P0, oro_p0)
    oro(g, P1, 2)
    return g, psico, objetivo


def resolver_psico(g, psico, *, extra, modo):
    """Juega la Psicofonia indicada y decide extra/modo."""
    g.aplicar(Action.jugar(psico.uid))
    for _ in range(20):
        if not g.elecciones:
            return psico
        e = g.elecciones[0]
        if e.clave.startswith("jugar_pago_extra"):
            g.aplicar(Action.elegir_opcion("1" if extra else "0"))
        elif e.parametro == "_modo_talisman":
            g.aplicar(Action.elegir_opcion(modo))
        elif e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas(
                tuple(e.candidatos[:max(1, e.minimo)])))
        else:
            responder_dracula(g)
            return psico
    return psico


class Estres131(unittest.TestCase):
    def _comprobar(self, g):
        responder_dracula(g)
        assert_invariantes(self, g)

    def test_e01_extra_y_modos(self):
        for seed in range(131800, 131820):
            for extra in (False, True):
                for modo in ("carta_coste_2", "aliado_paga_oro"):
                    with self.subTest(seed=seed, extra=extra, modo=modo):
                        g, psico, _obj = preparar(seed, oro_p0=3)
                        resolver_psico(g, psico, extra=extra, modo=modo)
                        self._comprobar(g)

    def test_e02_oro_justo_y_vision(self):
        for seed in range(131820, 131840):
            for extra in (False, True):
                with self.subTest(seed=seed, extra=extra):
                    g, psico, _obj = preparar(seed, oro_p0=2, vision=True)
                    try:
                        resolver_psico(g, psico, extra=extra, modo="carta_coste_2")
                    except GameError:
                        pass
                    self._comprobar(g)

    def test_e03_caleuche_y_permanentes(self):
        for seed in range(131840, 131855):
            with self.subTest(seed=seed):
                g = partida_nucleo(seed)
                totem = poner(g, P0, TOTEM, Zone.MANO)
                caleuche = viva(g, P1, CALEUCHE, Zone.MANO)
                for _ in range(6):
                    poner(g, P0, ALIADO_1, Zone.CASTILLO)
                    poner(g, P1, ALIADO_1, Zone.CASTILLO)
                oro(g, P1, 2)
                from myl.engine import efectos as E
                E.jugar(g, P0, origen="mano", filtro="totem",
                        sin_coste=True, opcional=False)
                if any(e.tipo.value == "respuesta" for e in g.elecciones):
                    g.aplicar(Action.jugar(caleuche.uid))
                self._comprobar(g)

    def test_e04_repetibilidad_de_escenario(self):
        for seed in range(131860, 131875):
            with self.subTest(seed=seed):
                g1, p1, _ = preparar(seed, oro_p0=3)
                resolver_psico(g1, p1, extra=True, modo="carta_coste_2")
                responder_dracula(g1)
                h1 = huella_estado(g1)
                g2, p2, _ = preparar(seed, oro_p0=3)
                resolver_psico(g2, p2, extra=True, modo="carta_coste_2")
                responder_dracula(g2)
                self.assertEqual(h1, huella_estado(g2))
                self.assertEqual(hash_log(g1), hash_log(g2))


if __name__ == "__main__":
    unittest.main()
