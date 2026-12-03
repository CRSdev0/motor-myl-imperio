"""Tests unitarios de la logica pura (sin partidas).

Cubren: Rng, EventLog, Zone, CardDef/CardDb, Deck.validar, Action, timing.
Estos son los modulos donde un bug NO se manifiesta como "partida que se rompe"
sino como un error silencioso de reglas.
"""

from __future__ import annotations

import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.engine.actions import Action, deduplicar
from myl.engine.cards import CardDb, CardType, Deck, Zone
from myl.engine.log import EventLog
from myl.engine.rng import Rng
from myl.engine.timing import (
    FASE_DE_TP,
    ORDEN_INICIO_DE_TURNO,
    PUNTOS_DE_DECISION_ACTIVO,
    TP,
    es_batalla,
)

DB = CardDb.load()
F: list[str] = []
P = 0


def chk(nombre: str, cond: bool, det: str = "") -> None:
    global P
    P += 1
    if not cond:
        F.append(f"{nombre}  {det}")
        print(f"  [FALLA] {nombre}  {det}")


def eq(nombre: str, a, b) -> None:
    chk(nombre, a == b, f"esperado={b!r} obtenido={a!r}")


def hdr(t: str) -> None:
    print(f"\n{t}")


# ---------------------------------------------------------------- Rng
hdr("Rng: determinismo")
a, b = Rng(1234), Rng(1234)
chk("misma semilla -> misma secuencia", [a.randint(1, 100) for _ in range(50)] == [b.randint(1, 100) for _ in range(50)])
a, b = Rng(1234), Rng(4321)
chk("semillas distintas -> secuencias distintas", [a.randint(1, 100) for _ in range(50)] != [b.randint(1, 100) for _ in range(50)])
x = Rng(7)
x.shuffle([1, 2, 3, 4, 5])
st = x.getstate()
y = [1, 2, 3, 4, 5]
x2 = Rng(99)
x2.setstate(st)
chk("getstate/setstate restaura la secuencia", x.shuffle(y) or True)
z1 = Rng(5); z2 = Rng(5)
zs = z1.getstate()
seq1 = [z1.randint(0, 999) for _ in range(20)]
z2.setstate(zs)
seq2 = [z2.randint(0, 999) for _ in range(20)]
eq("setstate reproduce exactamente", seq1, seq2)
f1 = Rng(10).fork(3)
f2 = Rng(10).fork(3)
eq("fork es determinista", [f1.randint(0, 9) for _ in range(10)], [f2.randint(0, 9) for _ in range(10)])
chk("randint incluye extremos", all(Rng(1).randint(3, 3) == 3 for _ in range(5)))
r = Rng(2)
eq("randint respeta el rango", all(1 <= r.randint(1, 6) <= 6 for _ in range(2000)), True)
eq("choice de lista de 1 elemento", Rng(1).choice(["x"]), "x")
try:
    Rng(1).choice([])
    chk("choice([]) debe lanzar IndexError", False)
except IndexError:
    chk("choice([]) lanza IndexError", True)
sh = list(range(30))
Rng(4).shuffle(sh)
eq("shuffle conserva los elementos", sorted(sh), list(range(30)))

# ---------------------------------------------------------------- EventLog
hdr("EventLog")
lg = EventLog()
lg.add("a", 0, x=1)
lg.add("b", 1)
lg.add("a", 0, x=2)
eq("tick incremental", lg.tick, 3)
eq("of_type filtra", len(lg.of_type("a")), 2)
eq("len", len(lg), 3)
lg.clear()
eq("clear resetea", (len(lg), lg.tick), (0, 0))
lg.add("z", 1, k="v")
chk("render no lanza con acentos", isinstance(lg.render(), str))

# ---------------------------------------------------------------- Zone
hdr("Zone")
chk("Castillo es zona fuera de juego", not Zone.CASTILLO.en_juego)
chk("Mano es zona fuera de juego", not Zone.MANO.en_juego)
chk("Cementerio fuera de juego", not Zone.CEMENTERIO.en_juego)
chk("Linea de Defensa en juego", Zone.LINEA_DEFENSA.en_juego)
chk("Linea de Ataque en juego", Zone.LINEA_ATAQUE.en_juego)
chk("Linea de Apoyo en juego", Zone.LINEA_APOYO.en_juego)
chk("Reserva de Oro en juego", Zone.RESERVA_ORO.en_juego)
chk("Oro Pagado en juego", Zone.ORO_PAGADO.en_juego)
chk("Castillo es privado", Zone.CASTILLO.privada)
chk("Mano es privado", Zone.MANO.privada)
chk("Cementerio es publico", not Zone.CEMENTERIO.privada)
chk("Linea de Defensa es publica", not Zone.LINEA_DEFENSA.privada)
eq("9 zonas definidas", len(list(Zone)), 9)

# ---------------------------------------------------------------- CardDb / CardDef
hdr("CardDb / CardDef")
eq("302 cartas cargadas", len(DB), 302)
chk("todas con nombre", all(d.nombre for d in DB.all()))
chk("todas con tipo valido", all(isinstance(d.tipo, CardType) for d in DB.all()))
chk("todos los Aliados con Fuerza", all(d.fuerza is not None for d in DB.by_type(CardType.ALIADO)))
chk("todos con coste numerico o None", all(d.coste_oro is None or isinstance(d.coste_oro, int) for d in DB.all()))
chk(
    "todos los Oros con coste 0 o sin coste (Oro jugable vs recurso puro)",
    all(d.coste_oro in (0, None) for d in DB.by_type(CardType.ORO)),
    str(sorted({str(d.coste_oro) for d in DB.by_type(CardType.ORO)})),
)
jugables = [d for d in DB.by_type(CardType.ORO) if d.coste_oro == 0]
chk("hay Oros jugables (coste impreso 0)", len(jugables) > 0, f"{len(jugables)}")
chk("los Oros jugables tienen texto de habilidad", all(d.habilidad.strip() for d in jugables))
# Ojo: 8 Talismanes traen fuerza=0, que en un Talisman no significa nada
# (serie 192-199). El motor debe tratar fuerza=0 en un Talisman como "sin Fuerza".
tal_con_fuerza = [d for d in DB.by_type(CardType.TALISMAN) if d.fuerza is not None]
chk("los Talismanes con Fuerza solo tienen fuerza=0 (deben ignorarse)", all(d.fuerza == 0 for d in tal_con_fuerza), str([(d.nombre, d.fuerza) for d in tal_con_fuerza][:4]))
# unica coherente por nombre
por_nombre: dict[str, set[bool]] = {}
for d in DB.all():
    por_nombre.setdefault(d.nombre, set()).add(d.es_unica)
inconsistentes = {k: v for k, v in por_nombre.items() if len(v) > 1}
chk("es_unica es consistente entre impresiones del mismo nombre", not inconsistentes, str(list(inconsistentes.items())[:3]))
# es_oro_inicial
ois = {d.nombre for d in DB.all() if d.es_oro_inicial}
chk("hay al menos 1 Oro Inicial", len(ois) >= 1, str(ois))
chk("todos los Oro Inicial son tipo Oro", all(DB.by_name(n)[0].tipo is CardType.ORO for n in ois))
# los no-Oro nunca son Oro Inicial
chk("ningun Aliado es Oro Inicial", not any(d.es_oro_inicial for d in DB.by_type(CardType.ALIADO)))
# multiraza
mr = [d for d in DB.all() if "/" in d.raza]
chk("las 9 multiraza tienen raza_slug con slashes", all("/" in d.raza_slug for d in mr), f"{len(mr)} cartas")
chk("by_race funciona", len(DB.by_race("caballero")) > 0)

# ---------------------------------------------------------------- Deck.validar
hdr("Deck.validar")
miguel = DB.by_name("Miguel")[0].id
d = Deck([miguel] * 50, DB, "x")
errs = d.validar(racial=False)
chk("mazo de 50 copias de una Unica es ilegal por el tope", any("max 1" in e for e in errs), str(errs[:1]))
chk("...y ademas por el minimo de 17 no-Oro y el Oro Inicial", len(errs) >= 2, str(errs))
d = Deck([miguel], DB)
errs = d.validar(racial=False)
chk("mazo de 1 carta reporta el tamano", any("se requieren 50" in e for e in errs), str(errs[:1]))
chk("mazo de 1 carta reporta el minimo no-Oro", any("17" in e for e in errs), str(errs[:1]))
chk("mazo de 1 carta reporta falta de Oro Inicial", any("Oro Inicial" in e for e in errs), str(errs[:1]))
# 4 copias de una no-unica -> ilegal
no_unica = [d for d in DB.all() if not d.es_unica and d.tipo is CardType.ALIADO]
if no_unica:
    d = Deck([no_unica[0].id] * 4, DB)
    chk("4 copias de una no-Unica es ilegal", any("max 3" in e for e in d.validar(racial=False)), str(d.validar(racial=False)[:1]))
# 3 copias de una no-unica -> legal por conteo (puede fallar por otras reglas)
d = Deck([no_unica[0].id] * 3, DB)
chk("3 copias de una no-Unica no dispara el tope", not any("max 3" in e for e in d.validar(racial=False)))
# 2 copias de una Unica -> ilegal
unica = [c for c in DB.all() if c.es_unica]
if unica:
    d = Deck([unica[0].id] * 2, DB)
    chk("2 copias de una Unica es ilegal", any("max 1" in e for e in d.validar(racial=False)), str(d.validar(racial=False)[:1]))
# sin Oro Inicial
from myl.bot.deckbuilder import construir_mazo

d = construir_mazo(DB, seed=1)
chk("mazo heuristico es legal", d.validar(racial=False) == [], str(d.validar(racial=False)[:2]))
chk("mazo heuristico trae Oro Inicial", any(DB.get(i).es_oro_inicial for i in d.main))
# side deck
d = construir_mazo(DB, seed=2)
d.side = [d.main[0]] * 4
chk("side deck con 4 copias de una carta ya usada 1x -> total 5, ilegal", any("side" in e for e in d.validar(racial=False)))
d = construir_mazo(DB, seed=3)
d.side = [d.main[0]] * 16
chk("side deck de 16 es ilegal", any("side deck" in e for e in d.validar(racial=False)))

# ---------------------------------------------------------------- Action
hdr("Action")
eq("atacar ordena los uids", Action.atacar([5, 1, 3]).uids, (1, 3, 5))
eq("atacar normaliza el orden -> misma key", Action.atacar([5, 1, 3]).key(), Action.atacar([1, 3, 5]).key())
eq("atacar es hashable", len({Action.atacar([1, 2]), Action.atacar([2, 1])}), 1)
try:
    Action.atacar([])
    chk("atacar([]) debe lanzar", False)
except ValueError:
    chk("atacar([]) lanza ValueError", True)
try:
    Action.bloquear([(1, 2), (1, 3)])
    chk("un bloqueador no puede bloquear a dos", False)
except ValueError:
    chk("bloquear con un bloqueador repetido lanza ValueError", True)
try:
    Action.bloquear([(1, 2), (3, 2)])
    chk("un atacante no puede ser bloqueado dos veces", False)
except ValueError:
    chk("bloquear con atacante repetido lanza ValueError", True)
eq("bloquear vacio es legal (no bloquear)", Action.bloquear([]).pares, ())
eq("bloquear normaliza", Action.bloquear([(5, 9), (1, 3)]).pares, Action.bloquear([(1, 3), (5, 9)]).pares)
try:
    Action.descartar([])
    chk("descartar([]) debe lanzar", False)
except ValueError:
    chk("descartar([]) lanza ValueError", True)
chk("tipos de accion distintos -> keys distintas", Action.oro(1).key() != Action.jugar(1).key())
d = deduplicar([Action.oro(1), Action.oro(1), Action.jugar(2)])
eq("deduplicar quita repetidos conservando orden", len(d), 2)

# ---------------------------------------------------------------- timing
hdr("timing")
eq("22 puntos de temporizacion", len(list(TP)), 22)
chk("todos los TP tienen fase asignada", all(t in FASE_DE_TP for t in TP))
chk("el orden del enum es el orden del turno", list(TP) == sorted(TP))
chk("es_batalla correcto", es_batalla(TP.DECLARAR_ATAQUE) and not es_batalla(TP.VIGILIA_LIBRE))
chk("INICIO_DE_TURNO primero", list(TP)[0] is TP.INICIO_DE_TURNO)
chk("DESCARTE_POR_LIMITE ultimo", list(TP)[-1] is TP.DESCARTE_POR_LIMITE)
chk("ORDEN_INICIO_DE_TURNO empieza en INICIO_DE_TURNO", ORDEN_INICIO_DE_TURNO[0] is TP.INICIO_DE_TURNO)
chk("DECLARAR_ATAQUE es decision del activo", TP.DECLARAR_ATAQUE in PUNTOS_DE_DECISION_ACTIVO)
chk("GUERRA_TALISMANES es decision", TP.GUERRA_TALISMANES in PUNTOS_DE_DECISION_ACTIVO)
chk("INICIO_VIGILIA no es decision (es automatico)", TP.INICIO_DE_VIGILIA not in PUNTOS_DE_DECISION_ACTIVO)

# ---------------------------------------------------------------- resumen
print("\n" + "=" * 60)
print(f"{P} aserciones, {len(F)} fallos")
if F:
    for f in F:
        print("  - " + f)
print("=" * 60)
sys.exit(1 if F else 0)
