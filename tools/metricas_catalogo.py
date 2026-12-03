"""Metrica del catalogo: cartas con ``completo_carta: true`` y sus tests.

Convencion: el test de una clausula de la carta #NNN se llama
``test_cNNN_<clausula>`` (en cualquier archivo de ``tests/``). Las clausulas de
una entrada se cuentan asi: un disparador por elemento de ``programa`` con
``evento``, mas ``activadas``, ``continuas``, ``restricciones`` y
``resolucion_talisman`` (1 si existe; sin ella, 1 por cada `destino_final` /
`inmunidades` declarado a nivel de carta). Una carta con ``sin_habilidades`` tiene 0.
``base.json`` y ``reimpresiones.json`` quedan fuera del modo estricto (la
primera es anterior a la convencion; la segunda es generada).

    python tools/metricas_catalogo.py            # tabla
    python tools/metricas_catalogo.py --estricto # sale 1 si una completa de un
                                                 # lote no llega a 1 test/clausula
"""
from __future__ import annotations

import argparse
import glob
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from myl.engine import CardDb, catalogo  # noqa: E402

PATRON_TEST = re.compile(r"def\s+(test_c(\d{3,4})_\w+)\s*\(")
SIN_ESTRICTO = {"base.json", "reimpresiones.json"}   # anteriores a la convencion


def _ascii(texto: str) -> str:
    """Nombre sin tildes: la salida se lee con la codificacion de la consola
    (cp1252 en Windows) y un byte UTF-8 como el de «Á» no decodifica."""
    import unicodedata

    plano = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in plano if not unicodedata.combining(c)).encode(
        "ascii", "replace").decode("ascii")


def _norm(texto: str | None) -> str:
    """Texto comparable: minusculas, sin puntuacion y espacios colapsados.

    Mismo criterio que ``tools/generar_reimpresiones.py`` para agrupar disenos
    y reimpresiones: el texto IMPRESO de dos copias del mismo diseno puede
    diferir en saltos de linea y puntuacion final, pero no en las palabras.
    """
    import unicodedata

    plano = unicodedata.normalize("NFKD", texto or "")
    plano = "".join(c for c in plano if not unicodedata.combining(c)).lower()
    palabras = "".join(c if c.isalnum() else " " for c in plano)
    return " ".join(palabras.split())


def textos_divergentes() -> list[dict]:
    """Cartas completas cuyo ``texto`` de catalogo no coincide con el impreso.

    La fuente de verdad del texto impreso es la base de datos (``CardDb``); el
    catalogo de programas es la fuente del comportamiento. Una carta
    ``completo_carta: true`` no puede declarar un texto distinto del impreso.
    """
    db = CardDb.load()
    impreso = {
        int((d.numero or "0").lstrip("0") or "0"): d.habilidad
        for d in db.all()
    }
    salida: list[dict] = []
    for f in filas():
        if not f["completa"]:
            continue
        entrada = f["entrada"]
        if _norm(entrada.get("texto")) != _norm(impreso.get(f["numero"])):
            salida.append({
                "numero": f["numero"],
                "nombre": f["nombre"],
                "fragmento": f["fragmento"],
                "texto": entrada.get("texto") or "",
                "impreso": impreso.get(f["numero"]) or "",
            })
    return salida


def tests_por_carta() -> dict[int, list[str]]:
    salida: dict[int, list[str]] = {}
    for ruta in sorted(glob.glob(os.path.join(RAIZ, "tests", "*.py"))):
        with open(ruta, encoding="utf-8") as fh:
            for nombre, num in PATRON_TEST.findall(fh.read()):
                salida.setdefault(int(num), []).append(
                    f"{os.path.basename(ruta)}::{nombre}")
    return salida


def clausulas(entrada: dict) -> int:
    if entrada.get("sin_habilidades") is True:
        return 0
    n = sum(1 for p in entrada.get("programa") or () if "evento" in p)
    for clave in ("activadas", "continuas", "restricciones"):
        n += len(entrada.get(clave) or ())
    if entrada.get("resolucion_talisman"):
        n += 1
    else:
        # Talisman parcial: `destino_final` / `inmunidades` a nivel de carta.
        n += sum(1 for c in ("destino_final", "inmunidades") if entrada.get(c))
    return n


def filas() -> list[dict]:
    tests = tests_por_carta()
    out = []
    for frag, cartas in catalogo.cargar_fragmentos().items():
        for clave, e in cartas.items():
            num = int(clave)
            out.append({
                "numero": num, "nombre": e.get("nombre", ""), "fragmento": frag,
                "completa": e.get("completo_carta") is True,
                "clausulas": clausulas(e), "tests": tests.get(num, []),
                "entrada": e,
            })
    # Extensiones: la entrada efectiva es la original con los campos nuevos.
    efectivas = catalogo.cargar_catalogo()["cartas"]
    for frag, ext in catalogo.cargar_extensiones().items():
        for clave in ext:
            num = int(clave)
            e = next(v for k, v in efectivas.items() if int(k) == num)
            out = [f for f in out if f["numero"] != num]
            out.append({
                "numero": num, "nombre": e.get("nombre", ""), "fragmento": frag,
                "completa": e.get("completo_carta") is True,
                "clausulas": clausulas(e), "tests": tests.get(num, []),
                "entrada": e,
            })
    # Una misma carta puede estar declarada en mas de un fragmento heredado
    # (p. ej. base.json + una extension que no usa `extensiones`). Se queda una
    # sola fila por numero, prefiriendo la que YA refleja `completo_carta`.
    unicas: dict[int, dict] = {}
    for f in out:
        previa = unicas.get(f["numero"])
        if previa is None or (f["completa"] and not previa["completa"]):
            unicas[f["numero"]] = f
    return sorted(unicas.values(), key=lambda f: f["numero"])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--estricto", action="store_true")
    a = ap.parse_args()
    todas = filas()
    completas = [f for f in todas if f["completa"]]
    print(f"{len(todas)} cartas con entrada; {len(completas)} con "
          f"completo_carta=true")
    print(f"{'#':>4}  {'carta':<28} {'fragmento':<16} clausulas tests")
    malas = []
    for f in completas:
        ok = len(f["tests"]) >= f["clausulas"]
        print(f"{f['numero']:>4}  {_ascii(f['nombre'])[:28]:<28} {f['fragmento']:<16} "
              f"{f['clausulas']:>8} {len(f['tests']):>5}  "
              f"{'ok' if ok else 'FALTAN TESTS'}")
        if not ok and f["fragmento"] not in SIN_ESTRICTO:
            malas.append(f)
    divergentes = textos_divergentes()
    if divergentes:
        print(f"ERROR: {len(divergentes)} carta(s) completas cuyo texto no "
              "coincide con el impreso:")
        for d in divergentes:
            print(f"  #{d["numero"]:04d} {_ascii(d["nombre"])} "
                  f"({d["fragmento"]})")
            print(f"    catalogo: {(d["texto"] or "")[:160]}")
            print(f"    impreso : {(d["impreso"] or "")[:160]}")
    if a.estricto and malas:
        print("ERROR: completas de lote sin un test por clausula:",
              [f["numero"] for f in malas])
        return 1
    if a.estricto and divergentes:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
