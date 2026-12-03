"""El Bandido Egipcio #127: buscar 2 Oros, y la restriccion de "no activar".

Este archivo se reescribio entero tras un hallazgo. El texto de la carta en la
base de datos estaba mal, y no era una ambiguedad: era otra regla.

  DB (incorrecto):  "Los Oros no disparan sus habilidades al entrar en juego."
  Carta impresa:    "Los jugadores no pueden activar habilidades de Oros que
                     controlan."

La diferencia no es de redaccion, es de MECANICA, y va justo en la palabra que
mas se leeria de un vistazo:

  - "no disparan" prohibe habilidades DISPARADAS. Un Oro que entra en juego con el
    Bandido en la mesa sigue disparando su "cuando entra en juego".
  - "no pueden ACTIVAR" prohibe habilidades ACTIVADAS, y el ambito es "de Oros que
    controlan": las que controls TU, no las que controls tu rival.

El alcance sigue siendo los Oros de los dos jugadores, porque cada jugador tiene
prohibidas las de los suyos. Pero lo que se prohibe es la ACTIVACION.

Por eso la restriccion lleva un campo ``prohibe`` y se comprueba en DOS sitios
distintos: en ``puede_activar_habilidad`` y en el despacho de disparos. Si se
comprobara en un solo sitio, esta carta silenciaria a los 14 Oros con ETB del pool
y eso no es lo que dice la carta. Estos tests separan los dos casos a proposito.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action,  CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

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


def nueva(seed: int = 55) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"), construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 11, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def num(n: str):
    return next(x for x in DB.all() if str(x.numero).lstrip("0").zfill(3) == n)


def poner(g: Game, jug: int, def_id: int, zona: Zone, 注册: bool = True) -> CardInst:
    """Coloca una carta en una zona PASANDO POR EL MOTOR.

    No se puede hacer con un ``append`` a pelo. El registro de disparadores vive
    en ``registrar_habilidades_de``, que se invoca cuando la carta ENTRA en
    juego. Una carta metida a mano en la Linea de Defensa esta en juego pero no
    tiene ningun disparador registrado, asi que su "cuando ataca" no dispara
    nunca. El sintoma parece un bug de la carta cuando es un atajo del test.
    """
    inst = CardInst(uid=g.st.nuevo_uid(), def_id=def_id, owner=jug, controller=jug,
                    zona=zona, texto_flags=DB.get(def_id).texto_flags)
    g.st.jugadores[jug].zona(zona).append(inst)
    if 注册:
        g.registrar_habilidades_de(inst)
    return inst


def vaciar_castillos(g: Game) -> None:
    """Vacia los Castillos: el mazo inicial viene con 45 cartas por jugador, asi
    que un test que pone "4 Oros" y despues comprueba que quedan 2 esta midiendo
    el mazo, no el efecto."""
    for j in (0, 1):
        g.st.jugadores[j].castillo.clear()


def oro_id() -> int:
    return next(x.id for x in DB.by_type(CardType.ORO))


# ==================================================================
hdr("0  El texto de la carta en la base de datos es el IMPRESO")
d127 = num("127")
texto = " ".join((d127.habilidad or "").split())
chk('la ultima clausula es "no pueden activar habilidades de Oros que controlan"',
    "no pueden activar habilidades de Oros que controlan" in texto, texto[-100:])
chk("y NO esta la version inventada que tenia antes",
    "no disparan sus habilidades" not in texto, texto[-100:])
chk("Fuerza 3, coste 1, Guerrero: coincide con la imagen",
    d127.fuerza == 3 and d127.coste_oro == 1 and d127.raza_slug == "guerrero",
    f"F={d127.fuerza} C={d127.coste_oro} R={d127.raza_slug}")

# ==================================================================
hdr("1  Buscar 2 Oros en el Castillo RIVAL, en el ETB y en cada ataque")
g = nueva()
vaciar_castillos(g)
bandido = poner(g, 0, d127.id, Zone.LINEA_DEFENSA)
bandido.turno_entrada_juego = g.st.turno - 1
for _ in range(4):
    poner(g, 1, oro_id(), Zone.CASTILLO, 注册=False)
p1 = g.st.jugadores[1]
n_cem = len(p1.cementerio)
chk("el Castillo rival tiene 4 Oros", len(p1.castillo) == 4, str(len(p1.castillo)))

g.st.turno_de = 0
g.st.activo = 0
g._declarar_ataque([bandido.uid])
# "Busca 2 Oros" con 4 candidatos ABRE ELECCION: los objetivos se seleccionan al
# declarar la carta (DAR 6 Paso A), y "al azar" es la variante ciega, que aqui no
# aparece. Antes este test comprobaba que 2 Oros se fueran al Cementerio sin mas,
# y pasaba solo porque el motor NO abria eleccion; cuando la abrió, el efecto se
# quedó a medias y el test tiene que resolverla.
if g.elecciones:
    chk("'Busca 2 Oros' con 4 candidatos abre eleccion", True, "")
    g.aplicar(Action.elegir_cartas(list(g.elecciones[0].candidatos[:2])))
chk("el ataque lleva 2 Oros al Cementerio rival",
    len(p1.cementerio) == n_cem + 2, f"{n_cem} -> {len(p1.cementerio)}")
chk("y quedan 2 en el Castillo", len(p1.castillo) == 2, str(len(p1.castillo)))

g.st.mover(bandido, Zone.LINEA_DEFENSA, razon="fin_combate")
bandido.turno_entrada_juego = g.st.turno - 1
g.st.turno_de = 0
g.st.activo = 0
g._declarar_ataque([bandido.uid])
if g.elecciones:
    g.aplicar(Action.elegir_cartas(list(g.elecciones[0].candidatos[:2])))
chk("el SEGUNDO ataque lleva los otros 2: no hay limite de una vez por turno",
    len(p1.cementerio) == n_cem + 4, f"{n_cem} -> {len(p1.cementerio)}")
chk("el Castillo rival queda sin Oros", len(p1.castillo) == 0, str(len(p1.castillo)))
chk("se dispararon 2 veces en total",
    len([e for e in g.st.log.events if e.tipo == "ataque_dispara"]) == 2)
# ECL-011 P2: la disparada sin marcador tiene el defecto de DAR 7.5 (una vez por
# turno por copia), asi que el ataque SI deja constancia del uso en la copia.
chk("y la habilidad queda marcada como usada (defecto 7.5, por copia)",
    bandido.habilidades_usadas.get("ataque:busca2_oro_rival") is not None,
    str(dict(bandido.habilidades_usadas)))

# ==================================================================
hdr("2  Bloqueado tambien dispara: atacar no es hacer dano")
g = nueva()
vaciar_castillos(g)
bandido = poner(g, 0, d127.id, Zone.LINEA_DEFENSA)
bandido.turno_entrada_juego = g.st.turno - 1
for _ in range(2):
    poner(g, 1, oro_id(), Zone.CASTILLO, 注册=False)
p1 = g.st.jugadores[1]
n_cem = len(p1.cementerio)
bloq = poner(g, 1, next(x.id for x in DB.by_type(CardType.ALIADO) if x.fuerza), Zone.LINEA_DEFENSA)
bloq.turno_entrada_juego = g.st.turno - 1
g.st.turno_de = 0
g.st.activo = 0
g._declarar_ataque([bandido.uid])
g._declarar_bloqueo([(bloq.uid, bandido.uid)])
if g.elecciones:
    chk("el ataque ofrece elegir los 2 Oros del Castillo rival", True, "")
    g.aplicar(Action.elegir_cartas(list(g.elecciones[0].candidatos)))
chk("el ataque quedo bloqueado y aun asi los 2 Oros fueron al Cementerio",
    len(p1.cementerio) == n_cem + 2, f"{n_cem} -> {len(p1.cementerio)}")

# ==================================================================
hdr("3  La restriccion: los Oros EN JUEGO no pueden ACTIVAR sus habilidades")
# Tetramorfo (#212) es un Oro con ETB ("Roba una carta") Y con activada ("Una vez
# en tu turno, Desterrar..."). Es el caso que separa las dos cosas.
g = nueva()
bandido = poner(g, 0, d127.id, Zone.LINEA_DEFENSA)
oro_propio = poner(g, 0, num("212").id, Zone.RESERVA_ORO)
oro_rival = poner(g, 1, num("212").id, Zone.RESERVA_ORO)
chk("la restriccion esta activa",
    any(r.clave == "restr:bandido_no_activar_oros" for r in C.restricciones_activas(g)),
    str([r.clave for r in C.restricciones_activas(g)]))
chk("y declara que prohibe ACTIVAR, no disparar",
    C.restricciones_activas(g)[0].prohibe == "activar",
    C.restricciones_activas(g)[0].prohibe)

puede_p, mot_p = g.puede_activar_habilidad(oro_propio, "activada:desterrar")
chk("un Oro PROPIO no puede activar su habilidad", not puede_p, mot_p)
puede_r, mot_r = g.puede_activar_habilidad(oro_rival, "activada:desterrar")
chk("y un Oro del RIVAL tampoco (cada uno no puede activar los suyos)", not puede_r, mot_r)
chk("el motivo nombra la carta que lo prohibe, para poder diagnosticar",
    "Bandido" in mot_p, mot_p)
chk("el motivo es util: dice que es una restriccion y de donde viene",
    "restr:bandido_no_activar_oros" in mot_p and "No puedes activar" in mot_p, mot_p)

# Sin el Bandido, un Oro si puede activar.
g2 = nueva()
oro_solo = poner(g2, 0, num("212").id, Zone.RESERVA_ORO)
puede_s, mot_s = g2.puede_activar_habilidad(oro_solo, "activada:desterrar")
chk("sin el Bandido, el mismo Oro si puede activar", puede_s, mot_s)

# ==================================================================
hdr("4  La restriccion NO toca las habilidades DISPARADAS (este era el error)")
g = nueva()
bandido = poner(g, 0, d127.id, Zone.LINEA_DEFENSA)
oro = poner(g, 0, num("212").id, Zone.RESERVA_ORO)
puede, mot = C.puede_disparar_habilidades(g, oro)
chk("un Oro bajo el Bandido SIGUE pudiendo disparar su 'cuando entra en juego'",
    puede, mot)
chk("porque la restriccion prohibe activar, no disparar",
    not C.restricciones_sobre(g, oro, "disparar"), "hay una restriccion de disparo")

# Y el efecto real: poner un Oro en juego con el Bandido en la mesa SI roba.
st = g.st
st.turno_de = 0
st.activo = 0
p0 = g.st.jugadores[0]
n_mano = len(p0.mano)
oro2 = poner(g, 0, num("212").id, Zone.MANO, 注册=False)
p0.oro_puesto_este_turno = False
p0.ha_hecho_accion_en_vigilia = False
st.tp = TP.PONER_ORO
g._poner_oro(0, oro2.uid)
# #272/#290 Sacrificio Solar puede cancelar la habilidad de una carta de coste
# 0: el Paso D se abre y hay que pasarlo para que el ETB resolver.
while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
    g.aplicar(Action.no_responder())
chk("el Oro entro en la Reserva", oro2.zona is Zone.RESERVA_ORO, oro2.zona.value)
chk("y su ETB robo 1 carta, con el Bandido en la mesa",
    len(p0.mano) == n_mano + 1, f"{n_mano} -> {len(p0.mano)} (esperado {n_mano + 1})")
ev = [e for e in st.log.events if e.tipo == "etb_dispara" and e.datos.get("carta") == oro2.uid]
chk("y el log NO lo marca como suprimido",
    ev and ev[-1].datos.get("suprimida") is False, str(ev[-1].datos) if ev else "sin evento")

# ==================================================================
hdr("5  Los Oros que NO estan en juego no se ven afectados")
g = nueva()
poner(g, 0, d127.id, Zone.LINEA_DEFENSA)
oro_cem = poner(g, 0, num("212").id, Zone.CEMENTERIO, 注册=False)
oro_cast = poner(g, 0, num("212").id, Zone.CASTILLO, 注册=False)
oro_res = poner(g, 0, num("212").id, Zone.RESERVA_ORO, 注册=False)
oro_pag = poner(g, 0, num("212").id, Zone.ORO_PAGADO, 注册=False)
chk("un Oro en el Cementerio no esta en juego: puede activar",
    C.puede_activar_habilidades(g, oro_cem)[0], "Cementerio")
chk("uno en el Castillo tampoco", C.puede_activar_habilidades(g, oro_cast)[0], "Castillo")
chk("uno en la Reserva si esta en juego: no puede activar",
    not C.puede_activar_habilidades(g, oro_res)[0], "Reserva")
chk("y uno en el Oro Pagado tampoco", not C.puede_activar_habilidades(g, oro_pag)[0], "Oro Pagado")

# ==================================================================
hdr("6  Al salir de juego, la restriccion se apaga sola")
g = nueva()
b = poner(g, 0, d127.id, Zone.LINEA_DEFENSA)
oro = poner(g, 0, num("212").id, Zone.RESERVA_ORO, 注册=False)
chk("con el Bandido en juego el Oro no puede activar",
    not g.puede_activar_habilidad(oro, "activada:desterrar")[0])
g.st.mover(b, Zone.CEMENTERIO, razon="prueba")
chk("al salir de juego la restriccion desaparece, sin limpieza manual",
    # (Los Siete Sellos #114, Oro Inicial de un mazo, trae su propia restriccion.)
    not [r for r in C.restricciones_activas(g) if "siete_sellos" not in r.clave],
    str([r.clave for r in C.restricciones_activas(g)]))
chk("y el Oro vuelve a poder activar",
    g.puede_activar_habilidad(oro, "activada:desterrar")[0], "sigue sin poder activar")

# ==================================================================
hdr("7  La restriccion no alcanza a los Aliados ni a los Totemes")
g = nueva()
poner(g, 0, d127.id, Zone.LINEA_DEFENSA)
aliado = poner(g, 0, num("073").id, Zone.LINEA_DEFENSA, 注册=False)
chk("un Aliado puede activar normalmente", C.puede_activar_habilidades(g, aliado)[0], "Aliado")
totem = next((x for x in DB.by_type(CardType.TOTEM)), None)
if totem is not None:
    t = poner(g, 0, totem.id, Zone.LINEA_DEFENSA, 注册=False)
    chk("un Totem tambien", C.puede_activar_habilidades(g, t)[0], "Totem")

# ==================================================================
hdr("8  Honestidad sobre el estado de la carta")
prog = g.habilidades[d127.id]
chk("el ETB y el ataque estan completos", prog["completo"] is True)
chk("y la CARTA tambien: la restriccion de activar ya se consulta en el motor",
    prog["completo_carta"] is True, str(prog.get("completo_carta")))
chk("y el pendiente lo explica", len(prog.get("pendiente", "")) > 80,
    prog.get("pendiente", "")[:60])
chk("el programa declara 2 disparadores y 1 restriccion",
    len(prog["programa"]) == 2 and len(prog["restricciones"]) == 1,
    f"{len(prog['programa'])} disparadores, {len(prog['restricciones'])} restricciones")

# ==================================================================
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print("  - " + f)
    sys.exit(1)
print("OK: #127 busca 2 Oros al entrar y al atacar, y prohibe ACTIVAR los Oros en juego")
