"""Barajar cartas del Destierro conserva identidad, dueño y selección."""

from __future__ import annotations

import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.efectos import aplicar_programa, barajar  # noqa: E402

DB = CardDb.load()
TOTAL = 0
FALLOS: list[str] = []


def chk(desc: str, cond: bool, extra: str = "") -> None:
    global TOTAL
    TOTAL += 1
    if not cond:
        FALLOS.append(f"{desc} [{extra}]")
        print(f"  [FALLA] {desc} {extra}")


def carta_numero(numero: str):
    return next(c for c in DB.all()
                if c.numero.lstrip("0") == numero.lstrip("0"))


def nueva(seed: int = 593) -> Game:
    g = Game([construir_mazo(DB, seed=seed, nombre="A"),
              construir_mazo(DB, seed=seed + 1, nombre="B")],
             DB, seed=seed * 13, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def poner_destierro(g: Game, jugador: int, numero: str) -> CardInst:
    d = carta_numero(numero)
    c = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=jugador,
                 controller=None, zona=Zone.DESTIERRO,
                 texto_flags=d.texto_flags)
    g.st.jugadores[jugador].destierro.append(c)
    return c


print("\n# Barajar desde Destierro")

# Los textos actuales fijan el alcance: #269 y #297 hablan de "tu Destierro".
# No se conecta aquí ninguna de sus otras habilidades ni se asume que sus cartas
# completas estén disponibles en el motor.
jinete = carta_numero("269")
cambiar = carta_numero("297")
chk("#269 pide barajarse desde tu Destierro con otro Jinete",
    "si está en tu Destierro" in jinete.habilidad
    and "Barajarlo con hasta a otro Jinete de ahí" in jinete.habilidad,
    jinete.habilidad)
chk("#297 pide Barajar hasta dos Aliados de tu Destierro",
    "Barajas hasta dos Aliados de tu Destierro en tu Castillo"
    in cambiar.habilidad, cambiar.habilidad)

# Cantidad 0 es inerte incluso con candidatas válidas presentes.
g = nueva()
p0 = g.st.jugadores[0]
aliado = poner_destierro(g, 0, "269")
antes = [c.uid for c in p0.castillo]
g.st.log.clear()
r = barajar(g, 0, n=0, objetivo="destierro", filtro=F.tipo("Aliado"))
chk("n=0 no mueve cartas ni abre elección", r == [] and not g.elecciones
    and aliado.zona is Zone.DESTIERRO,
    f"r={r}, elecciones={len(g.elecciones)}, zona={aliado.zona.value}")
chk("n=0 no baraja el Castillo", [c.uid for c in p0.castillo] == antes
    and not [e for e in g.st.log.events if e.tipo == "barajar_castillo"],
    "se movió o mezcló una carta")

# Una sola candidata que cumple el filtro se mueve sin una elección inútil. La
# identidad se conserva en el registro público porque el Destierro ya es público.
g = nueva(599)
p1 = g.st.jugadores[1]
un_aliado = poner_destierro(g, 1, "269")
no_aliado = poner_destierro(g, 1, "297")
g.st.log.clear()
r = barajar(g, 1, n=2, objetivo="destierro", filtro=F.tipo("Aliado"))
mezclas = [e for e in g.st.log.events if e.tipo == "barajar_castillo"
           and e.datos.get("razon") == "barajada"]
mov = [e for e in g.st.log.events if e.tipo == "mover"
       and e.datos.get("razon") == "barajada" and e.datos.get("carta") == un_aliado.uid]
chk("una candidata filtrada pasa al Castillo de su dueño sin elegir",
    r == [un_aliado.uid] and not g.elecciones
    and un_aliado in p1.castillo and no_aliado in p1.destierro,
    f"r={r}, Aliado={un_aliado.zona.value}, no Aliado={no_aliado.zona.value}")
chk("el Castillo del dueño se baraja exactamente una vez",
    len(mezclas) == 1 and mezclas[0].jugador == 1,
    str([(e.jugador, e.datos) for e in mezclas]))
chk("el movimiento registra públicamente la identidad antes de ocultarla",
    len(mov) == 1 and mov[0].datos.get("de") == Zone.DESTIERRO.value
    and mov[0].datos.get("a") == Zone.CASTILLO.value
    and mov[0].datos.get("nombre") == jinete.nombre
    and mov[0].datos.get("identidad_publica") is True
    and not mov[0].datos.get("carta_oculta"),
    str([e.datos for e in mov]))
chk("no se emite un Mostrar redundante desde una zona ya pública",
    not [e for e in g.st.log.events if e.tipo == "mostrar_carta"],
    str([e.datos for e in g.st.log.events if e.tipo == "mostrar_carta"]))

# Si el conjunto filtrado supera el máximo, el jugador elige exactamente el
# número solicitado. No se ofrecen las cartas de tipo incorrecto.
g = nueva(607)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
candidatas = [poner_destierro(g, 0, "269") for _ in range(3)]
fuera_filtro = poner_destierro(g, 0, "297")
antes = [c.uid for c in p0.castillo]
g.st.log.clear()
r = barajar(g, 0, n=2, objetivo="destierro", filtro=F.tipo("Aliado"))
pend = g.elecciones[0] if g.elecciones else None
chk("más candidatas que el máximo abre elección de cartas",
    pend is not None and pend.minimo == 2 and pend.maximo == 2
    and set(pend.candidatos) == {c.uid for c in candidatas},
    str(pend))
chk("abrir elección no mueve ni mezcla nada todavía",
    r == [] and all(c.zona is Zone.DESTIERRO for c in candidatas)
    and [c.uid for c in p0.castillo] == antes
    and not [e for e in g.st.log.events if e.tipo == "barajar_castillo"],
    "la elección tuvo efectos antes de confirmarse")
elegidas = [candidatas[0], candidatas[1]]
g.aplicar(Action.elegir_cartas([c.uid for c in elegidas]))
chk("la elección mueve las dos cartas seleccionadas, y solo ellas",
    all(c in p0.castillo for c in elegidas)
    and candidatas[2] in p0.destierro and fuera_filtro in p0.destierro,
    f"elegidas={[c.zona.value for c in elegidas]}, resto="
    f"{candidatas[2].zona.value}/{fuera_filtro.zona.value}")
mezclas = [e for e in g.st.log.events if e.tipo == "barajar_castillo"
           and e.datos.get("razon") == "barajada"]
chk("dos cartas del mismo dueño mezclan ese Castillo una sola vez",
    len(mezclas) == 1 and mezclas[0].jugador == 0,
    str([(e.jugador, e.datos) for e in mezclas]))
movs = [e for e in g.st.log.events if e.tipo == "mover"
        and e.datos.get("razon") == "barajada"]
chk("ambos movimientos conservan identidad pública y origen Destierro",
    {e.datos.get("carta") for e in movs} == {c.uid for c in elegidas}
    and all(e.datos.get("de") == Zone.DESTIERRO.value
            and e.datos.get("a") == Zone.CASTILLO.value
            and e.datos.get("identidad_publica") is True for e in movs),
    str([e.datos for e in movs]))

# El texto de #297 dice «hasta dos», por lo que usa el constructor opcional
# `hasta` alrededor del verbo. La habilidad del Talismán no se conecta aquí.
programa_hasta = [{
    "op": "hasta", "n": 2, "v": "barajar",
    "params": {"objetivo": "destierro", "filtro": F.tipo("Aliado")},
}]
g = nueva(619)
p0 = g.st.jugadores[0]
hasta_candidatas = [poner_destierro(g, 0, "269") for _ in range(3)]
poner_destierro(g, 0, "297")
g.st.log.clear()
aplicar_programa(g, programa_hasta, 0)
chk("hasta dos permite elegir cero antes de tocar el Destierro",
    g.elecciones and g.elecciones[0].opciones == ("0", "1", "2"),
    str(g.elecciones[0]) if g.elecciones else "sin elección")
g.aplicar(Action.elegir_opcion("0"))
chk("elegir cero mantiene todo y no baraja",
    not g.elecciones and all(c.zona is Zone.DESTIERRO for c in hasta_candidatas)
    and not [e for e in g.st.log.events if e.tipo == "barajar_castillo"],
    f"pendientes={len(g.elecciones)}, zonas="
    f"{[c.zona.value for c in hasta_candidatas]}")

g = nueva(631)
p0 = g.st.jugadores[0]
hasta_candidatas = [poner_destierro(g, 0, "269") for _ in range(3)]
poner_destierro(g, 0, "297")
g.st.log.clear()
aplicar_programa(g, programa_hasta, 0)
g.aplicar(Action.elegir_opcion("1"))
pend = g.elecciones[0] if g.elecciones else None
chk("elegir uno ofrece candidatas Aliado y deja elegir cuál",
    pend is not None and pend.minimo == 1 and pend.maximo == 1
    and set(pend.candidatos) == {c.uid for c in hasta_candidatas},
    str(pend))
g.aplicar(Action.elegir_cartas([hasta_candidatas[1].uid]))
mezclas = [e for e in g.st.log.events if e.tipo == "barajar_castillo"
           and e.datos.get("razon") == "barajada"]
chk("hasta uno mueve solo la elegida y mezcla una vez",
    not g.elecciones and hasta_candidatas[1] in p0.castillo
    and sum(c.zona is Zone.DESTIERRO for c in hasta_candidatas) == 2
    and len(mezclas) == 1,
    f"pendientes={len(g.elecciones)}, Castillos mezclados={len(mezclas)}")

print(f"\n{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print(f"  - {f}")
    raise SystemExit(1)
print("OK: filtro, elección, propietario, identidad pública y barajado por Castillo")
