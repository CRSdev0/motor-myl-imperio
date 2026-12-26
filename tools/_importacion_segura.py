"""Exporta importaciones nuevas sin tocar los artefactos publicados."""
from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import sqlite3
import tempfile


@contextmanager
def carpeta_nueva(destino):
    """Prepara los datos aparte y publica sólo en una raíz nueva.

    Un error al importar no crea el destino. La creación exclusiva que
    realiza copytree también rechaza un destino aparecido durante el proceso.
    """
    final = Path(destino).absolute()
    if os.path.lexists(final):
        raise FileExistsError(f"El destino ya existe; no se sobrescribe: {final}")
    if not final.parent.is_dir():
        raise FileNotFoundError(f"No existe la carpeta padre del destino: {final.parent}")
    with tempfile.TemporaryDirectory(prefix=".myl-importar-", dir=final.parent) as temporal:
        preparado = Path(temporal)
        yield preparado
        shutil.copytree(preparado, final)


def validar_base(path: Path, edicion: str, cantidad: int) -> None:
    """Comprueba integridad y que no hay una edición o recuento inesperados."""
    con = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        integridad = con.execute("PRAGMA quick_check").fetchall()
        slugs = con.execute("SELECT slug FROM ediciones").fetchall()
        n = con.execute("SELECT COUNT(*) FROM cartas").fetchone()[0]
    finally:
        con.close()
    if integridad != [("ok",)] or slugs != [(edicion,)] or n != cantidad:
        raise ValueError(f"Base generada no válida: {path.name} ({edicion}, {n} fichas)")


def escribir_comun(origen, destino: Path, edicion: str) -> None:
    """Reutiliza el vocabulario, no la identidad de otra edición."""
    with open(origen, encoding="utf-8") as fh:
        datos = json.load(fh)
    datos["_edicion"] = edicion
    with destino.open("x", encoding="utf-8") as fh:
        json.dump(datos, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
