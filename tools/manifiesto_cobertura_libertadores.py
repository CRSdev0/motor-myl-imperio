"""Manifiesto de cobertura de la edicion Libertadores (256 fichas).

Cruza tres fuentes:

* ``myl_libertadores.sqlite``: la carta impresa (numero, nombre, tipo, rareza,
  texto);
* ``datos/programas_libertadores/``: el programa declarado y ``completo_carta``;
* ``tests/*.py``: los tests ``test_cNNNN_<clausula>`` (NNNN = 2001..2257).

Genera ``Documentacion/jugabilidad/LIBERTADORES_COBERTURA.json`` y ``.md`` de
forma determinista (sin fechas) para que el test de frescura pueda comparar el
contenido byte a byte.

    python tools/manifiesto_cobertura_libertadores.py
    python tools/manifiesto_cobertura_libertadores.py --check
    python tools/manifiesto_cobertura_libertadores.py --check-actualizado
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sqlite3
import sys
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from myl.engine import CardDb, catalogo  # noqa: E402

RUTA_DB = os.path.join(RAIZ, "myl_libertadores.sqlite")
DIR_PROGRAMAS = os.path.join(RAIZ, "datos", "programas_libertadores")
DIR_SALIDA = os.path.join(RAIZ, "Documentacion", "jugabilidad")
RUTA_JSON = os.path.join(DIR_SALIDA, "LIBERTADORES_COBERTURA.json")
RUTA_MD = os.path.join(DIR_SALIDA, "LIBERTADORES_COBERTURA.md")
NUMERO_MIN = 2001
NUMERO_MAX = 2257
NUMERO_PORTADA = 2186
PATRON_TEST = re.compile(r"def\s+(test_c(\d{3,4})_\w+)\s*\(")
CAMPOS_COMPORTAMIENTO = (
    "programa", "activadas", "continuas", "restricciones",
    "resolucion_talisman", "coste_propio", "modificadores_coste", "limites",
)


def _norm(texto: str | None) -> str:
    plano = unicodedata.normalize("NFKD", texto or "")
    plano = "".join(c for c in plano if not unicodedata.combining(c)).lower()
    palabras = "".join(c if c.isalnum() else " " for c in plano)
    return " ".join(palabras.split())


def _ascii(texto: str) -> str:
    plano = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in plano if not unicodedata.combining(c))


def clausulas(entrada: dict) -> int:
    """Mismo criterio que ``tools/metricas_catalogo.py``."""
    if entrada.get("sin_habilidades") is True:
        return 0
    n = sum(1 for p in entrada.get("programa") or () if "evento" in p)
    for clave in ("activadas", "continuas", "restricciones"):
        n += len(entrada.get(clave) or ())
    if entrada.get("resolucion_talisman"):
        n += 1
    else:
        n += sum(1 for c in ("destino_final", "inmunidades")
                 if entrada.get(c))
    return n


def tests_por_carta() -> dict[int, list[str]]:
    salida: dict[int, list[str]] = {}
    for ruta in sorted(glob.glob(os.path.join(RAIZ, "tests", "*.py"))):
        with open(ruta, encoding="utf-8", errors="replace") as fh:
            for nombre, num in PATRON_TEST.findall(fh.read()):
                n = int(num)
                if NUMERO_MIN <= n <= NUMERO_MAX and n != NUMERO_PORTADA:
                    salida.setdefault(n, []).append(
                        f"{os.path.basename(ruta)}::{nombre}")
    return {n: sorted(v) for n, v in salida.items()}


def _codigos() -> dict[str, str]:
    con = sqlite3.connect(f"file:{RUTA_DB}?mode=ro", uri=True)
    try:
        return {
            str(numero).lstrip("0"): (codigo or "")
            for numero, codigo in con.execute(
                "SELECT numero, codigo_coleccion FROM cartas")
        }
    finally:
        con.close()


def _estado(entrada: dict) -> str:
    if entrada.get("sin_habilidades") is True:
        return "sin_habilidad"
    if entrada.get("completo_carta") is True:
        return "completa"
    if any(entrada.get(campo) for campo in CAMPOS_COMPORTAMIENTO):
        return "parcial"
    return "pendiente"


def construir() -> dict:
    db = CardDb.load(RUTA_DB)
    cartas_cat = catalogo.cargar_catalogo(DIR_PROGRAMAS).get("cartas") or {}
    por_numero = {str(k).lstrip("0"): e for k, e in cartas_cat.items()}
    tests = tests_por_carta()
    codigos = _codigos()

    filas: list[dict] = []
    for d in sorted(db.all(), key=lambda x: int(x.numero.lstrip("0") or 0)):
        num_txt = d.numero.lstrip("0")
        n = int(num_txt or 0)
        entrada = por_numero.get(num_txt) or {}
        n_clausulas = clausulas(entrada)
        estado = _estado(entrada)
        lista_tests = tests.get(n, [])
        falta_test = estado == "completa" and len(lista_tests) < n_clausulas
        texto_divergente = (
            estado == "completa"
            and _norm(entrada.get("texto")) != _norm(d.habilidad)
        )
        filas.append({
            "numero": n,
            "nombre": d.nombre,
            "tipo": d.tipo.value,
            "rareza": d.rareza,
            "codigo_coleccion": codigos.get(num_txt, ""),
            "estado": estado,
            "clausulas": n_clausulas,
            "tests": lista_tests,
            "n_tests": len(lista_tests),
            "falta_test": falta_test,
            "texto_divergente": texto_divergente,
            "pendiente": entrada.get("pendiente") or "",
        })

    numeros_db = {f["numero"] for f in filas}
    numeros_cat = {int(k) for k in por_numero if k.isdigit()}
    sobrantes = sorted(numeros_cat - numeros_db)
    faltantes = sorted(numeros_db - numeros_cat)
    resumen = {
        "total": len(filas),
        "completas": sum(f["estado"] == "completa" for f in filas),
        "parciales": sum(f["estado"] == "parcial" for f in filas),
        "pendientes": sum(f["estado"] == "pendiente" for f in filas),
        "sin_habilidad": sum(f["estado"] == "sin_habilidad" for f in filas),
        "clausulas": sum(f["clausulas"] for f in filas),
        "tests": sum(f["n_tests"] for f in filas),
        "completas_sin_tests": sum(f["falta_test"] for f in filas),
        "textos_divergentes": sum(f["texto_divergente"] for f in filas),
        "catalogo_sobrante": len(sobrantes),
        "catalogo_faltante": len(faltantes),
    }
    return {
        "version": 1,
        "fuente_db": "myl_libertadores.sqlite",
        "fuente_catalogo": "datos/programas_libertadores/",
        "total": len(filas),
        "resumen": resumen,
        "catalogo_sobrante": sobrantes,
        "catalogo_faltante": faltantes,
        "cartas": filas,
    }


def _md(doc: dict) -> str:
    r = doc["resumen"]
    lineas = [
        "# Cobertura de la edicion Libertadores",
        "",
        "Generado por `tools/manifiesto_cobertura_libertadores.py`. "
        "No editar a mano.",
        "",
        f"- Cartas en la base: **{r['total']}** (numeros 2001..2257; el 2186 "
        "no existe porque la ficha 186 no esta transcrita).",
        f"- Completas: **{r['completas']}** | parciales: **{r['parciales']}** | "
        f"pendientes: **{r['pendientes']}** | sin habilidad: "
        f"**{r['sin_habilidad']}**.",
        f"- Clausulas declaradas: **{r['clausulas']}** | tests "
        f"`test_cNNNN_*` localizados: **{r['tests']}**.",
        f"- Completas sin un test por clausula: **{r['completas_sin_tests']}**.",
        f"- Textos divergentes en completas: **{r['textos_divergentes']}**.",
        "",
    ]
    if doc["catalogo_sobrante"] or doc["catalogo_faltante"]:
        lineas += ["## Errores de catalogo", ""]
        if doc["catalogo_faltante"]:
            lineas.append(
                f"- En la base sin entrada de catalogo: "
                f"{doc['catalogo_faltante']}")
        if doc["catalogo_sobrante"]:
            lineas.append(
                f"- En el catalogo sin carta en la base: "
                f"{doc['catalogo_sobrante']}")
        lineas.append("")

    lineas += [
        "## Detalle",
        "",
        "| # | Carta | Tipo | Rareza | Clausulas | Tests | Estado |",
        "|---:|---|---|---|---:|---:|---|",
    ]
    for f in doc["cartas"]:
        nombre = _ascii(f["nombre"]).replace("|", "\\|")[:36]
        lineas.append(
            f"| {f['numero']} | {nombre} | {f['tipo']} | {f['rareza']} | "
            f"{f['clausulas']} | {f['n_tests']} | {f['estado']} |")
    lineas.append("")

    errores = [f for f in doc["cartas"]
               if f["falta_test"] or f["texto_divergente"]]
    if errores:
        lineas += ["## Errores de cobertura", ""]
        for f in errores:
            if f["falta_test"]:
                lineas.append(
                    f"- #{f['numero']} {f['nombre']}: {f['n_tests']} test(s) "
                    f"para {f['clausulas']} clausula(s).")
            if f["texto_divergente"]:
                lineas.append(
                    f"- #{f['numero']} {f['nombre']}: el texto del catalogo "
                    "no coincide con el impreso.")
        lineas.append("")
    return "\n".join(lineas).rstrip() + "\n"


def _textos(doc: dict) -> tuple[str, str]:
    texto_json = json.dumps(doc, ensure_ascii=False, indent=1,
                            sort_keys=True) + "\n"
    return texto_json, _md(doc)


def errores(doc: dict) -> list[str]:
    salida = []
    if doc["catalogo_faltante"]:
        salida.append(
            f"cartas de la base sin catalogo: {doc['catalogo_faltante']}")
    if doc["catalogo_sobrante"]:
        salida.append(
            f"cartas del catalogo sin base: {doc['catalogo_sobrante']}")
    for f in doc["cartas"]:
        if f["falta_test"]:
            salida.append(
                f"#{f['numero']} completa con {f['n_tests']} test(s) para "
                f"{f['clausulas']} clausula(s)")
        if f["texto_divergente"]:
            salida.append(
                f"#{f['numero']} completa con texto distinto del impreso")
    return salida


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Manifiesto de cobertura de la edicion Libertadores")
    ap.add_argument("--check", action="store_true",
                    help="valida sin escribir")
    ap.add_argument("--check-actualizado", action="store_true",
                    help="valida que los ficheros generados esten al dia")
    args = ap.parse_args(argv)

    doc = construir()
    texto_json, texto_md = _textos(doc)
    fallos = errores(doc)
    r = doc["resumen"]
    print(f"Libertadores: {r['total']} cartas | completas {r['completas']} | "
          f"parciales {r['parciales']} | pendientes {r['pendientes']} | "
          f"sin habilidad {r['sin_habilidad']}")
    print(f"Clausulas: {r['clausulas']} | tests: {r['tests']} | "
          f"completas sin test por clausula: {r['completas_sin_tests']} | "
          f"textos divergentes: {r['textos_divergentes']}")
    if fallos:
        print("ERRORES:")
        for f in fallos:
            print(f"  - {f}")
        return 1

    if args.check_actualizado:
        desactualizado = []
        for ruta, esperado in ((RUTA_JSON, texto_json), (RUTA_MD, texto_md)):
            try:
                with open(ruta, encoding="utf-8") as fh:
                    actual = fh.read()
            except OSError:
                actual = None
            if actual != esperado:
                desactualizado.append(os.path.relpath(ruta, RAIZ))
        if desactualizado:
            print("MANIFIESTO DESACTUALIZADO:", ", ".join(desactualizado))
            print("Ejecuta: python tools/manifiesto_cobertura_libertadores.py")
            return 1
        print("Manifiesto al dia.")
        return 0

    if not args.check:
        os.makedirs(DIR_SALIDA, exist_ok=True)
        with open(RUTA_JSON, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(texto_json)
        with open(RUTA_MD, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(texto_md)
        print(f"Escrito: {os.path.relpath(RUTA_JSON, RAIZ)}")
        print(f"Escrito: {os.path.relpath(RUTA_MD, RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
