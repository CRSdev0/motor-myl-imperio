"""Genera/verifica las entradas de las reimpresiones del catalogo de programas.

Las 302 cartas son 273 disenos; los otros 29 numeros son reimpresiones (mismo
nombre, tipo y texto normalizado (minusculas, sin puntuacion) en ``myl_vigilantes.sqlite``). El motor indexa
los programas por NUMERO, asi que cada reimpresion necesita su entrada. Este
script la copia del diseno y la escribe en ``datos/programas/reimpresiones.json``
(archivo GENERADO: no se edita a mano).

El mapa diseno -> reimpresiones vive en ``datos/reimpresiones.json``.

    python tools/generar_reimpresiones.py                  # genera (idempotente)
    python tools/generar_reimpresiones.py --check          # verifica; sale 1 si difiere
    python tools/generar_reimpresiones.py --regenerar-mapa # reescribe el mapa desde la DB

Reglas:
  * el diseno es el numero del grupo que tiene entrada en algun fragmento
    (distinto de ``reimpresiones.json``); si ninguno la tiene, el menor;
  * un diseno sin entrada no genera nada;
  * una reimpresion con entrada manual en otro fragmento no se genera: debe ser
    identica a la del diseno (salvo la nota ``pendiente``), o es un error;
  * el mapa debe coincidir con los grupos que deduce la DB.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re
import sqlite3
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from myl.engine import catalogo  # noqa: E402

DB = os.path.join(RAIZ, "myl_vigilantes.sqlite")
MAPA = os.path.join(RAIZ, "datos", "reimpresiones.json")
SALIDA_NOMBRE = "reimpresiones.json"
SALIDA = os.path.join(catalogo.DIR_PROGRAMAS, SALIDA_NOMBRE)
NOTA_MAPA = ("Mapa diseno -> reimpresiones (mismo nombre, tipo y texto "
             "normalizado). Lo regenera tools/generar_reimpresiones.py "
             "--regenerar-mapa; la verificacion lo contrasta con la DB.")
NOTA_SALIDA = ("ARCHIVO GENERADO por tools/generar_reimpresiones.py a partir "
               "de datos/reimpresiones.json. No editar a mano.")


def _norm(s: str | None) -> str:
    """Minusculas, sin puntuacion y con espacios colapsados."""
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", (s or "").lower())).strip()


def grupos_desde_db() -> dict[str, list[str]]:
    """``numero(4 cifras) del menor -> [reimpresiones]``, solo grupos de 2+."""
    con = sqlite3.connect(DB)
    filas = con.execute(
        "SELECT numero, nombre, tipo, habilidad FROM cartas").fetchall()
    con.close()
    grupos: dict[tuple, list[int]] = {}
    for numero, nombre, tipo, hab in filas:
        grupos.setdefault((_norm(nombre), _norm(tipo), _norm(hab)),
                          []).append(int(numero))
    salida = {}
    for nums in grupos.values():
        if len(nums) > 1:
            nums.sort()
            salida[f"{nums[0]:04d}"] = [f"{n:04d}" for n in nums[1:]]
    return dict(sorted(salida.items()))


def _sin_nota(entrada: dict) -> dict:
    """Copia sin la nota libre ``pendiente`` y con ``texto`` normalizado.

    ``pendiente`` puede citar el numero de la otra copia. Ademas, el ``texto``
    de cada entrada es el IMPRESO de su propio numero: el diseno y la
    reimpresion comparten redaccion, pero pueden diferir en saltos de linea y
    en la puntuacion final (p. ej. #018 y #036). Se comparan con el mismo
    criterio con el que la DB agrupa los disenos: minusculas, sin puntuacion y
    con espacios colapsados.
    """
    salida = {k: v for k, v in entrada.items() if k != "pendiente"}
    if "texto" in salida:
        salida["texto"] = _norm(salida["texto"])
    return salida


def _escribir(ruta: str, obj: dict) -> None:
    with open(ruta, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")


def _leer_mapa() -> dict[str, list[str]]:
    with open(MAPA, encoding="utf-8") as fh:
        return json.load(fh)["disenos"]


def calcular() -> tuple[dict, list[str]]:
    """Devuelve (entradas generadas, errores)."""
    errores: list[str] = []
    mapa = _leer_mapa()
    db = grupos_desde_db()
    miembros_mapa = {frozenset([d, *r]) for d, r in mapa.items()}
    miembros_db = {frozenset([d, *r]) for d, r in db.items()}
    if miembros_mapa != miembros_db:
        errores.append(
            "el mapa datos/reimpresiones.json no coincide con la DB "
            f"(sobran {sorted(map(sorted, miembros_mapa - miembros_db))}, "
            f"faltan {sorted(map(sorted, miembros_db - miembros_mapa))}); "
            "usa --regenerar-mapa")
    manuales: dict[int, dict] = {}
    for nombre, cartas in catalogo.cargar_fragmentos().items():
        if nombre == SALIDA_NOMBRE:
            continue
        for clave, entrada in cartas.items():
            manuales[int(clave)] = entrada
    # D.TRIGMOV: una `extension` amplia el diseno (p. ej. #004 Uriel) y sus
    # reimpresiones deben heredarla.
    for nombre, ext in catalogo.cargar_extensiones().items():
        if nombre == SALIDA_NOMBRE:
            continue
        for clave, campos in ext.items():
            if int(clave) in manuales:
                manuales[int(clave)] = {**manuales[int(clave)], **campos}
    generadas: dict[str, dict] = {}
    for d0, reimp in mapa.items():
        miembros = sorted(int(n) for n in [d0, *reimp])
        con_entrada = [n for n in miembros if n in manuales]
        diseno = con_entrada[0] if con_entrada else miembros[0]
        if diseno not in manuales:
            continue
        for n in miembros:
            if n == diseno:
                continue
            if n in manuales:
                if _sin_nota(manuales[n]) != _sin_nota(manuales[diseno]):
                    errores.append(
                        f"#{n:04d} esta definida a mano y difiere de su "
                        f"diseno #{diseno:04d}")
                continue
            generadas[f"{n:04d}"] = copy.deepcopy(manuales[diseno])
    return dict(sorted(generadas.items())), errores


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--regenerar-mapa", action="store_true")
    a = ap.parse_args()
    if a.regenerar_mapa:
        _escribir(MAPA, {"_nota": NOTA_MAPA, "disenos": grupos_desde_db()})
        print(f"mapa escrito: {len(grupos_desde_db())} disenos")
    generadas, errores = calcular()
    esperado = {"_nota": NOTA_SALIDA, "cartas": generadas}
    for e in errores:
        print("ERROR:", e)
    if a.check:
        try:
            with open(SALIDA, encoding="utf-8") as fh:
                actual = json.load(fh)
        except OSError:
            actual = None
        if actual != esperado:
            errores.append(f"{SALIDA_NOMBRE} no esta al dia; ejecuta "
                           "tools/generar_reimpresiones.py")
            print("ERROR:", errores[-1])
        if not errores:
            print(f"OK: {len(generadas)} reimpresiones al dia")
        return 1 if errores else 0
    if errores:
        return 1
    _escribir(SALIDA, esperado)
    print(f"{len(generadas)} reimpresiones escritas en {SALIDA_NOMBRE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
