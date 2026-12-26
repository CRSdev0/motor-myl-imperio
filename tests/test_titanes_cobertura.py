"""Integridad del manifiesto de cobertura y analisis de lotes de Titanes.

No prueba cartas: fija que el manifiesto cubre las 308 fichas, que no hay
errores de catalogo y que el manifiesto y el analisis de lotes por dificultad
estan al dia.
"""
from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from tools import analizar_titanes as A  # noqa: E402
from tools import manifiesto_cobertura_titanes as M  # noqa: E402


class CoberturaTitanes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = M.construir()
        cls.texto_json, cls.texto_md = M._textos(cls.doc)
        cls.analisis = A.construir()
        cls.ana_json, cls.ana_md = A._textos(cls.analisis)

    def test_308_cartas_y_numeracion(self):
        self.assertEqual(self.doc["total"], 308)
        numeros = [f["numero"] for f in self.doc["cartas"]]
        esperados = [n for n in range(4001, 4310) if n != 4220]
        self.assertEqual(numeros, esperados)

    def test_catalogo_y_base_coinciden(self):
        self.assertEqual(self.doc["catalogo_faltante"], [])
        self.assertEqual(self.doc["catalogo_sobrante"], [])

    def test_no_hay_errores_de_cobertura(self):
        self.assertEqual(M.errores(self.doc), [])

    def test_manifiesto_generado_esta_al_dia(self):
        for ruta, esperado in ((M.RUTA_JSON, self.texto_json),
                               (M.RUTA_MD, self.texto_md)):
            with open(ruta, encoding="utf-8") as fh:
                actual = fh.read()
            self.assertEqual(
                actual, esperado,
                f"{os.path.relpath(ruta, RAIZ)} desactualizado; ejecuta "
                "`python tools/manifiesto_cobertura_titanes.py`")

    def test_analisis_y_lotes_cubren_todos_los_disenos_sin_duplicar(self):
        r = self.analisis["resumen"]
        self.assertEqual(r["fichas"], 308)
        self.assertEqual(r["disenos_unicos"], 228)
        en_lotes = [
            c["numero"] for lote in self.analisis["lotes"]
            for c in lote["cartas"]
        ]
        self.assertEqual(len(en_lotes), 228)
        self.assertEqual(len(set(en_lotes)), 228)
        for ruta, esperado in ((A.RUTA_JSON, self.ana_json),
                               (A.RUTA_MD, self.ana_md)):
            with open(ruta, encoding="utf-8") as fh:
                actual = fh.read()
            self.assertEqual(
                actual, esperado,
                f"{os.path.relpath(ruta, RAIZ)} desactualizado; ejecuta "
                "`python tools/analizar_titanes.py`")

    def test_el_checker_detecta_una_completa_sin_tests(self):
        falso = {
            "catalogo_faltante": [], "catalogo_sobrante": [],
            "cartas": [{
                "numero": 4001, "nombre": "X", "n_tests": 0,
                "clausulas": 2, "falta_test": True,
                "texto_divergente": False,
            }],
        }
        self.assertTrue(any("#4001" in e for e in M.errores(falso)))

    def test_el_checker_detecta_texto_divergente(self):
        falso = {
            "catalogo_faltante": [], "catalogo_sobrante": [],
            "cartas": [{
                "numero": 4002, "nombre": "Y", "n_tests": 2,
                "clausulas": 2, "falta_test": False,
                "texto_divergente": True,
            }],
        }
        self.assertTrue(any("#4002" in e for e in M.errores(falso)))


if __name__ == "__main__":
    unittest.main()
