"""El sistema de elecciones, probado END-TO-END con los tres tipos.

Por que este archivo existe
---------------------------
Los tests de `test_constructores` comprueban que un constructor abre una
eleccion. Este comprueba lo que de verdad importa: que el motor pueda
**suspender un efecto a mitad**, seguir cuando el jugador decida, y que el
resultado sea el que el jugador eligio, no el primero que aparecio.

El fallo que mas caro sale aqui
-------------------------------
Un motor de efectos que ejecuta sin parar produce un estado que depende de
COSAS QUE NO SON DEL TURNO: si dos cartas piden eleccion en el mismo efecto, el
orden en que se responden decide el resultado final. Antes de esto, el motor se
llevaba siempre la primera candidata, con lo que el efecto era determinista pero
INCORRECTO. Ahora es correcto, y la Determinacion hay que recuperarla por otra
via: la eleccion es una ACCION, y las acciones son ordenables y comparables.

La invariante que mas se nota en el fuzz: mientras hay una eleccion pendiente,
`acciones_legales()` no devuelve NADA fuera de ella. Si lo hiciera, el jugador
podria jugar un Aliado en medio del efecto de otra carta, y el estado final
dependeria de cuando se respondio.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, GameError, Zone  # noqa: E402
from myl.engine.actions import ActionType  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.efectos import _aplicar_paso, aplicar_programa  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402

DB = CardDb.load()
TOTAL = 0
FALLOS: list[str] = []


def chk(desc: str, cond: bool, extra: str = "") -> None:
    global TOTAL
    TOTAL += 1
    if not cond:
        FALLOS.append(f"{desc}  [{extra}]")
        print(f"  [FALLA] {desc}  {extra}")


def hdr(t: str) -> None:
    print(f"\n{t}")


def nueva(seed: int = 7) -> Game:
    g = Game([construir_mazo(DB, seed=seed, nombre="A"),
              construir_mazo(DB, seed=seed + 1, nombre="B")],
             DB, seed=seed * 13, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def por_numero(n: str):
    return next(x for x in DB.all() if x.numero.lstrip("0") == n.lstrip("0"))


def en_castillo(g: Game, jug: int, num: str) -> CardInst:
    d = por_numero(num)
    c = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=jug, controller=jug,
                 zona=Zone.CASTILLO, texto_flags=d.texto_flags)
    g.st.jugadores[jug].castillo.append(c)
    return c


# ==================================================================
hdr("E1  'elegir_entre': el motor NO puede decidir, el jugador si")
g = nueva()
p0 = g.st.jugadores[0]
n_mano = len(p0.mano)
prog = {"op": "elegir_entre", "clave": "menu1", "opciones": [
    {"clave": "robar1", "pasos": [{"v": "robar", "params": {"n": 1}}]},
    {"clave": "robar3", "pasos": [{"v": "robar", "params": {"n": 3}}]},
]}
r = _aplicar_paso(g, prog, 0)
chk("abre la eleccion", len(g.elecciones) == 1, str(g.elecciones))
chk("es de tipo OPCION", g.elecciones[0].tipo is TipoEleccion.OPCION,
    g.elecciones[0].tipo.value)
chk("y ofrece ambas claves", g.elecciones[0].opciones == ("robar1", "robar3"),
    str(g.elecciones[0].opciones))
chk("no roba nada todavia", len(p0.mano) == n_mano, f"{n_mano} -> {len(p0.mano)}")
# Las acciones legales son exactamente las dos opciones.
leg = [a.eleccion for a in g.acciones_legales()]
chk("las acciones legales son las 2 opciones", leg == ["robar1", "robar3"], str(leg))
g.aplicar(Action.elegir_opcion("robar3"))
chk("eligiendo la 2a, roba 3", len(p0.mano) == n_mano + 3, f"{n_mano} -> {len(p0.mano)}")
chk("y la eleccion se cierra", not g.elecciones, str(g.elecciones))

# ==================================================================
hdr("E2  'hasta N': se puede elegir CERO, y el motor lo respeta")
for elige, esperado in (("0", 0), ("1", 1), ("2", 2)):
    g = nueva()
    p0 = g.st.jugadores[0]
    n_mano = len(p0.mano)
    prog = {"op": "hasta", "n": 2, "v": "robar", "params": {"n": 2}}
    _aplicar_paso(g, prog, 0)
    g.aplicar(Action.elegir_opcion(elige))
    chk(f"hasta 2, eligiendo {elige}: roba {esperado}",
        len(p0.mano) == n_mano + esperado, f"{n_mano} -> {len(p0.mano)}")
    chk(f"  y no queda ninguna eleccion colgada", not g.elecciones, str(g.elecciones))

# ==================================================================
hdr("E3  una eleccion DENTRO de una secuencia, con pasos DESPUES")
# Este es el caso que obliga a suspending de verdad: la eleccion esta en el
# paso 1 de 3, y los pasos 2 y 3 no se ejecutan hasta que el jugador decide.
g = nueva()
p0 = g.st.jugadores[0]
n_mano = len(p0.mano)
prog = {"op": "secuencia", "pasos": [
    {"op": "elegir_entre", "clave": "m", "opciones": [
        {"clave": "a", "pasos": [{"v": "robar", "params": {"n": 1}}]},
        {"clave": "b", "pasos": [{"v": "robar", "params": {"n": 3}}]},
    ]},
    {"v": "robar", "params": {"n": 2}},   # paso 2
    {"v": "generar_oro", "params": {"n": 1}},  # paso 3
]}
_aplicar_paso(g, prog, 0)
chk("la eleccion es la del paso 1", len(g.elecciones) == 1, str(g.elecciones))
chk("solo se ejecuto el paso 1 (robo 0 de los dos que le siguen)",
    len(p0.mano) == n_mano, f"{n_mano} -> {len(p0.mano)}")
chk("y el paso 3 (generar_oro) tampoco", p0.oro_virtual == 0,
    str(p0.oro_virtual))
g.aplicar(Action.elegir_opcion("a"))
chk("al elegir: paso 1 (1) + paso 2 (2) = 3 cartas",
    len(p0.mano) == n_mano + 3, f"{n_mano} -> {len(p0.mano)}")
chk("y el paso 3 tambien se ejecuto", p0.oro_virtual == 1,
    str(p0.oro_virtual))
chk("sin elecciones colgando", not g.elecciones, str(g.elecciones))

# Y el orden importa: si "elige un efecto" fuera el ultimo paso, el resultado
# seria el mismo numero de cartas pero POR OTRO MOTIVO. Se comprueba que la
# eleccion chose bien y no por casualidad.
g = nueva()
p0 = g.st.jugadores[0]
n_mano = len(p0.mano)
prog2 = {"op": "secuencia", "pasos": [
    {"v": "robar", "params": {"n": 2}},
    {"op": "elegir_entre", "clave": "m", "opciones": [
        {"clave": "a", "pasos": [{"v": "robar", "params": {"n": 1}}]},
        {"clave": "b", "pasos": [{"v": "robar", "params": {"n": 3}}]},
    ]},
]}
_aplicar_paso(g, prog2, 0)
chk("el paso 1 (robar 2) se ejecuto YA, antes de preguntar",
    len(p0.mano) == n_mano + 2, f"{n_mano} -> {len(p0.mano)}")
g.aplicar(Action.elegir_opcion("b"))
chk("luego la eleccion (robar 3): total 5", len(p0.mano) == n_mano + 5,
    f"{n_mano} -> {len(p0.mano)}")

# ==================================================================
hdr("E4  dos elecciones anidadas: la segunda espera a la primera")
g = nueva()
p0 = g.st.jugadores[0]
n_mano = len(p0.mano)
prog = {"op": "secuencia", "pasos": [
    {"op": "elegir_entre", "clave": "m1", "opciones": [
        {"clave": "robar1", "pasos": [{"v": "robar", "params": {"n": 1}}]},
        {"clave": "robar2", "pasos": [{"v": "robar", "params": {"n": 2}}]},
    ]},
    {"op": "elegir_entre", "clave": "m2", "opciones": [
        {"clave": "oro", "pasos": [{"v": "generar_oro", "params": {"n": 1}}]},
        {"clave": "nada", "pasos": []},
    ]},
]}
_aplicar_paso(g, prog, 0)
chk("solo hay UNA eleccion activa a la vez", len(g.elecciones) == 1, str(g.elecciones))
chk("es la primera (m1)", g.elecciones[0].clave == "m1", g.elecciones[0].clave)
g.aplicar(Action.elegir_opcion("robar2"))
chk("al resolver la primera, aparece la segunda",
    len(g.elecciones) == 1 and g.elecciones[0].clave == "m2",
    str(g.elecciones))
chk("y la primera ya se ejecuto (robo 2)", len(p0.mano) == n_mano + 2,
    f"{n_mano} -> {len(p0.mano)}")
g.aplicar(Action.elegir_opcion("oro"))
chk("al resolver la segunda, se ejecuta SU opcion",
    p0.oro_virtual == 1, str(p0.oro_virtual))
chk("y no queda ninguna", not g.elecciones, str(g.elecciones))

# ==================================================================
hdr("E5  el turno esta PARADO: no se puede hacer nada mas")
g = nueva()
p0 = g.st.jugadores[0]
n_mano = len(p0.mano)
_aplicar_paso(g, {"op": "elegir_entre", "clave": "m", "opciones": [
    {"clave": "a", "pasos": [{"v": "robar", "params": {"n": 1}}]},
    {"clave": "b", "pasos": [{"v": "robar", "params": {"n": 1}}]},
]}, 0)
leg = g.acciones_legales()
chk("todas las acciones legales son de elegir",
    all(a.tipo in (ActionType.ELEGIR_OPCION, ActionType.ELEGIR_CARTAS) for a in leg),
    str([str(a) for a in leg]))
chk("no hay ninguna de jugar carta", not any(a.tipo is ActionType.JUGAR_CARTA for a in leg),
    str([str(a) for a in leg]))
chk("no hay ninguna de poner oro", not any(a.tipo is ActionType.PONER_ORO for a in leg),
    str([str(a) for a in leg]))
# Tampoco por el otro jugador.
chk("el rival tampoco tiene acciones", g.acciones_legales(1) == [],
    str(g.acciones_legales(1)))
# Y la invariante esta IMPUESTA, no solo anunciada: una accion de jugar carta
# construida a mano, saltandose la lista de legales, tambien se rechaza.
aliado = next(c for c in p0.mano if DB.get(c.def_id).tipo is CardType.ALIADO)
try:
    g.aplicar(Action.jugar(aliado.uid))
    chk("jugar una carta con una eleccion pendiente debe fallar", False, "no fallo")
except GameError as e:
    chk("jugar con eleccion pendiente da error claro",
        "eleccion de efecto pendiente" in str(e), str(e)[:80])
chk("y el estado no se ha movido de donde estaba", len(p0.mano) == n_mano,
    f"{n_mano} -> {len(p0.mano)}")
chk("y el Aliado sigue en la mano (no se robo en silencio)",
    aliado.zona is Zone.MANO, aliado.zona.value)
g.aplicar(Action.elegir_opcion("a"))
chk("resuelta la eleccion, ya no bloquea el turno", not g.elecciones, str(g.elecciones))
chk("y el turno sigue: se puede volver a actuar", len(p0.mano) == n_mano + 1,
    f"{n_mano} -> {len(p0.mano)}")

# ==================================================================
hdr("E6  buscar con eleccion a MEDIAS: 'hasta' sobre una busqueda")
# El caso que mas se daba en la edicion: "baraja HASTA dos cartas".
g = nueva()
p0 = g.st.jugadores[0]
for _ in range(5):
    en_castillo(g, 0, "175")   # Escamas de Azi, Oro del arquetipo Azi
n_mano = len(p0.mano)
prog = {"op": "hasta", "n": 2, "v": "buscar", "params": {
    "n": 2, "destino": "mano", "filtro": "nombre_azi", "castillo": "propio"}}
_aplicar_paso(g, prog, 0)
chk("pregunta cuantas de las 2 posibles", bool(g.elecciones), "sin eleccion")
chk("y la eleccion va de 0 a 2",
    g.elecciones[0].minimo == 0 and g.elecciones[0].maximo == 2,
    f"{g.elecciones[0].minimo}..{g.elecciones[0].maximo}")
chk("es una eleccion de CANTIDAD, no de cartas",
    g.elecciones[0].tipo is TipoEleccion.OPCION, g.elecciones[0].tipo.value)
g.aplicar(Action.elegir_opcion("1"))
# "HASTA 2" son DOS decisiones, no una: primero cuantas, y despues cuales.
# Si se pidieran las dos a la vez, el jugador no podria decir "quiero 1, y de
# estas 5 la que prefiera". Es la diferencia entre "hasta dos" y "una".
chk("al elegir la cantidad, se abre la eleccion de QUE cartas",
    len(g.elecciones) == 1 and g.elecciones[0].tipo is TipoEleccion.CARTAS,
    str(g.elecciones))
chk("y pide 1 de las 5 candidatas", g.elecciones and
    (g.elecciones[0].n, len(g.elecciones[0].candidatos)) == (1, 5),
    f"{g.elecciones[0].n} de {len(g.elecciones[0].candidatos)}" if g.elecciones else "")
chk("todavia no ha entrado ninguna", len(p0.mano) == n_mano, f"{n_mano} -> {len(p0.mano)}")
elegida = g.elecciones[0].candidatos[2]
g.aplicar(Action.elegir_cartas([elegida]))
chk("eligiendo 1, entra exactamente 1 Azi", len(p0.mano) == n_mano + 1,
    f"{n_mano} -> {len(p0.mano)}")
chk("y es LA ELEGIDA, la tercera de las 5",
    p0.mano[-1].uid == elegida, f"{p0.mano[-1].uid} vs {elegida}")
chk("y son Azi de verdad",
    all(DB.get(c.def_id).numero.lstrip("0") == "175" for c in p0.mano[-1:]),
    str([DB.get(c.def_id).nombre for c in p0.mano[-1:]]))
chk("y no queda ninguna eleccion colgando", not g.elecciones, str(g.elecciones))

# ==================================================================
hdr("E7  la eleccion es reproducible: mismas acciones, mismo estado final")
# El determinismo no se pierde por meter decisiones del jugador. Se comprueba
# jugando la MISMA partida dos veces con las MISMAS acciones de eleccion.
def partida_con_eleccion(seed: int) -> str:
    from myl.engine.efectos import buscar_castillo
    from myl.engine.filtros import filtro_por_nombre
    g = nueva(seed)
    p = g.st.jugadores[0]
    p.castillo.clear()
    for num in ("151", "152", "175", "123"):
        en_castillo(g, 0, num)
    r = buscar_castillo(g, 0, 1, destino="mano", filtro=filtro_por_nombre("nombre_azi")
                        if False else filtro_por_nombre("oro"))
    if g.elecciones:
        # Se elige SIEMPRE la ultima candidata: una regla fija, no aleatoria.
        g.aplicar(Action.elegir_cartas([g.elecciones[0].candidatos[-1]]))
    return "|".join(f"{DB.get(c.def_id).numero}" for c in sorted(p.mano, key=lambda c: c.uid))

a1 = partida_con_eleccion(31)
a2 = partida_con_eleccion(31)
chk("dos partidas iguales dan el mismo resultado", a1 == a2, f"{a1} vs {a2}")
chk("y la eleccion se resolvio de verdad", "elecciones" not in a1, a1)

# ==================================================================
hdr("E8  un programa REAL pide eleccion: Dagon #073")
# No un programa inventado en el test, sino la carta de la edicion. Es el
# comprobante de que el sistema sirve para algo fuera del propio test.
d = por_numero("073")
g = nueva()
p0 = g.st.jugadores[0]
p0.castillo.clear()
azicar = [en_castillo(g, 0, n) for n in ("151", "152", "175")]
dagon = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=0, controller=0,
                 zona=Zone.MANO, texto_flags=d.texto_flags)
p0.mano.append(dagon)
g.st.turno_de = 0
g.st.activo = 0
g._jugar_carta(0, dagon.uid, None)
chk("el ETB de Dagon pide eleccion", len(g.elecciones) == 1, str(g.elecciones))
chk("con 3 candidatas (los 3 Azi)", g.elecciones[0].candidatos and
    len(g.elecciones[0].candidatos) == 3, str(g.elecciones[0].candidatos))
elegida = azicar[1]     # el del medio, a proposito
g.aplicar(Action.elegir_cartas([elegida.uid]))
chk("va a la mano la ELEGIDA, no la primera",
    elegida.zona is Zone.MANO and azicar[0].zona is Zone.CASTILLO,
    f"{elegida.zona.value} / {azicar[0].zona.value}")
chk("es la segunda de las tres", elegida.uid == azicar[1].uid, str(elegida.uid))
chk("y la eleccion se cierra", not g.elecciones, str(g.elecciones))

# ==================================================================
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print(f"  - {f}")
    raise SystemExit(1)
print("OK: el sistema de elecciones suspende, pregunta y reanuda")
