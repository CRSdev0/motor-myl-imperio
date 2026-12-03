"""Importa la edicion Dracula desde ``Edicion Dracula/dracula_maestro.json``.

Genera:
  * ``myl_dracula.sqlite``: base separada, con una fila en ``ediciones`` y las
    240 cartas. Los numeros globales son 1001..1240 para no colisionar con
    Angeles y Demonios (001..302).
  * ``datos/programas_dracula/``: copia de ``_comun.json`` y un esqueleto
    ``dracula.json`` con las 240 entradas marcadas como no implementadas.

No modifica ``myl_vigilantes.sqlite`` ni ``datos/programas/``.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sqlite3
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTE = os.path.join(RAIZ, "Edicion Dracula", "dracula_maestro.json")
DB_DESTINO = os.path.join(RAIZ, "myl_dracula.sqlite")
DIR_PROGRAMAS = os.path.join(RAIZ, "datos", "programas_dracula")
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


def importar(*, escribir_catalogo: bool = True) -> tuple[int, int]:
    with open(FUENTE, encoding="utf-8") as fh:
        cartas = json.load(fh)
    if not isinstance(cartas, list) or not cartas:
        raise SystemExit("dracula_maestro.json debe ser una lista no vacia")

    if os.path.exists(DB_DESTINO):
        os.remove(DB_DESTINO)
    con = sqlite3.connect(DB_DESTINO)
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
        os.makedirs(DIR_PROGRAMAS, exist_ok=True)
        shutil.copyfile(
            os.path.join(DIR_BASE, "_comun.json"),
            os.path.join(DIR_PROGRAMAS, "_comun.json"),
        )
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
        with open(os.path.join(DIR_PROGRAMAS, "dracula.json"),
                  "w", encoding="utf-8") as fh:
            json.dump(catalogo, fh, ensure_ascii=False, indent=1)
    return len(cartas), total


def main() -> int:
    ap = argparse.ArgumentParser(description="Importa la edicion Dracula")
    ap.add_argument("--sin-catalogo", action="store_true",
                    help="solo genera la base de datos")
    args = ap.parse_args()
    n, m = importar(escribir_catalogo=not args.sin_catalogo)
    print(f"DB: {DB_DESTINO}")
    print(f"Cartas: {n}; entradas de catalogo: {m}")
    print(f"Programas: {DIR_PROGRAMAS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
