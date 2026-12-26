"""Importa la edicion Libertadores desde ``Edicion Libertadores/Libertadores.md``.

Exporta a una carpeta nueva (no modifica los datos publicados):
  * ``myl_libertadores.sqlite``: base separada, con una fila en ``ediciones`` y
    las 256 cartas transcritas. Los numeros globales son 2001..2257 para no
    colisionar con Angeles y Demonios (001..302) ni con Dracula (1001..1240).
    El hueco 2186 corresponde a la ficha 186, que el .md considera portada y la
    lista de cartas de la edicion da como carta; ver la documentacion.
  * ``datos/programas_libertadores/``: copia de ``_comun.json`` y un esqueleto
    ``libertadores.json`` con las 256 entradas marcadas como no implementadas.

No modifica ``myl_vigilantes.sqlite``, ``myl_dracula.sqlite`` ni los catalogos
de otras ediciones.

Decisiones de datos (ver ``Documentacion/EDICION_LIBERTADORES_TERRENO.md``):
  * ``coste_oro`` de un Oro es NULL: el "0" impreso es el emblema de laurel,
    no un coste que se pague.
  * ``rareza`` se deduce del sufijo impreso: ``U`` Ultra Real, ``M`` Mega Real,
    ``R`` Real, ``C`` Cortesano, ``V`` Vasallo, ``L`` Legendaria, ``S`` Secreta
    y ``SP`` Real SP. Las nueve ``HA`` (Historia Alternativa) no llevan la
    rareza en el sufijo y se mapean por carta con la lista de cartas de la
    edicion (Wiki MyL). Las tandas
    promocionales (LTD 187-208, MRN, MTF, MTP, JO, FP, TRI, EDICION LIMITADA)
    quedan como ``Promocional``. Esto importa: Ultra/Mega Real marcan la carta
    como Unica en el motor.
  * Las razas multiples se normalizan a ``A/B/C`` sin espacios, tambien cuando
    el original las separa con espacios.
  * Correccion de transcripcion: Makemake (``MRN 07``) imprime "Pacifico" en el
    .md, pero no es una raza del juego. La lista de cartas de la edicion
    (Wiki MyL) y las cartas paralelas (MTF 07 Cenuku, TRI-006 Espiritu
    Desafiante) dan
    ``Eterno/Faerie/Sacerdote``. La correccion se aplica aqui y se documenta en
    ``Documentacion/EDICION_LIBERTADORES_TERRENO.md``; el .md se conserva tal
    cual.
  * Fe de Erratas de julio de 2026: las 8 entradas de Libertadores
    (Escarapela Nacional, Cancha Rayada, Al Abordaje Muchachos, Hijo de la
    Rebeldia, Plaza de Armas - SP, Lucerna, Manu Tara y Tyet) ya estan
    incorporadas en ``Libertadores.md``; la errata manda. El importador solo
    anota la procedencia en la columna ``errata`` y en el campo ``errata`` del
    catalogo. La errata mezcla otras ediciones; esas se ignoran.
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

FUENTE = os.path.join(RAIZ, "Edicion Libertadores", "Libertadores.md")
DB_NOMBRE = "myl_libertadores.sqlite"
DIR_NOMBRE = "programas_libertadores"
DIR_BASE = os.path.join(RAIZ, "datos", "programas")

EDICION_ID = 168
EDICION_SLUG = "libertadores"
EDICION_TITULO = "LTD - Libertadores"
NUMERO_BASE = 2000          # 2001..2257 (2186 = portada, no existe)
DEF_ID_BASE = 40000         # 40001..40257
ORDEN_EDICION = 78

#: Raza impresa -> forma canonica. La clave va sin acentos y en minusculas.
#: "Pacifico" NO es una raza del juego: si aparece, es una errata de
#: transcripcion (ver ``CORRECCIONES_RAZA``).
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

#: Sufijo impreso -> rareza. La lista de cartas de la edicion (Wiki MyL) usa
#: estas letras.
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

#: Las nueve HA (Historia Alternativa) no llevan la rareza en el sufijo; la
#: lista de cartas de la edicion (Wiki MyL) la declara por numero de coleccion.
RAREZAS_HA = {
    177: "Ultra Real",
    178: "Ultra Real",
    179: "Ultra Real",
    180: "Mega Real",
    181: "Mega Real",
    182: "Mega Real",
    183: "Real",
    184: "Real",
    185: "Real",
}

#: Correcciones de transcripcion, por codigo impreso. El valor es
#: ``(raza, raza_slug)``. Solo se aplican si el .md trae la errata.
CORRECCIONES_RAZA = {
    "MRN 07": ("Eterno/Faerie/Sacerdote", "eterno/faerie/sacerdote"),
}

#: Fe de Erratas de julio de 2026, SOLO las entradas de Libertadores.
#: Clave: codigo impreso. Valor: nota de procedencia.
#: El texto corregido vive en ``Libertadores.md`` (la errata manda); este mapa
#: solo conserva la trazabilidad en la columna ``errata`` de la base.
ERRATA_JULIO_2026 = {
    "LTD-014-157 U": "Fe de Erratas Julio 2026, item 26",
    "LTD 171 S": "Fe de Erratas Julio 2026, item 26",
    "LTD 026 - 157 M": "Fe de Erratas Julio 2026, item 27",
    "LTD 195": "Fe de Erratas Julio 2026, item 28",
    "LTD 172 SP": "Fe de Erratas Julio 2026, item 29",
    "LTD 175 SP": "Fe de Erratas Julio 2026, item 30",
    "LTD 108 - 157 C": "Fe de Erratas Julio 2026, item 33",
    "MRN 03": "Fe de Erratas Julio 2026, item 35",
    "JO-046": "Fe de Erratas Julio 2026, item 41",
}
TIPOS = ("Aliado", "Arma", "Oro", "Talismán", "Tótem")
OBLIGATORIOS = ("Coste", "Fuerza", "Tipo", "Habilidad", "Autor", "Codigo",
                "Archivo")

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
    """Normaliza la raza impresa a ``A/B/C`` y su slug."""
    if not valor:
        return "Sin Raza", "noraza"
    v = valor.strip()
    if not v or v.lower().startswith("(sin raza"):
        return "Sin Raza", "noraza"
    partes = [p.strip() for p in v.split("/") if p.strip()]
    if len(partes) == 1:
        # "Caballero Guerrero Héroe" -> tres razas; "Pacífico" -> una.
        partes = [p for p in v.split() if p]
    canonicas = [RAZAS.get(_sin_acentos(p).lower(), p) for p in partes]
    return "/".join(canonicas), "/".join(_slug(p) for p in canonicas)


def _rareza(campos: dict[str, str]) -> str:
    codigo = (campos.get("Codigo") or "").strip()
    m = re.match(r"LTD[- ](\d{3})", codigo)
    if m:
        numero = int(m.group(1))
        if numero in RAREZAS_HA:
            return RAREZAS_HA[numero]
        # Promos de la Guerra del Pacifico: la lista de la edicion las da como
        # Promocional, aunque el codigo no lleve letra de rareza.
        if 187 <= numero <= 208:
            return "Promocional"
    partes = codigo.split()
    if partes and partes[-1] in RAREZAS:
        return RAREZAS[partes[-1]]
    prefijo = re.split(r"[- ]", codigo)[0]
    if prefijo in ("MRN", "MTF", "MTP", "JO", "FP", "TRI"):
        return "Promocional"
    if codigo.startswith("EDICIÓN"):
        return "Promocional"
    variante = (campos.get("Variante") or "").strip()
    return {
        "Legendaria": "Legendaria",
        "Secreta": "Secreta",
        "SP": "SP",
        "Promo": "Promocional",
    }.get(variante, "")


def leer_md(ruta: str = FUENTE) -> list[dict]:
    """Lee ``Libertadores.md`` y devuelve las 256 fichas normalizadas."""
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
        tipo_raw = campos["Tipo"]
        if tipo_raw.startswith("Aliado"):
            resto = tipo_raw.split("—", 1)[1] if "—" in tipo_raw else ""
            raza, raza_slug = _raza(resto)
            correccion = CORRECCIONES_RAZA.get(campos["Codigo"].strip())
            if correccion and "Pacífico" in raza:
                raza, raza_slug = correccion
            tipo = "Aliado"
        else:
            tipo = tipo_raw.strip()
            raza, raza_slug = "Sin Raza", "noraza"
        if tipo not in TIPOS:
            raise SystemExit(
                f"#{numero:03d} ({f['nombre']}): tipo no reconocido "
                f"{tipo_raw!r}")
        coste = _entero(campos["Coste"], "Coste", numero)
        fuerza = _entero(campos["Fuerza"], "Fuerza", numero)
        habilidad = campos["Habilidad"].strip()
        if not habilidad:
            raise SystemExit(
                f"#{numero:03d} ({f['nombre']}): habilidad vacia")
        errata = ERRATA_JULIO_2026.get(campos["Codigo"].strip(), "")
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
            "errata": errata,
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
        CREATE VIEW cartas_libertadores AS
        SELECT c.*, e.slug AS edicion_slug, e.titulo AS edicion_titulo
        FROM cartas c
        JOIN ediciones e ON e.id = c.edicion_id;
        -- Esta base es EXCLUSIVA de Libertadores (edicion 168). Los triggers
        -- impiden que una carga o un UPDATE meta cartas de otra edicion.
        CREATE TRIGGER cartas_edicion_libertadores_insert
        BEFORE INSERT ON cartas
        FOR EACH ROW
        WHEN NEW.edicion_id <> {EDICION_ID}
        BEGIN
            SELECT RAISE(ABORT,
                'myl_libertadores.sqlite solo admite edicion_id {EDICION_ID} (libertadores)');
        END;
        CREATE TRIGGER cartas_edicion_libertadores_update
        BEFORE UPDATE OF edicion_id ON cartas
        FOR EACH ROW
        WHEN NEW.edicion_id <> {EDICION_ID}
        BEGIN
            SELECT RAISE(ABORT,
                'myl_libertadores.sqlite solo admite edicion_id {EDICION_ID} (libertadores)');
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
            "fuente": "Edicion Libertadores/Libertadores.md",
            "generado_por": "tools/importar_libertadores.py",
            "total_cartas": str(len(cartas)),
            "numeracion": (
                f"{NUMERO_BASE + min(numeros)}..{NUMERO_BASE + max(numeros)}"
            ),
            "huecos": "2186 (ficha 186 no transcrita)",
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
                    str(c["fuerza"]) if c["fuerza"] is not None else None,
                    c["texto_habilidad"], c["texto_lore"], palabras,
                    c["ilustrador"], c["errata"], 0, 0, 0, 0, 0, None, None, 1,
                    os.path.join("Edicion Libertadores", c["archivo"]),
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
                "Edicion Libertadores: 256 fichas (207 LTD + 49 de las tandas "
                "MRN/MTF/MTP/JO/FP/TRI). Numeros globales 2001..2257; el 2186 "
                "no existe porque la ficha 186 no esta transcrita. Esqueleto "
                "generado por "
                "tools/importar_libertadores.py; completar los programas por "
                "lotes."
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
                "errata": c["errata"],
                "completo": False,
                "completo_carta": False,
                "pendiente": "Sin implementar: definir programa y pruebas.",
            }
            total += 1
        with (dir_programas / "libertadores.json").open("x", encoding="utf-8") as fh:
            json.dump(catalogo, fh, ensure_ascii=False, indent=1)
    return len(cartas), total


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Importa la edicion Libertadores")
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
