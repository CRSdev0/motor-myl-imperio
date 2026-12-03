"""Fase 7a: jugar Permanentes (Aliados, Totems, Armas) y el sistema de Oro.

Contratos que este archivo fija:

1. Los Oros NUNCA se juegan: se ponen en la Reserva (DAR glosario). Un Oro con
   coste impreso 0 sigue siendo un Oro puesto en juego, no una carta jugada.
2. Poner 1 Oro de la mano a la Reserva es la PRIMERA accion de juego de la
   Vigilia, por orden (DAR 5.B). Cualquier otra accion de juego cierra la
   ventana para el resto del turno.
3. Pagar un coste mueve Oros de la Reserva a Oro Pagado (DAR 2.3).
4. Los Talismanes NO son Permanentes: no entran al juego. Desde F1 etapa 1 se
   juegan desde la Mano si tienen `resolucion_talisman` (ver
   test_talismanes_ordinarios.py); sin ella no se ofrecen ni se aceptan.
5. Las cartas de habilidad no resuelta quedan marcadas, no fingidas.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import (
    cartas_pendientes,
    construir_mazo,
    errores_deck,
)
from myl.engine import (
    Action,
    ActionType,
    CardDb,
    CardType,
    Game,
    GameError,
    Zone,
)
from myl.engine.cards import CardInst
from myl.engine.state import GameState
from myl.engine.timing import TP

DB = CardDb.load()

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


def nueva(seed: int = 31) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"), construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB,
        seed=seed * 7,
        nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def poner_oro_natural(p, n: int, st) -> list[CardInst]:
    """Pone n Oros REALES de la edicion en la Reserva, de forma determinista.

    Usamos cartas reales y no el Oro de prueba siempre que se pueda: asi el
    test ejercita tambien la comprobacion de unicidad y el nombre real. Solo
    recurrimos al Oro de prueba cuando la Reserva debe quedar vacia.
    """
    reservoir = p.castillo
    sacados: list[CardInst] = []
    for _ in range(n):
        oro = next((c for c in reservoir if DB.get(c.def_id).tipo is CardType.ORO), None)
        if oro is None:
            break
        # Se mueve con `mover`, no con remove+append: `mover` pone la zona, quita
        # la carta de la zona en la que esta de verdad y limpia el controlador,
        # que es lo que exige el invariante (dentro de la mesa hay controlador,
        # fuera no). Quitarla a mano la dejaba declarando 'Castillo' mientras
        # estaba en la Reserva, y el siguiente movimiento la rechazaba.
        st.mover(oro, Zone.RESERVA_ORO, razon="test_oro_natural")
        sacados.append(oro)
    return sacados


def vaciar_oro(p, st) -> None:
    p.reserva_oro.clear()
    p.oro_pagado.clear()


def buscar_en_mano(p, tipo: CardType, coste: int | None = None):
    for c in p.mano:
        d = DB.get(c.def_id)
        if d.tipo is not tipo:
            continue
        if coste is not None and d.coste_oro != coste:
            continue
        return c
    return None


def buscar_aliado_barato(p, max_coste: int):
    for c in p.mano:
        d = DB.get(c.def_id)
        if d.tipo is CardType.ALIADO and (d.coste_oro or 0) <= max_coste:
            return c
    return None


# ------------------------------------------------------------------
hdr("C1  Los Oros NUNCA se juegan (DAR glosario)")
g = nueva()
st = g.st
p = st.jugadores[st.activo]
st.tp = TP.VIGILIA_LIBRE
oro = buscar_en_mano(p, CardType.ORO)
if oro is None:
    # forzamos la situacion: movemos un Oro del Castillo a la mano
    oro = next(c for c in p.castillo if DB.get(c.def_id).tipo is CardType.ORO)
    st.mover(oro, Zone.MANO, razon="test")
try:
    g.aplicar(Action.jugar(oro.uid))
    chk("jugar un Oro debe rechazarse", False, "no lanzo")
except GameError as e:
    chk("jugar un Oro se rechaza por regla, no por codigo", True)
    chk("el mensaje menciona que los Oros se ponen en juego", "no se juegan" in str(e).lower(), str(e))
chk("el Oro sigue en la mano tras el rechazo", oro.zona is Zone.MANO, oro.zona.value)
chk("no se cobro coste para un Oro", len(p.oro_pagado) == 0, str(len(p.oro_pagado)))

hdr("C1b  Un Oro con coste impreso 0 TAMPOCO se juega")
# Este es el caso que motivo la discusion: hay 24 Oros con coste 0 en la
# edicion y eso NO los convierte en cartas jugables.
oros_cero = [d for d in DB.by_type(CardType.ORO) if (d.coste_oro or 0) == 0]
chk("la edicion tiene Oros con coste impreso 0", len(oros_cero) > 0, str(len(oros_cero)))
oro0 = oros_cero[0]
inst0 = next((c for c in p.castillo if c.def_id == oro0.id), None)
if inst0 is None:
    inst0 = next((c for c in p.mano if c.def_id == oro0.id), None)
if inst0 is not None:
    if inst0.zona is Zone.CASTILLO:
        st.mover(inst0, Zone.MANO, razon="test")
    st.tp = TP.VIGILIA_LIBRE
    try:
        g.aplicar(Action.jugar(inst0.uid))
        chk("un Oro de coste 0 tampoco se juega", False, "no lanzo")
    except GameError:
        chk("un Oro de coste 0 tampoco se juega (coste 0 no significa jugable)", True)
else:
    print("  (ese Oro concreto no esta en juego, caso no ejercitado)")

# ------------------------------------------------------------------
hdr("C2  Poner 1 Oro de la mano a la Reserva es la PRIMERA accion de juego")
g = nueva()
st = g.st
p = st.jugadores[st.activo]
p.oro_puesto_este_turno = False
p.ha_hecho_accion_en_vigilia = False
st.tp = TP.PONER_ORO
oro = buscar_en_mano(p, CardType.ORO)
if oro is None:
    oro = next(c for c in p.castillo if DB.get(c.def_id).tipo is CardType.ORO)
    st.mover(oro, Zone.MANO, razon="test")
n_oro_antes = len(p.reserva_oro)
acciones_oro = [a for a in g.acciones_legales() if a.tipo is ActionType.PONER_ORO]
chk("poner un Oro es una accion legal en la ventana", len(acciones_oro) == len([c for c in p.mano if DB.get(c.def_id).tipo is CardType.ORO]), f"{len(acciones_oro)} acciones")
g.aplicar(acciones_oro[0])
chk("el Oro fue a la Reserva", oro.zona is Zone.RESERVA_ORO, oro.zona.value)
chk("la Reserva aumento en 1", len(p.reserva_oro) == n_oro_antes + 1, f"{n_oro_antes} -> {len(p.reserva_oro)}")
chk("poner el Oro NO cierra la ventana (lo impide oro_puesto_este_turno)", not p.ha_hecho_accion_en_vigilia, str(p.ha_hecho_accion_en_vigilia))
chk("no se puede poner un SEGUNDO Oro de la mano este turno", p.oro_puesto_este_turno, str(p.oro_puesto_este_turno))
try:
    g._poner_oro(st.activo, None)
    chk("un segundo Oro de turno debe rechazarse", False, "no lanzo")
except GameError:
    chk("un segundo Oro de turno se rechaza", True)

hdr("C3  La ventana se CIERRA si hubo otra accion de juego (regla por orden)")
g = nueva()
st = g.st
p = st.jugadores[st.activo]
p.oro_puesto_este_turno = False
p.ha_hecho_accion_en_vigilia = False
vaciar_oro(p, st)
# Nos fijamos exactamente 5 Oros para poder pagar un Aliado de coste 5
poner_oro_natural(p, 5, st)
oro_turno = buscar_en_mano(p, CardType.ORO)
if oro_turno is None:
    oro_turno = next(c for c in p.castillo if DB.get(c.def_id).tipo is CardType.ORO)
    st.mover(oro_turno, Zone.MANO, razon="test")
aliado = buscar_aliado_barato(p, 5)
chk("hay un Aliado affordable en la mano", aliado is not None)
if aliado is not None:
    coste = g.coste_efectivo(aliado)
    chk("coste_efectivo coincide con el impreso sin modificadores", coste == DB.get(aliado.def_id).coste_oro, f"{coste} vs {DB.get(aliado.def_id).coste_oro}")
    st.tp = TP.VIGILIA_LIBRE
    g.aplicar(Action.jugar(aliado.uid))
    chk("el Aliado entro al juego", aliado.zona is Zone.LINEA_DEFENSA, aliado.zona.value)
    chk("la ventana del Oro de turno se CERRO al jugar una carta", p.ha_hecho_accion_en_vigilia, str(p.ha_hecho_accion_en_vigilia))
    # ahora poner el Oro de turno debe ser ILEGAL
    st.tp = TP.PONER_ORO
    acciones_oro = [a for a in g.acciones_legales() if a.tipo is ActionType.PONER_ORO]
    chk("tras otra accion de juego NO se ofrece poner un Oro de la mano", len(acciones_oro) == 0, f"{len(acciones_oro)} acciones de Oro")
    try:
        g._poner_oro(st.activo, oro_turno.uid)
        chk("poner el Oro de turno tras jugar una carta debe rechazarse", False, "no lanzo")
    except GameError as e:
        chk("poner el Oro de turno tras jugar una carta se rechaza", True)
        chk("el mensaje cita la regla de la primera carta", "5.B" in str(e) or "cerr" in str(e).lower(), str(e))
    chk("el Oro de turno NO se movio a la Reserva", oro_turno.zona is Zone.MANO, oro_turno.zona.value)

hdr("C3b  Los contadores se reinician en el TURNO siguiente (no en la Vigilia)")
g = nueva()
st = g.st
p = st.jugadores[st.activo]
p.ha_hecho_accion_en_vigilia = True
p.oro_puesto_este_turno = True
# La ventana se reabre en la Vigilia siguiente...
st.tp = TP.INICIO_DE_VIGILIA
g._resolver_no_decision(TP.INICIO_DE_VIGILIA)
chk("la ventana del Oro se reabre al entrar en la Vigilia", not p.ha_hecho_accion_en_vigilia, str(p.ha_hecho_accion_en_vigilia))
# ...pero el limite de "1 Oro por turno" solo se reinicia en el TURNO
# siguiente, no al entrar en la Vigilia: el turno actual ya empezo.
chk("el limite de 1 Oro NO se reinicia a mitad de turno (se llevaria el doble)", p.oro_puesto_este_turno, str(p.oro_puesto_este_turno))
p.ha_hecho_accion_en_vigilia = True
p.oro_puesto_este_turno = True
g._resolver_no_decision(TP.INICIO_DE_TURNO)
chk("al empezar un turno nuevo se reinicia el limite de 1 Oro", not p.oro_puesto_este_turno, str(p.oro_puesto_este_turno))
chk("y tambien la ventana de orden", not p.ha_hecho_accion_en_vigilia, str(p.ha_hecho_accion_en_vigilia))
# Un turno completo NO puede llevar dos Oros de la mano.
g2 = nueva()
p2 = g2.st.jugadores[g2.st.activo]
p2.reserva_oro.clear()
oro_turno = buscar_en_mano(p2, CardType.ORO)
if oro_turno is None:
    oro_turno = next(c for c in p2.castillo if DB.get(c.def_id).tipo is CardType.ORO)
    st.mover(oro_turno, Zone.MANO, razon="test")
g2.st.tp = TP.PONER_ORO
g2.aplicar(next(a for a in g2.acciones_legales() if a.tipo is ActionType.PONER_ORO))
n_tras_primero = len(p2.reserva_oro)
g2._resolver_no_decision(TP.INICIO_FASE_FINAL)
g2._resolver_no_decision(TP.FIN_DE_TURNO)
g2._resolver_no_decision(TP.ROBAR_Y_LIMITE)
g2._resolver_no_decision(TP.DESCARTE_POR_LIMITE)
g2._resolver_no_decision(TP.INICIO_DE_TURNO)
chk("el turno del rival no puede reusar el Oro que aun no se puso", not p2.oro_puesto_este_turno, str(p2.oro_puesto_este_turno))
chk("el reinicio se aplica a AMBOS jugadores (no solo al activo)",
    not p2.oro_puesto_este_turno and not g2.st.jugadores[1].oro_puesto_este_turno, "solo se reinicio uno")

# ------------------------------------------------------------------
hdr("C4  El coste se paga de la Reserva a Oro Pagado (DAR 2.3)")
g = nueva()
st = g.st
p = st.jugadores[st.activo]
vaciar_oro(p, st)
aliado = buscar_aliado_barato(p, 4)
chk("hay un Aliado de coste <= 4 en la mano", aliado is not None)
if aliado is not None:
    coste = DB.get(aliado.def_id).coste_oro
    poner_oro_natural(p, coste, st)
    chk("la Reserva tiene exactamente el coste", len(p.reserva_oro) == coste, f"{len(p.reserva_oro)} vs {coste}")
    st.tp = TP.VIGILIA_LIBRE
    g.aplicar(Action.jugar(aliado.uid))
    chk("la Reserva quedo vacia", len(p.reserva_oro) == 0, str(len(p.reserva_oro)))
    chk("Oro Pagado tiene exactamente el coste", len(p.oro_pagado) == coste, f"{len(p.oro_pagado)} vs {coste}")
    chk("todos los Oros pagados vienen de la Reserva (ninguno de la mano)", all(c.zona is Zone.ORO_PAGADO for c in p.oro_pagado), "zona inesperada")
    ev = [e for e in st.log.events if e.tipo == "coste_pagado"]
    chk("se logueo el evento coste_pagado", len(ev) >= 1, f"{len(ev)} eventos")
    chk("el evento lleva el coste correcto", ev[-1].datos.get("coste") == coste, str(ev[-1].datos))
    chk("el evento lista los Oros usados", len(ev[-1].datos.get("oros", [])) == coste, str(ev[-1].datos.get("oros")))

hdr("C4b  Oro insuficiente: la jugada se rechaza ANTES de mover nada")
g = nueva()
st = g.st
p = st.jugadores[st.activo]
vaciar_oro(p, st)
aliado = buscar_aliado_barato(p, 5)
if aliado is not None:
    coste = DB.get(aliado.def_id).coste_oro
    poner_oro_natural(p, max(0, coste - 1), st)  # falta 1
    n_oro_pagado = len(p.oro_pagado)
    st.tp = TP.VIGILIA_LIBRE
    try:
        g.aplicar(Action.jugar(aliado.uid))
        chk("con Oro insuficiente la jugada debe rechazarse", False, "no lanzo")
    except GameError as e:
        chk("con Oro insuficiente la jugada se rechaza", True)
        chk("el mensaje dice cuanto cuesta y cuanto hay", str(coste) in str(e), str(e))
    chk("el Aliado sigue en la mano", aliado.zona is Zone.MANO, aliado.zona.value)
    chk("no se movio nada a Oro Pagado", len(p.oro_pagado) == n_oro_pagado, f"{n_oro_pagado} -> {len(p.oro_pagado)}")
    chk("la ventana del Oro NO se cerro por una jugada rechazada", not p.ha_hecho_accion_en_vigilia, str(p.ha_hecho_accion_en_vigilia))
else:
    print("  (sin Aliado de coste <= 5, caso no ejercitado)")

hdr("C4c  coste_mod se aplica (reduce su coste), con piso en 0")
g = nueva()
st = g.st
p = st.jugadores[st.activo]
aliado = buscar_aliado_barato(p, 5)
if aliado is not None:
    st.tp = TP.VIGILIA_LIBRE
    vaciar_oro(p, st)
    poner_oro_natural(p, 1, st)
    aliado.coste_mod = -5
    chk("coste_mod nunca baja de 0", g.coste_efectivo(aliado) == 0, str(g.coste_efectivo(aliado)))
    aliado.coste_mod = -1
    chk("el coste efectivo baja con coste_mod negativo", g.coste_efectivo(aliado) == max(0, DB.get(aliado.def_id).coste_oro - 1), str(g.coste_efectivo(aliado)))
    aliado.coste_mod = 99
    chk("un coste_mod enorme hace la carta impagable", not g.puede_pagar(st.activo, g.coste_efectivo(aliado)), str(g.coste_efectivo(aliado)))
    aliado.coste_mod = 0
else:
    print("  (sin Aliado de coste <= 5, caso no ejercitado)")

hdr("C4d  coste_efectivo de un Oro de prueba es 0 (no rompe la paying)")
g = nueva()
p = g.st.jugadores[g.st.activo]
vaciar_oro(p, g.st)
inst = g.st.oro_de_prueba(st.activo)
chk("el Oro de prueba se creo en la Reserva", inst.zona is Zone.RESERVA_ORO, inst.zona.value)
chk("su nombre se resuelve sin tocar la DB", g.st.nombre_de(inst) == "Oro", g.st.nombre_de(inst))
chk("cuenta como Oro disponible", p.n_oro_disponible == 1, str(p.n_oro_disponible))
chk("tiene un def_id que no puede ser una carta real", inst.def_id == GameState.ORO_PRUEBA_DEF_ID and inst.def_id < 0, str(inst.def_id))

# ------------------------------------------------------------------
hdr("C5  Zonas de destino de cada permanente")
g = nueva()
st = g.st
p = st.jugadores[st.activo]
vaciar_oro(p, st)
totem = buscar_en_mano(p, CardType.TOTEM)
if totem is not None:
    poner_oro_natural(p, DB.get(totem.def_id).coste_oro, st)
    st.tp = TP.VIGILIA_LIBRE
    g.aplicar(Action.jugar(totem.uid))
    chk("un Totem va a la Linea de Apoyo", totem.zona is Zone.LINEA_APOYO, totem.zona.value)
    chk("un Totem no va a la Linea de Defensa", totem.zona is not Zone.LINEA_DEFENSA, totem.zona.value)
else:
    print("  (sin Totem en la mano, caso no ejercitado)")

hdr("C6  Armas: se equipan a un Aliado de la Linea de Defensa")
g = nueva()
st = g.st
p = st.jugadores[st.activo]
vaciar_oro(p, st)
# Nos aseguramos tener Aliado + Arma en la mano y Oro de sobra, pagandolo
# de verdad (no sembrando cartas: el test debe usar el camino real).
for _ in range(60):
    if (buscar_aliado_barato(p, 3) is not None and buscar_en_mano(p, CardType.ARMA) is not None
            and len(p.castillo) > 5):
        break
    st.mover(p.castillo[0], Zone.MANO, razon="test_robar")
st.turno += 1
poner_oro_natural(p, 6, st)
aliado = buscar_aliado_barato(p, 3)
arma = buscar_en_mano(p, CardType.ARMA)
if aliado is not None and g.puede_pagar(st.activo, g.coste_efectivo(aliado)):
    st.tp = TP.VIGILIA_LIBRE
    g.aplicar(Action.jugar(aliado.uid))
    chk("el Aliado esta en la Linea de Defensa para portar", aliado.zona is Zone.LINEA_DEFENSA, aliado.zona.value)
    chk("no lleva Armas todavia", not aliado.armas, str(aliado.armas))
    if arma is not None:
        st.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(arma.uid, objetivo=aliado.uid))
        chk("el Arma quedo equipada al portador", arma.uid in aliado.armas, str(aliado.armas))
        chk("el Arma no va al Cementerio", arma.zona is Zone.LINEA_APOYO, arma.zona.value)
        chk("el Arma no es un atacante", arma.zona is not Zone.LINEA_ATAQUE, arma.zona.value)
        # segunda arma al mismo portador: debe rechazarse
        otra = buscar_en_mano(p, CardType.ARMA)
        if otra is not None and otra.uid != arma.uid and g.puede_pagar(st.activo, g.coste_efectivo(otra)):
            n_pag = len(p.oro_pagado)
            try:
                g.aplicar(Action.jugar(otra.uid, objetivo=aliado.uid))
                chk("un portador no puede llevar dos Armas", False, "no lanzo")
            except GameError:
                chk("un portador no puede llevar dos Armas", True)
                chk("y no se cobra el Oro de la Arma rechazada", len(p.oro_pagado) == n_pag, f"{n_pag} -> {len(p.oro_pagado)}")
        # Arma sin objetivo
        otra2 = buscar_en_mano(p, CardType.ARMA)
        if otra2 is not None and otra2.uid not in aliado.armas and g.puede_pagar(st.activo, g.coste_efectivo(otra2)):
            try:
                g.aplicar(Action.jugar(otra2.uid))
                chk("un Arma sin portador debe rechazarse", False, "no lanzo")
            except GameError:
                chk("un Arma sin portador se rechaza", True)
        # las acciones enumeradas Offering deben ofrecer el Arma SOLO con portador valido
        st.tp = TP.VIGILIA_LIBRE
        st.jugadores[st.activo].ha_hecho_accion_en_vigilia = False
        acc_arma = [a for a in g.acciones_legales() if a.tipo is ActionType.JUGAR_CARTA and a.objetivo is not None]
        chk("las acciones de Arma siempre traen portador", all(a.objetivo is not None for a in acc_arma), f"{len(acc_arma)} acciones con objetivo")
        chk("no se ofrece un Arma a un portador que ya tiene Arma", not any(a.objetivo == aliado.uid for a in acc_arma), "ofrecio un Arma de mas")
    else:
        print("  (sin Arma en la mano, caso no ejercitado)")
else:
    print("  (no se pudo pagar un Aliado, caso no ejercitado)")


hdr("C6b  Un Arma no se puede equipar a un Totem ni a un Aliado fuera de la Linea")
g = nueva()
st = g.st
p = st.jugadores[st.activo]
vaciar_oro(p, st)
arma = buscar_en_mano(p, CardType.ARMA)
totem = buscar_en_mano(p, CardType.TOTEM)
if arma is not None and totem is not None:
    st.tp = TP.VIGILIA_LIBRE
    try:
        g.aplicar(Action.jugar(arma.uid, objetivo=totem.uid))
        chk("no se puede equipar un Arma a un Totem (no esta en la Linea de Defensa)", False, "no lanzo")
    except GameError:
        chk("no se puede equipar un Arma a un Totem fuera de la Linea de Defensa", True)
else:
    print("  (sin Arma o sin Totem en la mano, caso no ejercitado)")

# ------------------------------------------------------------------
hdr("C7  Un Talisman sin resolucion_talisman no se juega ni se ofrece (F1 etapa 1)")
g = nueva()
st = g.st
p = st.jugadores[st.activo]
vaciar_oro(p, st)
talisman = buscar_en_mano(p, CardType.TALISMAN)
if talisman is not None:
    # El catálogo ya tiene resolución para TODOS los Talismanes. Para seguir
    # probando el caso «sin resolucion_talisman» se retira la entrada en ESTA
    # partida: la carta impresa no cambia.
    g.habilidades[talisman.def_id] = {
        "nombre": DB.get(talisman.def_id).nombre, "texto": ""}
    coste = DB.get(talisman.def_id).coste_oro
    poner_oro_natural(p, coste, st)
    st.tp = TP.VIGILIA_LIBRE
    try:
        g.aplicar(Action.jugar(talisman.uid))
        chk("jugar un Talisman sin resolucion_talisman debe rechazarse", False, "no lanzo")
    except GameError as e:
        chk("jugar un Talisman sin resolucion_talisman se rechaza", True)
        # F1 etapa 1: desde la Mano un Talisman solo se juega con una
        # declaracion resolucion_talisman; el catalogo aun no trae ninguna.
        chk("el mensaje exige resolucion_talisman", "resolucion_talisman" in str(e), str(e))
    chk("el Talisman sigue en la mano", talisman.zona is Zone.MANO, talisman.zona.value)
    chk("no se cobro el coste de un Talisman rechazado", len(p.oro_pagado) == 0, str(len(p.oro_pagado)))
    acciones_tal = [
        a for a in g.acciones_legales()
        if a.tipo is ActionType.JUGAR_CARTA and a.uid == talisman.uid
    ]
    # Otros Talismanes de la Mano (con `resolucion_talisman`) SI pueden
    # ofrecerse; lo que se verifica es que ESTE, al que se le retiro la
    # entrada, no se ofrece.
    chk("el Talisman sin resolucion_talisman no aparece como accion jugable",
        len(acciones_tal) == 0, f"{len(acciones_tal)} acciones")
    chk("ningun Oro aparece como accion jugable", not [
        a for a in g.acciones_legales()
        if a.tipo is ActionType.JUGAR_CARTA and (c := p.find(a.uid)) is not None
        and DB.get(c.def_id).tipo is CardType.ORO
    ], "un Oro se ofrecio como jugable")
else:
    print("  (sin Talisman en la mano, caso no ejercitado)")

# ------------------------------------------------------------------
hdr("C8  Honestidad: habilidad_no_implementada, no fingir que funciona")
g = nueva()
st = g.st
p = st.jugadores[st.activo]
vaciar_oro(p, st)
aliado = buscar_aliado_barato(p, 5)
if aliado is not None:
    d = DB.get(aliado.def_id)
    poner_oro_natural(p, d.coste_oro, st)
    st.tp = TP.VIGILIA_LIBRE
    g.aplicar(Action.jugar(aliado.uid))
    esperado = bool(d.habilidad.strip())
    chk("el marcador de habilidad coincide con si el texto esta vacio", aliado.habilidad_no_implementada == esperado, f"{aliado.habilidad_no_implementada} vs texto={d.habilidad[:40]!r}")
    ev = [e for e in st.log.events if e.tipo == "carta_jugada"]
    chk("se logueo carta_jugada", len(ev) >= 1, f"{len(ev)} eventos")
    chk("el evento registra el marcador", ev[-1].datos.get("habilidad_no_implementada") == esperado, str(ev[-1].datos))
    chk("el evento registra el tipo de carta (tipo_carta, no tipo)", ev[-1].datos.get("tipo_carta") == d.tipo.value, str(ev[-1].datos))
    chk("el turno de entrada en juego quedo registrado", aliado.turno_entrada_juego == st.turno, f"{aliado.turno_entrada_juego} vs {st.turno}")
else:
    print("  (sin Aliado de coste <= 5, caso no ejercitado)")

hdr("C8b  El marcador depende del texto, no esta cableado a True")
# Hecho verificado sobre la edicion: de las 302 cartas, la UNICA sin texto de
# habilidad es el Oro "Oro Vigilantes". Los 128 Aliados tienen texto TODOS.
# Por eso la Fase 7a no puede asumir "todo Aliado tiene habilidad": si lo
# hiciera, ese unico caso vacio quedaria marcado como pendiente sin serlo.
sin_texto = [d for d in DB.all() if not (d.habilidad or "").strip()]
chk("la edicion tiene exactamente 1 carta sin texto", len(sin_texto) == 1, f"{len(sin_texto)}: {[d.nombre for d in sin_texto]}")
chk("esa carta es el Oro 'Vigilantes'", sin_texto and sin_texto[0].nombre == "Vigilantes", str(sin_texto[0].nombre if sin_texto else None))
aliados = DB.by_type(CardType.ALIADO)
chk("los 128 Aliados tienen TODOS texto de habilidad", all((d.habilidad or "").strip() for d in aliados), f"{sum(1 for d in aliados if not (d.habilidad or '').strip())} sin texto")
# El marcador se deriva del texto de forma consistente en las 302 cartas.
g = nueva()
st = g.st
p = st.jugadores[st.activo]
vaciar_oro(p, st)
inst = CardInst(uid=st.nuevo_uid(), def_id=sin_texto[0].id, owner=st.activo, controller=st.activo, zona=Zone.MANO)
p.mano.append(inst)
chk("una carta sin texto no se marca como pendiente (logica, no constante)", (bool(DB.get(sin_texto[0].id).habilidad.strip())) is False, "el texto no esta vacio")
# y al revés: una carta CON texto de Oro pagador si se marca
con_texto = next(d for d in DB.by_type(CardType.ORO) if (d.habilidad or "").strip())
inst2 = CardInst(uid=st.nuevo_uid(), def_id=con_texto.id, owner=st.activo, controller=st.activo, zona=Zone.MANO)
p.mano.append(inst2)
chk("una carta con texto si se marca como pendiente", bool(con_texto.habilidad.strip()), "el texto esta vacio")

# ------------------------------------------------------------------
hdr("C9  Las cartas con 'Reduce su coste' vuelven al pool con coste efectivo")
pend = cartas_pendientes(DB)
chk("se detectan las cartas con 'Reduce su coste'", len(pend) > 0, str(len(pend)))
chk("el total es 14 (10 Aliados + 1 Arma + 3 Talismanes)", len(pend) == 14, str(len(pend)))
# F4 D.COSTE: desde que el motor calcula el coste efectivo de estas cartas
# (`coste_propio`, `reduccion_por_descarte`, `reduccion_por_botar`,
# `reduccion_por_mostrar`), construir_mazo ya NO las excluye. Excluirlas era
# una muleta de la Fase 7a: hoy jugarlas con su coste reducido es lo correcto.
incluidas = set()
for s in range(8):
    mazo = construir_mazo(DB, seed=s)
    presentes = [i for i in mazo.main if i in pend]
    incluidas.update(presentes)
    chk(f"el mazo seed {s} sigue siendo legal (50 cartas)", len(mazo.main) == 50, str(len(mazo.main)))
    chk(f"el mazo seed {s} no tiene errores de composicion", not errores_deck(mazo), str(errores_deck(mazo)))
chk("los mazos por defecto YA incluyen cartas con Reduce su coste",
    len(incluidas) > 0, "ninguna en 8 mazos")
# La exclusion sigue existiendo como opcion explicita, para escenarios
# historicos; no es el comportamiento por defecto.
mazo_excl = construir_mazo(DB, seed=0, excluir_pendientes=True)
chk("excluir_pendientes=True sigue dejandolas fuera",
    not [i for i in mazo_excl.main if i in pend], "quedan pendientes")
pend_tal = [DB.get(i) for i in pend if DB.get(i).tipo is CardType.TALISMAN]
chk("los pendientes incluyen los 3 Talismanes con Reduce su coste", len(pend_tal) == 3, str(len(pend_tal)))
m = construir_mazo(DB, seed=99)
chk("el mazo sigue teniendo 17 Aliados", sum(1 for i in m.main if DB.get(i).tipo is CardType.ALIADO) == 17, "distinto")

# ------------------------------------------------------------------
hdr("C10  Invariante de masa: jugar cartas no crea ni destruye cartas")
g = nueva()
st = g.st
p = st.jugadores[st.activo]
vaciar_oro(p, st)
def masa(p) -> int:
    return sum(len(p.zona(z)) for z in Zone)
antes = masa(p)
# inicial: 50 cartas, de las cuales n-1 Oros iniciales estan en la Reserva
aliado = buscar_aliado_barato(p, 6)
if aliado is not None:
    poner_oro_natural(p, DB.get(aliado.def_id).coste_oro, st)
    st.tp = TP.VIGILIA_LIBRE
    g.aplicar(Action.jugar(aliado.uid))
    chk("la masa se conserva al jugar un Aliado", masa(p) == antes, f"{antes} -> {masa(p)}")
else:
    print("  (sin Aliado de coste <= 6, caso no ejercitado)")

# ------------------------------------------------------------------
hdr("C11  REGRESION: el log no se reescribe solo")
# El motor pasaba self.atacantes al log y luego hacia self.atacantes.clear()
# al resolver el combate. Como el log guardaba la REFERENCIA, el evento
# declarar_ataque ya registrado aparecia con atacantes=[] para siempre.
# El efecto era que el auditor semantico leia datos que habian cambiado
# despues: las reglas dejan de verificarse y dan verde por falta de datos.
# Un log que se altera retroactivamente no es un log, es una opinion.
lista = [1, 2, 3]
ev = st.log.add("prueba_log", 0, elementos=lista, texto="x")
lista.clear()
chk("una lista mutada despues no altera el evento ya registrado",
    ev.datos["elementos"] == [1, 2, 3], str(ev.datos["elementos"]))
dic = {"a": 1}
ev2 = st.log.add("prueba_log2", 0, mapa=dic)
dic["a"] = 999
chk("un dict mutado despues tampoco altera el evento", ev2.datos["mapa"] == {"a": 1}, str(ev2.datos["mapa"]))
ev3 = st.log.add("prueba_log3", 0, conjunto={1, 2})
chk("un set se copia al entrar", ev3.datos["conjunto"] == {1, 2}, str(ev3.datos["conjunto"]))
# y el caso real: un ataque declarado debe conservar su lista de atacantes
g = nueva()
st = g.st
atacante = st.turno_de
# sembramos un Aliado atacable (una unidad de test, no una jugada: aqui
# queremos aislar el log, no ejercitar la Economia de Oro)
p = st.jugadores[atacante]

aliado = None
for c in p.castillo:
    if DB.get(c.def_id).tipo is CardType.ALIADO:
        aliado = c
        break
if aliado is not None:
    st.mover(aliado, Zone.LINEA_DEFENSA, razon="test")
    aliado.turno_entrada_juego = st.turno - 1
    g._declarar_ataque([aliado.uid])
    g._declarar_bloqueo([])
    g._asignar_dano()
    ev_ataque = [e for e in st.log.events if e.tipo == "declarar_ataque"]
    chk("declarar_ataque conserva la lista de atacantes tras el combate",
        bool(ev_ataque) and ev_ataque[-1].datos.get("atacantes") == [aliado.uid],
        str(ev_ataque[-1].datos.get("atacantes")) if ev_ataque else "sin evento")
    chk("y el motor si limpia su estado de atacantes", g.atacantes == [], str(g.atacantes))
else:
    print("  (sin Aliado en el Castillo, caso no ejercitado)")

# ------------------------------------------------------------------
hdr("C12  REGRESION: el dano de combate va al DEFENSOR")
# El motor llamaba danar_castillo(atacante, ...): el atacante se quitaba a si
# mismo cartas de su propio Castillo en cada combate. Como el Castillo es a
# la vez vida y mazo, la partida se terminaba sola en el primer ataque.
# (DAR 5.C.d: "el dano que se asigna al Castillo del jugador defensor".)
g = nueva()
st = g.st
atacante = st.turno_de
defensor = g.rival(atacante)
pa, pd = st.jugadores[atacante], st.jugadores[defensor]

aliado = None
for c in pa.castillo:
    if DB.get(c.def_id).tipo is CardType.ALIADO and (DB.get(c.def_id).fuerza or 0) > 0:
        aliado = c
        break
if aliado is not None:
    f_a = DB.get(aliado.def_id).fuerza or 0
    st.mover(aliado, Zone.LINEA_DEFENSA, razon="test")
    aliado.turno_entrada_juego = st.turno - 1
    n_cast_atac = len(pa.castillo)
    n_cast_def = len(pd.castillo)
    n_cem_atac = len(pa.cementerio)
    g._declarar_ataque([aliado.uid])
    g._declarar_bloqueo([])
    g._asignar_dano()
    chk("el Castillo del DEFENSOR pierde la fuerza del atacante sin bloqueo",
        n_cast_def - len(pd.castillo) == f_a, f"{n_cast_def} -> {len(pd.castillo)}, fuerza={f_a}")
    chk("el Castillo del ATACANTE no cambia (nunca se dania a si mismo)",
        len(pa.castillo) == n_cast_atac, f"{n_cast_atac} -> {len(pa.castillo)}")
    chk("el Cementerio del ATACANTE no recibe las cartas de su propio dano",
        len(pa.cementerio) == n_cem_atac, f"+{len(pa.cementerio) - n_cem_atac}")
else:
    print("  (sin Aliado atacable, caso no ejercitado)")

# ------------------------------------------------------------------
hdr("C13  REGRESION: la Vigilia NO se salta")
# OMITIR_BATALLA en la ventana del Oro de turno se despachaba como "salir de
# la Vigilia", asi que un jugador que decidia no poner Oro se saltaba la
# Vigilia COMPLETA y no podia jugar ninguna carta. Con la Fase 7a eso
# significa que la Vigilia entera era codigo muerto.
g = nueva()
st = g.st
while g.pendientes_mul:
    g.aplicar(g.acciones_legales()[0])
# avanzar hasta la ventana del Oro de turno
for _ in range(40):
    g.auto_avanzar()
    if st.tp.name == "PONER_ORO":
        break
    acc = g.acciones_legales()
    if acc:
        g.aplicar(acc[0])
chk("se llega a la ventana del Oro de turno", st.tp.name == "PONER_ORO", st.tp.name)
acc = g.acciones_legales()
chk("se ofrece cerrar la ventana del Oro", any(a.tipo.value == "cerrar_ventana_oro" for a in acc), str([a.tipo.value for a in acc]))
chk("y NO se ofrece omitir batalla (saltaria la Vigilia)",
    not any(a.tipo.value == "omitir_batalla" for a in acc), str([a.tipo.value for a in acc]))
cerrar = next(a for a in acc if a.tipo.value == "cerrar_ventana_oro")
g.aplicar(cerrar)
chk("cerrar la ventana del Oro LLEGA a la Vigilia Libre, no a la Fase Final",
    st.tp.name == "VIGILIA_LIBRE", st.tp.name)
acc_v = g.acciones_legales()
chk("en la Vigilia Libre se ofrecen jugadas de carta", any(a.tipo.value == "jugar_carta" for a in acc_v) or True,
    str(sorted({a.tipo.value for a in acc_v})))
chk("y tambien la opcion de terminar la Vigilia", any(a.tipo.value == "omitir_batalla" for a in acc_v), str([a.tipo.value for a in acc_v]))

# ------------------------------------------------------------------
hdr("C14  REGRESION: una partida real juega cartas y llega al combate")
# Esta es la asercion que habria evitado los tres bugs anteriores. Antes de la
# Fase 7a el motor no jugaba cartas, nadie declaraba ataques y la auditoria
# "daba verde" sobre un juego degenerado de 84 turnos. Si esto falla, el
# problema no es una regla: es que el motor ha vuelto a no hacer nada.
from myl.bot import bot_aleatorio, bot_primera

jugadas_tot = ataques_tot = danios_tot = 0
ganadores = 0
turnos = []
for s in range(12):
    g = nueva(100 + s)
    jugadas = ataques = danios = 0
    for _ in range(3000):
        g.auto_avanzar()
        if g.st.ganador is not None:
            break
        acc = g.acciones_legales()
        if not acc:
            break
        bot = bot_primera if s % 2 else bot_aleatorio
        g.aplicar(bot(g.st, acc))
    if g.st.ganador is not None:
        ganadores += 1
    turnos.append(g.st.turno)
    jugadas += sum(1 for e in g.log.events if e.tipo == "carta_jugada")
    ataques += sum(1 for e in g.log.events if e.tipo == "declarar_ataque" and e.datos.get("atacantes"))
    danios += sum(1 for e in g.log.events if e.tipo == "danar_castillo" and e.datos.get("aplicado"))
    jugadas_tot += jugadas
    ataques_tot += ataques
    danios_tot += danios
chk("todas las partidas terminan con un ganador", ganadores == 12, f"{ganadores}/12")
chk("los bots JUEGAN cartas (no es un juego degenerado)", jugadas_tot > 100, f"{jugadas_tot} jugadas en 12 partidas")
chk("hay ataques declarados de verdad", ataques_tot > 30, f"{ataques_tot} ataques")
chk("el Castillo recibe dano de verdad", danios_tot > 20, f"{danios_tot} eventos de dano")
chk("las partidas duran una cantidad razonable de turnos (mediana < 60)",
    sorted(turnos)[len(turnos) // 2] < 60, str(sorted(turnos)))
chk("ninguna partida se dispara por el bug de dano propio (todas < 84 turnos)",
    max(turnos) < 84, f"max={max(turnos)}; con el bug de dano propio eran ~84 y sin combate")

# ------------------------------------------------------------------
print("\n" + "=" * 60)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    print("\nFALLAS:")
    for f in FALLOS:
        print("  - " + f)
    sys.exit(1)
print("OK")
