"""Guardas del registro de suites del runner.

Evita duplicados (que hacían ejecutar dos veces la misma suite), ficheros
inexistentes y perfiles vacíos. No ejecuta ninguna suite.
"""
from __future__ import annotations

import os
from contextlib import redirect_stderr
from io import StringIO
import sys
import unittest
from argparse import Namespace

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "tests"))

import run_all  # noqa: E402


class RegistroSuites(unittest.TestCase):
    def test_no_hay_nombres_duplicados(self):
        nombres = [s[0] for s in run_all.SUITES]
        self.assertEqual(len(nombres), len(set(nombres)),
                         f"duplicados: {[n for n in nombres if nombres.count(n) > 1]}")

    def test_todos_los_ficheros_existen(self):
        faltan = [a for _n, a, _l in run_all.SUITES
                  if not os.path.exists(os.path.join(RAIZ, "tests", a))]
        self.assertEqual(faltan, [])

    def test_todos_los_tests_estan_registrados(self):
        registrados = {a for _n, a, _l in run_all.SUITES}
        en_disco = {a for a in os.listdir(os.path.join(RAIZ, "tests"))
                    if a.startswith("test_") and a.endswith(".py")}
        self.assertEqual(en_disco - registrados, run_all.ARCHIVOS_MUTACION)

    def test_perfiles_con_suites(self):
        self.assertIn("nuevo", run_all.PERFILES)
        lote = [s for s in run_all.SUITES
                if s[0] not in run_all.SUITES_LOTE_SALTAR]
        self.assertGreater(len(lote), 300)
        dracula = [s for s in run_all.SUITES
                   if run_all._es_dracula(s[0], s[1])]
        self.assertGreaterEqual(len(dracula), 2)

    def test_el_perfil_nuevo_reconoce_lotes_futuros(self):
        self.assertTrue(run_all._es_dracula(
            "lote_dracula_01", "test_lote_dracula_01.py"))
        self.assertFalse(run_all._es_dracula("costes", "test_costes.py"))

    def test_el_runner_rechaza_nombre_incorrecto_aunque_haya_otra_suite_valida(self):
        log = StringIO()
        with redirect_stderr(log), self.assertRaises(SystemExit) as fallo:
            run_all.main(["--suite", "costes", "--suite", "nombre_inexistente"])
        self.assertEqual(fallo.exception.code, 2)
        self.assertIn("nombre_inexistente", log.getvalue())

    def test_shards_nunca_exceden_los_trabajos_pedidos(self):
        args = Namespace(sin_fragmentar=False, jobs=10, perfil="completo")
        for nombre in run_all.SUITES_FRAGMENTABLES:
            n = run_all._n_shards(nombre, args)
            self.assertGreaterEqual(n, 1)
            self.assertLessEqual(n, 4)
        args.jobs = 1
        self.assertEqual(run_all._n_shards("fuzz", args), 1)


if __name__ == "__main__":
    unittest.main()
