"""Regresiones de partidas forzadas (auditoría 4b7af04, revisión 2026-11-05).

Cada caso juega una partida completa en el motor con la carta forzada en el
mazo, usando la herramienta `tools/partidas_forzadas.py` (fuente de verdad de
estas partidas). Antes de la corrección fallaban:

* 710803 (#109 Cetro Demoniaco, variante 03): `GameError` de selección de Oro
  virtual porque la elección se abría con 1 crédito y la reanudación pedía 2.
  La causa era que #068 Baphomet descartaba una carta para reducir su coste y
  la elección de créditos perdía el descuento ya decidido.
* 713410 (#135 Despertar de Behemot, variante 10): la activada de #028 (Miguel)
  se ofrecía con 0 Oro y el verbo `jugar` la rechazaba al declarar el objetivo:
  el recargo «afectar a tus Aliados» (#037) no cabía en la oferta.
"""
from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "tools"))

import partidas_forzadas as PF  # noqa: E402


class PartidasForzadasRegresion(unittest.TestCase):
    def _limpia(self, seed: int) -> None:
        estado, dato = PF.jugar(seed)
        self.assertEqual(estado, "ok", f"semilla {seed}: {dato}")

    def test_la_herramienta_cubre_las_302_cartas(self):
        # El rango por defecto perdia la primera carta (301 de 302): con
        # `--desde 1 --hasta len(TODAS)` deben salir 302 x 6 semillas.
        class Args:
            seed = None
            cartas = None
            desde = 1
            hasta = len(PF.TODAS)
            variante_inicial = 0
            semillas = 6

        semillas = PF._semillas_de(Args())
        self.assertEqual(len(semillas), len(PF.TODAS) * 6)
        self.assertEqual({PF.decodificar(s)[0] for s in semillas},
                         set(range(len(PF.TODAS))))

    def test_710803_baphomet_descarta_y_paga_con_oro_virtual(self):
        self._limpia(710803)

    def test_705402_marca_bestia_no_ofrece_si_el_objetivo_no_cabe(self):
        self._limpia(705402)

    def test_713410_miguel_no_ofrece_jugar_si_no_cabe_el_recargo_afectar(self):
        self._limpia(713410)


if __name__ == "__main__":
    unittest.main()
