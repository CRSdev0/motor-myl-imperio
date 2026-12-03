"""El motor debe ser reproducible: misma semilla -> mismo log, sin importar
`PYTHONHASHSEED` (orden de set/dict de str), `id()` ni el `random` global.

Regresion de la auditoria R01/R11/R16: los conteos del auditor variaban entre
corridas porque `bot_aleatorio` usa el `random` GLOBAL sin semilla (defecto del
arnes, no del motor). Este test fija que, con un bot sembrado localmente, el
LOG COMPLETO de cada partida (tipo, jugador, datos) es identico en subprocesos
con distinto PYTHONHASHSEED, y que el propio auditor (tools/auditar_partidas)
da los mismos conteos en dos corridas.

La suite admite ``--shard k/n``: reparte las N partidas en n shards y compara
las 4 semillas de hash dentro de cada shard. El runner la trocea para que el
trabajo largo no acapare un solo proceso (el resultado es el mismo: se comparan
todas las partidas).
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_HIJO = r'''
import hashlib, sys
sys.path.insert(0, RAIZ); sys.path.insert(0, RAIZ + "/tools")
import auditar_partidas as A
sal = []
for s in range(INICIO, FIN):
    g = A.jugar_partida(s)
    h = hashlib.sha256()
    for e in g.log.events:
        h.update(repr((e.tipo, e.jugador, sorted(e.datos.items(), key=lambda kv: kv[0]))).encode("utf-8", "replace"))
    sal.append(f"{s}:{g.st.ganador}:{g.st.turno}:{len(g.log.events)}:{h.hexdigest()[:16]}")
print("\n".join(sal))
'''

N = 24
P = 0
F: list[str] = []


def chk(nombre: str, cond: bool, det: str = "") -> None:
    global P
    P += 1
    if not cond:
        F.append(nombre)
        print(f"  [FALLA] {nombre}  {det}")


def correr_hijo(hashseed: str, inicio: int, fin: int) -> list[str]:
    codigo = (f"RAIZ = {RAIZ!r}\nINICIO = {inicio}\nFIN = {fin}\n" + _HIJO)
    env = dict(os.environ, PYTHONHASHSEED=hashseed, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-c", codigo], capture_output=True,
                       text=True, env=env, timeout=900)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-800:])
    return r.stdout.strip().splitlines()


def _parsear_shard(shard: str | None) -> tuple[int, int]:
    if not shard:
        return 0, 1
    try:
        k_txt, n_txt = shard.split("/")
        k, n = int(k_txt), int(n_txt)
    except (TypeError, ValueError) as exc:
        raise SystemExit(f"--shard debe ser k/n, recibido {shard!r}") from exc
    if n < 1 or not (0 <= k < n):
        raise SystemExit(f"--shard fuera de rango: {shard!r}")
    return k, n


def _rango_shard(shard: str | None, total: int) -> tuple[int, int, int, int]:
    k, n = _parsear_shard(shard)
    base, resto = divmod(total, n)
    inicio = sum(base + (1 if i < resto else 0) for i in range(k))
    fin = inicio + base + (1 if k < resto else 0)
    return k, n, inicio, fin


def main(argv=None) -> int:
    global P, F
    P, F = 0, []
    ap = argparse.ArgumentParser(
        description="Determinismo frente a PYTHONHASHSEED, por shards")
    ap.add_argument("--shard", help="ejecuta solo el shard k/n (p. ej. 1/4)")
    args, _resto = ap.parse_known_args(argv)
    k, n, inicio, fin = _rango_shard(args.shard, N)
    if fin <= inicio:
        print(f"[shard {k}/{n}] sin partidas asignadas")
        return 0

    print("Determinismo del motor frente a PYTHONHASHSEED"
          + (f" [shard {k}/{n}: semillas {inicio}..{fin - 1}]" if n > 1 else ""))
    print("=" * 66)
    t0 = time.perf_counter()
    corridas = {hs: correr_hijo(hs, inicio, fin)
                for hs in ("0", "1", "12345", "random")}
    dt = time.perf_counter() - t0
    base = corridas["0"]
    chk("el hijo produjo una huella por partida", len(base) == fin - inicio,
        str(len(base)))
    for hs, sal in corridas.items():
        difs = [(a, b) for a, b in zip(base, sal) if a != b]
        chk(f"PYTHONHASHSEED={hs}: log identico en {fin - inicio} partidas",
            not difs, f"{len(difs)} difieren, p. ej. {difs[:1]}")

    # El auditor: dos corridas seguidas en el mismo proceso, mismos conteos.
    # Basta con hacerlo en un shard: es una comprobacion independiente de la
    # semilla y repetirla en los 4 shards solo duplicaria trabajo.
    if k == 0:
        sys.path.insert(0, os.path.join(RAIZ, "tools"))
        import auditar_partidas as A  # noqa: E402

        r1 = A.correr(12)[0]
        r2 = A.correr(12)[0]
        chk("auditor: dos corridas con la misma semilla dan los mismos conteos",
            dict(r1) == dict(r2), f"{dict(r1)} vs {dict(r2)}")

    print("=" * 66)
    partidas = 4 * (fin - inicio)
    print(f"{P} aserciones, {len(F)} fallos "
          f"({partidas} partidas en {dt:.1f}s, "
          f"{1000 * dt / max(1, partidas):.1f} ms/partida)")
    for f in F:
        print(f"  - {f}")
    return 1 if F else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
