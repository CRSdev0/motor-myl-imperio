"""Importa la edicion Dracula desde ``Edicion Dracula/dracula_maestro.json``.

Exporta a una carpeta nueva (no modifica los datos publicados):
  * ``myl_dracula.sqlite``: base separada, con una fila en ``ediciones`` y las
    240 cartas. Los numeros globales son 1001..1240 para no colisionar con
    Angeles y Demonios (001..302).
  * Opcional: ``programas_dracula/`` con un ``_comun.json`` y un esqueleto
    ``dracula.json`` con las 240 entradas marcadas como no implementadas.

No modifica ``myl_vigilantes.sqlite`` ni ``datos/programas/``.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import unicodedata
from pathlib import Path

if __package__:
    from ._importacion_segura import carpeta_nueva, escribir_comun, validar_base
else:
    from _importacion_segura import carpeta_nueva, escribir_comun, validar_base

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTE = os.path.join(RAIZ, "Edicion Dracula", "dracula_maestro.json")
DB_NOMBRE = "myl_dracula.sqlite"
DIR_NOMBRE = "programas_dracula"
DIR_BASE = os.path.join(RAIZ, "datos", "programas")

EDICION_ID = 167
EDICION_SLUG = "dracula"
EDICION_TITULO = "DRAC - Dracula"
NUMERO_BASE = 1000          # 1001..1240
DEF_ID_BASE = 30000         # 30001..30240

RAREZAS = {
    "Ultrareal": "Ultra Real",
    "Megareal": "Mega Real",
}
RAZAS = {
    "Caballero": "caballero",
    "Dragón": "dragon",
    "Sombra": "sombra",
    "Bestia": "bestia",
    "Guerrero": "guerrero",
    "Héroe": "heroe",
    "Eterno": "eterno",
    "Faerie": "faerie",
    "Sacerdote": "sacerdote",
}


def _sin_acentos(texto: str) -> str:
    base = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in base if not unicodedata.combining(c))


def _slug(texto: str) -> str:
    limpio = _sin_acentos(texto).lower()
    limpio = re.sub(r"[^a-z0-9]+", "_", limpio).strip("_")
    return limpio or "carta"


def _raza(valor):
    if not valor:
        return "Sin Raza", "noraza"
    partes = [p.strip() for p in str(valor).split("/") if p.strip()]
    if not partes:
        return "Sin Raza", "noraza"
    return (
        "/".join(partes),
        "/".join(RAZAS.get(p, _slug(p)) for p in partes),
    )


def _crear_esquema(con: sqlite3.Connection) -> None:
    con.executescript(
        """
        CREATE TABLE ediciones (
            id INTEGER PRIMARY KEY,
            slug TEXT,
            titulo TEXT,
            orden INTEGER,
            fecha_lanzamiento TEXT,
            valida_imperio_hasta TEXT,
            es_imperio INTEGER
        );
        CREATE TABLE cartas (
            id INTEGER PRIMARY KEY,
            numero TEXT,
            edicion_id INTEGER,
            nombre TEXT NOT NULL,
            slug TEXT,
            tipo TEXT,
            raza TEXT,
            raza_slug TEXT,
            rareza TEXT,
            coste_oro TEXT,
            fuerza TEXT,
            habilidad TEXT,
            sabores TEXT,
            palabras_clave TEXT,
            ilustrador TEXT,
            errata TEXT,
            f_empire INTEGER DEFAULT 0,
            f_vcr INTEGER DEFAULT 0,
            f_infantry INTEGER DEFAULT 0,
            f_primera_era INTEGER DEFAULT 0,
            f_unified INTEGER DEFAULT 0,
            imagen TEXT,
            url_tor TEXT,
            perfil_ok INTEGER DEFAULT 1,
            imagen_local TEXT,
            habilidad_cursiva TEXT,
            codigo_coleccion TEXT,
            numero_archivo INTEGER
        );
        """
    )


def importar(*, destino, escribir_catalogo: bool = False,
             fuente: str = FUENTE) -> tuple[int, int]:
    with carpeta_nueva(destino) as salida:
        cartas, programas = _generar(salida, escribir_catalogo, fuente)
        validar_base(salida / DB_NOMBRE, EDICION_SLUG, cartas)
    return cartas, programas


def _generar(salida: Path, escribir_catalogo: bool,
             fuente: str) -> tuple[int, int]:
    db_destino = salida / DB_NOMBRE
    dir_programas = salida / DIR_NOMBRE
    with open(fuente, encoding="utf-8") as fh:
        cartas = json.load(fh)
    if not isinstance(cartas, list) or not cartas:
        raise SystemExit("dracula_maestro.json debe ser una lista no vacia")

    con = sqlite3.connect(db_destino)
    try:
        _crear_esquema(con)
        con.execute(
            "INSERT INTO ediciones VALUES (?, ?, ?, ?, ?, ?, ?)",
            (EDICION_ID, EDICION_SLUG, EDICION_TITULO, 77,
             None, None, 1),
        )
        vistos_slug: set[str] = set()
        for c in cartas:
            n = int(c["numero_archivo"])
            numero = f"{NUMERO_BASE + n:04d}"
            def_id = DEF_ID_BASE + n
            raza, raza_slug = _raza(c.get("raza"))
            rareza = RAREZAS.get(c.get("rareza"), c.get("rareza") or "")
            slug = _slug(c.get("nombre") or "")
            if slug in vistos_slug:
                slug = f"{slug}_{n:03d}"
            vistos_slug.add(slug)
            palabras = "; ".join(c.get("habilidades_clave") or ())
            con.execute(
                """
                INSERT INTO cartas (
                    id, numero, edicion_id, nombre, slug, tipo, raza,
                    raza_slug, rareza, coste_oro, fuerza, habilidad, sabores,
                    palabras_clave, ilustrador, errata, f_empire, f_vcr,
                    f_infantry, f_primera_era, f_unified, imagen, url_tor,
                    perfil_ok, imagen_local, habilidad_cursiva,
                    codigo_coleccion, numero_archivo
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    def_id, numero, EDICION_ID, c.get("nombre") or "",
                    slug, c.get("tipo") or "", raza, raza_slug, rareza,
                    str(c["coste"]) if c.get("coste") is not None else None,
                    str(c["fuerza"]) if c.get("fuerza") is not None else None,
                    c.get("texto_habilidad") or "",
                    c.get("texto_lore") or "",
                    palabras, c.get("ilustrador") or "", "",
                    0, 0, 0, 0, 0, None, None, 1,
                    os.path.join("Edicion Dracula", c.get("archivo") or ""),
                    None, c.get("codigo_coleccion") or "", n,
                ),
            )
        con.commit()
    finally:
        con.close()

    total = 0
    if escribir_catalogo:
        dir_programas.mkdir()
        escribir_comun(os.path.join(DIR_BASE, "_comun.json"),
                       dir_programas / "_comun.json", EDICION_SLUG)
        catalogo = {
            "_nota": (
                "Edicion Dracula: 240 cartas (190 DRAC + 50 INMDRAC). "
                "Numeros globales 1001..1240 para no colisionar con AyD. "
                "Esqueleto generado por tools/importar_dracula.py; completar "
                "los programas por lotes."
            ),
            "cartas": {},
        }
        for c in cartas:
            n = int(c["numero_archivo"])
            numero = f"{NUMERO_BASE + n:04d}"
            catalogo["cartas"][numero] = {
                "nombre": c.get("nombre") or "",
                "texto": c.get("texto_habilidad") or "",
                "codigo_coleccion": c.get("codigo_coleccion") or "",
                "numero_archivo": n,
                "completo": False,
                "completo_carta": False,
                "pendiente": "Sin implementar: definir programa y pruebas.",
            }
            total += 1
        with (dir_programas / "dracula.json").open("x", encoding="utf-8") as fh:
            json.dump(catalogo, fh, ensure_ascii=False, indent=1)
    return len(cartas), total


def main() -> int:
    ap = argparse.ArgumentParser(description="Importa la edicion Dracula")
    ap.add_argument("--destino", required=True, type=Path,
                    help="carpeta nueva de exportación; no puede existir")
    modos = ap.add_mutually_exclusive_group()
    modos.add_argument("--crear-catalogo", action="store_true",
                       dest="escribir_catalogo",
                       help="además de la base, crea un catálogo inicial INCOMPLETO")
    modos.add_argument("--sin-catalogo", action="store_false",
                       dest="escribir_catalogo",
                       help="solo exporta la base (por defecto)")
    ap.set_defaults(escribir_catalogo=False)
    ap.add_argument("--fuente", default=FUENTE,
                    help="ruta alternativa al archivo maestro")
    args = ap.parse_args()
    try:
        n, m = importar(destino=args.destino, escribir_catalogo=args.escribir_catalogo,
                        fuente=args.fuente)
    except (OSError, ValueError, sqlite3.Error) as exc:
        ap.error(str(exc))
    print(f"DB: {args.destino / DB_NOMBRE}")
    print(f"Cartas: {n}; entradas de catalogo: {m}")
    if args.escribir_catalogo:
        print(f"Programas: {args.destino / DIR_NOMBRE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
