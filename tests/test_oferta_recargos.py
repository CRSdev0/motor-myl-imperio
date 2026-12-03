"""Regresión de la auditoría 4b7af04 §2.1 residual.

Un Talismán con modos declara sus objetivos dentro de cada modo. El pago cobra
el recargo «afectar a tus Aliados» (#037) y el recargo por ACCIÓN (#286)
después de declarar modo y objetivos, pero la OFERTA solo miraba el programa de
nivel superior. Resultado: la carta se ofrecía con 1 Oro y el pago la rechazaba
(o lanzaba `GameError` con el recargo de acción).

Estas semillas reproducen los dos síntomas jugando la partida completa:
  * 672 / 1812: «Segundo Sello» ofrecido y rechazado por el recargo «afectar».
  * 473 / 1843: `GameError` al pagar el recargo por ACCIÓN.

Las cuatro partidas usan el motor real (mazos, bot y resolución de elecciones),
no una comprobación de que la carta «se ofrece».
"""
from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from test_regresion import jugar_una  # noqa: E402


class OfertaRecargos(unittest.TestCase):
    def _limpia(self, seed: int) -> None:
        estado, dato = jugar_una(seed)
        self.assertEqual(estado, "ok", f"semilla {seed}: {dato}")

    def test_semilla_672_no_ofrece_si_no_paga_el_recargo_afectar(self):
        self._limpia(672)

    def test_semilla_1812_no_ofrece_si_no_paga_el_recargo_afectar(self):
        self._limpia(1812)

    def test_semilla_473_no_lanza_el_recargo_de_accion(self):
        self._limpia(473)

    def test_semilla_1843_no_lanza_el_recargo_de_accion(self):
        self._limpia(1843)


if __name__ == "__main__":
    unittest.main()
