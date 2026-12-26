"""Staging offline de fichas autorizadas de Kaiju vs Mecha: Titanes."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sqlite3

if __package__:
    from ._importacion_segura import carpeta_nueva, validar_base
else:
    from _importacion_segura import carpeta_nueva, validar_base

SLUG = "kvsm_titanes"
TIPOS = {"Aliado", "Talismán", "Tótem", "Arma", "Oro"}
TEXTO = ("raza", "raza_slug", "rareza", "habilidad", "sabores", "palabras_clave",
         "ilustrador", "errata", "codigo_coleccion")
REQUIRED = {"id", "numero", "nombre", "slug", "tipo", "habilidad", "coste_oro", "fuerza"}
SCHEMA = """
CREATE TABLE ediciones(id INTEGER PRIMARY KEY, slug TEXT UNIQUE NOT NULL, titulo TEXT NOT NULL);
CREATE TABLE cartas(id INTEGER PRIMARY KEY, numero TEXT UNIQUE NOT NULL,
 edicion_id INTEGER NOT NULL REFERENCES ediciones(id), nombre TEXT NOT NULL,
 slug TEXT UNIQUE NOT NULL, tipo TEXT NOT NULL, raza TEXT, raza_slug TEXT,
 rareza TEXT, habilidad TEXT NOT NULL, sabores TEXT, palabras_clave TEXT,
 ilustrador TEXT, errata TEXT, codigo_coleccion TEXT, coste_oro INTEGER, fuerza INTEGER);
"""


def _id(valor):
    return type(valor) is int and 0 < valor < 2**63


def _txt(v):
    return isinstance(v, str) and bool(v.strip()) and "\x00" not in v


def _slug(v):
    return _txt(v) and re.fullmatch(r"[a-z0-9]+(?:[_-][a-z0-9]+)*", v) is not None


def _json_sin_duplicados(pares):
    obj = {}
    for k, v in pares:
        if k in obj:
            raise ValueError(f"Campo JSON duplicado: {k!r}")
        obj[k] = v
    return obj


def importar(fichas, destino, *, autorizado=False, comparar=()):
    if autorizado is not True:
        raise ValueError("Se exige un export propio/autorizado y confirmación expresa.")
    path = Path(fichas)
    if not path.is_file() or path.stat().st_size > 16 * 1024 * 1024:
        raise ValueError("Entrada: archivo JSON local regular de hasta 16 MiB.")
    bruto = path.read_bytes()
    data = json.loads(bruto.decode("utf-8-sig"), object_pairs_hook=_json_sin_duplicados)
    if (not isinstance(data, dict)
            or set(data) != {"version", "edicion", "procedencia", "cartas"}
            or type(data["version"]) is not int or data["version"] != 1):
        raise ValueError("Bundle v1: se requieren edicion, procedencia y cartas.")
    ed = data["edicion"]
    if (not isinstance(ed, dict) or set(ed) != {"id", "slug", "titulo"}
            or ed["slug"] != SLUG or not _id(ed["id"]) or not _txt(ed["titulo"])):
        raise ValueError(f"La edición debe tener ID interno, título y slug {SLUG}.")
    if not _txt(data["procedencia"]):
        raise ValueError("Describe la procedencia de tu export autorizado.")
    cartas = data["cartas"]
    if not isinstance(cartas, list) or not 1 <= len(cartas) <= 5000:
        raise ValueError("cartas debe contener entre 1 y 5000 fichas.")
    filas, ids, nums, slugs = [], set(), set(), set()
    for c in cartas:
        if (not isinstance(c, dict) or not REQUIRED <= set(c)
                or set(c) - REQUIRED - set(TEXTO)):
            raise ValueError("Campos de ficha inválidos; no se aceptan programas.")
        if (not _id(c["id"]) or not _txt(c["nombre"]) or not _slug(c["slug"])
                or not _txt(c["numero"]) or not c["numero"].strip().isdigit()
                or not isinstance(c["tipo"], str) or c["tipo"] not in TIPOS):
            raise ValueError("ID, número, nombre, slug o tipo inválido.")
        if any(not isinstance(c.get(k, ""), str) or "\x00" in c.get(k, "") for k in TEXTO):
            raise ValueError("Campos de texto inválidos.")
        if any(c[k] is not None and (type(c[k]) is not int or not 0 <= c[k] < 2**31)
               for k in ("coste_oro", "fuerza")):
            raise ValueError("Coste y fuerza deben ser enteros no negativos o null.")
        num = c["numero"].strip().lstrip("0") or "0"
        if c["id"] in ids or num in nums or c["slug"] in slugs:
            raise ValueError("ID, número normalizado o slug duplicado.")
        ids.add(c["id"])
        nums.add(num)
        slugs.add(c["slug"])
        filas.append((c["id"], c["numero"].strip(), ed["id"], c["nombre"], c["slug"],
                      c["tipo"], *(c.get(k, "") for k in TEXTO),
                      c["coste_oro"], c["fuerza"]))
    comparadas = []
    for otras in comparar:
        origen = Path(otras).resolve()
        con = sqlite3.connect(origen.as_uri() + "?mode=ro", uri=True)
        try:
            con.execute("PRAGMA trusted_schema = OFF")
            if con.execute("SELECT id FROM ediciones WHERE id=? OR slug=?", (ed["id"], SLUG)).fetchone():
                raise ValueError(f"Colisión de edición con {origen.name}.")
            if any(i in ids for i, in con.execute("SELECT id FROM cartas")):
                raise ValueError(f"Colisión de ID de carta con {origen.name}.")
            comparadas.extend(slug for slug, in con.execute("SELECT slug FROM ediciones"))
        finally:
            con.close()
    with carpeta_nueva(destino) as stage:
        destino_db = stage / "myl_titanes.sqlite"
        con = sqlite3.connect(destino_db)
        try:
            con.execute("PRAGMA foreign_keys = ON")
            con.executescript(SCHEMA)
            con.execute("INSERT INTO ediciones VALUES (?, ?, ?)", (ed["id"], SLUG, ed["titulo"]))
            con.executemany("INSERT INTO cartas VALUES (" + ",".join("?" for _ in range(17)) + ")", filas)
            con.commit()
        finally:
            con.close()
        validar_base(destino_db, SLUG, len(filas))
        meta = {"estado": "fichas_sin_programas", "cartas": len(filas),
                "cartas_con_programas": 0, "jugable_certificado": False,
                "edicion": ed, "procedencia": data["procedencia"],
                "sha256_export": hashlib.sha256(bruto).hexdigest(),
                "ediciones_comparadas": sorted(set(comparadas))}
        (stage / "importacion.json").write_text(
            json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return meta


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fichas", required=True)
    p.add_argument("--destino", required=True)
    p.add_argument("--confirmar-export-autorizado", action="store_true")
    p.add_argument("--comparar", action="append", default=[], metavar="BASE_LOCAL")
    a = p.parse_args(argv)
    try:
        print(json.dumps(importar(a.fichas, a.destino, autorizado=a.confirmar_export_autorizado,
                                  comparar=a.comparar), ensure_ascii=False))
        return 0
    except (OSError, ValueError, sqlite3.Error) as exc:
        p.exit(2, f"Importación rechazada: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
