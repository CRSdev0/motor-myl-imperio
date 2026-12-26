"""Continuación local de L4 ligada a una copia exacta y a su configuración."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import tempfile


def _json(datos):
    return json.dumps(datos, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False)


def _es_fuente(ruta):
    return (not any(x in {".git", "__pycache__", ".pytest_cache"} for x in ruta.parts)
            and ruta.suffix not in (".pyc", ".pyo", ".sqlite-journal", ".sqlite-wal", ".sqlite-shm"))


def huella_candidato(raiz):
    """Incluye código, tests, datos, bases, reglas y fuentes de las cartas."""
    raiz = Path(raiz)
    archivos = list(raiz.glob("*.sqlite")) + [raiz / "AGENTS.md", raiz / "README.md"]
    dirs = [raiz / d for d in ("myl", "tests", "tools", "datos", "Documentacion")]
    dirs += sorted(p for p in raiz.glob("Edicion *") if p.is_dir())
    for d in dirs:
        archivos.extend(p for p in d.rglob("*") if p.is_file())
    h = hashlib.sha256()
    for p in sorted(archivos, key=lambda f: f.relative_to(raiz).as_posix()):
        rel = p.relative_to(raiz)
        if _es_fuente(rel):
            with p.open("rb") as fh:
                dato = hashlib.file_digest(fh, "sha256").hexdigest()
            h.update((_json([rel.as_posix(), dato]) + "\n").encode("ascii"))
    return h.hexdigest()


class CheckpointError(ValueError):
    pass


class Checkpoint:
    def __init__(self, destino, raiz, plan):
        destino, raiz = Path(destino).resolve(), Path(raiz).resolve()
        if destino.is_relative_to(raiz):
            raise CheckpointError("El checkpoint debe estar fuera de la copia del proyecto.")
        self.dir = destino
        self.candidato = huella_candidato(raiz)
        marca = {"schema": 1, "candidato_sha256": self.candidato, "plan": plan,
                 "python": sys.version, "ejecutable": sys.executable,
                 "plataforma": [sys.platform, platform.machine()],
                 "variables": {x: os.environ.get(x) for x in
                               ("PYTHONHASHSEED", "PYTHONUTF8", "PYTHONPATH",
                                "PYTHONHOME", "ROBUSTEZ_PARTIDAS")}}
        self.clave = hashlib.sha256(_json(marca).encode("ascii")).hexdigest()
        self.dir.mkdir(parents=True, exist_ok=True)
        registro = self.dir / "plan.json"
        if not registro.exists() and any(self.dir.iterdir()):
            raise CheckpointError("El directorio no está vacío y no tiene plan de checkpoint.")
        try:
            with registro.open("x", encoding="utf-8", newline="\n") as fh:
                fh.write(_json(marca) + "\n")
        except FileExistsError:
            try:
                anterior = json.loads(registro.read_text(encoding="utf-8"))
            except (OSError, ValueError) as e:
                raise CheckpointError("No se pudo leer el plan del checkpoint.") from e
            if _json(anterior) != _json(marca):
                raise CheckpointError("El checkpoint es de otro código, intérprete o plan; usa otro directorio.")

    @staticmethod
    def _identidad(tarea):
        # json es una ruta temporal, no parte de la identidad reproducible.
        return {k: v for k, v in tarea.items() if k != "json"}

    def _archivo(self, tarea):
        digest = hashlib.sha256(_json(self._identidad(tarea)).encode("ascii")).hexdigest()
        return self.dir / f"tarea-{digest}.json"

    def recuperar(self, tarea):
        try:
            fila = json.loads(self._archivo(tarea).read_text(encoding="utf-8"))
            if fila["clave"] != self.clave or _json(fila["tarea"]) != _json(self._identidad(tarea)):
                return None
            r = fila["resultado"]
            if (r["ok"] is not True or r["tipo"] != tarea["tipo"]
                    or r["nombre"] != tarea["nombre"] or type(r["dt"]) not in (int, float)
                    or r["dt"] < 0 or not isinstance(r["salida"], str)):
                return None
            if tarea["tipo"] == "grupo":
                if [m["nombre"] for m in r["miembros"]] != tarea["miembros"]:
                    return None
                if any(m["ok"] is not True or type(m["dt"]) not in (int, float)
                       or m["dt"] < 0 or not isinstance(m["salida"], str) for m in r["miembros"]):
                    return None
            else:
                esperado = tarea.get("shard")
                if _json(r["shard"]) != _json(esperado):
                    return None
                if tarea.get("json") and not isinstance(r["json"], dict):
                    return None
            return r
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def registrar(self, tarea, resultado):
        fila = {"clave": self.clave, "tarea": self._identidad(tarea), "resultado": resultado}
        # Escribir/renombrar de manera atómica: nunca se reutiliza un fichero a medias.
        temp = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                            dir=self.dir, suffix=".tmp", delete=False) as fh:
                temp = Path(fh.name)
                fh.write(_json(fila) + "\n")
            temp.replace(self._archivo(tarea))
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)
