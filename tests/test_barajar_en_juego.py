"""`barajar` desde la mesa: el cuarto punto de entrada, el que mas cartas toca.

43 fragmentos de la edicion, de los cuales 12 son "puedes Barajarlo" (barajarse
a uno mismo al propio mazo). El verbo `barajar` solo aceptaba origen Castillo,
Cementerio o Mano, asi que ninguno de los 43 cabia.

Las cuatro reglas del dictamen, y por que cada una cambia el codigo
--------------------------------------------------------------------
1. **Objetivo ABIERTO**: cuando el texto no dice "que controles" ni "oponente",
   la carta puede ser de cualquiera de los dos jugadores, y tambien tuya. No es
   un detalle: si solo admitiera las del rival, "Baraja hasta una carta de coste
   3 o menos" (Rafael #003) seria un efecto que no puede tocar tus propias
   cartas, y no es lo que dice.
2. **Destino RESPECTIVO**: la carta va al Castillo de SU dueno y se baraja ESE
   mazo. Es el mismo principio que el arrastre de Armas, y por el mismo motivo:
   una carta puede tener dueno de una parte y control de otra.
3. **"En juego" son 5 zonas**, no 3: las tres lineas mas la Reserva de Oro y el
   Oro Pagado. Un Arma SI cuenta, y si es su portador, el Arma va con el.
4. **Barajar ES salir del juego**, asi que respeta "No puede salir del juego"
   (5 cartas) y dispara "Cuando salga del juego" (2 cartas: #172, #257).

Lo que este archivo NO cubre
---------------------------
`mostrar` y `mirar`, que son la otra mitad del bloque. Sus reglas ya estan
dictadas (mostrar baraja SIEMPRE el Castillo del controlador; mirar NO baraja y
el jugador elige el orden) pero el verbo no existe, y sus 24 cartas se declaran
pendientes en `datos/verificacion/INVENTARIO_MOSTRAR_Y_BARAJAR.md`.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.efectos import barajar  # noqa: E402
from myl.engine import filtros as F  # noqa: E402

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


def nueva(seed: int = 43) -> Game:
    g = Game([construir_mazo(DB, seed=seed, nombre="A"),
              construir_mazo(DB, seed=seed + 1, nombre="B")],
             DB, seed=seed * 13, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def por_numero(n: str):
    return next(x for x in DB.all() if x.numero.lstrip("0") == n.lstrip("0"))


def en_juego(g: Game, jug: int, num: str, zona: Zone = Zone.LINEA_DEFENSA,
             controlador: int | None = None) -> CardInst:
    d = por_numero(num)
    c = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=jug,
                 controller=jugador_si(controlador, jug), zona=zona,
                 texto_flags=d.texto_flags)
    g.st.jugadores[jug].zona(zona).append(c)
    return c


def jugador_si(v: int | None, por_defecto: int) -> int:
    return por_defecto if v is None else v


def limpiar(g: Game) -> None:
    for p in g.st.jugadores:
        for z in (Zone.CASTILLO, Zone.MANO, Zone.CEMENTERIO, Zone.DESTIERRO,
                  Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
                  Zone.RESERVA_ORO, Zone.ORO_PAGADO):
            p.zona(z).clear()


def llenar_castillo(p, n: int, num: str, g: Game):
    d = por_numero(num)
    for _ in range(n):
        p.castillo.append(CardInst(uid=g.st.nuevo_uid(), def_id=d.id,
                                    owner=p.indice, controller=p.indice,
                                    zona=Zone.CASTILLO, texto_flags=d.texto_flags))


# ==================================================================
hdr("B6  'en juego' son las CINCO zonas, no las tres lineas")
g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
llenador = en_juego(g, 0, "133", Zone.LINEA_DEFENSA)
ataque = en_juego(g, 0, "158", Zone.LINEA_ATAQUE)
apoyo = en_juego(g, 0, "007", Zone.LINEA_APOYO)
oro_def = next(x for x in DB.by_type(CardType.ORO))
reserva = CardInst(uid=g.st.nuevo_uid(), def_id=oro_def.id, owner=0, controller=0,
                   zona=Zone.RESERVA_ORO, texto_flags=oro_def.texto_flags)
p0.reserva_oro.append(reserva)
pagado = CardInst(uid=g.st.nuevo_uid(), def_id=oro_def.id, owner=0, controller=0,
                  zona=Zone.ORO_PAGADO, texto_flags=oro_def.texto_flags)
p0.oro_pagado.append(pagado)
barajadas = barajar(g, 0, 5, objetivo="en_juego", filtro=F.tipo("Aliado"))
chk("las 3 lineas + los Oros son 5 candidatas a la vez", len(barajadas) == 3,
    str(len(barajadas)))
chk("las tres lineas se barajan", all(
    c.zona is Zone.CASTILLO for c in (llenador, ataque, apoyo)),
    str([c.zona.value for c in (llenador, ataque, apoyo)]))
# Y con filtro de Oros, los dos Oros tambien salen
g = nueva()
limpiar(g)
p0 = g.st.jugadores[0]
r1 = CardInst(uid=g.st.nuevo_uid(), def_id=oro_def.id, owner=0, controller=0,
              zona=Zone.RESERVA_ORO, texto_flags=oro_def.texto_flags)
p0.reserva_oro.append(r1)
r2 = CardInst(uid=g.st.nuevo_uid(), def_id=oro_def.id, owner=0, controller=0,
              zona=Zone.ORO_PAGADO, texto_flags=oro_def.texto_flags)
p0.oro_pagado.append(r2)
salidas = barajar(g, 0, 2, objetivo="en_juego", filtro=F.tipo("Oro"))
chk("la Reserva de Oro y el Oro Pagado tambien son 'en juego'",
    r1.zona is Zone.CASTILLO and r2.zona is Zone.CASTILLO,
    f"{r1.zona.value} / {r2.zona.value}")

# ==================================================================
hdr("B7  objetivo ABIERTO: tambien puedo barajar MI carta")
# Rafael #003: "Baraja hasta una carta de coste 3 o menos". No dice "que
# controles" ni "oponente", asi que la carta puede ser de cualquiera de los dos.
g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
mio = en_juego(g, 0, "133")
suyo = en_juego(g, 1, "133")
barajar(g, 0, 1, objetivo="en_juego", filtro=F.tipo("Aliado"))
chk("con 2 candidatos y 1 pedido, PREGUNTA", len(g.elecciones) == 1, str(g.elecciones))
if g.elecciones:
    g.aplicar(Action.elegir_cartas([mio.uid]))
chk("puedo elegir MI propia carta y se baraja", mio.zona is Zone.CASTILLO,
    mio.zona.value)
chk("la del rival NO se toca si no la elijo", suyo.zona is Zone.LINEA_DEFENSA,
    suyo.zona.value)
# Y al reves
g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
mio2 = en_juego(g, 0, "133")
suyo2 = en_juego(g, 1, "133")
barajar(g, 0, 1, objetivo="en_juego", filtro=F.tipo("Aliado"))
if g.elecciones:
    g.aplicar(Action.elegir_cartas([suyo2.uid]))
chk("y puedo elegir la del RIVAL", suyo2.zona is Zone.CASTILLO, suyo2.zona.value)
chk("la mia se queda en mesa", mio2.zona is Zone.LINEA_DEFENSA, mio2.zona.value)

# ==================================================================
hdr("B8  destino RESPECTIVO: cada carta va al mazo de SU dueno")
# 08_glosario.md:40-42. Es el mismo principio que el arrastre de Armas: dueno y
# controlador pueden ser jugadores distintos.
g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
llenar_p1 = [en_juego(g, 1, "133") for _ in range(8)]
llenar_p0 = [en_juego(g, 0, "133") for _ in range(8)]
# Se eligen las DOS de P1, de entre todas las candidatas
barajar(g, 0, 2, objetivo="en_juego", filtro=F.tipo("Aliado"))
if g.elecciones:
    g.aplicar(Action.elegir_cartas([llenar_p1[0].uid, llenar_p1[1].uid]))
chk("las 2 de P1 van al Castillo de P1",
    all(c.zona is Zone.CASTILLO for c in llenar_p1[:2]),
    str([c.zona.value for c in llenar_p1[:2]]))
chk("y no han entrado en el Castillo de P0",
    all(c.zona is Zone.LINEA_DEFENSA for c in llenar_p0),
    "una carta ajena se coló en mi mazo")

# Y una carta de P0 CONTROLADA por P1: al barajarla, va al mazo de P0
g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
prestada = en_juego(g, 0, "133", Zone.LINEA_DEFENSA, controlador=1)
p0.linea_defensa.remove(prestada)
p1.linea_defensa.append(prestada)
barajar(g, 0, 1, objetivo="en_juego", filtro=F.tipo("Aliado"))
if g.elecciones:
    g.aplicar(Action.elegir_cartas([prestada.uid]))
chk("una carta de P0 controlada por P1 va al Castillo de P0 (su dueno)",
    prestada.zona is Zone.CASTILLO and prestada in p0.castillo,
    "acabo en el Castillo equivocado")

# ==================================================================
hdr("B9  un Arma SI se puede barajar, y el portador SOBREVIVE")
g = nueva()
limpiar(g)
p0 = g.st.jugadores[0]
aliado = en_juego(g, 0, "133")
arma_def = next(x for x in DB.by_type(CardType.ARMA))
arma = CardInst(uid=g.st.nuevo_uid(), def_id=arma_def.id, owner=0, controller=0,
                zona=Zone.LINEA_APOYO, texto_flags=arma_def.texto_flags)
p0.linea_apoyo.append(arma)
aliado.armas.append(arma.uid)
barajar(g, 0, 1, objetivo="en_juego", filtro=F.tipo("Arma"))
chk("el Arma va a su mazo", arma.zona is Zone.CASTILLO, arma.zona.value)
chk("el Aliado portador SIGUE EN MESA", aliado.zona is Zone.LINEA_DEFENSA,
    aliado.zona.value)
chk("simplemente queda desarmado", not aliado.armas, str(aliado.armas))

# ==================================================================
hdr("B10  si barajo al PORTADOR, el Arma va con el (Regla de Arrastre)")
# "un Arma no puede existir en juego flotando sin un portador valido"
# (08_glosario.md:406-407). Asi que el Arrastre lo resuelve solo: la misma logica
# que lleva al Cementerio o al Destierro lo lleva al Castillo.
g = nueva()
limpiar(g)
p0 = g.st.jugadores[0]
aliado2 = en_juego(g, 0, "133")
arma2 = CardInst(uid=g.st.nuevo_uid(), def_id=arma_def.id, owner=0, controller=0,
                 zona=Zone.LINEA_APOYO, texto_flags=arma_def.texto_flags)
p0.linea_apoyo.append(arma2)
aliado2.armas.append(arma2.uid)
barajar(g, 0, 1, objetivo="en_juego", filtro=F.tipo("Aliado"))
if g.elecciones:
    g.aplicar(Action.elegir_cartas([aliado2.uid]))
chk("el Aliado va a su mazo", aliado2.zona is Zone.CASTILLO, aliado2.zona.value)
chk("y el Arma va CON el, no se queda flotando", arma2.zona is Zone.CASTILLO,
    arma2.zona.value)
chk("el Aliado se queda sin Armas", not aliado2.armas, str(aliado2.armas))
chk("el mazo tiene las dos", len(p0.castillo) == 2, str(len(p0.castillo)))

# ==================================================================
hdr("B11  'No puede salir del juego' protege del barajado (5 cartas)")
# #085 Cam, #134 Azrael, #151 Azi Demoniaco, #213 Salmon, #244 Altar de Moloch.
# Y la caducidad va por TURNO, no con un booleano: el texto siempre dice "hasta
# tu proximo turno", y con un booleano basta olvidarse de apagarlo una vez para
# que la proteccion sea permanente.
g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
protegido = en_juego(g, 0, "133")
normal = en_juego(g, 0, "133")
protegido.no_puede_salir_hasta_turno = g.st.turno + 1
chk("con la proteccion activa, no puede salir del juego",
    not g.st.puede_salir_del_juego(protegido), "se puede")
# LA REGLA CAMBIO, y esta asercion era la que la codificaba mal.
# Decia: "el protegido NI SIQUIERA es candidato", y el filtro de candidatas
# hacia que eso fuera cierto. NO lo es: una carta protegida es un OBJETIVO
# VALIDO, se elige, y al resolver el efecto falla SOBRE ELLA sin sustituirla por
# otra. "Tambien podrias seleccionar una carta Indesterrable, en cuyo caso no
# desterrarias nada ni robarias cartas, pero se resolvera el efecto mas de un
# 0%" (08_glosario.md:639-641).
# Filtrarla hacia que la proteccion fuera MAS FUERTE de lo que dice: el jugador
# perderia un objetivo en vez de perder un efecto.
barajar(g, 0, 1, objetivo="en_juego", filtro=F.tipo("Aliado"))
pend = g.elecciones[-1] if g.elecciones else None
chk("el protegido SI se ofrece como candidato: es un objetivo valido",
    pend is not None and protegido.uid in pend.candidatos,
    f"elec={g.elecciones}")
chk("por eso ahora SI hay eleccion: 2 candidatas y se pide 1",
    pend is not None, "no abrio eleccion")
if pend:
    g.aplicar(Action.elegir_cartas([protegido.uid]))
chk("al elegir el protegido, el efecto falla sobre el y NO se mueve",
    protegido.zona is Zone.LINEA_DEFENSA, protegido.zona.value)
chk("y el normal se queda donde estaba: no se sustituye por el",
    normal.zona is Zone.LINEA_DEFENSA, normal.zona.value)
# Y la proteccion CADUCA al volver a empezar su turno
g.st.turno = protegido.no_puede_salir_hasta_turno
chk("al volver su turno, ya puede salir del juego",
    g.st.puede_salir_del_juego(protegido), "sigue protegido")
barajar(g, 0, 1, objetivo="en_juego", filtro=F.tipo("Aliado"))
if g.elecciones:
    g.aplicar(Action.elegir_cartas([protegido.uid]))
chk("y ahora si se baraja", protegido.zona is Zone.CASTILLO, protegido.zona.value)
chk("y el otro tambien, si le toca", normal.zona in (Zone.LINEA_DEFENSA, Zone.CASTILLO),
    normal.zona.value)

# ==================================================================
hdr("B12  barajar ES salir del juego: dispara 'Cuando salga del juego'")
# Solo dos cartas lo tienen (#172 Garras de Demonio, #257 Carcosa) y las dos
# castigan al oponente. Si el motor no lo tiene, no disparan nunca: sus cartas no
# se destruyen ni se destierran, se barajan.
from myl.engine.triggers import Disparador  # noqa: E402

g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
saliendo = en_juego(g, 0, "133")
g.registro.registrar(saliendo.uid, Disparador(
    evento="salida", clave="salida:bota2",
    verbos=("botar",), params={"n": 2, "a": "rival"}))
llenar_castillo(p1, 10, "133", g)      # sin mazo rival, "bota 2" no se nota
n_cast1 = len(p1.castillo)
barajar(g, 0, 1, objetivo="en_juego", filtro=F.tipo("Aliado"))
if g.elecciones:
    g.aplicar(Action.elegir_cartas([saliendo.uid]))
chk("la carta se baraja", saliendo.zona is Zone.CASTILLO, saliendo.zona.value)
chk("y 'Cuando salga del juego' DISPARA (el rival bota 2)",
    len(p1.castillo) == n_cast1 - 2, f"{n_cast1} -> {len(p1.castillo)}")
chk("queda registrado el motivo de la salida",
    any(e.tipo == "salida_dispara" for e in g.st.log.events), "sin evento")
# Y si la proteccion bloquea, no hay salida y por tanto no hay disparador
g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
bloqueada = en_juego(g, 0, "133")
g.registro.registrar(bloqueada.uid, Disparador(
    evento="salida", clave="salida:bota2",
    verbos=("botar",), params={"n": 2, "a": "rival"}))
bloqueada.no_puede_salir_hasta_turno = g.st.turno + 5
llenar_castillo(p1, 10, "133", g)
# Una segunda carta DESPROTEGIDA, para que haya eleccion de verdad: con una sola
# candidata y n=1 no hay ambiguedad y el verbo va por la via directa, donde la
# proteccion tambien se respeta. Las dos rutas tienen que impedir la salida.
libre = en_juego(g, 0, "133")
n_cast1b = len(p1.castillo)
barajar(g, 0, 1, objetivo="en_juego", filtro=F.tipo("Aliado"))
pend12 = g.elecciones[-1] if g.elecciones else None
chk("con la proteccion activa, la carta sigue siendo CANDIDATA",
    pend12 is not None and bloqueada.uid in pend12.candidatos,
    str(g.elecciones))
if pend12:
    g.aplicar(Action.elegir_cartas([bloqueada.uid]))
chk("al elegir la protegida, NO se baraja",
    bloqueada.zona is Zone.LINEA_DEFENSA, bloqueada.zona.value)
chk("y el disparador NO dispara (no hubo salida)",
    len(p1.castillo) == n_cast1b, f"{n_cast1b} -> {len(p1.castillo)}")
# Y la via directa (sin eleccion) respeta lo mismo: pide 2 y solo hay 2
barajar(g, 0, 2, objetivo="en_juego", filtro=F.tipo("Aliado"))
chk("y por la via DIRECTA tampoco sale: la libre si, la protegida no",
    libre.zona is Zone.CASTILLO and bloqueada.zona is Zone.LINEA_DEFENSA,
    f"libre={libre.zona.value} bloqueada={bloqueada.zona.value}")

# ==================================================================
hdr("B12b  cantidad cero en juego: no mueve, elige ni mezcla")
g = nueva()
limpiar(g)
p0 = g.st.jugadores[0]
cero = en_juego(g, 0, "133")
antes_castillo = [c.uid for c in p0.castillo]
g.st.log.clear()
r_cero = barajar(g, 0, n=0, objetivo="en_juego", filtro=F.tipo("Aliado"))
chk("Barajar 0 en juego conserva la carta presente", r_cero == []
    and cero.zona is Zone.LINEA_DEFENSA, cero.zona.value)
chk("Barajar 0 en juego no abre elección", not g.elecciones,
    str(g.elecciones))
chk("Barajar 0 en juego no revuelve el Castillo",
    [c.uid for c in p0.castillo] == antes_castillo
    and not [e for e in g.st.log.events if e.tipo == "barajar_castillo"],
    str([e.datos for e in g.st.log.events if e.tipo == "barajar_castillo"]))

# ==================================================================
hdr("B13  la zona nueva 'en_juego' es la MISMA lista que para Destruir")
from myl.engine.efectos import ZONAS_DESTRUIBLES, ZONAS_EN_JUEGO  # noqa: E402

chk("las dos listas son la misma (no pueden divergir en silencio)",
    ZONAS_DESTRUIBLES == ZONAS_EN_JUEGO, f"{ZONAS_DESTRUIBLES} vs {ZONAS_EN_JUEGO}")
chk("y son las 5 zonas de la regla (02_zonas.md:4-5)",
    len(ZONAS_EN_JUEGO) == 5, str(len(ZONAS_EN_JUEGO)))

# ==================================================================
hdr("B14  VERBOS: Mostrar y Mirar tienen contratos distintos")
g = nueva()
from myl.engine.efectos import EFECTOS  # noqa: E402
chk("hay verbo 'mostrar' para revelar publicamente", "mostrar" in EFECTOS,
    str(sorted(EFECTOS)))
chk("hay verbo 'mirar' para información privada", "mirar" in EFECTOS,
    str(sorted(EFECTOS)))
print("  (Mostrar revela públicamente y puede barajar; Mirar es privado y no baraja)")

# ==================================================================
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print(f"  - {f}")
    raise SystemExit(1)
print("OK: barajar desde la mesa, con objetivo abierto y destino respectivo")
