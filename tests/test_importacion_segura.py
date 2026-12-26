"""Exportaciones aisladas, nunca regeneración implícita del catálogo publicado."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from tools import importar_dracula, importar_libertadores, importar_onyria

EDICIONES = (
    ("dracula", importar_dracula, 240),
    ("libertadores", importar_libertadores, 256),
    ("onyria", importar_onyria, 384),
)


def huella(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cli(edicion, *args):
    return subprocess.run(
        [sys.executable, "-B", f"tools/importar_{edicion}.py", *map(str, args)],
        cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=30, check=False,
    )


class ImportacionSegura(unittest.TestCase):
    def test_destino_obligatorio_y_directorio_existente_intacto(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            for edicion, _, _ in EDICIONES:
                with self.subTest(edicion=edicion):
                    vacio = cli(edicion)
                    self.assertEqual(vacio.returncode, 2, vacio.stdout + vacio.stderr)
                    self.assertIn("--destino", vacio.stderr)
                    existente = t / edicion
                    existente.mkdir()
                    catalogo = existente / f"{edicion}.json"
                    catalogo.write_bytes(b'{"implementado":true}')
                    db = existente / f"myl_{edicion}.sqlite"
                    db.write_bytes(b"datos anteriores")
                    antes = [huella(f) for f in (catalogo, db)]
                    r = cli(edicion, "--destino", existente, "--crear-catalogo")
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.assertIn("no se sobrescribe", r.stderr)
                    self.assertEqual([huella(f) for f in (catalogo, db)], antes)
                    self.assertEqual(set(existente.iterdir()), {catalogo, db})

    def test_exportacion_predeterminada_solo_escribe_sqlite_nuevo(self):
        with tempfile.TemporaryDirectory() as t:
            for edicion, modulo, total in EDICIONES:
                with self.subTest(edicion=edicion):
                    destino = Path(t) / edicion
                    self.assertEqual(modulo.importar(destino=destino), (total, 0))
                    base = destino / f"myl_{edicion}.sqlite"
                    self.assertEqual(list(destino.iterdir()), [base])
                    con = sqlite3.connect(base.resolve().as_uri() + "?mode=ro", uri=True)
                    try:
                        self.assertEqual(con.execute("SELECT COUNT(*) FROM cartas").fetchone()[0], total)
                        self.assertEqual(con.execute("SELECT slug FROM ediciones").fetchone()[0], edicion)
                    finally:
                        con.close()

    def test_catalogo_inicial_solo_si_lo_pido_en_ruta_nueva(self):
        with tempfile.TemporaryDirectory() as t:
            for edicion, _, total in EDICIONES:
                with self.subTest(edicion=edicion):
                    destino = Path(t) / edicion
                    r = cli(edicion, "--destino", destino, "--crear-catalogo")
                    self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                    carpeta = destino / f"programas_{edicion}"
                    comun = json.loads((carpeta / "_comun.json").read_text(encoding="utf-8"))
                    fichas = json.loads((carpeta / f"{edicion}.json").read_text(encoding="utf-8"))["cartas"]
                    self.assertEqual(comun["_edicion"], edicion)
                    self.assertEqual(len(fichas), total)
                    self.assertFalse(any(x["completo_carta"] for x in fichas.values()))

    def test_fallo_durante_generacion_no_publica_una_base_parcial(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            fuente = t / "invalida.json"
            fuente.write_text('[{"numero_archivo":"invalido"}]', encoding="utf-8")
            destino = t / "no_crear"
            with self.assertRaises(ValueError):
                importar_dracula.importar(destino=destino, fuente=fuente)
            self.assertFalse(destino.exists())
            self.assertEqual(list(t.iterdir()), [fuente])


if __name__ == "__main__":
    unittest.main()
