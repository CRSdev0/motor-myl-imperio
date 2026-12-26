# -*- coding: utf-8 -*-
"""Maraton de pruebas de hasta 4 horas para Onyria (384/384) + L4 completo.

Fases orquestadas bajo un presupuesto global de tiempo (--duracion-min):
  - Fase 0 (--con-l4): validacion de manifiesto Onyria y matriz CP-NNN.
  - Fase 1 (--con-l4): suite completa L4 (`tests/run_all.py --perfil completo`).
  - Fase 2: simulacion masiva de partidas completas con las 384 cartas de Onyria
    mezclando mazos ricos en F4, ricos en F3, raciales y mixtos 384/384.
  - Fase 3: verificacion de determinismo bit-a-bit sobre semillas limpias.

Blindajes contra timeouts, bloqueos y consumo de memoria:
  - Lectura en streaming con hilo lector y deadline explicito en Fase 0 y Fase 1
    (mata el arbol de procesos con `taskkill /T /F` si excede su presupuesto).
  - Watchdog interno en cada worker (`threading.Timer`) con captura de pila
    (`sys._current_frames`) + `limite_duro` en el coordinador padre.
  - Corte por limite de pasos por partida y por turno (`max_pasos_por_turno`).
  - Reciclado periodico de workers (`max_partidas_ciclo=150`) para memoria plana.
  - Escritura en tiempo real en `.log` y volcado atomico incremental del `.json`
    cada 50 partidas, ante cada fallo y ante `Ctrl+C`.

Uso:
    python -B tools/simular_onyria.py --con-l4 --duracion-min 240 --workers 8 --timeout 90
    python -B tools/simular_onyria.py --partidas 16 --workers 4 --timeout 60 --determinismo 4
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import multiprocessing as mp
import os
import queue
import random
import subprocess
import sys
import threading
import time
import traceback

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.engine import CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.cards import Deck, keywords_efectivas  # noqa: E402

DIR_PROGRAMAS = os.path.join(RAIZ, "datos", "programas_onyria")
DB_PATH = os.path.join(RAIZ, "myl_onyria.sqlite")
COMPLEJIDAD_PATH = os.path.join(
    RAIZ, "Documentacion", "jugabilidad", "ONYRIA_COMPLEJIDAD.json",
)

F4_NUMS = frozenset({
    "3001", "3002", "3003", "3004", "3005", "3006", "3009", "3020", "3022",
    "3039", "3049", "3063", "3064", "3078", "3084", "3126", "3142", "3145",
    "3161", "3162", "3163", "3164", "3165", "3166", "3169", "3183", "3225",
    "3241", "3244", "3262", "3267", "3273", "3321", "3324", "3326", "3335",
    "3337", "3351", "3358", "3360", "3363", "3366", "3368", "3374", "3375",
})

_DB: CardDb | None = None
_OROS_POOL: list = []
_NO_OROS_POOL: list = []
_F4_NO_OROS: list = []
_F3_NO_OROS: list = []
_RAZAS_VALIDAS: tuple[str, ...] = ()
_ALIADOS_POR_RAZA: dict[str, list] = {}
_NO_ALIADOS_NO_ORO: list = []
_TODOS_NUMEROS: tuple[str, ...] = ()
_NUM_POR_DEF_ID: dict[int, str] = {}


def _cargar_db():
    global _DB, _OROS_POOL, _NO_OROS_POOL, _F4_NO_OROS, _F3_NO_OROS
    global _RAZAS_VALIDAS, _ALIADOS_POR_RAZA, _NO_ALIADOS_NO_ORO
    global _TODOS_NUMEROS, _NUM_POR_DEF_ID
    if _DB is not None:
        return _DB

    _DB = CardDb.load(DB_PATH)
    F.construir_grupos(_DB)
    todas = list(_DB.all())
    _OROS_POOL = [d for d in todas if d.tipo is CardType.ORO]
    _NO_OROS_POOL = [d for d in todas if d.tipo is not CardType.ORO]
    _NO_ALIADOS_NO_ORO = [
        d for d in _NO_OROS_POOL if d.tipo is not CardType.ALIADO
    ]
    _F4_NO_OROS = [d for d in _NO_OROS_POOL if d.numero in F4_NUMS]

    f3_nums: set[str] = set()
    if os.path.exists(COMPLEJIDAD_PATH):
        with open(COMPLEJIDAD_PATH, encoding="utf-8") as fh:
            comp = json.load(fh)
        by_n = {c["numero"]: c for c in comp.get("cartas", ())}
        for lote in comp.get("lotes", ()):
            if lote.get("fase") == "F3":
                for it in lote.get("cartas", ()):
                    n = it["numero"]
                    if n not in F4_NUMS:
                        f3_nums.add(n)
                    for v in (by_n.get(n) or {}).get("variantes", ()):
                        if v not in F4_NUMS:
                            f3_nums.add(v)
    _F3_NO_OROS = [d for d in _NO_OROS_POOL if d.numero in f3_nums]

    por_raza: dict[str, list] = {}
    for d in _NO_OROS_POOL:
        if d.tipo is CardType.ALIADO and d.raza_slug and d.raza_slug != "noraza":
            por_raza.setdefault(d.raza_slug, []).append(d)
    _ALIADOS_POR_RAZA = por_raza
    _RAZAS_VALIDAS = tuple(sorted(
        r for r, lst in por_raza.items() if len(lst) >= 10
    ))

    _NUM_POR_DEF_ID = {d.id: d.numero for d in todas}
    _TODOS_NUMEROS = tuple(sorted(
        {d.numero for d in todas},
        key=lambda s: (int(s) if s.isdigit() else 999999, s),
    ))
    return _DB


def _construir_mazo(seed: int, nombre: str) -> tuple[Deck, str, tuple[str, ...]]:
    """Mazo legal de 50 cartas de Onyria (~15 Oros + 35 no-Oros), variado por semilla."""
    db = _cargar_db()
    rng = random.Random(seed)
    modo_idx = abs(seed) % 5

    oros = list(_OROS_POOL)
    rng.shuffle(oros)

    if modo_idx == 0 and _F4_NO_OROS:
        modo = "f4"
        resto_no_oro = [d for d in _NO_OROS_POOL if d.numero not in F4_NUMS]
        f4_shuf = list(_F4_NO_OROS)
        rng.shuffle(f4_shuf)
        rng.shuffle(resto_no_oro)
        # Prioriza cartas F4 (varias copias respetando tope) y rellena con pool general
        no_oros_pref = f4_shuf * 2 + resto_no_oro
    elif modo_idx == 1 and _F3_NO_OROS:
        modo = "f3"
        f3_set = {d.numero for d in _F3_NO_OROS}
        resto_no_oro = [d for d in _NO_OROS_POOL if d.numero not in f3_set]
        f3_shuf = list(_F3_NO_OROS)
        rng.shuffle(f3_shuf)
        rng.shuffle(resto_no_oro)
        no_oros_pref = f3_shuf + resto_no_oro
    elif modo_idx == 2 and _RAZAS_VALIDAS:
        raza = rng.choice(_RAZAS_VALIDAS)
        modo = f"racial:{raza}"
        al_raza = list(_ALIADOS_POR_RAZA[raza]) * 2
        soporte = list(_NO_ALIADOS_NO_ORO)
        rng.shuffle(al_raza)
        rng.shuffle(soporte)
        no_oros_pref = al_raza + soporte + list(_NO_OROS_POOL)
    else:
        modo = "mixto"
        no_oros_pref = list(_NO_OROS_POOL)
        rng.shuffle(no_oros_pref)

    ids: list[int] = []
    numeros: set[str] = set()
    por_nombre: Counter[str] = Counter()

    def intentar_agregar(d) -> bool:
        if d.es_unica:
            limite = 1
        elif getattr(d, "sin_limite_copias", False):
            limite = Deck.TAMANO
        else:
            limite = Deck.MAX_COPIAS
        if por_nombre[d.nombre] >= limite:
            return False
        ids.append(d.id)
        numeros.add(d.numero)
        por_nombre[d.nombre] += 1
        return True

    # Garantizar ~15 Oros
    for d in oros:
        if len(ids) >= 15:
            break
        intentar_agregar(d)

    # 35 no-Oros segun el perfil elegido
    for d in no_oros_pref:
        if len(ids) >= Deck.TAMANO:
            break
        intentar_agregar(d)

    # Respaldo por si el perfil dejo <50 cartas
    if len(ids) < Deck.TAMANO:
        pool_extra = list(_NO_OROS_POOL) + list(_OROS_POOL)
        rng.shuffle(pool_extra)
        for d in pool_extra:
            if len(ids) >= Deck.TAMANO:
                break
            intentar_agregar(d)

    deck = Deck(ids[:Deck.TAMANO], db, nombre=nombre)
    return deck, modo, tuple(sorted(numeros))


def _registrar_numero_accion(g: Game, uid: int | None, vistas: set[str]) -> None:
    if type(uid) is not int:
        return
    inst = g._buscar_instancia(uid)
    if inst is not None and inst.def_id in _NUM_POR_DEF_ID:
        vistas.add(_NUM_POR_DEF_ID[inst.def_id])


def _resolver_elecciones(
    g: Game, rng: random.Random, limite: int = 400,
    cartas_jugadas: set[str] | None = None,
) -> None:
    for _ in range(limite):
        if g.st.terminada or not g.elecciones:
            return
        acciones = g.acciones_legales()
        if not acciones:
            raise RuntimeError("eleccion abierta sin acciones legales")
        act = rng.choice(acciones) if len(acciones) > 1 else acciones[0]
        if (cartas_jugadas is not None
                and act.tipo.name in ("JUGAR_CARTA", "ACTIVAR_HABILIDAD")):
            _registrar_numero_accion(g, act.uid, cartas_jugadas)
        g.aplicar(act)
    raise RuntimeError("elecciones sin terminar tras el limite")


def _invariantes(g: Game) -> list[str]:
    errores: list[str] = []
    vistos: dict[int, tuple] = {}
    conteo_dueno: Counter[int] = Counter()
    for p in g.st.jugadores:
        for z in Zone:
            for c in p.zona(z):
                if c.uid in vistos:
                    errores.append(
                        f"UID {c.uid} en dos zonas: {vistos[c.uid]} y {z.value}")
                vistos[c.uid] = (p.indice, z.value)
                conteo_dueno[c.owner] += 1
                if c.jugandose and not g.st.terminada:
                    errores.append(f"carta {c.uid} sigue jugandose")
    for idx in range(len(g.st.jugadores)):
        if conteo_dueno[idx] != 50:
            errores.append(
                f"P{idx} tiene {conteo_dueno[idx]} cartas (debe ser 50)")
    if not g.st.terminada and g.en_curso:
        errores.append(f"{len(g.en_curso)} marcos abiertos")
    if not g.st.terminada and g.elecciones:
        errores.append(f"{len(g.elecciones)} elecciones abiertas")
    if g.st.terminada and g.elecciones:
        errores.append(
            f"{len(g.elecciones)} elecciones colgadas tras ganador={g.st.ganador}")
    return errores


def _elegir_accion(g: Game, rng: random.Random):
    acciones = g.acciones_legales()
    if not acciones:
        return None
    ataques = [a for a in acciones
               if a.tipo.name == "DECLARAR_ATAQUE" and a.uids]
    if ataques and rng.random() < 0.80:
        return rng.choice(ataques)
    activas = [
        a for a in acciones
        if a.tipo.name in ("JUGAR_CARTA", "ACTIVAR_HABILIDAD", "PONER_ORO")
    ]
    if activas and rng.random() < 0.78:
        return rng.choice(activas)
    return rng.choice(acciones) if len(acciones) > 1 else acciones[0]


def jugar(
    seed: int,
    max_pasos: int = 15000,
    max_segundos: float = 90.0,
    max_pasos_por_turno: int = 500,
    estado_vivo: dict | None = None,
    incluir_hash_log: bool = False,
) -> dict:
    """Juega una partida completa de Onyria 384/384 y devuelve resultado JSON."""
    db = _cargar_db()
    inicio = time.monotonic()
    rng = random.Random(seed * 7919 + 13)
    traza: list[str] = []
    cartas_jugadas: set[str] = set()
    g = None
    a = None
    modo = "mixto"
    if estado_vivo is not None:
        estado_vivo.clear()
        estado_vivo.update({"seed": seed, "pasos": 0, "turno": 0,
                            "accion": None, "traza": traza})
    try:
        mazo_a, modo_a, nums_a = _construir_mazo(seed * 3 + 1, "A")
        mazo_b, _modo_b, nums_b = _construir_mazo(seed * 3 + 2, "B")
        modo = modo_a
        en_mazos = sorted(set(nums_a) | set(nums_b))

        g = Game(
            [mazo_a, mazo_b], db, seed=seed, nombres=("A", "B"),
            partida_id=f"sim-onyria-{seed}",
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
                    "seed": seed, "estado": "timeout", "modo": modo,
                    "detalle": (f"excedio {max_segundos:.0f}s "
                                f"(pasos={pasos}, turno={g.st.turno})"),
                    "accion": a.key() if a is not None else None,
                    "pasos": pasos, "turno": g.st.turno,
                    "traza": traza[-25:],
                    "cartas_en_mazos": en_mazos,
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
                        "seed": seed, "estado": "bucle_turno", "modo": modo,
                        "detalle": (f"mas de {max_pasos_por_turno} pasos en "
                                    f"el turno {g.st.turno}"),
                        "accion": a.key() if a is not None else None,
                        "pasos": pasos, "turno": g.st.turno,
                        "traza": traza[-25:],
                        "cartas_en_mazos": en_mazos,
                        "cartas_jugadas": sorted(cartas_jugadas),
                        "segundos": round(time.monotonic() - inicio, 2),
                    }
            if estado_vivo is not None:
                estado_vivo["pasos"] = pasos
                estado_vivo["turno"] = g.st.turno
            _resolver_elecciones(g, rng, cartas_jugadas=cartas_jugadas)
            g.auto_avanzar()
            if g.st.terminada:
                break
            a = _elegir_accion(g, rng)
            if a is None:
                return {
                    "seed": seed, "estado": "bloqueo", "modo": modo,
                    "detalle": "sin acciones legales",
                    "pasos": pasos, "turno": g.st.turno,
                    "traza": traza[-25:],
                    "cartas_en_mazos": en_mazos,
                    "cartas_jugadas": sorted(cartas_jugadas),
                    "segundos": round(time.monotonic() - inicio, 2),
                }
            if estado_vivo is not None:
                estado_vivo["accion"] = a.key()
            if a.tipo.name in ("JUGAR_CARTA", "PONER_ORO", "ACTIVAR_HABILIDAD"):
                _registrar_numero_accion(g, a.uid, cartas_jugadas)
            traza.append(f"T{g.st.turno}:{pasos}:{a.key()}")
            n0 = len(g.st.log.events)
            g.aplicar(a)
            _resolver_elecciones(g, rng, cartas_jugadas=cartas_jugadas)
            nuevos = g.st.log.events[n0:]
            for ev in nuevos:
                if ev.tipo == "carta_jugada":
                    _registrar_numero_accion(
                        g, ev.datos.get("carta"), cartas_jugadas)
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
                    "seed": seed, "estado": "rechazo", "modo": modo,
                    "detalle": (f"accion ofrecida y rechazada: {a.key()} "
                                f"motivo={rechazo.datos.get('motivo')}"),
                    "pasos": pasos, "turno": g.st.turno,
                    "traza": traza[-25:],
                    "cartas_en_mazos": en_mazos,
                    "cartas_jugadas": sorted(cartas_jugadas),
                    "segundos": round(time.monotonic() - inicio, 2),
                }
            errores = _invariantes(g)
            if errores:
                return {
                    "seed": seed, "estado": "invariante", "modo": modo,
                    "detalle": "; ".join(errores[:4]),
                    "pasos": pasos, "turno": g.st.turno,
                    "traza": traza[-25:],
                    "cartas_en_mazos": en_mazos,
                    "cartas_jugadas": sorted(cartas_jugadas),
                    "segundos": round(time.monotonic() - inicio, 2),
                }
            pasos += 1

        if not g.st.terminada:
            return {
                "seed": seed, "estado": "limite", "modo": modo,
                "detalle": f"{pasos} pasos sin ganador",
                "pasos": pasos, "turno": g.st.turno,
                "traza": traza[-25:],
                "cartas_en_mazos": en_mazos,
                "cartas_jugadas": sorted(cartas_jugadas),
                "segundos": round(time.monotonic() - inicio, 2),
            }
        errores_fin = _invariantes(g)
        if errores_fin:
            return {
                "seed": seed, "estado": "invariante", "modo": modo,
                "detalle": "; ".join(errores_fin[:4]),
                "pasos": pasos, "turno": g.st.turno,
                "traza": traza[-25:],
                "cartas_en_mazos": en_mazos,
                "cartas_jugadas": sorted(cartas_jugadas),
                "segundos": round(time.monotonic() - inicio, 2),
            }
        out = {
            "seed": seed, "estado": "ok", "modo": modo,
            "ganador": g.st.ganador, "duelo_nulo": g.st.duelo_nulo, "pasos": pasos,
            "turno": g.st.turno, "eventos": len(g.st.log.events),
            "cartas_en_mazos": en_mazos,
            "cartas_jugadas": sorted(cartas_jugadas),
            "segundos": round(time.monotonic() - inicio, 2),
        }
        if incluir_hash_log:
            serial = json.dumps(
                [(e.tipo, e.jugador, e.datos) for e in g.st.log.events],
                ensure_ascii=False, sort_keys=True, default=str,
            ).encode("utf-8")
            out["log_sha256"] = hashlib.sha256(serial).hexdigest()
        return out
    except Exception as exc:  # noqa: BLE001 - el corredor registra fallos
        carta_fallida = None
        if g is not None and a is not None:
            uids_fallo = (
                (a.uid,) if a.uid is not None else tuple(a.uids or ())
            )
            if uids_fallo:
                c = g._buscar_instancia(uids_fallo[0])
                if c is not None:
                    carta_fallida = {
                        "uid": c.uid, "def_id": c.def_id,
                        "numero": _NUM_POR_DEF_ID.get(c.def_id, str(c.def_id)),
                        "nombre": g.st.nombre_de(c),
                        "owner": c.owner, "controller": c.controller,
                        "zona": c.zona.value,
                        "jugandose": c.jugandose,
                        "keywords": int(keywords_efectivas(c)),
                    }
        return {
            "seed": seed, "estado": "excepcion", "modo": modo,
            "detalle": f"{type(exc).__name__}: {exc}",
            "accion": a.key() if a is not None else None,
            "carta": carta_fallida,
            "pasos": len(traza), "traza": traza[-25:],
            "stack": traceback.format_exc()[-2200:],
            "cartas_en_mazos": [],
            "cartas_jugadas": sorted(cartas_jugadas),
            "segundos": round(time.monotonic() - inicio, 2),
        }


def _bucle_worker(req_q: mp.Queue, res_q: mp.Queue, timeout_s: float) -> None:
    """Worker persistente con watchdog interno para capturar bucles infinitos."""
    try:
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
                    "cartas_en_mazos": [],
                    "cartas_jugadas": [],
                    "segundos": round(time.monotonic() - t0, 2),
                })
                time.sleep(0.15)
                os._exit(2)

            timer = threading.Timer(timeout_s + 3.0, _watchdog)
            timer.daemon = True
            timer.start()
            try:
                res = jugar(seed, max_segundos=timeout_s, estado_vivo=estado_vivo)
            finally:
                terminado.set()
                timer.cancel()
            res_q.put(res)
    except KeyboardInterrupt:
        return


class _RanuraWorker:
    def __init__(self, ctx, timeout_s: float, max_partidas_ciclo: int = 150):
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
    est = r.get("estado", "?")
    det = str(r.get("detalle") or "")
    if "motivo=" in det:
        det = "motivo=" + det.split("motivo=", 1)[1]
    elif len(det) > 120:
        det = det[:120]
    return f"{est}: {det}"


def _matar_arbol(proc: subprocess.Popen) -> None:
    if proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/T", "/F", "/PID", str(proc.pid)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
        )
    else:
        proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()


def _correr_subproceso_streaming(
    nombre: str, cmd: list[str], timeout_s: float, emitir,
) -> dict:
    """Ejecuta un subproceso con streaming sin bloqueos y timeout real."""
    env = os.environ.copy()
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"

    t0 = time.monotonic()
    deadline = t0 + max(1.0, timeout_s)
    emitir(f"--- [{nombre}] Inicio: {' '.join(cmd)} (timeout={timeout_s:.0f}s) ---")

    proc = subprocess.Popen(
        cmd, cwd=RAIZ, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace", bufsize=1,
    )
    q_lin: queue.Queue[str | None] = queue.Queue()

    def _lector():
        try:
            assert proc.stdout is not None
            for linea in proc.stdout:
                q_lin.put(linea.rstrip("\r\n"))
        finally:
            q_lin.put(None)

    hilo = threading.Thread(target=_lector, daemon=True)
    hilo.start()

    ultimas_lineas: list[str] = []
    timed_out = False
    stream_cerrado = False
    try:
        while not stream_cerrado or proc.poll() is None:
            ahora = time.monotonic()
            if ahora >= deadline:
                timed_out = True
                emitir(f"!!! [{nombre}] TIMEOUT tras {timeout_s:.0f}s — cerrando procesos !!!")
                _matar_arbol(proc)
                break
            try:
                linea = q_lin.get(timeout=0.5)
            except queue.Empty:
                continue
            if linea is None:
                stream_cerrado = True
                continue
            emitir(f"  [{nombre}] {linea}")
            ultimas_lineas.append(linea)
            if len(ultimas_lineas) > 40:
                ultimas_lineas.pop(0)
        if not timed_out:
            proc.wait(timeout=10)
    except KeyboardInterrupt:
        _matar_arbol(proc)
        raise

    dt = round(time.monotonic() - t0, 2)
    code = -1 if timed_out else (proc.returncode if proc.returncode is not None else -1)
    ok = (not timed_out) and (code == 0)
    emitir(f"--- [{nombre}] Fin: ok={ok} exit={code} ({dt}s) ---")
    return {
        "nombre": nombre,
        "ok": ok,
        "exit_code": code,
        "timeout": timed_out,
        "segundos": dt,
        "ultimas_lineas": ultimas_lineas[-10:],
    }


def _verificar_determinismo(semillas: list[int], emitir) -> dict:
    """Re-ejecuta semillas limpias dos veces y exige hash SHA-256 idéntico del log."""
    detalles: list[dict] = []
    fallos = 0
    for s in semillas:
        r1 = jugar(s, max_segundos=90.0, incluir_hash_log=True)
        r2 = jugar(s, max_segundos=90.0, incluir_hash_log=True)
        c1 = (r1.get("estado"), r1.get("ganador"), r1.get("turno"),
              r1.get("pasos"), r1.get("eventos"), r1.get("log_sha256"))
        c2 = (r2.get("estado"), r2.get("ganador"), r2.get("turno"),
              r2.get("pasos"), r2.get("eventos"), r2.get("log_sha256"))
        igual = (r1.get("estado") == "ok" and c1 == c2)
        if not igual:
            fallos += 1
            emitir(f"  [DETERMINISMO FALLO] seed={s} r1={c1} r2={c2}")
        detalles.append({
            "seed": s,
            "ok": igual,
            "modo": r1.get("modo"),
            "turno": r1.get("turno"),
            "eventos": r1.get("eventos"),
            "sha256": r1.get("log_sha256"),
        })
    return {
        "probadas": len(semillas),
        "ok": len(semillas) - fallos,
        "fallos": fallos,
        "detalles": detalles,
    }


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Maraton de pruebas de hasta 4 horas (Onyria 384/384 + L4 completo).",
    )
    ap.add_argument("--partidas", type=int, default=200000,
                    help="Tope de partidas de Fase 2 (con --duracion-min > 0 actua como techo).")
    ap.add_argument("--duracion-min", type=float, default=0.0,
                    help="Presupuesto total en minutos para toda la corrida (ej. 240 para 4 h).")
    ap.add_argument("--desde", type=int, default=400000)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--timeout", type=float, default=90.0,
                    help="Segundos maximos por partida antes de cortar.")
    ap.add_argument("--con-l4", action="store_true",
                    help="Ejecuta pre-chequeos y L4 completo antes del maraton Onyria.")
    ap.add_argument("--l4-jobs", type=int, default=8,
                    help="Workers para `tests/run_all.py --perfil completo`.")
    ap.add_argument("--determinismo", type=int, default=10,
                    help="Máximo de semillas OK a repetir; 0 omite esta fase.")
    ap.add_argument("--max-fallos-json", type=int, default=500)
    ap.add_argument(
        "--salida",
        default=os.path.join(
            RAIZ, "Documentacion", "jugabilidad",
            "PRUEBA_ONYRIA_4H_RESULTADO.json",
        ),
    )
    ap.add_argument(
        "--log",
        default=os.path.join(
            RAIZ, "Documentacion", "jugabilidad",
            "PRUEBA_ONYRIA_4H.log",
        ),
    )
    args = ap.parse_args()
    if args.partidas < 1:
        ap.error("--partidas debe ser al menos 1")
    if args.determinismo < 0:
        ap.error("--determinismo no puede ser negativo")

    _cargar_db()
    os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(args.log)), exist_ok=True)

    log_fh = open(args.log, "w", encoding="utf-8", buffering=1)

    def emitir(linea: str) -> None:
        print(linea, flush=True)
        log_fh.write(linea + "\n")
        log_fh.flush()

    t0 = time.monotonic()
    duracion_total_s = max(0.0, args.duracion_min * 60.0)
    reserva_final_s = 180.0 if duracion_total_s >= 900.0 else 0.0

    fase0_res: list[dict] = []
    fase1_res: dict | None = None
    fase3_res: dict | None = None

    completadas = 0
    estados: Counter[str] = Counter()
    modos_cnt: Counter[str] = Counter()
    fallos_por_motivo: Counter[str] = Counter()
    fallos_detalle: list[dict] = []
    cartas_en_mazos: set[str] = set()
    cartas_jugadas: set[str] = set()
    semillas_ok_muestra: list[tuple[str, int]] = []
    modos_muestreados: set[str] = set()
    suma_turnos_ok = 0
    max_turno_ok = 0
    suma_pasos_ok = 0
    semilla_max_despachada = args.desde - 1
    interrumpida = False

    def guardar_json(final: bool = False) -> dict:
        n_ok = estados["ok"]
        faltantes_mazo = [n for n in _TODOS_NUMEROS if n not in cartas_en_mazos]
        faltantes_jug = [n for n in _TODOS_NUMEROS if n not in cartas_jugadas]
        trans = round(time.monotonic() - t0, 2)
        def estado_fase(ejecutadas: int, esperadas: int, fallos: int = 0) -> str:
            if fallos:
                return "fallo"
            if ejecutadas == 0:
                return "no_evaluada"
            if ejecutadas < esperadas:
                return "incompleta" if final else "en_progreso"
            return "ok"

        # Una corrida por tiempo es una muestra, no promete agotar el tope.
        # Incluso en ese modo debe finalizar como mínimo una partida.
        esperadas_f2 = 1 if duracion_total_s > 0 else args.partidas
        fases = {
            "fase0_chequeos": estado_fase(
                len(fase0_res), 2, sum(not r["ok"] for r in fase0_res)),
            "fase1_l4": estado_fase(
                int(fase1_res is not None), 1,
                int(fase1_res is not None and not fase1_res["ok"])),
            "fase2_onyria": estado_fase(completadas, esperadas_f2, completadas - n_ok),
            "fase3_determinismo": estado_fase(
                fase3_res["probadas"] if fase3_res is not None else 0,
                len(semillas_ok_muestra),
                fase3_res["fallos"] if fase3_res is not None else 0),
        }
        exigidas = ["fase2_onyria"]
        if args.con_l4:
            exigidas.extend(("fase0_chequeos", "fase1_l4"))
        if args.determinismo > 0:
            exigidas.append("fase3_determinismo")
        resumen = {
            "final": final,
            "interrumpida": interrumpida,
            "segundos_totales": trans,
            "duracion_objetivo_min": args.duracion_min,
            "alcance": "simulacion_con_l4" if args.con_l4 else "simulacion",
            "estado_fases": fases,
            "fases_exigidas": exigidas,
            "fase0_chequeos": fase0_res,
            "fase1_l4": fase1_res,
            "fase2_onyria": {
                "completadas": completadas,
                "desde": args.desde,
                "hasta": semilla_max_despachada,
                "workers": args.workers,
                "timeout_s": args.timeout,
                "estados": dict(estados),
                "modos": dict(modos_cnt),
                "fallos_totales": completadas - n_ok,
                "fallos_por_motivo": dict(fallos_por_motivo.most_common()),
                "cartas_en_mazos": len(cartas_en_mazos),
                "cartas_distintas_ejercitadas": len(cartas_jugadas),
                "total_cartas_edicion": len(_TODOS_NUMEROS),
                "cartas_fuera_de_mazos": faltantes_mazo,
                "cartas_no_ejercitadas": faltantes_jug,
                "partidas_por_minuto": (
                    round(completadas / (trans / 60.0), 1)
                    if trans > 0 else 0.0
                ),
                "turno_medio": round(suma_turnos_ok / n_ok, 1) if n_ok else 0,
                "turno_max": max_turno_ok,
                "pasos_medios": round(suma_pasos_ok / n_ok, 1) if n_ok else 0,
            },
            "fase3_determinismo": fase3_res,
            "apto_general": (
                final and not interrumpida
                and all(fases[k] == "ok" for k in exigidas)
            ),
        }
        tmp = args.salida + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(
                {"resumen": resumen, "fallos": fallos_detalle},
                fh, ensure_ascii=False, indent=2,
            )
        os.replace(tmp, args.salida)
        return resumen

    emitir(
        f"======================================================================\n"
        f"  PRUEBA INTEGRAL ONYRIA 384/384 | con_l4={args.con_l4} | "
        f"duracion_min={args.duracion_min:.1f} | workers={args.workers} | "
        f"timeout_partida={args.timeout:.0f}s\n"
        f"======================================================================"
    )

    try:
        if args.con_l4:
            emitir("\n>>> FASE 0: Manifiesto de cobertura y matriz CP-NNN <<<")
            fase0_res.append(_correr_subproceso_streaming(
                "manifiesto_onyria",
                [sys.executable, "-B",
                 "tools/manifiesto_cobertura_onyria.py", "--check-actualizado"],
                120.0, emitir,
            ))
            fase0_res.append(_correr_subproceso_streaming(
                "matriz_cp",
                [sys.executable, "-B",
                 "Documentacion/criterios_provisionales/validar_matriz_integracion_avisos.py"],
                120.0, emitir,
            ))
            guardar_json(final=False)

            restante_s = (
                max(600.0, duracion_total_s - (time.monotonic() - t0) - 300.0)
                if duracion_total_s > 0 else 5400.0
            )
            l4_timeout = min(5400.0, restante_s)
            emitir(f"\n>>> FASE 1: Suite L4 completa (--jobs {args.l4_jobs}) <<<")
            fase1_res = _correr_subproceso_streaming(
                "L4_completo",
                [sys.executable, "-B", "tests/run_all.py",
                 "--perfil", "completo", "--jobs", str(max(1, args.l4_jobs))],
                l4_timeout, emitir,
            )
            guardar_json(final=False)

        emitir(f"\n>>> FASE 2: Maraton Onyria 384/384 (desde seed {args.desde}) <<<")
        cada_reporte = 50

        def registrar(r: dict) -> None:
            nonlocal completadas, suma_turnos_ok, max_turno_ok, suma_pasos_ok
            completadas += 1
            est = r["estado"]
            estados[est] += 1
            modo = r.get("modo") or "?"
            modos_cnt[modo.split(":")[0]] += 1
            cartas_en_mazos.update(r.get("cartas_en_mazos") or ())
            cartas_jugadas.update(r.get("cartas_jugadas") or ())
            if est == "ok":
                t_p = int(r.get("turno") or 0)
                suma_turnos_ok += t_p
                if t_p > max_turno_ok:
                    max_turno_ok = t_p
                suma_pasos_ok += int(r.get("pasos") or 0)
                if len(semillas_ok_muestra) < args.determinismo:
                    clave_m = modo.split(":")[0]
                    if (clave_m not in modos_muestreados
                            or len(modos_muestreados) >= 4):
                        modos_muestreados.add(clave_m)
                        semillas_ok_muestra.append((clave_m, int(r["seed"])))
            else:
                fallos_por_motivo[_firma_fallo(r)] += 1
                if len(fallos_detalle) < args.max_fallos_json:
                    fallos_detalle.append(r)
                emitir(
                    f"  [FALLO #{completadas}] seed={r['seed']} modo={modo} "
                    f"estado={est} ({r.get('segundos')}s) detalle={r.get('detalle')}"
                )
                guardar_json(final=False)
                return

            if completadas % cada_reporte == 0:
                trans = time.monotonic() - t0
                ritmo = completadas / (trans / 60.0) if trans > 0 else 0.0
                extra = ""
                if duracion_total_s > 0:
                    rest_m = max(0.0, (duracion_total_s - trans) / 60.0)
                    extra = f" | restante={rest_m:.1f}m"
                emitir(
                    f"  [{completadas}] ok={estados['ok']} "
                    f"fallos={completadas - estados['ok']} "
                    f"mazos={len(cartas_en_mazos)}/384 "
                    f"jugadas={len(cartas_jugadas)}/384 "
                    f"ritmo={ritmo:.0f}/min ({trans:.1f}s{extra})"
                )
                guardar_json(final=False)

        siguiente_seed = args.desde
        despachadas = 0
        tope_partidas = args.partidas

        def puede_despachar() -> bool:
            if despachadas >= tope_partidas:
                return False
            if duracion_total_s > 0:
                trans = time.monotonic() - t0
                if trans >= max(10.0, duracion_total_s - reserva_final_s):
                    return False
            return True

        def tomar_seed() -> int:
            nonlocal siguiente_seed, despachadas, semilla_max_despachada
            s = siguiente_seed
            siguiente_seed += 1
            despachadas += 1
            semilla_max_despachada = s
            return s

        if puede_despachar():
            n_workers = max(1, min(args.workers, tope_partidas))
            ctx = mp.get_context("spawn")
            ranuras = [_RanuraWorker(ctx, args.timeout) for _ in range(n_workers)]
            try:
                for w in ranuras:
                    if puede_despachar():
                        w.asignar(tomar_seed())

                limite_duro = args.timeout + 15.0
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
                                    "detalle": (
                                        f"worker termino sin respuesta "
                                        f"(exitcode={w.proc.exitcode})"
                                    ),
                                    "segundos": round(transcurrido, 2),
                                    "cartas_en_mazos": [],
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
                                "cartas_en_mazos": [],
                                "cartas_jugadas": [],
                            })
                            progreso = True
                            if puede_despachar():
                                w.arrancar()
                                w.asignar(tomar_seed())

                    if not progreso:
                        time.sleep(0.05)
            finally:
                for w in ranuras:
                    w.detener()

        if args.determinismo > 0 and semillas_ok_muestra:
            emitir(f"\n>>> FASE 3: Determinismo bit-a-bit ({len(semillas_ok_muestra)} semillas) <<<")
            fase3_res = _verificar_determinismo(
                [s for _, s in semillas_ok_muestra], emitir)

    except KeyboardInterrupt:
        interrumpida = True
        emitir("\n!!! Interrumpida por el usuario (Ctrl+C): guardando resumen final... !!!")

    resumen = guardar_json(final=True)
    emitir("\n=== RESUMEN FINAL ===")
    emitir(json.dumps(resumen, ensure_ascii=False, indent=2))
    emitir(f"JSON detallado: {args.salida}")
    emitir(f"Log guardado  : {args.log}")
    log_fh.close()

    return 0 if resumen["apto_general"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
