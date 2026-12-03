"""Test end-to-end del milestone 1.

Todavia NO hay motor de efectos ni se pueden jugar cartas, asi que el test
verifica lo que si debe funcionar: setup, maquina de turnos completa, robo,
limite de mano, mulligan, y que la partida termina con un ganador.
"""

from __future__ import annotations

import os
import sys

# permite ejecutar el test desde la raiz del proyecto o desde tests/
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot import bot_primera
from myl.bot.deckbuilder import construir_mazo
from myl.engine import CardDb, Game, GameError
from myl.engine.cards import CardType
from myl.engine.timing import TP
from myl.engine.zones import Zone

DB = CardDb.load()
fallos = 0


def check(nombre: str, cond: bool, detalle: str = "") -> None:
    global fallos
    if cond:
        print(f"  [OK]   {nombre}")
    else:
        fallos += 1
        print(f"  [FALLA] {nombre}  {detalle}")


def nueva(seed: int, **kw) -> Game:
    d1 = construir_mazo(DB, seed=1, nombre="p0")
    d2 = construir_mazo(DB, seed=2, nombre="p1", raza="sombra", racial=True)
    return Game([d1, d2], DB, seed=seed, **kw)


print("=" * 70)
print("1. Setup (DAR Seccion 4)")
print("=" * 70)
g = nueva(42)
for p in g.st.jugadores:
    # 50 del mazo - 1 Oro Inicial a la Reserva - 8 robadas = 41
    check(
        f"P{p.indice}: Castillo de 41 cartas (50 - 1 Oro Inicial - 8 robadas)",
        len(p.castillo) == 41,
        f"hay {len(p.castillo)}",
    )
    check(f"P{p.indice}: mano de 8", len(p.mano) == 8, f"hay {len(p.mano)}")
    check(f"P{p.indice}: 1 Oro Inicial en Reserva", len(p.reserva_oro) == 1, f"hay {len(p.reserva_oro)}")
    d = DB.get(p.reserva_oro[0].def_id)
    check(
        f"P{p.indice}: el Oro de la Reserva es un Oro Inicial valido (DAR 4.2)",
        d.es_oro_inicial,
        d.habilidad[:50],
    )
check("Quedan 2 jugadores en mulligan", len(g.pendientes_mul) == 2)

print()
print("=" * 70)
print("2. Primer turno salta la Fase de Agrupacion (DAR 4.3)")
print("=" * 70)
while g.pendientes_mul:
    g.aplicar(g.acciones_legales()[0])
check("turno == 1", g.st.turno == 1)
check("tp == INICIO_DE_VIGILIA (no Agrupacion)", g.st.tp is TP.INICIO_DE_VIGILIA, g.st.tp.name)
g.auto_avanzar()
check("tras auto_avanzar, tp == PONER_ORO", g.st.tp is TP.PONER_ORO, g.st.tp.name)

print()
hdr = print
print("=" * 70)
print("3. Poner Oro: solo uno por turno, y la primera carta de la Vigilia")
print("=" * 70)
# OJO: con 14 Oros en 50, hay ~3% de manos iniciales de 8 SIN ningun Oro.
# Este test no debe depender del azar: si la mano no trae Oro, se coloca uno
# desde el Castillo con mover() (nunca con pop(), que perderia la carta).
p_turno = g.st.jugadores[g.st.turno_de]
if not any(DB.get(c.def_id).tipo is CardType.ORO for c in p_turno.mano):
    for c in list(p_turno.castillo):
        if DB.get(c.def_id).tipo is CardType.ORO:
            g.st.mover(c, Zone.MANO, razon="test_oro")
            break
acc = g.acciones_legales(g.st.turno_de)
oros = [a for a in acc if a.tipo.value == "poner_oro"]
check("hay acciones de poner Oro", len(oros) > 0, f"{len(oros)}")
check("hay tambien la de cerrar la ventana del Oro (no ponerlo)",
      any(a.tipo.value == "cerrar_ventana_oro" for a in acc))
check("y NO la de omitir batalla: omitir la batalla saltaria la Vigilia entera",
      not any(a.tipo.value == "omitir_batalla" for a in acc))

n_antes = len(g.st.jugadores[g.st.turno_de].reserva_oro)
g.aplicar(oros[0])
check("Reserva oro aumento en 1", len(g.st.jugadores[g.st.turno_de].reserva_oro) == n_antes + 1)
try:
    g._poner_oro(g.st.turno_de, oros[0].uid)
    check("segundo Oro en el mismo turno debe fallar", False, "no lanzo GameError")
except GameError:
    check("segundo Oro en el mismo turno falla (DAR 5.B.3)", True)


print()
print("=" * 70)
print("4. Partida completa: los bots toman la primera accion legal")
print("=" * 70)
g = nueva(7)
turnos_vistos = 0
try:
    while g.st.ganador is None and turnos_vistos < 4000:
        g.auto_avanzar()
        if g.st.ganador is not None:
            break
        acc = g.acciones_legales()
        g.aplicar(bot_primera(g.st, acc))
        turnos_vistos += 1
    check("la partida termina", g.st.ganador is not None, f"tras {turnos_vistos} acciones")
    check("hay ganador", g.st.ganador in (0, 1), str(g.st.ganador))
    snap = g.st.snapshot()
    perdedor = 1 - g.st.ganador
    check(
        f"P{perdedor} se quedo sin Castillo (mazo vacio = derrota)",
        snap["jugadores"][perdedor]["castillo"] == 0,
        str(snap["jugadores"][perdedor]),
    )
except GameError as e:
    check("la partida corre sin errores", False, str(e))

print()
print(f"Eventos registrados: {len(g.log)}")
print("Ultimos 12 eventos:")
for line in g.log.render(12).splitlines():
    print("   " + line)

print()
print("=" * 70)
print(f"RESULTADO: {'TODO OK' if fallos == 0 else str(fallos) + ' FALLOS'}")
print("=" * 70)
sys.exit(1 if fallos else 0)
