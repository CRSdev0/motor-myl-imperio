"""Regresion: partidas completas + invariantes de zona (por niveles).

Por defecto ejecuta 2500 partidas (L4). Con ``--partidas 300`` sirve de
regresion rapida (L3). ``--jobs N`` reparte bloques de semillas entre procesos.
Cada partida es determinista por ``seed``; al fallar se imprime la semilla y el
comando para reproducirla.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot import bot_aleatorio, bot_primera
from myl.bot.deckbuilder import construir_mazo
from myl.engine import CardDb, Game, GameError, Zone

N_PARTIDAS = 2500
DB = CardDb.load()
ZONAS = list(Zone)
RAZAS = [None, "caballero", "sombra", "heroe", "guerrero", "sacerdote", "eterno", "bestia", "dragon", "faerie"]


def resolver_elecciones(g) -> int:
    """Resuelve las elecciones PENDIENTES que tenga el juego. Devuelve cuantas.

    Hace falta ANTES de `auto_avanzar()`. El bucle del juego llama a
    `auto_avanzar()` al principio de cada vuelta, y eso avanza fase; si en ese
    momento hay una eleccion a medias, la fase cambia con el efecto sin
    terminar y el turno se descuadra (el sintoma era un invariante de mano > 9,
    porque el descarte de final de turno nunca llegaba).

    En el pool solo lo abria una ambiguedad rara, y por eso 2500 partidas no lo
    habian visto. En cuanto un verbo pide elegir sus objetivos con frecuencia
    (barajar, que elige las cartas del "hasta N" y las 11 del "y/o"), aparece.

    No es un parche del sintoma: una eleccion de objetivos es OBLIGATORIA de
    resolver antes de continuar, y un arnes que dice jugar partidas completas
    tiene que hacerlo.
    """
    n = 0
    while g.elecciones and n < 50:
        acc = g.acciones_legales()
        if not acc:
            break
        g.aplicar(acc[0])
        n += 1
    return n


def jugar_una(seed: int, acumulador_trazabilidad=None) -> tuple[str, str]:
    """Devuelve ('ok', turnos) o ('ERR', descripcion)."""
    try:
        decks, raza_por_jugador = [], []
        for i in range(2):
            r = RAZAS[(seed + i) % len(RAZAS)]
            raza_por_jugador.append(r)
            decks.append(
                construir_mazo(
                    DB, seed=seed * 7 + i, nombre=f"p{i}", raza=r, racial=r is not None
                )
            )
        for i, dk in enumerate(decks):
            errores = dk.validar(racial=raza_por_jugador[i] is not None)
            if errores:
                return "ERR", "mazo ilegal: " + "; ".join(errores)[:140]

        # La semilla identifica de forma reproducible la partida simulada; los
        # eventos de criterio quedan localizables al volver a correrla.
        g = Game(
            decks, DB, seed=seed, nombres=("A", "B"),
            partida_id=f"tests-regresion-seed-{seed}",
        )
        rng = random.Random(seed)

        # setup con mulligan a veces
        guarda = 0
        while g.pendientes_mul:
            guarda += 1
            # Hasta 8 cambios normales, 1 gratis y 1 conservar por jugador.
            if guarda > 20:
                return "ERR", "loop en el mulligan"
            acc = g.acciones_legales()
            if len(acc) > 1 and rng.random() < 0.5:
                g.aplicar(acc[-1])
            else:
                g.aplicar(acc[0])

        # El bot debe usar un RNG LOCAL: `bot_aleatorio` usa el `random` global
        # y hacia que 2/3 de las partidas no fueran reproducibles (auditoria
        # 2026-11-02). Semilla propia para no alterar la secuencia del mulligan.
        rng_bot = random.Random(seed * 31 + 7)
        repeticiones: dict[tuple[int, str], int] = {}

        def bot(_st, acciones):
            # Un jugador puede repetir un ciclo legal y voluntario sin ganar
            # nada (semilla 557: Azi del Abismo, Caos y Voces de Hielo; cada
            # cambio de zona es otra copia, DAR 8 «Copia»). El bot lo deja
            # tras diez vueltas; el motor no lo corta, porque es legal.
            libres = [a for a in acciones
                      if repeticiones.get((_st.turno, str(a)), 0) < 10]
            elegida = elegir(libres or acciones)
            if elegida.tipo.name == "ACTIVAR_HABILIDAD":
                llave = (_st.turno, str(elegida))
                repeticiones[llave] = repeticiones.get(llave, 0) + 1
            return elegida

        def elegir(acciones):
            # Preferir un ataque con atacantes evita que el bot se quede
            # omitiendo batallas para siempre (semilla 2120: turno 3000+ con
            # un unico Aliado en la Linea de Ataque y Castillos estables).
            ataques = [a for a in acciones
                       if a.tipo.name == "DECLARAR_ATAQUE" and a.uids]
            if ataques:
                return ataques[0]
            return acciones[0] if seed % 3 else rng_bot.choice(acciones)

        while not g.st.terminada:
            # Sin topes artificiales de pasos ni turnos: una partida que no
            # termina es un defecto, no un empate tecnico que se pueda tapar.
            # La eleccion abierta se resuelve ANTES de tocar la fase: si no, el
            # turno avanza con el efecto a medias.
            resolver_elecciones(g)
            g.auto_avanzar()
            if g.st.terminada:
                break
            acciones = g.acciones_legales()
            a = bot(g.st, acciones)
            n0 = len(g.state.log.events)
            g.aplicar(a)
            resolver_elecciones(g)
            nuevos = g.state.log.events[n0:]
            rechazo = next((e for e in nuevos
                            if e.tipo in ("habilidad_no_activada",
                                          "jugada_no_realizada")), None)
            if rechazo is not None:
                # Auditoria 4b7af04 §2.1: una accion ofrecida y luego rechazada
                # es un fallo del motor, no algo que la regresion deba esconder.
                return "ERR", ("accion ofrecida y rechazada: "
                               f"{a.key()} motivo={rechazo.datos.get('motivo')}")

        # --- invariantes ---
        for p in g.st.jugadores:
            # Por DUENO y no por lista: una carta ajena que un efecto juega
            # desde un Cementerio rival (#094, F3 etapa 5) vive en las zonas de
            # su controlador sin dejar de ser del otro jugador.
            total = sum(1 for q in g.st.jugadores for z in ZONAS
                        for c in q.zona(z) if c.owner == p.indice)
            if total != 50:
                return "ERR", f"INVARIANTE P{p.indice}: {total} cartas en zonas (deberia ser 50)"
            # El limite de 8 se comprueba al DESCARTE, y el robo obligatorio va
            # ANTES (ROBAR_Y_LIMITE -> DESCARTE_POR_LIMITE). Si el Castillo se
            # vacia en ese robo, la partida se decide ahi, antes de descartar, y
            # el jugador se queda con 9 en la mano. Eso es legal: la condicion
            # de derrota (02_zonas.md:11) se cumple en el instante en que el
            # mazo llega a 0, y el descarte por limite es un paso posterior.
            #
            # Por eso el tope aqui es 9 y no 8. Con 8, este test empezaria a
            # marcar como error un estado de juego correcto en cuanto se corrigio
            # la comprobacion de derrota del robo.
            # El límite se comprueba en DESCARTE_POR_LIMITE. Si alguien pierde
            # al vaciar su Castillo durante el robo obligatorio, la partida
            # termina antes de esa fase. Efectos que hayan añadido cartas a la
            # mano durante el turno (por ejemplo Mostrar) pueden dejarla por
            # encima de 9 en ese estado terminal sin infringir el límite.
            if not g.st.terminada and len(p.mano) > 9:
                return "ERR", f"INVARIANTE P{p.indice}: mano={len(p.mano)} (> 9)"
            if p.indice != g.st.ganador and len(p.castillo) != 0:
                return "ERR", f"INVARIANTE P{p.indice} perdio pero conserva Castillo"
        if acumulador_trazabilidad is not None:
            acumulador_trazabilidad.agregar_game(g)
        return "ok", str(g.st.turno)

    except Exception as e:  # noqa: BLE001
        return "ERR", f"{type(e).__name__}: {e}\n{traceback.format_exc()}"


def _jugar_rango(inicio: int, fin: int) -> list[tuple[int, str, str]]:
    """Juega las semillas ``[inicio, fin)`` y devuelve sus resultados.

    Funcion de nivel superior para poder usarla con ``ProcessPoolExecutor`` en
    Windows (spawn). No usa el acumulador de trazabilidad: ese informe solo se
    emite en modo serie.
    """
    return [(i, *jugar_una(i)) for i in range(inicio, fin)]


class _Cobertura:
    """Colector mínimo compatible con ``jugar_una(seed, acumulador)``.

    Guarda los ``def_id`` que entraron en juego en esa partida. Se usa para
    elegir semillas de cobertura para L3, no para el informe de trazabilidad.
    """

    __slots__ = ("defs",)

    def __init__(self):
        self.defs: set[int] = set()

    def agregar_game(self, g) -> None:
        for e in g.log.events:
            if e.tipo == "mover" and e.datos.get("def_id") is not None:
                self.defs.add(e.datos["def_id"])


def _jugar_lista(seeds: list[int]) -> list[tuple[int, str, str]]:
    return [(i, *jugar_una(i)) for i in seeds]


def _jugar_rango_tupla(rango: tuple[int, int]) -> list[tuple[int, str, str]]:
    return _jugar_rango(*rango)


def _jugar_rango_cobertura(inicio: int, fin: int) -> list[tuple[int, list[int]]]:
    salida = []
    for i in range(inicio, fin):
        cob = _Cobertura()
        jugar_una(i, cob)
        salida.append((i, sorted(cob.defs)))
    return salida


def partida_completa(seed: int, AccionDecide) -> Game:
    """Juega una partida completa. Devuelve el Game para poder inspeccionarlo."""
    d1 = construir_mazo(DB, seed=seed * 13 + 1, nombre="A")
    d2 = construir_mazo(DB, seed=seed * 13 + 2, nombre="B", raza="sombra", racial=True)
    g = Game([d1, d2], DB, seed=seed, nombres=("A", "B"))
    rng = random.Random(seed)
    resolver_elecciones(g)
    resolver_elecciones(g)
    while g.pendientes_mul:
        acc = g.acciones_legales()
        g.aplicar(AccionDecide(g, acc, rng))
    n = 0
    while not g.st.terminada:
        n += 1
        if n > 3000:
            raise GameError("la partida no termina")
        g.auto_avanzar()
        if g.st.terminada:
            break
        g.aplicar(AccionDecide(g, g.acciones_legales(), rng))
    return g


def _parse(argv=None):
    p = argparse.ArgumentParser(description="Regresion de partidas completas")
    p.add_argument("--partidas", type=int, default=N_PARTIDAS)
    p.add_argument("--desde", type=int, default=0)
    p.add_argument("--lote-l4", metavar="K/N",
                   help="ejecuta un intervalo de las 2500 semillas L4, K desde 0")
    p.add_argument("--jobs", type=int, default=1,
                   help="procesos en paralelo (1 = serie)")
    p.add_argument("--semillas",
                   help="JSON con una lista explícita de semillas")
    p.add_argument("--con-fases", action="store_true",
                   help="anade las fases internas de determinismo/fases/legalidad")
    p.add_argument("--sin-fases", action="store_true", deprecated=True,
                   help="obsoleto: las fases ya son opt-in")
    args = p.parse_args(argv)
    if args.partidas < 1 or args.desde < 0:
        p.error("se requiere un número positivo de partidas y una semilla inicial no negativa")
    if args.lote_l4:
        try:
            k, n = map(int, args.lote_l4.split("/"))
            if not 0 <= k < n <= N_PARTIDAS:
                raise ValueError
        except ValueError:
            p.error("--lote-l4 requiere K/N con 0 <= K < N <= 2500")
        if args.semillas or args.desde != 0 or args.partidas != N_PARTIDAS or args.con_fases:
            p.error("--lote-l4 no se combina con rangos, semillas ni fases adicionales")
        args.desde = k * N_PARTIDAS // n
        args.partidas = (k + 1) * N_PARTIDAS // n - args.desde
    return args


def main(argv=None) -> int:
    args = _parse(argv)
    if args.semillas:
        with open(args.semillas, encoding="utf-8") as fh:
            seeds = [int(s) for s in json.load(fh)]
    else:
        seeds = list(range(args.desde, args.desde + args.partidas))
    n_partidas = len(seeds)
    if not n_partidas:
        print("No se puede aprobar una regresión sin semillas.", file=sys.stderr)
        return 2
    con_fases = bool(args.con_fases)
    print(f"CardDb: {len(DB)} cartas | {n_partidas} partidas completas"
          f" | jobs={max(1, args.jobs)}")
    print()
    from myl.engine.trazabilidad import AcumuladorSimulacionesCriterios

    trazabilidad = (AcumuladorSimulacionesCriterios()
                    if args.jobs <= 1 else None)
    errores: dict[str, int] = {}
    fallos_semillas: dict[str, list[int]] = {}
    turnos: list[int] = []
    ok = 0
    t0 = time.perf_counter()

    def anotar(i, estado, dato):
        nonlocal ok
        if estado == "ok":
            ok += 1
            turnos.append(int(dato))
        else:
            errores[dato] = errores.get(dato, 0) + 1
            fallos_semillas.setdefault(dato, []).append(i)

    if args.jobs <= 1:
        for i in seeds:
            anotar(i, *jugar_una(i, trazabilidad))
    else:
        # Bloques contiguos para amortizar el coste de IPC y del spawn. Con una
        # lista explícita (`--semillas`) los bloques son sublistas: las semillas
        # de cobertura NO son contiguas.
        n_bloques = max(1, args.jobs * 4)
        tam = max(1, (n_partidas + n_bloques - 1) // n_bloques)
        if args.semillas:
            bloques = [seeds[k * tam:(k + 1) * tam] for k in range(n_bloques)
                       if k * tam < n_partidas]
            funcion = _jugar_lista
        else:
            bloques = [(seeds[0] + k * tam,
                        seeds[0] + min((k + 1) * tam, n_partidas))
                       for k in range(n_bloques) if k * tam < n_partidas]
            funcion = _jugar_rango_tupla
        with ProcessPoolExecutor(max_workers=args.jobs) as ex:
            for resultado in ex.map(funcion, bloques):
                for i, estado, dato in resultado:
                    anotar(i, estado, dato)

    turnos.sort()
    dt = time.perf_counter() - t0
    print(f"tiempo por partida: {dt:.1f}s total, "
          f"{1000 * dt / max(1, n_partidas):.1f} ms/partida "
          f"(jobs={max(1, args.jobs)}, media de pared)")
    print(f"partidas limpias : {ok}/{n_partidas}")
    if turnos:
        print(
            f"turnos           : min={turnos[0]} mediana={turnos[len(turnos)//2]} max={turnos[-1]}"
        )
    if trazabilidad is None:
        print("trazabilidad      : omitida en modo paralelo (solo informativa)")
    else:
        agregado = trazabilidad.resultado()
        presencia = agregado["presencia_por_mazo_y_criterio"]
        aplicaciones = agregado["aplicacion_por_mazo_y_criterio"]
        print(
            "trazabilidad      : "
            f"{agregado['partidas_unicas']} partidas, "
            f"{len(agregado['mazos'])} huellas de mazo, "
            f"{len(presencia)} pares mazo/criterio con presencia, "
            f"{len(aplicaciones)} pares mazo/criterio aplicador"
        )
        if not presencia:
            print(
                "                    sin aplicaciones interpretativas registradas; "
                "cobertura parcial"
            )
        else:
            for fila in presencia:
                print(
                    "                    "
                    f"mazo={fila['huella_mazo']} "
                    f"criterio={fila['criterio']}@{fila['version_documental']} "
                    f"partidas_presencia={fila['partidas_con_presencia']} "
                    f"participaciones={fila['participaciones_con_presencia']} "
                    f"victorias/derrotas_con_presencia="
                    f"{fila['victorias_con_presencia']}/"
                    f"{fila['derrotas_con_presencia']} "
                    f"ocurrencias_en_partidas={fila['ocurrencias_en_partidas']} "
                    f"referencias={fila['referencias']}"
                )
        for fila in aplicaciones:
            print(
                "                    aplicador="
                f"{fila['huella_mazo']} "
                f"criterio={fila['criterio']}@{fila['version_documental']} "
                f"partidas={fila['partidas_con_aplicaciones']} "
                f"victorias/derrotas_del_aplicador="
                f"{fila['victorias_del_aplicador']}/"
                f"{fila['derrotas_del_aplicador']} "
                f"ocurrencias={fila['ocurrencias_aplicadas']} "
                f"referencias={fila['referencias']}"
            )

    # --- determinismo: misma semilla -> misma partida ---
    fallos_det: list[str] = []

    # --- transiciones de fase: la secuencia de TimingPoints del DAR ---
    # Antes esto era vacio: solo buscaba "omitir_batalla" en el log y siempre
    # reportaba ['VIGILIA']. Ahora se instrumenta _resolver_no_decision y se
    # comprueba la secuencia real de fases recorridas.
    from myl.engine.timing import FASE_DE_TP, TP

    fases_por_partida: list[list[str]] = []
    for s in range(80 if con_fases else 0):
        g = Game(
            [
                construir_mazo(DB, seed=5000 + s, nombre="A"),
                construir_mazo(DB, seed=6000 + s, nombre="B", raza="sombra", racial=True),
            ],
            DB,
            seed=7000 + s,
        )
        visto: list[str] = []
        orig = g._resolver_no_decision

        def instrumentado(tp, _orig=orig, _v=visto):
            _v.append(tp.name)
            return _orig(tp)

        g._resolver_no_decision = instrumentado  # type: ignore[method-assign]
        while g.pendientes_mul or g.elecciones:
            g.aplicar(g.acciones_legales()[0])
        n = 0
        while not g.st.terminada and n < 3000:
            n += 1
            g.auto_avanzar()
            if g.st.terminada:
                break
            g.aplicar(g.acciones_legales()[0])
        fases_por_partida.append([FASE_DE_TP[TP[t]] for t in visto])

    if con_fases:
        todas = {f for sec in fases_por_partida for f in sec}
        print(f"fases recorridas  : {sorted(todas)}")
        if "BATALLA" not in todas:
            # Correcto hoy: sin poder jugar cartas nunca se declara un atacante,
            # asi que la Batalla Mitologica jamas se entra. Lo documentamos en vez
            # de fingir que se probo.
            print("                  (BATALLA no se recorre aun: _jugar_carta no existe)")
        # Cada turno (salvo el primero) debe recorrer AGRUPACION -> VIGILIA -> FASE_FINAL.
        # Ojo: el PRIMER turno salta AGRUPACION (DAR 4.3), asi que su secuencia es
        # VIGILIA -> FASE_FINAL y no debe juzgarse con el mismo patron.
        patron = ["AGRUPACION", "VIGILIA", "FASE_FINAL"]
        patron_ok = any(
            fases_por_partida[0][i : i + 3] == patron for i in range(len(fases_por_partida[0]) - 2)
        )
        if patron_ok:
            print("secuencia turno  : AGRUPACION -> VIGILIA -> FASE_FINAL (correcto)")
        else:
            fallos_det.append(
                f"nunca se recorre {patron} en la partida: {fases_por_partida[0][:8]}"
            )
        # y el primer turno NO debe pasar por AGRUPACION
        if fases_por_partida[0][:1] == ["AGRUPACION"]:
            fallos_det.append("el primer turno paso por AGRUPACION (deberia saltarla, DAR 4.3)")
        else:
            print("primer turno    : salta AGRUPACION (correcto, DAR 4.3)")


    # --- determinismo: misma semilla -> misma partida ---
    for s in range(80 if con_fases else 0):
        a = partida_completa(2000 + s, lambda g, acc, r: acc[0])
        b = partida_completa(2000 + s, lambda g, acc, r: acc[0])
        if a.st.ganador != b.st.ganador or a.st.turno != b.st.turno:
            fallos_det.append(
                f"seed {2000+s}: no determinista "
                f"(ganador/turno {a.st.ganador}/{a.st.turno} vs {b.st.ganador}/{b.st.turno})"
            )
        fa = [e.tipo for e in a.log.events]
        fb = [e.tipo for e in b.log.events]
        if fa != fb:
            fallos_det.append(f"seed {2000+s}: la traza de eventos difiere")
    if fallos_det:
        print()
        print("DETERMINISMO: FALLA")
        for f in fallos_det[:5]:
            print(f"  {f}")
        errores.update({f: 1 for f in fallos_det})
    else:
        if con_fases:
            print("determinismo     : 80/80 semillas reproducen partida identica")

    # --- el bot SIEMPRE elige una accion legal ---
    fuera: list[str] = []
    for s in range(400 if con_fases else 0):
        g = partida_completa(3000 + s, lambda g, acc, r: r.choice(acc))
        # ya se aplico todo; verificamos que ninguna accion aplicada estaba fuera
        for e in g.log.events:
            if e.tipo == "accion" and e.datos.get("acc", "").startswith("None"):
                fuera.append(f"seed {3000+s}: accion nula")
    if fuera:
        print(f"ACCIONES ILEGALES: {len(fuera)}")
        errores.update({fuera[0]: len(fuera)})
    else:
        if con_fases:
            print("acciones legales : 400/400 partidas, el bot siempre eligio de la lista")
    if errores:
        print()
        print("ERRORES:")
        for e, c in sorted(errores.items(), key=lambda kv: -kv[1]):
            print(f"  [{c:4}x] {e}")
        if fallos_semillas:
            print()
            print("SEMILLAS FALLIDAS (reproducir con "
                  "`python tests/test_regresion.py --desde N --partidas 1`):")
            for e, semillas in sorted(fallos_semillas.items()):
                muestra = ", ".join(str(s) for s in semillas[:20])
                print(f"  {muestra}  <- {e[:100]}")
        return 1
    print()
    print(f"OK: {n_partidas} partidas con invariantes respetados"
          + (" + fases extra" if con_fases else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
