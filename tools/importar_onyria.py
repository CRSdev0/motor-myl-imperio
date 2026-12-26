"""Importa la edicion Onyria desde ``Edicion Onyria/Onyria.md``.

Exporta a una carpeta nueva (no modifica los datos publicados):
  * ``myl_onyria.sqlite``: base separada, con una fila en ``ediciones`` y
    las 384 cartas transcritas. Los numeros globales son 3001..3385 para no
    colisionar con Angeles y Demonios (001..302), Dracula (1001..1240) ni
    Libertadores (2001..2257). El hueco 3310 corresponde a la ficha 310
    (portada ``310_onyria.png``, no transcrita).
  * ``datos/programas_onyria/``: copia de ``_comun.json`` y un esqueleto
    ``onyria.json`` con las 384 entradas marcadas como no implementadas.

No modifica ``myl_vigilantes.sqlite``, ``myl_dracula.sqlite``,
``myl_libertadores.sqlite`` ni los catalogos de otras ediciones.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

if __package__:
    from ._importacion_segura import carpeta_nueva, escribir_comun, validar_base
else:
    from _importacion_segura import carpeta_nueva, escribir_comun, validar_base

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.engine.keywords import keywords_de  # noqa: E402

FUENTE = os.path.join(RAIZ, "Edicion Onyria", "Onyria.md")
DB_NOMBRE = "myl_onyria.sqlite"
DIR_NOMBRE = "programas_onyria"
DIR_BASE = os.path.join(RAIZ, "datos", "programas")

EDICION_ID = 169
EDICION_SLUG = "onyria"
EDICION_TITULO = "ONY - Onyria"
NUMERO_BASE = 3000          # 3001..3385 (3310 = portada, no existe)
DEF_ID_BASE = 50000         # 50001..50385 (50310 no existe)
ORDEN_EDICION = 79

RAZAS = {
    "bestia": "Bestia",
    "caballero": "Caballero",
    "dragon": "Dragón",
    "eterno": "Eterno",
    "faerie": "Faerie",
    "guerrero": "Guerrero",
    "heroe": "Héroe",
    "sacerdote": "Sacerdote",
    "sombra": "Sombra",
}

RAREZAS = {
    "U": "Ultra Real",
    "M": "Mega Real",
    "R": "Real",
    "C": "Cortesano",
    "V": "Vasallo",
    "L": "Legendaria",
    "S": "Secreta",
    "SP": "Real SP",
}

TIPOS = ("Aliado", "Arma", "Oro", "Talismán", "Tótem")
OBLIGATORIOS = (
    "Coste", "Fuerza", "Tipo", "Raza", "Habilidad", "Autor", "Codigo", "Archivo",
)

_RE_SECCION = re.compile(r"^###\s+(\d{3})\s+·\s+(.+?)\s*$")
_RE_CAMPO = re.compile(r"^-\s+\*\*(.+?):\*\*\s*(.*)$")


def _sin_acentos(texto: str) -> str:
    base = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in base if not unicodedata.combining(c))


def _clave(texto: str) -> str:
    return _sin_acentos(texto).strip()


def _slug(texto: str) -> str:
    limpio = _sin_acentos(texto).lower()
    limpio = re.sub(r"[^a-z0-9]+", "_", limpio).strip("_")
    return limpio or "carta"


def _entero(valor: str, campo: str, numero: int) -> int | None:
    v = (valor or "").strip()
    if v in ("—", "-", ""):
        return None
    if not re.fullmatch(r"\d+", v):
        raise SystemExit(
            f"#{numero:03d}: {campo} no numerico ({valor!r})")
    return int(v)


def _raza(valor: str | None) -> tuple[str, str]:
    """Normaliza la raza impresa a ``A/B`` sin espacios y su slug."""
    if not valor:
        return "Sin Raza", "noraza"
    v = valor.strip()
    if not v or v in ("—", "-") or v.lower().startswith("(sin raza"):
        return "Sin Raza", "noraza"
    partes = [p.strip() for p in v.split("/") if p.strip()]
    if len(partes) == 1:
        partes = [p for p in v.split() if p]
    canonicas = [RAZAS.get(_sin_acentos(p).lower(), p) for p in partes]
    return "/".join(canonicas), "/".join(_slug(p) for p in canonicas)


def _rareza(campos: dict[str, str]) -> str:
    codigo = (campos.get("Codigo") or "").strip()
    partes = codigo.split()
    if partes and partes[-1] in RAREZAS:
        return RAREZAS[partes[-1]]
    if codigo.startswith("INM"):
        return "Inmortal"
    return "Promocional"


def leer_md(ruta: str = FUENTE) -> list[dict]:
    """Lee ``Onyria.md`` y devuelve las 384 fichas normalizadas."""
    with open(ruta, encoding="utf-8") as fh:
        lineas = fh.read().splitlines()

    fichas: list[dict] = []
    actual: dict | None = None
    for num, linea in enumerate(lineas, 1):
        m = _RE_SECCION.match(linea)
        if m:
            if actual is not None:
                fichas.append(actual)
            actual = {
                "numero_archivo": int(m.group(1)),
                "nombre": m.group(2).strip(),
                "campos": {},
                "linea": num,
            }
            continue
        if linea.startswith("## "):
            if actual is not None:
                fichas.append(actual)
                actual = None
            continue
        if actual is None:
            continue
        m = _RE_CAMPO.match(linea)
        if m:
            actual["campos"][_clave(m.group(1))] = m.group(2).strip()
    if actual is not None:
        fichas.append(actual)

    if not fichas:
        raise SystemExit(f"{ruta}: no se encontro ninguna ficha '### NNN · Nombre'")

    salida: list[dict] = []
    for f in fichas:
        numero = f["numero_archivo"]
        faltan = [c for c in OBLIGATORIOS if c not in f["campos"]]
        if faltan:
            raise SystemExit(
                f"#{numero:03d} ({f['nombre']}): faltan campos {faltan}")
        campos = f["campos"]
        tipo = campos["Tipo"].strip()
        if tipo not in TIPOS:
            raise SystemExit(
                f"#{numero:03d} ({f['nombre']}): tipo no reconocido {tipo!r}")
        if tipo == "Aliado":
            raza, raza_slug = _raza(campos["Raza"])
        else:
            raza, raza_slug = "Sin Raza", "noraza"
        coste = _entero(campos["Coste"], "Coste", numero)
        fuerza = _entero(campos["Fuerza"], "Fuerza", numero)
        habilidad = campos["Habilidad"].strip()
        if not habilidad or habilidad in ("—", "-"):
            raise SystemExit(
                f"#{numero:03d} ({f['nombre']}): habilidad vacia")
        lore = campos.get("Ambientacion", "").strip()
        if lore in ("—", "-"):
            lore = ""
        archivo = campos["Archivo"].strip().strip("`")
        salida.append({
            "numero_archivo": numero,
            "nombre": f["nombre"],
            "tipo": tipo,
            "raza": raza,
            "raza_slug": raza_slug,
            "coste": coste,
            "fuerza": fuerza,
            "rareza": _rareza(campos),
            "texto_habilidad": habilidad,
            "texto_lore": lore,
            "errata": "",
            "ilustrador": campos["Autor"].strip(),
            "codigo_coleccion": campos["Codigo"].strip(),
            "variante": (campos.get("Variante") or "").strip(),
            "archivo": archivo,
        })
    return salida


def _crear_esquema(con: sqlite3.Connection) -> None:
    con.executescript(
        f"""
        CREATE TABLE ediciones (
            id INTEGER PRIMARY KEY,
            slug TEXT,
            titulo TEXT,
            orden INTEGER,
            fecha_lanzamiento TEXT,
            valida_imperio_hasta TEXT,
            es_imperio INTEGER
        );
        CREATE TABLE meta (
            clave TEXT PRIMARY KEY,
            valor TEXT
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
        -- Vista de lectura: cada carta sale ya etiquetada con su edicion.
        CREATE VIEW cartas_onyria AS
        SELECT c.*, e.slug AS edicion_slug, e.titulo AS edicion_titulo
        FROM cartas c
        JOIN ediciones e ON e.id = c.edicion_id;
        -- Esta base es EXCLUSIVA de Onyria (edicion 169). Los triggers
        -- impiden que una carga o un UPDATE meta cartas de otra edicion.
        CREATE TRIGGER cartas_edicion_onyria_insert
        BEFORE INSERT ON cartas
        FOR EACH ROW
        WHEN NEW.edicion_id <> {EDICION_ID}
        BEGIN
            SELECT RAISE(ABORT,
                'myl_onyria.sqlite solo admite edicion_id {EDICION_ID} (onyria)');
        END;
        CREATE TRIGGER cartas_edicion_onyria_update
        BEFORE UPDATE OF edicion_id ON cartas
        FOR EACH ROW
        WHEN NEW.edicion_id <> {EDICION_ID}
        BEGIN
            SELECT RAISE(ABORT,
                'myl_onyria.sqlite solo admite edicion_id {EDICION_ID} (onyria)');
        END;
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
    cartas = leer_md(fuente)
    if not cartas:
        raise SystemExit("el fichero no contiene cartas")

    con = sqlite3.connect(db_destino)
    try:
        _crear_esquema(con)
        con.execute(
            "INSERT INTO ediciones VALUES (?, ?, ?, ?, ?, ?, ?)",
            (EDICION_ID, EDICION_SLUG, EDICION_TITULO, ORDEN_EDICION,
             None, None, 1),
        )
        numeros = [c["numero_archivo"] for c in cartas]
        meta = {
            "edicion_id": str(EDICION_ID),
            "edicion_slug": EDICION_SLUG,
            "edicion_titulo": EDICION_TITULO,
            "fuente": "Edicion Onyria/Onyria.md",
            "generado_por": "tools/importar_onyria.py",
            "total_cartas": str(len(cartas)),
            "numeracion": (
                f"{NUMERO_BASE + min(numeros)}..{NUMERO_BASE + max(numeros)}"
            ),
            "huecos": "3310 (ficha 310 no transcrita: portada)",
            "version_esquema": "1",
        }
        con.executemany(
            "INSERT INTO meta (clave, valor) VALUES (?, ?)",
            meta.items(),
        )
        vistos_slug: set[str] = set()
        for c in cartas:
            n = c["numero_archivo"]
            numero = f"{NUMERO_BASE + n:04d}"
            def_id = DEF_ID_BASE + n
            slug = _slug(c["nombre"])
            if slug in vistos_slug:
                slug = f"{slug}_{n:03d}"
            vistos_slug.add(slug)
            # El "0" de un Oro es el emblema impreso, no un coste pagable.
            coste = None if c["tipo"] == "Oro" else c["coste"]
            fuerza = c["fuerza"] if c["tipo"] == "Aliado" else None
            palabras = "; ".join(keywords_de(c["texto_habilidad"]))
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
                    def_id, numero, EDICION_ID, c["nombre"], slug, c["tipo"],
                    c["raza"], c["raza_slug"], c["rareza"],
                    str(coste) if coste is not None else None,
                    str(fuerza) if fuerza is not None else None,
                    c["texto_habilidad"], c["texto_lore"], palabras,
                    c["ilustrador"], c["errata"], 0, 0, 0, 0, 0, None, None, 1,
                    os.path.join("Edicion Onyria", c["archivo"]),
                    None, c["codigo_coleccion"], n,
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
                "Edicion Onyria: 384 fichas (ONY, ORP, INM, MA, MDQ, JO, "
                "TK25, NACIONAL). Numeros globales 3001..3385; el 3310 no "
                "existe porque la ficha 310 es la portada y no esta "
                "transcrita. Esqueleto generado por tools/importar_onyria.py; "
                "completar los programas por lotes."
            ),
            "cartas": {},
        }
        for c in cartas:
            n = c["numero_archivo"]
            numero = f"{NUMERO_BASE + n:04d}"
            catalogo["cartas"][numero] = {
                "nombre": c["nombre"],
                "texto": c["texto_habilidad"],
                "codigo_coleccion": c["codigo_coleccion"],
                "numero_archivo": n,
                "variante": c["variante"],
                "errata": c["errata"],
                "completo": False,
                "completo_carta": False,
                "pendiente": "Sin implementar: definir programa y pruebas.",
            }
            total += 1
        with (dir_programas / "onyria.json").open("x", encoding="utf-8") as fh:
            json.dump(catalogo, fh, ensure_ascii=False, indent=1)
    return len(cartas), total


def main() -> int:
    ap = argparse.ArgumentParser(description="Importa la edicion Onyria")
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
