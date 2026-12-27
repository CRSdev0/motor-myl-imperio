"""Partidas al azar que cruzan Vigilantes con las demás ediciones.

Uso: python tools/partidas_mixtas_vigilantes.py DESDE HASTA [--jobs N] [--salida F]

Cada semilla arma dos mazos legales, inserta cartas elegidas de Vigilantes y de
otra edición, y juega acciones legales al azar dando prioridad a esas cartas.
Informa de excepciones, de efectos que terminan en error y de cartas perdidas o
duplicadas. No juzga si la regla es correcta: solo que el motor no se rompe.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import traceback
from collections import Counter
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import CardDb, Deck, Game, Zone  # noqa: E402

EDICIONES = ("vigilantes", "dracula", "libertadores", "onyria", "titanes")
CARTAS_POR_MAZO = 50
ACCIONES_CON_CARTA = ("JUGAR_CARTA", "ACTIVAR_HABILIDAD", "PONER_ORO")


@lru_cache(maxsize=None)
def catalogos():
    por_edicion = {n: CardDb.load(str(RAIZ / f"myl_{n}.sqlite"))
                   for n in EDICIONES}
    return por_edicion, CardDb.combinar(*por_edicion.values())


def _insertar(base, cartas, db, rng):
    """Mazo ``base`` con hasta tres copias de cada carta (una si es Única)."""
    main = list(base.main)
    nombres = {d.nombre for d in cartas}
    for d in cartas:
        actuales = sum(db.get(x).nombre == d.nombre for x in main)
        huecos = [
            k for k, x in enumerate(main)
            if db.get(x).tipo is d.tipo and db.get(x).nombre not in nombres
            and not db.get(x).es_oro_inicial
        ]
        rng.shuffle(huecos)
        faltan = max(0, (1 if d.es_unica else 3) - actuales)
        for k in huecos[:faltan]:
            main[k] = d.id
    return Deck(main, db)


def _mazos(seed, rng):
    por_edicion, db = catalogos()
    vigilantes = por_edicion["vigilantes"].all()
    otras = [d for n in EDICIONES[1:] for d in por_edicion[n].all()]
    vuelta = seed // 3
    propia = vigilantes[vuelta % len(vigilantes)]
    if seed % 3 == 0:      # Vigilantes contra otra edición
        rival = por_edicion[rng.choice(EDICIONES[1:])]
        bases = [por_edicion["vigilantes"], rival]
        cartas = [[propia] + rng.sample(vigilantes, 3),
                  rng.sample(rival.all(), 4)]
    elif seed % 3 == 1:    # los dos mazos mezclan ediciones
        bases = [db, db]
        cartas = [[propia] + [otras[(vuelta * 7 + k * 311) % len(otras)]
                              for k in range(3)] for _ in range(2)]
    else:                  # Vigilantes con cartas de fuera
        bases = [por_edicion["vigilantes"], db]
        cartas = [[otras[vuelta % len(otras)]] + rng.sample(otras, 5),
                  rng.sample(vigilantes, 4)]
    if seed % 2:
        bases.reverse()
        cartas.reverse()
    mazos = [_insertar(construir_mazo(bases[i], seed * 7 + i), cartas[i], db,
                       rng) for i in range(2)]
    return mazos, {d.id for lista in cartas for d in lista}, db


def _errores_de_efecto(eventos):
    return [
        f"{e.tipo}: {e.datos.get('errores') or e.datos.get('sin_implementar') or e.datos}"
        for e in eventos
        if "error" in e.tipo or e.datos.get("errores")
        or e.datos.get("sin_implementar")
    ]


def _conserva_cartas(g):
    for j in range(2):
        total = sum(1 for p in g.state.jugadores for z in Zone
                    for c in p.zona(z) if c.owner == j and c.def_id >= 0)
        if total != CARTAS_POR_MAZO:
            return False
    return True


def _elegir(g, legales, destacadas, azar):
    preferidas = []
    for a in legales:
        if a.uid is not None and a.tipo.name in ACCIONES_CON_CARTA:
            c = g._buscar_instancia(a.uid)
            if c is not None and c.def_id in destacadas:
                preferidas.append(a)
    r = azar.random()
    if preferidas and r < .7:
        return azar.choice(preferidas)
    ataques = [a for a in legales
               if a.tipo.name == "DECLARAR_ATAQUE" and a.uids]
    return azar.choice(ataques if ataques and r < .9 else legales)


def jugar_partida(seed: int, max_pasos: int = 3500) -> dict:
    salida = {"seed": seed, "resultado": "ok", "errores": []}
    accion = None
    try:
        mazos, destacadas, db = _mazos(seed, random.Random(seed))
        ilegal = [e for m in mazos for e in m.validar(racial=False)]
        if ilegal:
            return {**salida, "resultado": "mazo_ilegal", "detalle": ilegal}
        g = Game(mazos, db, seed=seed)
        if seed % 5 == 0:
            g.modo_ventana_respuesta = "siempre"
        while g.pendientes_mul:
            g.aplicar(g.acciones_legales()[0])
        azar = random.Random(seed * 31 + 7)
        vistos = 0
        for paso in range(1, max_pasos + 1):
            g.auto_avanzar()
            if g.state.terminada:
                break
            legales = (g.acciones_legales() if g.elecciones
                       else g.acciones_legales(g.quien_decide()))
            if not legales:
                return {**salida, "resultado": "sin_acciones"}
            accion = _elegir(g, legales, destacadas, azar)
            g.aplicar(accion)
            eventos = g.state.log.events
            salida["errores"] += _errores_de_efecto(eventos[vistos:])
            vistos = len(eventos)
            if paso % 25 == 0 and not _conserva_cartas(g):
                return {**salida, "resultado": "cartas_descuadradas"}
        else:
            salida["resultado"] = "sin_terminar"
    except Exception as exc:  # noqa: BLE001 - la herramienta informa del fallo
        salida.update(resultado="excepcion",
                      detalle=f"{type(exc).__name__}: {exc}",
                      accion=str(accion and accion.key()),
                      traza=traceback.format_exc()[-1500:])
    return salida


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("desde", type=int)
    ap.add_argument("hasta", type=int)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--salida", type=Path)
    args = ap.parse_args(argv)
    cuenta, malas = Counter(), []
    with Pool(args.jobs) as pool:
        for r in pool.imap_unordered(jugar_partida,
                                     range(args.desde, args.hasta)):
            cuenta[r["resultado"]] += 1
            if r["resultado"] not in ("ok", "mazo_ilegal") or r["errores"]:
                malas.append(r)
                print(json.dumps(r, ensure_ascii=False), flush=True)
    if args.salida:
        args.salida.write_text(
            json.dumps(malas, ensure_ascii=False, indent=1), encoding="utf-8")
    print(dict(cuenta), "con problemas:", len(malas))
    return 1 if malas else 0


if __name__ == "__main__":
    raise SystemExit(main())
