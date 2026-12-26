"""Pruebas acotadas del checkpoint L4; no ejecutan partidas."""
from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from _qa_checkpoint import Checkpoint, CheckpointError
from test_regresion import N_PARTIDAS, _parse


class CheckpointL4(unittest.TestCase):
    def setUp(self):
        padre = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.raiz, self.destino = padre / "proyecto", padre / "checkpoint"
        self.raiz.mkdir()
        for nombre in ("AGENTS.md", "README.md", "base.sqlite"):
            (self.raiz / nombre).write_text(nombre, encoding="utf-8")
        self.plan = {"perfil": "completo", "jobs": 2, "suites": [("prueba", "x.py", 90)]}

    def abrir(self):
        return Checkpoint(self.destino, self.raiz, self.plan)

    def test_reutiliza_solamente_la_misma_tarea_aprobada(self):
        c = self.abrir()
        tarea = {"tipo": "suite", "nombre": "regresion", "lote_l4": (0, 25),
                 "limite": 300, "shard": None, "json": None}
        r = {"tipo": "suite", "nombre": "regresion", "dt": 0.3, "ok": True,
             "shard": None, "salida": "100/100", "json": None}
        c.registrar(tarea, r)
        self.assertEqual(self.abrir().recuperar(tarea), r)
        self.assertIsNone(self.abrir().recuperar(dict(tarea, lote_l4=(1, 25))))
        c.registrar(tarea, dict(r, ok=False))
        self.assertIsNone(self.abrir().recuperar(tarea))

    def test_roto_o_ruta_json_distinta_no_falsean_resultado(self):
        c = self.abrir()
        tarea = {"tipo": "suite", "nombre": "robustez_f1", "limite": 300,
                 "shard": (0, 2), "json": "temporal/primero"}
        r = {"tipo": "suite", "nombre": "robustez_f1", "dt": 0.3, "ok": True,
             "shard": (0, 2), "salida": "fragmento", "json": {"cobertura": {}, "fallos": []}}
        c.registrar(tarea, r)
        previo = self.abrir().recuperar(dict(tarea, json="temporal/segundo"))
        self.assertEqual(previo["json"], r["json"])
        next(self.destino.glob("tarea-*.json")).write_text('{"cortado":', encoding="utf-8")
        self.assertIsNone(self.abrir().recuperar(tarea))

    def test_no_reutiliza_otro_candidato_ni_plan(self):
        self.abrir()
        self.plan["jobs"] = 3
        with self.assertRaises(CheckpointError):
            self.abrir()
        self.plan["jobs"] = 2
        (self.raiz / "base.sqlite").write_text("otra versión", encoding="utf-8")
        with self.assertRaises(CheckpointError):
            self.abrir()

    def test_protege_copia_original(self):
        with self.assertRaises(CheckpointError):
            Checkpoint(self.raiz / "local", self.raiz, self.plan)
        self.assertFalse((self.raiz / "local").exists())

    def test_intervalos_exhaustivos_sin_saltar_ni_duplicar_semillas(self):
        seeds = []
        for k in range(25):
            a = _parse(["--lote-l4", f"{k}/25", "--jobs", "2"])
            seeds += list(range(a.desde, a.desde + a.partidas))
        self.assertEqual(seeds, list(range(N_PARTIDAS)))
        self.assertEqual(N_PARTIDAS, 2500)


if __name__ == "__main__":
    unittest.main()
