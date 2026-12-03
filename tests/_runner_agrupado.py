"""Worker persistente para agrupar suites pequenas en un solo proceso.

El runner lanza este script con varias suites; cada una se ejecuta con
``runpy.run_path(..., run_name="__main__")`` como si fuera un subproceso, pero
reutilizando los imports de ``myl`` y la carga de la base. Escribe una linea
JSON por suite en ``--resultado`` (flush tras cada una), de modo que si el
worker muere por timeout el runner conserva lo ya ejecutado.

Aislamiento: se repone ``sys.argv``, se siembra ``random`` y se capturan
stdout/stderr. Las suites de una misma edicion se agrupan entre si; nunca se
mezclan Angeles y Demonios con Dracula en el mismo proceso porque
``filtros.construir_grupos`` es estado global del proceso.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import random
import runpy
import sys
import time
import traceback

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TESTS = os.path.join(RAIZ, "tests")
for _ruta in (RAIZ, TESTS):
    if _ruta not in sys.path:
        sys.path.insert(0, _ruta)


def _ejecutar(ruta: str) -> tuple[int, str]:
    argv_previo = sys.argv
    salida = io.StringIO()
    codigo = 0
    random.seed(0)
    sys.argv = [ruta]
    try:
        with contextlib.redirect_stdout(salida), \
                contextlib.redirect_stderr(salida):
            runpy.run_path(ruta, run_name="__main__")
    except SystemExit as exc:
        valor = exc.code
        if valor is None:
            codigo = 0
        elif isinstance(valor, int):
            codigo = valor
        else:
            codigo = 1
            salida.write(f"\nSystemExit: {valor}\n")
    except BaseException:  # noqa: BLE001 - el worker no debe morir
        codigo = 1
        salida.write("\n" + traceback.format_exc())
    finally:
        sys.argv = argv_previo
    return codigo, salida.getvalue()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Agrupa suites en un proceso")
    ap.add_argument("--resultado", required=True)
    ap.add_argument("suites", nargs="+")
    args = ap.parse_args(argv)

    todo_ok = True
    with open(args.resultado, "w", encoding="utf-8") as fh:
        for ruta in args.suites:
            t0 = time.perf_counter()
            codigo, salida = _ejecutar(ruta)
            dt = time.perf_counter() - t0
            ok = codigo == 0
            todo_ok = todo_ok and ok
            fh.write(json.dumps({
                "archivo": os.path.basename(ruta),
                "ok": ok,
                "dt": round(dt, 3),
                "salida": salida[-8000:],
            }, ensure_ascii=False) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
    return 0 if todo_ok else 1


if __name__ == "__main__":
    sys.exit(main())
