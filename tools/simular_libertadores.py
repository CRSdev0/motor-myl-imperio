# -*- coding: utf-8 -*-
"""Simulacion masiva de partidas completas de la edicion Libertadores (256 cartas).

Construye mazos legales de 50 cartas variados por semilla cubriendo las 256
cartas del catalogo Libertadores (garantizando Oros suficientes y respetando
limites de copias/Unicas) y juega partidas sembradas con un bot que solo usa
acciones legales.

Blindajes incluidos para tandas largas (ej. 30 minutos):
  - Presupuesto exacto de tiempo (--duracion-min): deja de despachar semillas
    nuevas al cumplirse el tiempo y cierra limpiamente las partidas en curso.
  - Timeout estricto por partida (--timeout, por defecto 45 s) con watchdog
    interno que captura la pila exacta de Python (sys._current_frames) si una
    semilla queda atrapada dentro del motor, y reinicia ese worker al instante.
  - Detector de bucles intra-turno (corta si un mismo turno supera 400 pasos).
  - Reciclado periodico de workers (cada 200 partidas) para memoria plana.
  - Escritura en tiempo real del log (.log) y volcado atomico incremental del
    JSON de resultados (incluso ante Ctrl+C).
  - Resumen agrupado de fallos por causa y lista de cartas no ejercitadas.

Uso:
    python -B tools/simular_libertadores.py --partidas 600 --workers 8 --timeout 45
    python -B tools/simular_libertadores.py --duracion-min 30 --workers 10 --timeout 45
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import queue
import random
import sys
import threading
import time
import traceback
from collections import Counter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.engine import CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.cards import Deck, keywords_efectivas  # noqa: E402

_DB = None
_OROS_POOL = None
_NO_OROS_POOL = None
_TODOS_NUMEROS: tuple[int, ...] = ()
DIR_PROGRAMAS = os.path.join(RAIZ, "datos", "programas_libertadores")


def _cargar_db():
    global _DB, _OROS_POOL, _NO_OROS_POOL, _TODOS_NUMEROS
    if _DB is None:
        _DB = CardDb.load(os.path.join(RAIZ, "myl_libertadores.sqlite"))
        F.construir_grupos(_DB)
        _OROS_POOL = [d for d in _DB.all() if d.tipo is CardType.ORO]
        _NO_OROS_POOL = [d for d in _DB.all() if d.tipo is not CardType.ORO]
        _TODOS_NUMEROS = tuple(sorted(
            d.id - 38000 for d in _DB.all() if d.id >= 40000
        ))
    return _DB, _OROS_POOL, _NO_OROS_POOL


def _construir_mazo(seed: int, nombre: str) -> Deck:
    """Mazo legal de 50 cartas de Libertadores (~15 Oros + 35 no-Oros),
    respetando copias maximas y cartas Unicas."""
    db, oros_pool, no_oros_pool = _cargar_db()
    rng = random.Random(seed)
    oros = list(oros_pool)
    no_oros = list(no_oros_pool)
    rng.shuffle(oros)
    rng.shuffle(no_oros)

    ids: list[int] = []
    por_nombre: Counter[str] = Counter()

    def intentar_agregar(d) -> bool:
        limite = 1 if d.es_unica else 3
        if por_nombre[d.nombre] >= limite:
            return False
        ids.append(d.id)
        por_nombre[d.nombre] += 1
        return True

    for d in oros:
        if len(ids) >= 15:
            break
        intentar_agregar(d)

    for d in no_oros:
        if len(ids) >= 50:
            break
        intentar_agregar(d)

    if len(ids) < 50:
        for d in no_oros + oros:
            if len(ids) >= 50:
                break
            intentar_agregar(d)

    return Deck(ids[:50], db, nombre=nombre)


def _resolver_elecciones(
    g: Game, limite: int = 300, cartas_jugadas: set[int] | None = None,
) -> None:
    for _ in range(limite):
        if g.st.terminada or not g.elecciones:
            return
        acciones = g.acciones_legales()
        if not acciones:
            raise RuntimeError("eleccion abierta sin acciones legales")
        act = acciones[0]
        if (cartas_jugadas is not None
                and act.tipo.name in ("JUGAR_CARTA", "ACTIVAR_HABILIDAD")
                and act.uid is not None):
            inst = g._buscar_instancia(act.uid)
            if inst is not None and inst.def_id >= 40000:
                cartas_jugadas.add(inst.def_id - 38000)
        g.aplicar(act)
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
    if seed % 3 == 0:
        return acciones[0]
    return rng.choice(acciones)


def jugar(
    seed: int,
    max_pasos: int = 12000,
    max_segundos: float = 45.0,
    max_pasos_por_turno: int = 400,
    estado_vivo: dict | None = None,
) -> dict:
    """Juega una partida completa de Libertadores y devuelve resultado JSON."""
    db, _, _ = _cargar_db()
    inicio = time.monotonic()
    rng = random.Random(seed * 7919 + 13)
    traza: list[str] = []
    cartas_jugadas: set[int] = set()
    g = None
    a = None
    if estado_vivo is not None:
        estado_vivo.clear()
        estado_vivo.update({"seed": seed, "pasos": 0, "turno": 0,
                            "accion": None, "traza": traza})
    try:
        mazo_a = _construir_mazo(seed * 3 + 1, "A")
        mazo_b = _construir_mazo(seed * 3 + 2, "B")
        g = Game(
            [mazo_a, mazo_b], db, seed=seed, nombres=("A", "B"),
            partida_id=f"sim-libertadores-{seed}",
            programas_dir=DIR_PROGRAMAS,
        )
        while g.pendientes_mul:
            g.aplicar(g.acciones_legales()[0])
        pasos = 0
        ultimo_turno = g.st.turno
        pasos_en_turno = 0
        while not g.st.terminada and pasos < max_pasos:
            if max_segundos > 0 and (time.monotonic() - inicio) >= max_segundos:
                return {
                    "seed": seed, "estado": "timeout",
                    "detalle": (f"excedio {max_segundos:.0f}s "
                                f"(pasos={pasos}, turno={g.st.turno})"),
                    "accion": a.key() if a is not None else None,
                    "pasos": pasos, "turno": g.st.turno,
                    "traza": traza[-25:],
                    "cartas_jugadas": sorted(cartas_jugadas),
                    "segundos": round(time.monotonic() - inicio, 2),
                }
            if g.st.turno != ultimo_turno:
                ultimo_turno = g.st.turno
                pasos_en_turno = 0
            else:
                pasos_en_turno += 1
                if pasos_en_turno > max_pasos_por_turno:
                    return {
                        "seed": seed, "estado": "bucle_turno",
                        "detalle": (f"mas de {max_pasos_por_turno} pasos en "
                                    f"el turno {g.st.turno}"),
                        "accion": a.key() if a is not None else None,
                        "pasos": pasos, "turno": g.st.turno,
                        "traza": traza[-25:],
                        "cartas_jugadas": sorted(cartas_jugadas),
                        "segundos": round(time.monotonic() - inicio, 2),
                    }
            if estado_vivo is not None:
                estado_vivo["pasos"] = pasos
                estado_vivo["turno"] = g.st.turno
            _resolver_elecciones(g, cartas_jugadas=cartas_jugadas)
            g.auto_avanzar()
            if g.st.terminada:
                break
            a = _elegir_accion(g, rng, seed)
            if a is None:
                return {
                    "seed": seed, "estado": "bloqueo",
                    "detalle": "sin acciones legales",
                    "pasos": pasos, "turno": g.st.turno,
                    "traza": traza[-25:],
                    "cartas_jugadas": sorted(cartas_jugadas),
                    "segundos": round(time.monotonic() - inicio, 2),
                }
            if estado_vivo is not None:
                estado_vivo["accion"] = a.key()
            if a.tipo.name in ("JUGAR_CARTA", "PONER_ORO", "ACTIVAR_HABILIDAD"):
                if a.uid is not None:
                    inst = g._buscar_instancia(a.uid)
                    if inst is not None and inst.def_id >= 40000:
                        cartas_jugadas.add(inst.def_id - 38000)
            traza.append(f"{pasos}:{a.key()}")
            n0 = len(g.st.log.events)
            g.aplicar(a)
            _resolver_elecciones(g, cartas_jugadas=cartas_jugadas)
            nuevos = g.st.log.events[n0:]
            rechazo = next(
                (e for e in nuevos
                 if ((e.tipo == "habilidad_no_activada"
                      and a.tipo.name == "ACTIVAR_HABILIDAD"
                      and e.datos.get("carta") == a.uid)
                     or (e.tipo == "jugada_no_realizada"
                         and a.tipo.name == "JUGAR_CARTA"
                         and e.datos.get("carta") == a.uid))),
                None,
            )
            if rechazo is not None:
                return {
                    "seed": seed, "estado": "rechazo",
                    "detalle": (f"accion ofrecida y rechazada: {a.key()} "
                                f"motivo={rechazo.datos.get('motivo')}"),
                    "pasos": pasos, "turno": g.st.turno,
                    "traza": traza[-25:],
                    "cartas_jugadas": sorted(cartas_jugadas),
                    "segundos": round(time.monotonic() - inicio, 2),
                }
            errores = _invariantes(g)
            if errores:
                return {
                    "seed": seed, "estado": "invariante",
                    "detalle": "; ".join(errores[:4]),
                    "pasos": pasos, "turno": g.st.turno,
                    "traza": traza[-25:],
                    "cartas_jugadas": sorted(cartas_jugadas),
                    "segundos": round(time.monotonic() - inicio, 2),
                }
            pasos += 1

        if not g.st.terminada:
            return {
                "seed": seed, "estado": "limite",
                "detalle": f"{pasos} pasos sin ganador",
                "pasos": pasos, "turno": g.st.turno,
                "traza": traza[-25:],
                "cartas_jugadas": sorted(cartas_jugadas),
                "segundos": round(time.monotonic() - inicio, 2),
            }
        return {
            "seed": seed, "estado": "ok",
            "ganador": g.st.ganador, "duelo_nulo": g.st.duelo_nulo, "pasos": pasos,
            "turno": g.st.turno, "eventos": len(g.st.log.events),
            "cartas_jugadas": sorted(cartas_jugadas),
            "segundos": round(time.monotonic() - inicio, 2),
        }
    except Exception as exc:  # noqa: BLE001 - la simulacion busca fallos
        carta_fallida = None
        if g is not None and a is not None:
            uids_fallo = (
                (a.uid,) if a.uid is not None else tuple(a.uids or ())
            )
            if uids_fallo:
                c = next(
                    (x for p in g.st.jugadores for z in Zone
                     for x in p.zona(z) if x.uid == uids_fallo[0]),
                    None,
                )
                if c is not None:
                    carta_fallida = {
                        "uid": c.uid, "def_id": c.def_id,
                        "numero": (c.def_id - 38000
                                   if c.def_id >= 40000 else c.def_id),
                        "nombre": g.st.nombre_de(c),
                        "owner": c.owner, "controller": c.controller,
                        "zona": c.zona.value,
                        "turno_entrada_juego": c.turno_entrada_juego,
                        "jugandose": c.jugandose,
                        "keywords": int(keywords_efectivas(c)),
                    }
        return {
            "seed": seed, "estado": "excepcion",
            "detalle": f"{type(exc).__name__}: {exc}",
            "accion": a.key() if a is not None else None,
            "carta": carta_fallida,
            "pasos": len(traza), "traza": traza[-25:],
            "stack": traceback.format_exc()[-2000:],
            "cartas_jugadas": sorted(cartas_jugadas),
            "segundos": round(time.monotonic() - inicio, 2),
        }


def _bucle_worker(req_q: mp.Queue, res_q: mp.Queue, timeout_s: float) -> None:
    """Worker persistente con watchdog interno para capturar bucles infinitos."""
    _cargar_db()
    main_tid = threading.get_ident()
    while True:
        seed = req_q.get()
        if seed is None:
            return
        estado_vivo: dict = {}
        inicio = time.monotonic()
        terminado = threading.Event()

        def _watchdog(s=seed, t0=inicio):
            if terminado.is_set():
                return
            frame = sys._current_frames().get(main_tid)
            pila = ("".join(traceback.format_stack(frame))[-3000:]
                    if frame is not None else "(sin pila)")
            res_q.put({
                "seed": s,
                "estado": "cuelgue",
                "detalle": (
                    f"bloqueado > {timeout_s:.0f}s dentro del motor "
                    f"(pasos={estado_vivo.get('pasos')}, "
                    f"turno={estado_vivo.get('turno')})"
                ),
                "accion": estado_vivo.get("accion"),
                "pasos": estado_vivo.get("pasos", 0),
                "turno": estado_vivo.get("turno", 0),
                "traza": list(estado_vivo.get("traza") or ())[-25:],
                "stack": pila,
                "cartas_jugadas": [],
                "segundos": round(time.monotonic() - t0, 2),
            })
            time.sleep(0.15)
            os._exit(2)

        timer = threading.Timer(timeout_s + 2.0, _watchdog)
        timer.daemon = True
        timer.start()
        try:
            res = jugar(seed, max_segundos=timeout_s, estado_vivo=estado_vivo)
        finally:
            terminado.set()
            timer.cancel()
        res_q.put(res)


class _RanuraWorker:
    def __init__(self, ctx, timeout_s: float, max_partidas_ciclo: int = 200):
        self.ctx = ctx
        self.timeout_s = timeout_s
        self.max_partidas_ciclo = max_partidas_ciclo
        self.req_q = None
        self.res_q = None
        self.proc = None
        self.seed_actual: int | None = None
        self.inicio_seed: float = 0.0
        self.hechas_en_ciclo: int = 0
        self.arrancar()

    def arrancar(self) -> None:
        self.detener()
        self.req_q = self.ctx.Queue()
        self.res_q = self.ctx.Queue()
        self.proc = self.ctx.Process(
            target=_bucle_worker,
            args=(self.req_q, self.res_q, self.timeout_s),
            daemon=True,
        )
        self.proc.start()
        self.seed_actual = None
        self.inicio_seed = 0.0
        self.hechas_en_ciclo = 0

    def asignar(self, seed: int) -> None:
        if (self.proc is None or not self.proc.is_alive()
                or self.hechas_en_ciclo >= self.max_partidas_ciclo):
            self.arrancar()
        self.seed_actual = seed
        self.inicio_seed = time.monotonic()
        self.req_q.put(seed)

    def detener(self) -> None:
        if self.proc is not None:
            if self.proc.is_alive():
                try:
                    self.req_q.put_nowait(None)
                except Exception:
                    pass
                self.proc.join(timeout=0.5)
                if self.proc.is_alive():
                    self.proc.terminate()
                    self.proc.join(timeout=1.0)
            self.proc = None
        self.seed_actual = None


def _firma_fallo(r: dict) -> str:
    """Agrupa fallos equivalentes quitando UIDs y contadores concretos."""
    est = r.get("estado", "?")
    det = str(r.get("detalle") or "")
    if "motivo=" in det:
        det = "motivo=" + det.split("motivo=", 1)[1]
    elif len(det) > 120:
        det = det[:120]
    return f"{est}: {det}"


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Simulacion masiva de partidas completas de Libertadores.",
    )
    ap.add_argument("--partidas", type=int, default=600,
                    help="Tope de partidas (con --duracion-min actua como techo).")
    ap.add_argument("--duracion-min", type=float, default=0.0,
                    help="Si > 0, corre durante estos minutos (ej. 30).")
    ap.add_argument("--desde", type=int, default=300000)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--timeout", type=float, default=45.0,
                    help="Segundos maximos por partida antes de cortar.")
    ap.add_argument("--max-fallos-json", type=int, default=500,
                    help="Maximo de fallos detallados guardados en el JSON.")
    ap.add_argument(
        "--salida",
        default=os.path.join(
            RAIZ, "Documentacion", "jugabilidad",
            "SIMULACION_LIBERTADORES_RESULTADO.json",
        ),
    )
    ap.add_argument(
        "--log",
        default=os.path.join(
            RAIZ, "Documentacion", "jugabilidad",
            "SIMULACION_LIBERTADORES.log",
        ),
    )
    args = ap.parse_args()
    if args.partidas < 1:
        ap.error("--partidas debe ser al menos 1")

    _cargar_db()
    os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(args.log)), exist_ok=True)

    log_fh = open(args.log, "w", encoding="utf-8", buffering=1)

    def emitir(linea: str) -> None:
        print(linea, flush=True)
        log_fh.write(linea + "\n")
        log_fh.flush()

    duracion_s = max(0.0, args.duracion_min * 60.0)
    tope_partidas = args.partidas
    if duracion_s > 0 and tope_partidas <= 600:
        # En modo por duracion, subir techo automaticamente para no cortar antes.
        tope_partidas = 100000

    modo_txt = (f"duracion={args.duracion_min:.1f} min (techo {tope_partidas})"
                if duracion_s > 0 else f"{tope_partidas} partidas")
    emitir(
        f"=== SIMULACION LIBERTADORES | {modo_txt} | "
        f"desde semilla {args.desde} | workers={args.workers} | "
        f"timeout={args.timeout:.0f}s ==="
    )

    t0 = time.monotonic()
    completadas = 0
    estados: Counter[str] = Counter()
    fallos_por_motivo: Counter[str] = Counter()
    fallos_detalle: list[dict] = []
    cartas_vistas: set[int] = set()
    suma_turnos_ok = 0
    max_turno_ok = 0
    suma_pasos_ok = 0
    semilla_max_despachada = args.desde - 1
    interrumpida = False

    def guardar_json(final: bool = False) -> dict:
        n_ok = estados["ok"]
        faltantes = [n for n in _TODOS_NUMEROS if n not in cartas_vistas]
        trans = round(time.monotonic() - t0, 2)
        resumen = {
            "completadas": completadas,
            "objetivo_partidas": tope_partidas,
            "duracion_objetivo_min": args.duracion_min,
            "desde": args.desde,
            "hasta": semilla_max_despachada,
            "workers": args.workers,
            "timeout_s": args.timeout,
            "final": final,
            "interrumpida": interrumpida,
            "estados": dict(estados),
            "fallos_totales": completadas - n_ok,
            "fallos_por_motivo": dict(fallos_por_motivo.most_common()),
            "cartas_distintas_ejercitadas": len(cartas_vistas),
            "total_cartas_edicion": len(_TODOS_NUMEROS),
            "cartas_no_ejercitadas": faltantes,
            "segundos": trans,
            "partidas_por_minuto": (round(completadas / (trans / 60.0), 1)
                                    if trans > 0 else 0.0),
            "turno_medio": round(suma_turnos_ok / n_ok, 1) if n_ok else 0,
            "turno_max": max_turno_ok,
            "pasos_medios": round(suma_pasos_ok / n_ok, 1) if n_ok else 0,
        }
        tmp = args.salida + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(
                {"resumen": resumen, "fallos": fallos_detalle},
                fh, ensure_ascii=False, indent=2,
            )
        os.replace(tmp, args.salida)
        return resumen

    cada_reporte = 50 if duracion_s > 0 else 25

    def registrar(r: dict) -> None:
        nonlocal completadas, suma_turnos_ok, max_turno_ok, suma_pasos_ok
        completadas += 1
        est = r["estado"]
        estados[est] += 1
        cartas_vistas.update(r.get("cartas_jugadas") or ())
        if est == "ok":
            t_p = int(r.get("turno") or 0)
            suma_turnos_ok += t_p
            if t_p > max_turno_ok:
                max_turno_ok = t_p
            suma_pasos_ok += int(r.get("pasos") or 0)
        else:
            fallos_por_motivo[_firma_fallo(r)] += 1
            if len(fallos_detalle) < args.max_fallos_json:
                fallos_detalle.append(r)
            emitir(
                f"  [FALLO #{completadas}] seed={r['seed']} estado={est} "
                f"({r.get('segundos')}s) detalle={r.get('detalle')}"
            )
            guardar_json(final=False)
            return

        if completadas % cada_reporte == 0:
            trans = time.monotonic() - t0
            ritmo = completadas / (trans / 60.0) if trans > 0 else 0.0
            extra = ""
            if duracion_s > 0:
                rest_min = max(0.0, (duracion_s - trans) / 60.0)
                extra = f" | restante={rest_min:.1f}m"
            emitir(
                f"  [{completadas}] ok={estados['ok']} "
                f"fallos={completadas - estados['ok']} "
                f"cartas={len(cartas_vistas)}/{len(_TODOS_NUMEROS)} "
                f"ritmo={ritmo:.0f}/min ({trans:.1f}s{extra})"
            )
            guardar_json(final=False)

    siguiente_seed = args.desde
    despachadas = 0

    def puede_despachar() -> bool:
        if despachadas >= tope_partidas:
            return False
        if duracion_s > 0 and (time.monotonic() - t0) >= duracion_s:
            return False
        return True

    def tomar_seed() -> int:
        nonlocal siguiente_seed, despachadas, semilla_max_despachada
        s = siguiente_seed
        siguiente_seed += 1
        despachadas += 1
        semilla_max_despachada = s
        return s

    n_workers = max(1, min(args.workers, tope_partidas))
    ctx = mp.get_context("spawn")
    ranuras = [_RanuraWorker(ctx, args.timeout) for _ in range(n_workers)]

    try:
        for w in ranuras:
            if puede_despachar():
                w.asignar(tomar_seed())

        limite_duro = args.timeout + 10.0
        while any(w.seed_actual is not None for w in ranuras):
            progreso = False
            ahora = time.monotonic()
            for w in ranuras:
                if w.seed_actual is None:
                    continue
                res = None
                try:
                    res = w.res_q.get_nowait()
                except queue.Empty:
                    pass

                if res is not None:
                    w.seed_actual = None
                    w.hechas_en_ciclo += 1
                    registrar(res)
                    progreso = True
                    if puede_despachar():
                        w.asignar(tomar_seed())
                    continue

                transcurrido = ahora - w.inicio_seed
                if not w.proc.is_alive():
                    try:
                        res = w.res_q.get(timeout=0.2)
                    except queue.Empty:
                        res = {
                            "seed": w.seed_actual,
                            "estado": "cuelgue_duro",
                            "detalle": (f"worker termino sin respuesta "
                                        f"(exitcode={w.proc.exitcode})"),
                            "segundos": round(transcurrido, 2),
                            "cartas_jugadas": [],
                        }
                    w.seed_actual = None
                    registrar(res)
                    progreso = True
                    if puede_despachar():
                        w.arrancar()
                        w.asignar(tomar_seed())
                elif transcurrido > limite_duro:
                    seed_colgada = w.seed_actual
                    w.detener()
                    registrar({
                        "seed": seed_colgada,
                        "estado": "cuelgue_duro",
                        "detalle": f"worker excedio limite duro ({limite_duro:.0f}s)",
                        "segundos": round(transcurrido, 2),
                        "cartas_jugadas": [],
                    })
                    progreso = True
                    if puede_despachar():
                        w.arrancar()
                        w.asignar(tomar_seed())

            if not progreso:
                time.sleep(0.05)
    except KeyboardInterrupt:
        interrumpida = True
        emitir("")
        emitir("!!! Interrumpida por el usuario (Ctrl+C): guardando avance... !!!")
    finally:
        for w in ranuras:
            w.detener()

    resumen = guardar_json(final=True)
    emitir("")
    emitir("=== RESUMEN FINAL ===")
    emitir(json.dumps(resumen, ensure_ascii=False, indent=2))
    emitir(f"JSON detallado: {args.salida}")
    emitir(f"Log guardado : {args.log}")
    log_fh.close()

    fallos_totales = completadas - estados["ok"]
    return 0 if completadas > 0 and fallos_totales == 0 and not interrumpida else 1


if __name__ == "__main__":
    raise SystemExit(main())
