"""Lote 52 de la edicion Dracula: #1101 HIEMAL (dados)."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, jugar_dracula, partida_dracula,
    relleno_dracula, responder_dracula,
)

P0, P1 = 0, 1
HIEMAL = 1101


class _DadosFijos:
    """Sustituto minimo del RNG para fijar los dados de una prueba."""

    def __init__(self, valores):
        self.valores = list(valores)

    def randint(self, a, b):
        return self.valores.pop(0)


def montar(seed, dados):
    g = partida_dracula(seed)
    hiemal = colocar_dracula(g, P0, HIEMAL, Zone.MANO)
    relleno_dracula(g, P0, Zone.CASTILLO, 10)
    relleno_dracula(g, P1, Zone.CASTILLO, 20)
    g.rng._r = _DadosFijos(dados)
    jugar_dracula(g, hiemal)
    responder_dracula(g)
    return g, hiemal


class Hiemal1101(PlantillaDracula):
    def test_c1101_entrada_del_catalogo(self):
        e = self.assert_entrada(HIEMAL, completo_carta=True)
        self.assertEqual(e["inmunidades"], ["anular"])
        pasos = e["resolucion_talisman"]["programa"]
        self.assertEqual(pasos[0]["v"], "tirar_dados")
        self.assertEqual(pasos[1]["params"]["n"],
                         {"tipo": "dados_pares", "por": 3})

    def test_c1101_un_par_bota_tres(self):
        g, hiemal = montar(1101001, [2, 3, 5])
        self.assertEqual(g._dados_ultimo, (2, 3, 5))
        self.assertEqual(len(g.state.jugadores[P1].castillo), 17)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)
        self.assertIs(hiemal.zona, Zone.CEMENTERIO)

    def test_c1101_dos_pares_botan_seis(self):
        g, _ = montar(1101002, [2, 4, 5])
        self.assertEqual(len(g.state.jugadores[P1].castillo), 14)

    def test_c1101_tres_pares_botan_nueve(self):
        g, _ = montar(1101003, [2, 4, 6])
        self.assertEqual(len(g.state.jugadores[P1].castillo), 11)

    def test_c1101_sin_pares_no_bota(self):
        g, _ = montar(1101004, [3, 5, 3])
        self.assertEqual(len(g.state.jugadores[P1].castillo), 20)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    def test_c1101_un_1_genera_un_oro(self):
        g, _ = montar(1101005, [1, 3, 5])
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 20)

    def test_c1101_un_1_y_un_par_bota_y_genera(self):
        g, _ = montar(1101006, [1, 2, 5])
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 17)


if __name__ == "__main__":
    unittest.main()
