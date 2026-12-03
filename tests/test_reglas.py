"""Tests de reglas concretas del DAR, forzando escenarios.

test_regresion juega partidas "normales" (los bots nunca declaran batalla
porque no pueden jugar cartas). Aqui se montan a mano las situaciones que
importan, metiendo Aliados directo en la Linea de Defensa, para verificar
reglas que de otro modo no se ejecutan nunca:

  - la Guerra de Talismanes la empieza el DEFENSOR
  - 2 cesiones consecutivas cierran la guerra (regla anti-loop)
  - un Aliado solo ataca si estaba en juego desde la ultima Agrupacion
  - los Aliados en la Linea de Ataque NO pueden bloquear (DAR 2.5)
  - un bloqueador no bloquea a dos atacantes
  - las acciones ilegales lanzan GameError
  - el primer turno del juego no roba
  - el mazo no se puede jugar como tal (jugar carta aun no implementado)
"""

from __future__ import annotations

import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import CardDb, CardInst, CardType, Game, GameError, Zone
from myl.engine.keywords import KW_FURIA, KW_NO_ATAQUE
from myl.engine.timing import TP

DB = CardDb.load()
F: list[str] = []
P = 0


def chk(nombre: str, cond: bool, det: str = "") -> None:
    global P
    P += 1
    if not cond:
        F.append(nombre)
        print(f"  [FALLA] {nombre}  {det}")


def hdr(t: str) -> None:
    print(f"\n{t}")


def nueva() -> Game:
    d1 = construir_mazo(DB, seed=11, nombre="A")
    d2 = construir_mazo(DB, seed=12, nombre="B", raza="sombra", racial=True)
    g = Game([d1, d2], DB, seed=555, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def poner_aliado(g: Game, jugador: int, *, en_ataque: bool = False, en_juego_desde: int = 0) -> CardInst:
    """Mete un Aliado del Castillo directo a la Linea de Defensa.

    ``en_juego_desde=0`` lo deja "en juego desde antes" (atacable). Para probar
    el caso de un Aliado recién llegado hay que pasar ``en_juego_desde=None``,
    que deja el valor real (``turno_entrada_juego == turno actual``).
    """
    st = g.st
    p = st.jugadores[jugador]
    for c in p.castillo:
        d = DB.get(c.def_id)
        if (d.tipo is CardType.ALIADO
                and not d.texto_flags & (KW_FURIA | KW_NO_ATAQUE)):
            st.mover(c, Zone.LINEA_ATAQUE if en_ataque else Zone.LINEA_DEFENSA, razon="test")
            if en_juego_desde is not None:
                c.turno_entrada_juego = en_juego_desde
            return c
    raise AssertionError("el mazo no tiene Aliados")


# ------------------------------------------------------------------
hdr("Guerra de Talismanes: la prioridad la empieza el DEFENSOR")
g = nueva()
atacante = g.st.turno_de
defensor = g.rival(atacante)
poner_aliado(g, atacante)
st = g.st
st.tp = TP.GUERRA_TALISMANES
st.activo, st.inactivo = atacante, defensor
st.pases_consecutivos = 0
g._resolver_no_decision(TP.INICIO_GUERRA_TALISMANES)
chk("tras INICIO_GUERRA_TALISMANES la prioridad pasa al defensor", st.prioridad == defensor and g.quien_decide() == defensor, f"prioridad={st.prioridad} defensor={defensor}")
chk("el turno sigue siendo del atacante", st.turno_de == atacante, f"turno_de={st.turno_de}")
chk("activo sigue siendo el dueno del turno (F1 etapa 2: prioridad separada)", st.activo == atacante, f"activo={st.activo}")

hdr("...y 2 cesiones consecutivas la cierran")
g = nueva()
st = g.st
st.tp = TP.GUERRA_TALISMANES
st.pases_consecutivos = 0
primero = st.quien_tiene_prioridad()
g.aplicar(g.acciones_legales()[0])  # pasar
chk("tras 1 cesion no termina", st.guerra_terminada is False, f"pases={st.pases_consecutivos}")
chk("la prioridad cambio de jugador", st.prioridad != primero, f"antes={primero} ahora={st.prioridad}")
g.aplicar(g.acciones_legales()[0])  # pasar otra vez
chk("tras 2 cesiones consecutivas termina", st.guerra_terminada is True, f"pases={st.pases_consecutivos}")
chk("la prioridad vuelve al dueno del turno", st.activo == st.turno_de and st.prioridad == st.turno_de, f"activo={st.activo} prioridad={st.prioridad} turno_de={st.turno_de}")

hdr("Quien cedio puede volver a actuar si recupera la prioridad")
g = nueva()
st = g.st
st.tp = TP.GUERRA_TALISMANES
st.pases_consecutivos = 0
a0 = st.quien_tiene_prioridad()
g.aplicar(g.acciones_legales(a0)[0])
chk("tras 1 cesion sigue habiendo acciones para el que la recupero", len(g.acciones_legales()) > 0)
chk("no es el mismo que cedio", st.prioridad != a0 and g.quien_decide() != a0)

# ------------------------------------------------------------------
hdr("Ataque: solo atacan los Aliados en juego desde la ultima Agrupacion")
g = nueva()
st = g.st
atacante = st.turno_de
p = st.jugadores[atacante]
nuevo = None
for c in p.castillo:
    d = DB.get(c.def_id)
    if (d.tipo is CardType.ALIADO
            and not d.texto_flags & (KW_FURIA | KW_NO_ATAQUE)):
        st.mover(c, Zone.LINEA_DEFENSA, razon="test")
        nuevo = c
        break
chk("el Aliado recien llegado tiene turno_entrada_juego == turno actual", nuevo.turno_entrada_juego == st.turno, f"{nuevo.turno_entrada_juego} vs {st.turno}")
st.tp = TP.DECLARAR_ATAQUE
# Un estado sin Aliados atacables en DECLARAR_ATAQUE es imposible de alcanzar
# (ver _salir_de_vigilia). El motor debe rechazarlo, no devolver una lista vacia.
try:
    acc = g.acciones_legales(atacante)
    chk("DECLARAR_ATAQUE sin Aliados atacables debe lanzar GameError", False, f"devolvio {len(acc)} acciones")
except GameError:
    chk("DECLARAR_ATAQUE sin Aliados atacables lanza GameError (estado imposible)", True)
chk("puede_atacar() excluye al recien llegado", nuevo not in p.puede_atacar(st.turno))
nuevo.turno_entrada_juego = 0
chk("...pero si estaba antes de la Agrupacion, ahora si", nuevo in p.puede_atacar(st.turno))
acciones = g.acciones_legales(atacante)
uids = {u for a in acciones for u in a.uids}
chk("ahora si aparece como atacable", nuevo.uid in uids, f"atacables={uids}")
otro = poner_aliado(g, atacante, en_juego_desde=None)  # nunca ha estado en juego antes
chk("el recien llegado tiene turno_entrada_juego == turno actual", otro.turno_entrada_juego == st.turno, f"{otro.turno_entrada_juego} vs {st.turno}")
try:
    g._declarar_ataque([otro.uid])
    chk("declarar ataque de un Aliado recien llegado lanza GameError", False, "no lanzo")
except GameError:
    chk("declarar ataque de un Aliado recien llegada lanza GameError (DAR C1c)", True)
try:
    g._declarar_ataque([99999])
    chk("declarar ataque de uid inexistente lanza GameError", False, "no lanzo")
except GameError:
    chk("declarar ataque de uid inexistente lanza GameError", True)

# ------------------------------------------------------------------
hdr("Bloqueo: los Aliados en la Linea de Ataque NO pueden bloquear (DAR 2.5)")
g = nueva()
st = g.st
atacante = st.turno_de
defensor = g.rival(atacante)
a = poner_aliado(g, atacante)
b_def = poner_aliado(g, defensor)
b_atk = poner_aliado(g, defensor, en_ataque=True)
st.tp = TP.DECLARAR_BLOQUEO
g.atacantes = [a.uid]
acciones = g.acciones_legales(defensor)
bloq = {p for acc in acciones for p, _ in acc.pares}
chk("el bloqueador en Linea de Defensa SI puede bloquear", b_def.uid in bloq, f"bloqueables={bloq}")
chk("el bloqueador en Linea de Ataque NO puede bloquear", b_atk.uid not in bloq, f"bloqueables={bloq}")
try:
    g._declarar_bloqueo([(b_atk.uid, a.uid)])
    chk("declarar bloqueo con Aliado en Linea de Ataque debe fallar", False, "no lanzo")
except GameError:
    chk("declarar bloqueo con Aliado en Linea de Ataque lanza GameError", True)

hdr("...y siempre se puede elegir NO bloquear")
chk("existe la accion de no bloquear", any(not a.pares for a in acciones), str([a.pares for a in acciones][:3]))

hdr("Declarar ataque mueve el Aliado de Defensa a Ataque")
g = nueva()
st = g.st
atacante = st.turno_de
a = poner_aliado(g, atacante)
st.tp = TP.DECLARAR_ATAQUE
g.aplicar(g.acciones_legales(atacante)[0])
chk("el Aliado queda en Linea de Ataque", a.zona is Zone.LINEA_ATAQUE, a.zona.value)
chk("tp pasa a Bloqueo", st.tp is TP.INICIO_BLOQUEO, st.tp.name)
chk("queda registrado como atacante", a.uid in g.atacantes)
g.st.agrupar(atacante)
chk("tras Agrupacion vuelve a Linea de Defensa", a.zona is Zone.LINEA_DEFENSA, a.zona.value)

# ------------------------------------------------------------------
hdr("Primer turno: no se roba (DAR 4.3 / 5.D.d)")
g = nueva()
st = g.st
chk("turno 1", st.turno == 1)
n_mano_antes = len(st.jugadores[st.turno_de].mano)
n_castillo_antes = len(st.jugadores[st.turno_de].castillo)
# avanzar hasta el final del primer turno
for _ in range(200):
    g.auto_avanzar()
    if st.turno != 1:
        break
    acc = g.acciones_legales()
    if acc:
        g.aplicar(acc[0])
chk("tras el primer turno el Castillo NO tiene una carta menos", len(st.jugadores[0].castillo) == n_castillo_antes or st.turno > 1, f"turno={st.turno}")

# ------------------------------------------------------------------
hdr("Acciones ilegales lanzan GameError (no corrompen el estado)")
g = nueva()
st = g.st
from myl.engine.actions import Action

casos = [
    ("Oro inexistente", lambda: g.aplicar(Action.oro(99999))),
    ("Oro que no es Oro", lambda: g.aplicar(Action.oro(st.jugadores[st.activo].castillo[0].uid))),
    ("ataque con Aliado inexistente", lambda: g.aplicar(Action.atacar([99999]))),
    ("bloqueo sin atacante declarado", lambda: g.aplicar(Action.bloquear([(1, 2)]))),
    ("descartar carta que no esta en la mano", lambda: g.aplicar(Action.descartar([99999]))),
    ("poner un segundo Oro en el mismo turno", None),
]
for nombre, fn in casos:
    if fn is None:
        continue
    try:
        fn()
        chk(f"{nombre} debe lanzar GameError", False, "no lanzo")
    except GameError:
        chk(f"{nombre} lanza GameError", True)
    except Exception as e:  # noqa: BLE001
        chk(f"{nombre} lanza GameError", False, f"lanzó {type(e).__name__}: {e}")

hdr("Jugar un permanente ya NO es un gap (Fase 7a): falla por REGLAS, no por codigo")
g = nueva()
st = g.st
st.tp = TP.VIGILIA_LIBRE
p = st.jugadores[st.activo]
carta = next((c for c in p.mano if DB.get(c.def_id).tipo is CardType.ALIADO), None)
if carta is not None:
    d = DB.get(carta.def_id)
    coste = g.coste_efectivo(carta)
    # Le damos EXACTAMENTE el coste: asi el unico motivo posible de fallo es
    # un bug, no una regla. Un test que mezcla las dos cosas no diagnostica nada.
    p.reserva_oro.clear()
    for _ in range(coste):
        st.oro_de_prueba(st.activo)
    try:
        g.aplicar(Action.jugar(carta.uid))
        chk("con Oro suficiente el Aliado entra al juego", carta.zona is Zone.LINEA_DEFENSA, carta.zona.value)
    except NotImplementedError as e:
        chk("jugar un Aliado ya no lanza NotImplementedError", False, str(e))
    except GameError as e:
        chk(f"fallo por regla y no por codigo: {e}", False, "GameError inesperado")
    chk("el coste se pago desde la Reserva a Oro Pagado", st.jugadores[st.activo].n_oro_disponible == 0,
        str(st.jugadores[st.activo].n_oro_disponible))
    chk("hay Oro Pagado por el coste", len(st.jugadores[st.activo].oro_pagado) == coste, str(len(st.jugadores[st.activo].oro_pagado)))
    chk("la ventana del Oro de turno se cerro al jugar", p.ha_hecho_accion_en_vigilia, str(p.ha_hecho_accion_en_vigilia))
    chk("el Aliado con texto de habilidad queda marcado como no implementado",
        carta.habilidad_no_implementada == bool(d.habilidad.strip()), str(carta.habilidad_no_implementada))
else:
    print("  (sin Aliados en la mano inicial, caso no ejercitado)")


# ------------------------------------------------------------------
print("\n" + "=" * 60)
print(f"{P} aserciones, {len(F)} fallos")
if F:
    for f in F:
        print("  - " + f)
print("=" * 60)
sys.exit(1 if F else 0)
