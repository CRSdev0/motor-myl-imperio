"""Partidas con CADA carta forzada en el mazo.

Fuente de verdad de las "partidas forzadas": no depende de ningun script
externo. Para cada definicion del catalogo construye un mazo legal con copias
de esa carta (respetando Unica y el tope de 3 por nombre) y juega una partida
completa con un bot que PRIORIZA las acciones de esa carta.

Formato de semilla: ``7 + indice(3 cifras, 0-based en CardDb.all()) +
variante(2 cifras)``. Por ejemplo, ``721902`` = indice 219 (#220 Grimorio),
variante 02.

    python tools/partidas_forzadas.py --semillas 6
    python tools/partidas_forzadas.py --seed 721902 --seed 714205
    python tools/partidas_forzadas.py --cartas 220,143 --semillas 6
    python tools/partidas_forzadas.py --semillas 6 --bot aleatorio  # sin priorizar

Comprueba: ninguna excepcion, ninguna accion ofrecida y luego rechazada
(``jugada_no_realizada`` / ``habilidad_no_activada``), 50 cartas por dueno y
sin elecciones colgadas. Sale 1 si hay algun fallo.
"""
from __future__ import annotations

import argparse
import os
import random
import sys
import traceback

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "tests"))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import CardDb, Game, Zone  # noqa: E402
from myl.engine.cards import Deck  # noqa: E402

DB = CardDb.load()
TODAS = list(DB.all())
ZONAS = list(Zone)
RAZAS = [None, "caballero", "sombra", "heroe", "guerrero", "sacerdote",
         "eterno", "bestia", "dragon", "faerie"]


def semilla(indice: int, variante: int) -> int:
    """Semilla reproducible de la carta ``indice`` (0-based) y variante."""
    if not 0 <= indice < len(TODAS):
        raise ValueError(f"indice de carta fuera de rango: {indice}")
    if not 0 <= variante < 100:
        raise ValueError(f"variante fuera de rango: {variante}")
    return int(f"7{indice:03d}{variante:02d}")


def decodificar(seed: int) -> tuple[int, int]:
    """``(indice, variante)`` de una semilla con el formato de este modulo.

    Admite dos bases: ``7xxxxx`` (7 + indice + variante, la propia) y
    ``9xxxxx`` (900000 + indice*100 + variante, la de la verificacion externa
    de la auditoria) para poder reproducir sus semillas sin otro arnes.
    """
    if 900000 <= seed < 1000000:
        indice = (seed - 900000) // 100
        variante = (seed - 900000) % 100
    elif 700000 <= seed < 800000:
        indice = (seed // 100) % 1000
        variante = seed % 100
    else:
        raise ValueError(
            f"semilla {seed}: se esperaba 7xxxxx o 9xxxxx")
    if indice >= len(TODAS):
        raise ValueError(f"semilla {seed}: indice {indice} fuera de rango")
    return indice, variante


def _resolver_elecciones(g: Game, limite: int = 50) -> None:
    n = 0
    while g.elecciones and n < limite:
        acc = g.acciones_legales()
        if not acc:
            break
        g.aplicar(acc[0])
        n += 1


def _mazo(def_id: int | None, deck_seed: int, i: int) -> Deck:
    """Mazo legal con el objetivo inyectado (jugador 0) o normal (jugador 1)."""
    # Mazo NO racial en ambos jugadores: el objetivo es forzar la carta, no
    # probar Imperio Racial. Un mazo racial con el pool completo puede ser
    # ilegal por multiraza y convertiria el arnes en un falso positivo.
    raza, racial = None, False
    base = construir_mazo(DB, seed=deck_seed + i, nombre=f"p{i}", raza=raza,
                          racial=racial)
    if def_id is None:
        return base
    d = DB.get(def_id)
    main = list(base.main)
    tope = 1 if d.es_unica else 3
    existentes = sum(1 for x in main if DB.get(x).nombre == d.nombre)
    nuevas = max(0, tope - existentes)
    cand = [
        k for k, x in enumerate(main)
        if DB.get(x).tipo is d.tipo and DB.get(x).nombre != d.nombre
        and not (d.tipo.value == "Oro" and DB.get(x).es_oro_inicial)
    ]
    for k in cand[:nuevas]:
        main[k] = def_id
    return Deck(main, DB, nombre=f"p{i}")


def jugar(seed: int, bot: str = "objetivo", *, mazo_seed: str = "seed7",
          inicio: str = "mazo", ambos: bool = False) -> tuple[str, str]:
    """Devuelve ('ok', '') o ('EXC'/'ERR', descripcion)."""
    indice, _variante = decodificar(seed)
    objetivo_id = TODAS[indice].id
    deck_seed = seed if mazo_seed == "seed" else seed * 7
    try:
        decks = [_mazo(objetivo_id, deck_seed, 0),
                 _mazo(objetivo_id if ambos else None, deck_seed, 1)]
        for dk in decks:
            errores = dk.validar(racial=False)
            if errores:
                return "ERR", f"mazo ilegal: {'; '.join(errores)[:160]}"
        g = Game(decks, DB, seed=seed, nombres=("A", "B"),
                 partida_id=f"forzada-{seed}")
        rng = random.Random(seed)
        guarda = 0
        while g.pendientes_mul:
            guarda += 1
            # Hasta 8 cambios normales, 1 gratis y 1 conservar por jugador.
            if guarda > 20:
                return "ERR", "loop en el mulligan"
            acc = g.acciones_legales()
            g.aplicar(acc[-1] if len(acc) > 1 and rng.random() < 0.5 else acc[0])
        if inicio != "mazo":
            p0 = g.st.jugadores[0]
            copia = next((c for c in p0.todas() if c.def_id == objetivo_id),
                         None)
            if copia is not None:
                destino = (Zone.MANO if inicio == "mano"
                           else Zone.RESERVA_ORO)
                g.state.mover(copia, destino, razon="fixture_forzada")
        rng_bot = random.Random(seed * 31 + 7)
        while not g.st.terminada:
            # Sin topes artificiales de pasos ni turnos.
            _resolver_elecciones(g)
            g.auto_avanzar()
            if g.st.terminada:
                break
            acciones = g.acciones_legales()
            objetivo = []
            for a in acciones:
                inst = next((p.find(a.uid) for p in g.st.jugadores
                             if p.find(a.uid) is not None), None)
                if inst is not None and inst.def_id == objetivo_id:
                    objetivo.append(a)
            if bot == "objetivo" and objetivo:
                a = objetivo[0]
            elif bot == "aleatorio":
                a = rng_bot.choice(acciones)
            else:
                ataques = [x for x in acciones
                           if x.tipo.name == "DECLARAR_ATAQUE" and x.uids]
                a = (ataques[0] if ataques
                     else (acciones[0] if seed % 3 else rng_bot.choice(acciones)))
            n0 = len(g.state.log.events)
            g.aplicar(a)
            _resolver_elecciones(g)
            nuevos = g.state.log.events[n0:]
            rechazo = next((e for e in nuevos
                            if e.tipo in ("habilidad_no_activada",
                                          "jugada_no_realizada")), None)
            if rechazo is not None:
                return "ERR", ("accion ofrecida y rechazada: "
                               f"{a.key()} motivo={rechazo.datos.get('motivo')}")
        for p in g.st.jugadores:
            total = sum(1 for q in g.st.jugadores for z in ZONAS
                        for c in q.zona(z) if c.owner == p.indice)
            if total != 50:
                return "ERR", f"INVARIANTE P{p.indice}: {total} cartas"
        # Una eleccion abierta cuando la partida YA termino es un efecto
        # interrumpido por el fin (el motor no admite acciones con ganador);
        # no es una accion ofrecida y rechazada. Solo se denuncia si la
        # partida sigue viva.
        if g.elecciones and not g.st.terminada:
            return "ERR", f"quedan {len(g.elecciones)} elecciones abiertas"
        return "ok", ""
    except Exception as exc:  # noqa: BLE001
        if os.environ.get("FORZADAS_RAISE") == "1":
            raise
        return "EXC", f"{type(exc).__name__}: {exc}\n" + traceback.format_exc()[-900:]


def _semillas_de(args) -> list[int]:
    if args.seed:
        return list(args.seed)
    if args.cartas:
        indices = []
        for trozo in args.cartas.split(","):
            num = int(trozo.strip())
            idx = next(k for k, d in enumerate(TODAS)
                       if int(d.numero) == num)
            indices.append(idx)
    else:
        # `--desde`/`--hasta` son posiciones 1-based entre TODAS: con los
        # valores por defecto (1 y len(TODAS)) se cubren las 302 cartas. Antes
        # el rango perdia la primera carta (301 de 302).
        indices = list(range(args.desde - 1,
                             min(args.hasta, len(TODAS))))
    variantes = range(args.variante_inicial,
                       args.variante_inicial + args.semillas)
    return [semilla(idx, v) for idx in indices for v in variantes]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--semillas", type=int, default=6,
                    help="variantes por carta")
    ap.add_argument("--variante-inicial", type=int, default=0,
                    help="primera variante (para una segunda tanda de semillas)")
    ap.add_argument("--seed", type=int, action="append", default=None,
                    help="semilla concreta (repetible)")
    ap.add_argument("--cartas", default=None,
                    help="numeros de carta separados por comas")
    ap.add_argument("--desde", type=int, default=1)
    ap.add_argument("--hasta", type=int, default=len(TODAS))
    ap.add_argument("--bot", choices=("objetivo", "aleatorio", "primera"),
                    default="objetivo")
    ap.add_argument("--mazo-seed", choices=("seed7", "seed"), default="seed7")
    ap.add_argument("--inicio", choices=("mazo", "mano", "reserva"),
                    default="mazo")
    ap.add_argument("--ambos", action="store_true",
                    help="inyecta la carta en los dos mazos")
    a = ap.parse_args()
    semillas = _semillas_de(a)
    fallos = []
    for seed in semillas:
        estado, dato = jugar(seed, bot=a.bot, mazo_seed=a.mazo_seed,
                             inicio=a.inicio, ambos=a.ambos)
        indice, variante = decodificar(seed)
        d = TODAS[indice]
        if estado == "ok":
            continue
        fallos.append((seed, d.numero, d.nombre, estado, dato))
        print(f"[FALLO] seed {seed} #{d.numero} {d.nombre} "
              f"(variante {variante}) -> {estado}: {dato[:400]}")
    print(f"\n{len(semillas)} partidas forzadas; {len(fallos)} fallo(s)")
    for seed, num, nom, estado, _dato in fallos:
        print(f"  seed {seed} #{num} {nom}: {estado}")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
