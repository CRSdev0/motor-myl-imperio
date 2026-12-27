"""Integridad del manifiesto de cobertura y analisis de lotes de Onyria.

No prueba cartas: fija que el manifiesto cubre las 384 fichas, que no hay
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

from tools import analizar_onyria as A  # noqa: E402
from tools import manifiesto_cobertura_onyria as M  # noqa: E402


class CoberturaOnyria(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = M.construir()
        cls.texto_json, cls.texto_md = M._textos(cls.doc)
        cls.analisis = A.construir()
        cls.ana_json, cls.ana_md = A._textos(cls.analisis)

    def test_384_cartas_y_numeracion(self):
        self.assertEqual(self.doc["total"], 384)
        numeros = [f["numero"] for f in self.doc["cartas"]]
        esperados = [n for n in range(3001, 3386) if n != 3310]
        self.assertEqual(numeros, esperados)

    def test_espejo_completo_ambas_impresiones(self):
        es = [f for f in self.doc["cartas"] if f["numero"] in (3149, 3248)]
        self.assertEqual({f["numero"] for f in es}, {3149, 3248})
        self.assertTrue(all(f["estado"] == "completa" for f in es))
        self.assertTrue(all(f["pendiente"].startswith("Carta completa") for f in es))
        self.assertTrue(all(f["clausulas"] > 0 for f in es))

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
                "`python tools/manifiesto_cobertura_onyria.py`")

    def test_analisis_y_lotes_cubren_todos_los_disenos_sin_duplicar(self):
        r = self.analisis["resumen"]
        self.assertEqual(r["fichas"], 384)
        self.assertEqual(r["disenos_unicos"], 281)
        en_lotes = [
            c["numero"] for lote in self.analisis["lotes"]
            for c in lote["cartas"]
        ]
        self.assertEqual(len(en_lotes), 281)
        self.assertEqual(len(set(en_lotes)), 281)
        for ruta, esperado in ((A.RUTA_JSON, self.ana_json),
                               (A.RUTA_MD, self.ana_md)):
            with open(ruta, encoding="utf-8") as fh:
                actual = fh.read()
            self.assertEqual(
                actual, esperado,
                f"{os.path.relpath(ruta, RAIZ)} desactualizado; ejecuta "
                "`python tools/analizar_onyria.py`")

    def test_el_checker_detecta_una_completa_sin_tests(self):
        falso = {
            "catalogo_faltante": [], "catalogo_sobrante": [],
            "cartas": [{
                "numero": 3001, "nombre": "X", "n_tests": 0,
                "clausulas": 2, "falta_test": True,
                "texto_divergente": False,
            }],
        }
        self.assertTrue(any("#3001" in e for e in M.errores(falso)))

    def test_el_checker_detecta_texto_divergente(self):
        falso = {
            "catalogo_faltante": [], "catalogo_sobrante": [],
            "cartas": [{
                "numero": 3002, "nombre": "Y", "n_tests": 2,
                "clausulas": 2, "falta_test": False,
                "texto_divergente": True,
            }],
        }
        self.assertTrue(any("#3002" in e for e in M.errores(falso)))


if __name__ == "__main__":
    unittest.main()
