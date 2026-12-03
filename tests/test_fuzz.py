"""Fuzz de operaciones sobre el estado, verificando invariantes duras.

A diferencia de test_regresion (que juega partidas completas con bots), esto
aplica operaciones INTERNAS al azar -mover cartas, danar el Castillo, barajar
el Cementerio, forzar Oros- y despues comprueba que el estado sigue siendo
internamente coherente. Busca los bugs de tipo "una carta se duplica" o
"una carta desaparece", que en una partida normal no se ven porque esas rutas
solo las alcanzan los efectos de carta (que todavia no existen).

Invariantes:
  I1  cada jugador tiene exactamente 50 cartas, en alguna zona
  I2  ninguna carta aparece dos veces
  I3  la zona declarada de cada carta coincide con la lista donde esta
  I5  todo uid es unico en toda la partida
  I6  el Castillo de cada jugador solo contiene cartas suyas

OJO: aqui NO se verifica "mano <= 8". El fuzz mete cartas en la mano a proposito,
saltandose el turno, asi que esa comprobacion daria falsos positivos. El limite
de mano SI se verifica en test_regresion, donde las partidas si respetan la
maquina de turnos.
"""

from __future__ import annotations

import argparse
import os
import sys
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import CardDb, CardType, Game, Zone
from myl.engine.rng import Rng

DB = CardDb.load()
ZONAS = list(Zone)
N_ITERACIONES = 8000
RAZAS = [None, "caballero", "sombra", "heroe", "guerrero", "sacerdote", "eterno", "bestia", "dragon", "faerie"]


def invariantes(g: Game) -> list[str]:
    st = g.st
    errs: list[str] = []
    vistos_global: set[int] = set()
    for p in st.jugadores:
        # I1
        total = sum(len(p.zona(z)) for z in ZONAS)
        if total != 50:
            errs.append(f"I1 P{p.indice}: {total} cartas en zonas (esperado 50)")
        # I2 + I3 + I5
        for z in ZONAS:
            for c in p.zona(z):
                if c.zona is not z:
                    errs.append(f"I3 uid={c.uid} esta en la lista de {z.value} pero su zona dice {c.zona.value}")
                if c.uid in vistos_global:
                    errs.append(f"I5/I2 uid={c.uid} duplicado (P{p.indice} {z.value})")
                vistos_global.add(c.uid)
    # I6: el Castillo debe contener solo cartas suyas
    for p in st.jugadores:
        for c in p.castillo:
            if c.owner != p.indice:
                errs.append(f"I6 uid={c.uid} en el Castillo de P{p.indice} pero owner={c.owner}")
    return errs


def fuzz(seed: int, iteraciones: int = N_ITERACIONES) -> list[str]:
    rng = Rng(seed)
    decks = [
        construir_mazo(DB, seed=seed * 3 + i, nombre=f"p{i}", raza=RAZAS[(seed + i) % len(RAZAS)],
                       racial=RAZAS[(seed + i) % len(RAZAS)] is not None)
        for i in range(2)
    ]
    g = Game(decks, DB, seed=seed)

    #.setup sin mulligan
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])

    ops = 0
    for _ in range(iteraciones):
        ops += 1
        p = rng.choice(g.st.jugadores)
        destino = rng.choice(ZONAS)
        candidatas = [c for z in ZONAS for c in p.zona(z)]
        if not candidatas:
            continue
        carta = rng.choice(candidatas)
        op = rng.randint(0, 6)

        try:
            if op == 0:
                # Al Castillo hay que decirle el extremo. `mover` lo EXIGE desde
                # el dictamen de que solo hay tres formas de entrar al Castillo
                # ("Baraja", "pon en el fondo", "pon en el tope") y ninguna dice
                # "pon en el Castillo" a secas. El fuzz el mandaba sin extremo y
                # el motor se lo comia en silencio: 80 operaciones por partida
                #这款 quita o cambiaba de sitio la carta sin que nadie se enterara.
                g.st.mover(carta, destino,
                           index=(rng.choice(("tope", "fondo"))
                                  if destino is Zone.CASTILLO else None),
                           razon="fuzz")
            elif op == 1:
                g.st.danar_castillo(p.indice, rng.randint(1, 6))
            elif op == 2:
                n = rng.randint(1, 3)
                g.st.barajar_cementerio(p.indice, g.rng, n=n, al_mazo=rng.random() < 0.7)
            elif op == 3:
                g.st.robar(p.indice, rng.randint(1, 3), g.rng)
            elif op == 4:
                # poner un Oro de la mano a la reserva, o robar si no hay
                oros = [c for c in p.mano if DB.get(c.def_id).tipo is CardType.ORO]
                if oros:
                    g.st.mover(rng.choice(oros), Zone.RESERVA_ORO, razon="fuzz_oro")
                else:
                    g.st.robar(p.indice, 1, g.rng)
            elif op == 5:
                # agrupar: es seguro solo si no estamos en Batalla
                g.st.agrupar(p.indice)
            elif op == 6:
                # subir una carta del Cementerio a la mano
                if p.cementerio:
                    g.st.mover(rng.choice(p.cementerio), Zone.MANO, razon="fuzz_subir")
        except Exception as e:  # noqa: BLE001
            return [f"EXCEPCION op={op} destino={destino.value}: {type(e).__name__}: {e}"]

        e = invariantes(g)
        if e:
            return e
    return []


def _semillas_shard(shard: str | None, total: int) -> list[int]:
    """Semillas de este shard: ``--shard k/n`` (k de 0 a n-1).

    Reparte por saltos (k, k+n, k+2n...) para que cualquier shard vea todas las
    razas y no dependa de un rango contiguo de semillas.
    """
    if not shard:
        return list(range(total))
    try:
        k_txt, n_txt = shard.split("/")
        k, n = int(k_txt), int(n_txt)
    except (TypeError, ValueError) as exc:
        raise SystemExit(f"--shard debe ser k/n, recibido {shard!r}") from exc
    if n < 1 or not (0 <= k < n):
        raise SystemExit(f"--shard fuera de rango: {shard!r}")
    return list(range(k, total, n))


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Fuzz de invariantes internas")
    p.add_argument("--seeds", type=int, default=80)
    p.add_argument("--ops", type=int, default=N_ITERACIONES)
    p.add_argument("--shard", help="ejecuta solo el shard k/n (p. ej. 1/4)")
    args = p.parse_args(argv)
    semillas = _semillas_shard(args.shard, args.seeds)
    print(f"CardDb: {len(DB)} cartas")
    print(f"Fuzz: {args.ops} operaciones x {len(semillas)} partidas "
          f"({args.ops * len(semillas)} ops totales)"
          + (f" [shard {args.shard}]" if args.shard else ""))
    print()
    t0 = time.perf_counter()
    fallos: dict[str, int] = {}
    primero = None
    for s in semillas:
        errs = fuzz(s, args.ops)
        if errs:
            for e in errs:
                fallos[e] = fallos.get(e, 0) + 1
            if primero is None:
                primero = (s, errs)
    dt = time.perf_counter() - t0
    if fallos:
        print("ERRORES:")
        for e, c in sorted(fallos.items(), key=lambda kv: -kv[1])[:15]:
            print(f"  [{c:3}x] {e}")
        if primero:
            print(f"\nprimer fallo en seed={primero[0]}: {primero[1][:3]}")
        return 1
    ops = args.ops * len(semillas)
    print(f"OK: {ops} operaciones, invariantes I1-I6 respetados "
          f"({dt:.1f}s, {ops / dt:.0f} ops/s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
