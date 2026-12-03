"""Elige un conjunto de semillas de cobertura para la regresión rápida (L3).

Ejecuta un rango de partidas (por defecto 0..2499) en paralelo, registra qué
diseños entran en juego en cada una y elige ``--n`` semillas por cobertura
marginal (greedy). El resultado se guarda en ``tests/semillas_cobertura.json``
y su metadato en ``tests/semillas_cobertura_meta.json``.

Uso:
    python tools/seleccionar_semillas.py --partidas 2500 --jobs 6 --n 300
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "tests"))


def _rango(rango):
    import test_regresion as R
    return R._jugar_rango_cobertura(*rango)


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--partidas", type=int, default=2500)
    p.add_argument("--desde", type=int, default=0)
    p.add_argument("--jobs", type=int, default=6)
    p.add_argument("--n", type=int, default=300)
    p.add_argument("--salida", default=os.path.join(
        RAIZ, "tests", "semillas_cobertura.json"))
    args = p.parse_args(argv)

    seeds = list(range(args.desde, args.desde + args.partidas))
    n_bloques = max(1, args.jobs * 4)
    tam = max(1, (len(seeds) + n_bloques - 1) // n_bloques)
    rangos = [(seeds[0] + k * tam,
               seeds[0] + min((k + 1) * tam, len(seeds)))
              for k in range(n_bloques) if k * tam < len(seeds)]
    t0 = time.time()
    cobertura: dict[int, set[int]] = {}
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        for bloque in ex.map(_rango, rangos):
            for seed, defs in bloque:
                cobertura[seed] = set(defs)
            print(f"  {len(cobertura)}/{len(seeds)} partidas "
                  f"({time.time()-t0:.0f}s)", flush=True)

    todos = set().union(*cobertura.values()) if cobertura else set()
    elegidas: list[int] = []
    cubiertos: set[int] = set()
    restantes = set(cobertura)
    while restantes and len(elegidas) < args.n:
        mejor = max(restantes,
                    key=lambda s: (len(cobertura[s] - cubiertos), -s))
        ganancia = cobertura[mejor] - cubiertos
        if not ganancia:
            break
        elegidas.append(mejor)
        cubiertos |= ganancia
        restantes.remove(mejor)
        if len(elegidas) % 50 == 0:
            print(f"  elegidas {len(elegidas)}: "
                  f"{len(cubiertos)}/{len(todos)} diseños", flush=True)

    elegidas.sort()
    with open(args.salida, "w", encoding="utf-8") as fh:
        json.dump(elegidas, fh, indent=1)
    meta = {
        "fecha": time.strftime("%Y-%m-%d"),
        "partidas_analizadas": len(seeds),
        "desde": args.desde,
        "semillas": len(elegidas),
        "disenos_totales": len(todos),
        "disenos_cubiertos": len(cubiertos),
        "cobertura": round(len(cubiertos) / max(1, len(todos)), 4),
        "comando": ("python tools/seleccionar_semillas.py "
                    f"--partidas {len(seeds)} --jobs {args.jobs} --n {len(elegidas)}"),
    }
    with open(args.salida.replace(".json", "_meta.json"), "w",
              encoding="utf-8") as fh:
        json.dump(meta, fh, indent=1)
    print(json.dumps(meta, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
