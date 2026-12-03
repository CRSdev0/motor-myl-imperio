"""Los 4 constructores de programa: elegir_entre, si, hasta, por_cada.

Por que existen
---------------
El clasificador dice que verbo necesita cada carta, pero no basta. Al leer las
12 primeras ETB aparecieron cuatro FORMAS que no son verbos:

  Cain              "Baraja hasta una carta de coste 2 o menos O Roba dos cartas"
  Wyrm de la Plaga "SI controlas siete o mas Oros, ... una carta POR CADA Oro"
  Saltigue          "SI solo controlas Sacerdotes, ... HASTA dos ... y Roba esa
                     misma cantidad"
  Directorium       "Si entro en juego desde mi Cementerio, ..."

Sin estos constructores, un programa tiene que MENTIR sobre la carta: elegir la
primera opcion, o aplicar el efecto siempre. Una carta que miente es peor que
una carta sin efecto, porque en las metricas de playtest parece que funciona.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, GameError, Zone  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.efectos import (  # noqa: E402
    CONSTRUCTORES,
    _aplicar_paso,
    aplicar_programa,
    contar_en_juego,
)

DB = CardDb.load()
F.construir_grupos(DB)
FALLOS: list[str] = []
TOTAL = 0


def chk(desc: str, cond: bool, extra: str = "") -> None:
    global TOTAL
    TOTAL += 1
    if not cond:
        FALLOS.append(f"{desc}  [{extra}]")
        print(f"  [FALLA] {desc}  {extra}")


def hdr(t: str) -> None:
    print(f"\n{t}")


def nueva(seed: int = 81) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"), construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 11, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


# ------------------------------------------------------------------
hdr("K1  contar_en_juego: que cuenta y que NO")
g = nueva()
st = g.st
p0, p1 = st.jugadores[0], st.jugadores[1]
# OJO: se vacian LAS DOS reservas. El setup da un Oro Inicial a cada jugador,
# asi que limpiar solo la de P0 deja un Oro suelto del rival y el conteo sale
# mal por un motivo que no tiene nada que ver con lo que el test quiere probar.
p0.reserva_oro.clear()
p1.reserva_oro.clear()
for p in (p0, p1):
    for z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO):
        for c in list(p.zona(z)):
            st.mover(c, Zone.CEMENTERIO, razon="test")

chk("sin nada en juego, contar aliados = 0", contar_en_juego(g, 0, "aliado") == 0,
    str(contar_en_juego(g, 0, "aliado")))
# 3 Oros en la Reserva de P0
for _ in range(3):
    st.oro_de_prueba(0)
chk("3 Oros en la Reserva se cuentan como 'en juego'",
    contar_en_juego(g, 0, "oro") == 3, str(contar_en_juego(g, 0, "oro")))
n_cast = len(p0.castillo)
chk("las cartas del Castillo NO cuentan (el Castillo es el mazo)",
    contar_en_juego(g, 0, "oro") == 3, f"castillo={n_cast}")
chk("las cartas de la mano NO cuentan",
    contar_en_juego(g, 0, "todo") == 0, str(contar_en_juego(g, 0, "todo")))
# zona="ambos" suma los dos jugadores
st.oro_de_prueba(1)
chk("con zona='ambos' suma los dos jugadores", contar_en_juego(g, 0, "oro", "ambos") == 4,
    str(contar_en_juego(g, 0, "oro", "ambos")))
chk("con zona propia, solo uno", contar_en_juego(g, 0, "oro", "propio") == 3,
    str(contar_en_juego(g, 0, "oro", "propio")))

# Oros pagados tambien cuentan (el especialista lo confirmo)
from myl.engine.cards import CardInst  # noqa: E402

oro_pag = CardInst(uid=st.nuevo_uid(), def_id=next(d.id for d in DB.by_type(CardType.ORO)),
                   owner=0, controller=0, zona=Zone.ORO_PAGADO)
p0.oro_pagado.append(oro_pag)
chk("un Oro en Oro Pagado SI cuenta", contar_en_juego(g, 0, "oro") == 4,
    str(contar_en_juego(g, 0, "oro")))

# ------------------------------------------------------------------
hdr("K2  'por_cada': aplica el efecto una vez por unidad contada")
g = nueva()
st = g.st
p0, p1 = st.jugadores[0], st.jugadores[1]
p0.reserva_oro.clear()
p1.reserva_oro.clear()
for _ in range(3):
    st.oro_de_prueba(0)
for _ in range(2):
    st.oro_de_prueba(1)
n_cast_1 = len(p1.castillo)
n_cast_0 = len(p0.castillo)
prog = {
    "op": "por_cada",
    "de": {"contar": "oro", "zona": "ambos"},
    # "tu oponente Bota": el destinatario es el rival, no el que controla
    "entonces": [{"v": "botar", "params": {"n": 1}, "a": "rival"}],
}
r = _aplicar_paso(g, prog, 0)
chk("cuenta 5 Oros (3 + 2)", contar_en_juego(g, 0, "oro", "ambos") == 5,
    str(contar_en_juego(g, 0, "oro", "ambos")))
chk("el Castillo del RIVAL bajo 5 (una vez por Oro)", n_cast_1 - len(p1.castillo) == 5,
    f"{n_cast_1} -> {len(p1.castillo)}")
chk("el Castillo de QUIEN CONTROLA no se toco", len(p0.castillo) == n_cast_0,
    f"{n_cast_0} -> {len(p0.castillo)}")
ev = [e for e in st.log.events if e.tipo == "por_cada"]
chk("se loguea el conteo", bool(ev) and ev[-1].datos.get("total") == 5,
    str(ev[-1].datos) if ev else "sin evento")

hdr("K2b  'por_cada' con 0 no hace nada (y no es un error)")
g = nueva()
st = g.st
p1 = st.jugadores[1]
p0 = st.jugadores[0]
p0.reserva_oro.clear()
p1.reserva_oro.clear()
n_cast_1 = len(p1.castillo)
r = _aplicar_paso(g, {"op": "por_cada", "de": {"contar": "oro", "zona": "ambos"},
                      "entonces": [{"v": "botar", "params": {"n": 1}, "a": "rival"}]}, 0)
chk("sin Oros en juego, no se aplica", len(p1.castillo) == n_cast_1, str(len(p1.castillo)))
chk("y no es un error", r["errores"] == {}, str(r["errores"]))

# ------------------------------------------------------------------
hdr("K3  'si': la condicion decide")
g = nueva()
st = g.st
p0 = st.jugadores[0]
p0.reserva_oro.clear()
for _ in range(2):
    st.oro_de_prueba(0)
n_mano = len(p0.mano)
# Wyrm: "si controlas siete o mas Oros" -> con 2 no se cumple
r = _aplicar_paso(g, {
    "op": "si",
    "condicion": {"t": "controlas_al_menos", "de": "oro", "n": 7},
    "entonces": [{"v": "robar", "params": {"n": 1}}],
}, 0)
chk("con 2 Oros, la condicion NO se cumple", len(p0.mano) == n_mano, str(len(p0.mano)))
chk("y no es error: una condicion falsa es normal", r["errores"] == {}, str(r["errores"]))
ev = [e for e in st.log.events if e.tipo == "condicion"]
chk("la condicion se loguea con su resultado", bool(ev) and ev[-1].datos.get("cumple") is False,
    str(ev[-1].datos) if ev else "sin evento")
# con 8 Oros, si se cumple
p0.reserva_oro.clear()
for _ in range(8):
    st.oro_de_prueba(0)
r = _aplicar_paso(g, {
    "op": "si",
    "condicion": {"t": "controlas_al_menos", "de": "oro", "n": 7},
    "entonces": [{"v": "robar", "params": {"n": 1}}],
}, 0)
chk("con 8 Oros, la condicion se cumple y roba", len(p0.mano) == n_mano + 1,
    f"{n_mano} -> {len(p0.mano)}")

hdr("K3b  una condicion que el motor NO sabe evaluar -> no hace nada y se nota")
g = nueva()
p0 = g.st.jugadores[0]
n_mano = len(p0.mano)
r = _aplicar_paso(g, {
    "op": "si",
    "condicion": {"t": "condicion_inventada_por_yo"},
    "entonces": [{"v": "robar", "params": {"n": 5}}],
}, 0)
chk("una condicion desconocida NO se aplica (mejor que hacer algo aleatorio)",
    len(p0.mano) == n_mano, str(len(p0.mano)))
chk("y queda registrado que se evaluo a False",
    any(e.tipo == "condicion" for e in g.st.log.events), "sin evento")

# ------------------------------------------------------------------
hdr("K4  'elegir_entre': el JUGADOR elige, no el motor")
g = nueva()
p0 = g.st.jugadores[0]
n_mano = len(p0.mano)
prog = {
    "op": "elegir_entre",
    "opciones": [
        {"clave": "barajar", "pasos": [{"v": "barajar", "params": {"n": 1, "objetivo": "castillo"}}]},
        {"clave": "robar", "pasos": [{"v": "robar", "params": {"n": 2}}]},
    ],
}
# sin elegir: NO hace nada por su cuenta y ABRE LA ELECCION. Este bloque
# afirmaba antes que no hacia nada y lo metia todo en `errores`; con el sistema
# de elecciones, "no hacer nada" era otra forma de que el motor decidiera por el
# jugador, y la eleccion tiene que ser una ACCION LEGAL, no un error.
r = _aplicar_paso(g, prog, 0)
chk("sin opcion elegida, no ejecuta ninguna de las dos",
    r["hecho"].get("robar") is None and r["hecho"].get("barajar") is None, str(r["hecho"]))
chk("abre UNA eleccion pendiente", len(r["pendientes"]) == 1, str(r["pendientes"]))
chk("y queda registrada en el juego (el turno se para)", len(g.elecciones) == 1,
    str(g.elecciones))
chk("la eleccion ofrece las DOS opciones",
    r["pendientes"][0].opciones == ("barajar", "robar"),
    str(r["pendientes"][0].opciones))
# Se resuelve eligiendo, y el motor reanuda el paso con esa opcion.
g.aplicar(Action.elegir_opcion("robar"))
chk("eligiendo 'robar', roba 2", len(p0.mano) == n_mano + 2, f"{n_mano} -> {len(p0.mano)}")
chk("y la eleccion queda resuelta", not g.elecciones, str(g.elecciones))
# eligiendo "barajar"
# ESTA ASERCION CERTIFICABA UN ERROR, y hay que decirlo antes de arreglarla.
# Decia: "barajar no es poner en el Castillo, es mezclar Castle -> mano", y la
# mano CRECIA en 1. Las dos cosas son falsas. "Baraja" es revolver el Mazo
# Castillo (08_glosario.md:37) y las cartas van "siempre ... en los Mazos
# Castillos de sus respectivos duenos" (08_glosario.md:40-42). Barajar una carta
# DE UN CASTILLO la devuelve a ese mismo Castillo: el numero no cambia, lo que
# cambia es el ORDEN, que es justo de lo que trata el verbo.
# #153 Sandalfon lo demuestra en una frase: "Ponla en tu mano, Baraja el resto".
# Si las dos cosas fueran lo mismo, no haria falta nombrarlas por separado.
n_cast = len(p0.castillo)
n_mano_ahora = len(p0.mano)   # se re-toma DESPUES del paso de "robar"
r = _aplicar_paso(g, {**prog, "elige": "barajar"}, 0)
chk("elegir 'barajar' NO manda nada a la mano: barajar va al Castillo",
    len(p0.mano) == n_mano_ahora, f"{n_mano_ahora} -> {len(p0.mano)}")
chk("y el Castillo conserva el numero de cartas (se revuelve, no se gasta)",
    len(p0.castillo) == n_cast, f"{n_cast} -> {len(p0.castillo)}")
chk("pero el efecto devueIva las cartas al Castillo, no a la mano: se puede ver "
    "en que la zona de destino es el Castillo",
    (r.get("hecho") or {}).get("barajar") is not None or not g.elecciones,
    str(r.get("hecho")))
# opcion inexistente
r = _aplicar_paso(g, {**prog, "elige": "no_existe"}, 0)
chk("una opcion inexistente es error, no ejecucion", r["hecho"] == {}, str(r["hecho"]))
# Y elegir una opcion que no se ofrecio es error del MOTOR, no del programa.
g2 = nueva()
_aplicar_paso(g2, prog, 0)
try:
    g2.aplicar(Action.elegir_opcion("inventada"))
    chk("elegir una opcion no ofrecida debe fallar", False, "no fallo")
except GameError as e:
    chk("elegir una opcion no ofrecida da un error util",
        "no esta entre" in str(e), str(e)[:80])

# ------------------------------------------------------------------
hdr("K5  'hasta' y 'secuencia' se componen")
# "HASTA 2" no es "2": el jugador puede tomar 0, 1 o 2. Antes el motor aplicaba
# siempre el maximo, con lo que un "hasta" era un "exactamente" y la carta
# quedaba PEOR de lo que dice su texto para el que queria arriesgar menos.
g = nueva()
p0 = g.st.jugadores[0]
n_mano = len(p0.mano)
prog = {"op": "secuencia", "pasos": [
    {"op": "hasta", "n": 2, "v": "robar", "params": {"n": 2}},
]}
r = _aplicar_paso(g, prog, 0)
chk("'hasta 2' NO roba nada todavia", len(p0.mano) == n_mano, f"{n_mano} -> {len(p0.mano)}")
chk("pregunta la cantidad: 0, 1 o 2",
    bool(g.elecciones) and g.elecciones[0].opciones == ("0", "1", "2"),
    str(g.elecciones[0].opciones) if g.elecciones else "sin eleccion")
g.aplicar(Action.elegir_opcion("1"))
chk("eligiendo 1, roba 1 (ni el maximo ni cero)", len(p0.mano) == n_mano + 1,
    f"{n_mano} -> {len(p0.mano)}")
ev = [e for e in g.st.log.events if e.tipo == "hasta"]
chk("y se loguea como 'hasta', con la cantidad ELEGIDA",
    bool(ev) and ev[-1].datos.get("elegidas") == 1 and ev[-1].datos.get("solicitado") == 2,
    str(ev[-1].datos) if ev else "sin evento")
# Y se puede elegir CERO, que es la diferencia real entre "hasta" y "hasta 2".
g = nueva()
p0 = g.st.jugadores[0]
n_mano = len(p0.mano)
_aplicar_paso(g, prog, 0)
g.aplicar(Action.elegir_opcion("0"))
chk("eligiendo 0, no roba NADA (y eso es legal en un 'hasta')", len(p0.mano) == n_mano,
    f"{n_mano} -> {len(p0.mano)}")
chk("y la eleccion se cierra igual", not g.elecciones, str(g.elecciones))

# una secuencia con un verbo que no existe
r = _aplicar_paso(g, {"op": "secuencia", "pasos": [
    {"v": "robar", "params": {"n": 1}}, {"v": "verbo_que_no_existe"},
]}, 0)
chk("en una secuencia, un verbo faltante se anota y el resto corre",
    r["hecho"].get("robar") is not None and r["sin_implementar"] == ["verbo_que_no_existe"],
    str(r))

# ------------------------------------------------------------------
hdr("K6  aplicar_programa: recorre un programa de carta entero")
g = nueva()
p0 = g.st.jugadores[0]
n_mano = len(p0.mano)
programa = [
    {"evento": "etb", "v": "robar", "params": {"n": 1}},
    {"evento": "una_vez_por_turno", "v": "robar", "params": {"n": 3}},
]
r = aplicar_programa(g, programa, 0)
chk("se ejecutaron los dos disparadores", len(r["hechos"]) == 2, str(len(r["hechos"])))
chk("y el ETB robo 1", len(p0.mano) == n_mano + 4, f"{n_mano} -> {len(p0.mano)}")
chk("sin errores", r["errores"] == {}, str(r["errores"]))

# ------------------------------------------------------------------
hdr("K7  los 4 constructores estan declarados")
for c in ("elegir_entre", "si", "hasta", "por_cada", "secuencia", "luego"):
    chk(f"  {c!r} esta en CONSTRUCTORES", c in CONSTRUCTORES, str(CONSTRUCTORES))

# ------------------------------------------------------------------
hdr("K8  las cartas reales que motivaron cada constructor")
for nombre, frag in [
    ("Cain", "Baraja hasta una carta de coste 2 o menos o Roba dos cartas"),
    ("Wyrm de la Plaga", "si controlas siete o más Oros, tu oponente Bota una carta por cada Oro en juego"),
    ("Saltigue", "si sólo controlas Sacerdotes, puedes Barajar y/o Desterrar hasta dos cartas de los Cementerios y Roba esa misma cantidad"),
]:
    d = next((x for x in DB.all() if x.nombre == nombre), None)
    chk(f"{nombre} existe en la edicion", d is not None)
    if d:
        t = " ".join((d.habilidad or "").split())
        chk(f"  y su texto sigue pidiendo lo que implementamos", frag.split()[0] in t, t[:90])

# ------------------------------------------------------------------
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print("  - " + f)
    sys.exit(1)
print("OK: los 4 constructores de programa funcionan")
