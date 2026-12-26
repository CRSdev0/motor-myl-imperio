# -*- coding: utf-8 -*-
"""Simulacion de partidas Dracula con cartas compuestas.

Construye mazos cargados con las cartas de interaccion mas complejas del
catalogo (costes alternativos, respuestas, eventos posteriores, replay,
repartos, conversiones y restricciones) y juega partidas sembradas con un bot
que solo usa acciones legales. Busca excepciones, acciones ofrecidas y luego
rechazadas, bloqueos, marcos/elecciones abiertos e invariantes de zona/UID.

Uso:
    python tools/simular_compuestas.py --partidas 400 --desde 100000
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
import traceback
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.engine import CardDb, Game, Zone  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.cards import Deck, keywords_efectivas  # noqa: E402

DB = CardDb.load(os.path.join(RAIZ, "myl_dracula.sqlite"))
F.construir_grupos(DB)
DIR_PROGRAMAS = os.path.join(RAIZ, "datos", "programas_dracula")

#: Cartas con primitivas compuestas: respuestas, Anular, eventos posteriores,
#: replay, peajes, repartos, conversiones, busquedas y restricciones.
CORE = [
    1030, 1035, 1059, 1064, 1076, 1078, 1086, 1089, 1099, 1104, 1112,
    1126, 1186, 1194, 1196, 1201, 1206, 1212, 1230, 1237, 1048, 1116,
    1174, 1180, 1197, 1205, 1218, 1221, 1227, 1234, 1235, 1033, 1039,
    1041, 1043, 1044, 1045, 1046, 1047, 1052, 1053, 1055, 1057, 1061,
    1062, 1067, 1069, 1070,
]

#: Perfil B: se eligen 40 cartas compuestas DISTINTAS por partida de este
#: pool (todas las cartas Dracula con comportamiento declarado, salvo CORE).
with open(os.path.join(DIR_PROGRAMAS, "dracula.json"), encoding="utf-8") as _fh:
    _CATALOGO = json.load(_fh)
_CAMPOS_COMPUESTOS = (
    "programa", "activadas", "continuas", "restricciones",
    "resolucion_talisman",
)
POOL_B = sorted(
    int(numero) for numero, entrada in _CATALOGO["cartas"].items()
    if int(numero) not in CORE
    and any(entrada.get(campo) for campo in _CAMPOS_COMPUESTOS)
)


def _core_para(seed: int, perfil: str) -> list[int]:
    if perfil == "a":
        return list(CORE)
    rng = random.Random(seed * 104729 + 7)
    return rng.sample(POOL_B, 40)


def _def_id(numero: int) -> int:
    for d in DB.all():
        if str(d.numero) == str(numero):
            return d.id
    raise KeyError(f"carta Dracula {numero} no encontrada")


def mazo(seed: int, nombre: str, numeros: list[int] | None = None) -> Deck:
    """Mazo de 50 con las cartas indicadas (CORE por defecto) y relleno."""
    rng = random.Random(seed)
    ids: list[int] = []
    vistos: set[int] = set()
    for numero in (CORE if numeros is None else numeros):
        did = _def_id(numero)
        if did not in vistos:
            ids.append(did)
            vistos.add(did)
    pool = [d.id for d in DB.all() if d.id not in vistos]
    rng.shuffle(pool)
    for did in pool:
        if len(ids) >= 50:
            break
        ids.append(did)
    return Deck(ids[:50], DB, nombre=nombre)


def _resolver_elecciones(g: Game, limite: int = 80) -> None:
    for _ in range(limite):
        if not g.elecciones:
            return
        acciones = g.acciones_legales()
        if not acciones:
            raise RuntimeError("eleccion abierta sin acciones legales")
        g.aplicar(acciones[0])
    raise RuntimeError("elecciones sin terminar tras el limite")


def _invariantes(g: Game) -> list[str]:
    errores: list[str] = []
    vistos: dict[int, tuple] = {}
    for p in g.st.jugadores:
        for z in Zone:
            for c in p.zona(z):
                if c.uid in vistos:
                    errores.append(
                        f"UID {c.uid} en dos zonas: {vistos[c.uid]} y {z.value}")
                vistos[c.uid] = (p.indice, z.value)
                if c.jugandose and not g.st.terminada:
                    errores.append(f"carta {c.uid} sigue jugandose")
    if not g.st.terminada and g.en_curso:
        errores.append(f"{len(g.en_curso)} marcos abiertos")
    if not g.st.terminada and g.elecciones:
        errores.append(f"{len(g.elecciones)} elecciones abiertas")
    for i, p in enumerate(g.st.jugadores):
        if len(p.reserva_oro) < 0:
            errores.append(f"P{i} con Oro negativo")
    return errores


def _elegir_accion(g: Game, rng: random.Random, seed: int):
    acciones = g.acciones_legales()
    if not acciones:
        return None
    ataques = [a for a in acciones
               if a.tipo.name == "DECLARAR_ATAQUE" and a.uids]
    if ataques:
        return ataques[0]
    if seed % 2:
        return acciones[0]
    return rng.choice(acciones)


def jugar(seed: int, max_pasos: int = 12000, perfil: str = "a") -> dict:
    """Juega una partida y devuelve un resultado serializable."""
    inicio = time.time()
    rng = random.Random(seed * 7919 + 13)
    traza: list[str] = []
    try:
        core = _core_para(seed, perfil)
        g = Game([mazo(seed * 3 + 1, "A", core),
                  mazo(seed * 3 + 2, "B", core)],
                 DB, seed=seed, nombres=("A", "B"),
                 partida_id=f"sim-compuestas-{seed}",
                 programas_dir=DIR_PROGRAMAS)
        while g.pendientes_mul:
            g.aplicar(g.acciones_legales()[0])
        pasos = 0
        while not g.st.terminada and pasos < max_pasos:
            _resolver_elecciones(g)
            g.auto_avanzar()
            if g.st.terminada:
                break
            a = _elegir_accion(g, rng, seed)
            if a is None:
                return {"seed": seed, "estado": "bloqueo",
                        "detalle": "sin acciones legales", "pasos": pasos,
                        "turno": g.st.turno, "traza": traza[-25:],
                        "segundos": round(time.time() - inicio, 2)}
            traza.append(f"{pasos}:{a.key()}")
            n0 = len(g.st.log.events)
            g.aplicar(a)
            _resolver_elecciones(g)
            nuevos = g.st.log.events[n0:]
            rechazo = next((e for e in nuevos
                            if e.tipo in ("habilidad_no_activada",
                                          "jugada_no_realizada")), None)
            if rechazo is not None:
                return {"seed": seed, "estado": "rechazo",
                        "detalle": (f"accion ofrecida y rechazada: "
                                    f"{a.key()} motivo="
                                    f"{rechazo.datos.get('motivo')}"),
                        "pasos": pasos, "turno": g.st.turno,
                        "traza": traza[-25:],
                        "segundos": round(time.time() - inicio, 2)}
            errores = _invariantes(g)
            if errores:
                return {"seed": seed, "estado": "invariante",
                        "detalle": "; ".join(errores[:4]), "pasos": pasos,
                        "turno": g.st.turno, "traza": traza[-25:],
                        "segundos": round(time.time() - inicio, 2)}
            pasos += 1
        if not g.st.terminada:
            return {"seed": seed, "estado": "limite",
                    "detalle": f"{pasos} pasos sin ganador",
                    "pasos": pasos, "turno": g.st.turno,
                    "traza": traza[-25:],
                    "segundos": round(time.time() - inicio, 2)}
        return {"seed": seed, "estado": "ok",
                "ganador": g.st.ganador, "duelo_nulo": g.st.duelo_nulo, "pasos": pasos,
                "turno": g.st.turno, "eventos": len(g.st.log.events),
                "segundos": round(time.time() - inicio, 2)}
    except Exception as exc:  # noqa: BLE001 - la simulacion busca fallos
        accion_fallida = locals().get("a")
        carta_fallida = None
        uids_fallo = ()
        if accion_fallida is not None:
            uids_fallo = ((accion_fallida.uid,)
                          if accion_fallida.uid is not None
                          else tuple(accion_fallida.uids or ()))
        if uids_fallo:
            c = next((x for p in g.st.jugadores for z in Zone
                      for x in p.zona(z) if x.uid == uids_fallo[0]), None)
            if c is not None:
                carta_fallida = {
                    "uid": c.uid, "def_id": c.def_id,
                    "nombre": g.st.nombre_de(c),
                    "owner": c.owner, "controller": c.controller,
                    "zona": c.zona.value,
                    "turno_entrada_juego": c.turno_entrada_juego,
                    "jugandose": c.jugandose,
                    "keywords": int(keywords_efectivas(c)),
                }
        return {"seed": seed, "estado": "excepcion",
                "detalle": f"{type(exc).__name__}: {exc}",
                "accion": (accion_fallida.key()
                           if accion_fallida is not None else None),
                "carta": carta_fallida,
                "pasos": len(traza), "traza": traza[-25:],
                "stack": traceback.format_exc()[-1800:],
                "segundos": round(time.time() - inicio, 2)}


def _worker(item):
    seed, perfil = item
    return jugar(seed, perfil=perfil)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--partidas", type=int, default=400)
    ap.add_argument("--desde", type=int, default=100000)
    ap.add_argument("--perfil", choices=("a", "b"), default="a")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--salida", default="")
    args = ap.parse_args()
    if args.partidas < 1:
        ap.error("--partidas debe ser al menos 1")

    resultados = []
    t0 = time.time()
    tareas = [(args.desde + i, args.perfil) for i in range(args.partidas)]
    if args.workers > 1:
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            for i, r in enumerate(ex.map(_worker, tareas), 1):
                seed = r["seed"]
                resultados.append(r)
                if r["estado"] != "ok":
                    print(f"[{i}/{args.partidas}] {r['estado']} seed={seed}: "
                          f"{r.get('detalle', '')}", flush=True)
                elif i % 25 == 0:
                    print(f"[{i}/{args.partidas}] ok (seed={seed})", flush=True)
    else:
        for i, (seed, perfil) in enumerate(tareas, 1):
            r = jugar(seed, perfil=perfil)
            resultados.append(r)
            if r["estado"] != "ok":
                print(f"[{i}/{args.partidas}] {r['estado']} seed={seed}: "
                      f"{r.get('detalle', '')}", flush=True)
            elif i % 25 == 0:
                print(f"[{i}/{args.partidas}] ok (seed={seed})", flush=True)

    resumen = Counter(r["estado"] for r in resultados)
    ok = [r for r in resultados if r["estado"] == "ok"]
    salida = {
        "partidas": len(resultados),
        "desde": args.desde,
        "resumen": dict(resumen),
        "segundos": round(time.time() - t0, 2),
        "turno_medio": (round(sum(r["turno"] for r in ok) / len(ok), 1)
                        if ok else None),
        "turno_max": max((r["turno"] for r in ok), default=None),
        "pasos_medios": (round(sum(r["pasos"] for r in ok) / len(ok), 1)
                         if ok else None),
        "fallos": [r for r in resultados if r["estado"] != "ok"],
    }
    nombre = ("SIMULACION_COMPUESTAS_2026_11_25.json" if args.perfil == "a"
              else "SIMULACION_COMPUESTAS_B_2026_11_25.json")
    destino = args.salida or os.path.join(
        RAIZ, "Documentacion", "jugabilidad", nombre)
    with open(destino, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(salida, fh, ensure_ascii=False, indent=1)
    print(json.dumps({k: salida[k] for k in
                      ("partidas", "resumen", "segundos", "turno_medio",
                       "turno_max", "pasos_medios")},
                     ensure_ascii=False, indent=1))
    print(f"detalle: {destino}")
    return 0 if resultados and not salida["fallos"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
