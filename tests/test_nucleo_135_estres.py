"""Estres de nucleo del lote 135.

Escenarios encadenados de captura y replay de Llamada Sombria.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Zone, activaciones_dracula, colocar_dracula, relleno_dracula,
)
from plantilla_nucleo import (  # noqa: E402
    P0, P1, assert_invariantes, eventos, hash_log, huella_estado,
    partida_nucleo, responder_dracula,
)

LLAMADA = 1078
HACHA_DANESA = 1174
ESPADA_JUICIO = 1225
ALIADO = 1002
ALIADO_BARATO = 1039


def base(seed, *, oro=2):
    g = partida_nucleo(seed)
    relleno_dracula(g, P0, Zone.CASTILLO, 8)
    relleno_dracula(g, P1, Zone.CASTILLO, 8)
    for _ in range(oro):
        g.state.oro_de_prueba(P0)
    return g


def escenario_espada(seed, *, oro=2, llamadas=1):
    g = base(seed, oro=oro)
    aliado = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
    espada = colocar_dracula(g, P0, ESPADA_JUICIO, Zone.CEMENTERIO)
    cartas = [colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
              for _ in range(llamadas)]
    return g, aliado, espada, cartas


def escenario_hacha(seed, *, oro=2, llamadas=1):
    g = base(seed, oro=oro)
    colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
    hacha = colocar_dracula(g, P0, HACHA_DANESA, Zone.LINEA_APOYO)
    objetivo = colocar_dracula(g, P1, ALIADO_BARATO, Zone.LINEA_DEFENSA)
    cartas = [colocar_dracula(g, P0, LLAMADA, Zone.CEMENTERIO)
              for _ in range(llamadas)]
    return g, hacha, objetivo, cartas


class Estres135(unittest.TestCase):
    def test_e01_armas_oro_y_llamadas(self):
        for seed in range(135800, 135815):
            for arma in ("espada", "hacha"):
                for oro in (0, 2):
                    with self.subTest(seed=seed, arma=arma, oro=oro):
                        if arma == "espada":
                            g, aliado, carta, _ll = escenario_espada(
                                seed, oro=oro)
                            g.aplicar(activaciones_dracula(g, carta, P0)[0])
                            responder_dracula(g, elegir=(aliado.uid,))
                        else:
                            g, carta, objetivo, _ll = escenario_hacha(
                                seed, oro=oro)
                            g.aplicar(activaciones_dracula(g, carta, P0)[0])
                            responder_dracula(g, elegir=(objetivo.uid,))
                        assert_invariantes(self, g)

    def test_e02_objetivo_que_sale(self):
        for seed in range(135820, 135835):
            for variante in (0, 1):
              with self.subTest(seed=seed, variante=variante):
                g, hacha, objetivo, _ll = escenario_hacha(seed, oro=2)
                g.aplicar(activaciones_dracula(g, hacha, P0)[0])
                responder_dracula(g, elegir=(objetivo.uid,))
                self.assertEqual(g._replay_arma1_en_curso, 0)
                assert_invariantes(self, g)

    def test_e03_dos_llamadas_y_oro(self):
        for seed in range(135840, 135855):
            for oro in (0, 1, 2):
                with self.subTest(seed=seed, oro=oro):
                    g, aliado, espada, cartas = escenario_espada(
                        seed, oro=oro, llamadas=2)
                    g.aplicar(activaciones_dracula(g, espada, P0)[0])
                    responder_dracula(g, elegir=(aliado.uid,))
                    repetidas = len(eventos(g, "habilidad_arma1_repetida"))
                    self.assertEqual(repetidas, min(oro, 2))
                    assert_invariantes(self, g)

    def test_e04_repetibilidad(self):
        for seed in range(135860, 135875):
            with self.subTest(seed=seed):
                g1, a1, e1, _ = escenario_espada(seed, oro=2)
                g1.aplicar(activaciones_dracula(g1, e1, P0)[0])
                responder_dracula(g1, elegir=(a1.uid,))
                g2, a2, e2, _ = escenario_espada(seed, oro=2)
                g2.aplicar(activaciones_dracula(g2, e2, P0)[0])
                responder_dracula(g2, elegir=(a2.uid,))
                self.assertEqual(huella_estado(g1), huella_estado(g2))
                self.assertEqual(hash_log(g1), hash_log(g2))


if __name__ == "__main__":
    unittest.main()
