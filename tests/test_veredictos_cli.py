"""Contratos de salida, con los puntos de entrada de las tres simulaciones."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

RAIZ = Path(__file__).resolve().parents[1]


def invocar(herramienta, *args):
    return subprocess.run(
        [sys.executable, "-B", f"tools/{herramienta}.py", *map(str, args)],
        cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=45, check=False,
    )


class VeredictosCLI(unittest.TestCase):
    def test_las_tres_cli_rechazan_partidas_cero_o_negativas_sin_artefacto(self):
        with tempfile.TemporaryDirectory() as d:
            destino = Path(d) / "resultado.json"
            log = Path(d) / "salida.log"
            for herramienta in ("simular_onyria", "simular_libertadores", "simular_compuestas"):
                logs = [] if herramienta == "simular_compuestas" else ["--log", log]
                for cantidad in (0, -1):
                    with self.subTest(herramienta=herramienta, cantidad=cantidad):
                        r = invocar(herramienta, "--partidas", cantidad,
                                    "--salida", destino, *logs)
                        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                        self.assertIn("--partidas debe ser al menos 1", r.stderr)
                        self.assertFalse(destino.exists())
                        self.assertFalse(log.exists())

    def test_una_muestra_real_no_certifica_las_fases_omitidas(self):
        with tempfile.TemporaryDirectory() as d:
            salida, log = Path(d) / "resultado.json", Path(d) / "salida.log"
            r = invocar("simular_onyria", "--partidas", 1, "--workers", 1,
                        "--desde", 400000, "--timeout", 12, "--determinismo", 0,
                        "--salida", salida, "--log", log)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            datos = json.loads(salida.read_text(encoding="utf-8"))["resumen"]
            self.assertTrue(datos["apto_general"])
            self.assertEqual(datos["alcance"], "simulacion")
            self.assertEqual(datos["fase2_onyria"]["completadas"], 1)
            self.assertEqual(datos["estado_fases"], {
                "fase0_chequeos": "no_evaluada", "fase1_l4": "no_evaluada",
                "fase2_onyria": "ok", "fase3_determinismo": "no_evaluada",
            })
            self.assertEqual(datos["fases_exigidas"], ["fase2_onyria"])

    def test_determinismo_solicitado_si_se_mide_es_exigido(self):
        with tempfile.TemporaryDirectory() as d:
            salida, log = Path(d) / "resultado.json", Path(d) / "salida.log"
            r = invocar("simular_onyria", "--partidas", 1, "--workers", 1,
                        "--desde", 400000, "--timeout", 12, "--determinismo", 1,
                        "--salida", salida, "--log", log)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            datos = json.loads(salida.read_text(encoding="utf-8"))["resumen"]
            self.assertIn("fase3_determinismo", datos["fases_exigidas"])
            self.assertEqual(datos["estado_fases"]["fase3_determinismo"], "ok")
            self.assertEqual(datos["fase3_determinismo"]["probadas"], 1)


if __name__ == "__main__":
    unittest.main()
