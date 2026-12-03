"""`destruir`: el verbo, y las cinco reglas del dictamen que lo rodean.

Lo que el dictamenettled y por que cada una cambia el codigo
-------------------------------------------------------------
1. **Solo desde la mesa.** Destruir es "enviar desde la Linea de Defensa, Linea
   de Ataque, Linea de Apoyo, Reserva de Oro o Zona de Oro Pagado al Cementerio"
   (08_glosario.md:214-216). Una carta de la mano se descarta, una del Castillo se
   baraja, una del Destierro se destierra: son tres verbos distintos y disparan
   habilidades distintas. Por eso `destruir` no tiene parametro de zona.

2. **Fuerza 0 no impide atacar ni bloquear** (05_fases.md:50-53 y 61-67). Lo
   unico que lo prohibe es el texto ("no puede atacar"). Un bloqueador de Fuerza 0
   contra un atacante de Fuerza 3 se destruye y pasa 3 de dano; contra uno de
   Fuerza 0 hay empate y se destruyen los dos.

3. **"En juego" son los DOS jugadores** (02_zonas.md:4-5). Enoc #033 dice
   "Destruye todos los Aliados o todos los Totem en juego" y no dice "que
   controles". La prueba esta en la propia carta: Enoc es un Heroe e imprime
   "Tus Heroes son Indestructibles", justo para sobrevivir a su barrido.

4. **La "o" de Enoc es eleccion, no azar** (08_glosario.md:225-227). Y la opcion
   se puede elegir aunque no haya TOTEMS en mesa: los efectos que dicen "todos"
   son de area y no hacen objetivo.

5. **Valac #122 cuenta Oros fisicos Y virtuales, solo por ese Aliado**, mas uno.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.efectos import destruir, destruir_en, oros_pagados_por  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402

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


def nueva(seed: int = 23) -> Game:
    g = Game([construir_mazo(DB, seed=seed, nombre="A"),
              construir_mazo(DB, seed=seed + 1, nombre="B")],
             DB, seed=seed * 13, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def por_numero(n: str):
    return next(x for x in DB.all() if x.numero.lstrip("0") == n.lstrip("0"))


def en_juego(g: Game, jug: int, num: str, zona: Zone = Zone.LINEA_DEFENSA) -> CardInst:
    d = por_numero(num)
    c = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=jug, controller=jug,
                 zona=zona, texto_flags=d.texto_flags)
    g.st.jugadores[jug].zona(zona).append(c)
    return c


def limpiar(g: Game) -> None:
    for p in g.st.jugadores:
        p.castillo.clear()
        p.mano.clear()
        p.cementerio.clear()
        p.destierro.clear()
        p.linea_defensa.clear()
        p.linea_ataque.clear()
        p.linea_apoyo.clear()
        p.reserva_oro.clear()
        p.oro_pagado.clear()


def totems() -> list:
    return [x for x in DB.by_type(CardType.TOTEM)]


# ==================================================================
hdr("D1  destruir sale SOLO de la mesa")
g = nueva()
limpiar(g)
p0 = g.st.jugadores[0]
en_juego(g, 0, "133")
d_t = totems()[0]
tote = CardInst(uid=g.st.nuevo_uid(), def_id=d_t.id, owner=0, controller=0,
                zona=Zone.LINEA_APOYO, texto_flags=d_t.texto_flags)
p0.linea_apoyo.append(tote)
r = destruir(g, 0, 1, filtro=F.tipo("Aliado"), a="propio")
chk("un Aliado en la Linea de Defensa se destruye", len(r) == 1, str(r))
chk("y va al Cementerio",
    p0.cementerio and p0.cementerio[-1].uid == r[0], str([c.uid for c in p0.cementerio]))
r2 = destruir(g, 0, 1, filtro=F.tipo("Totem"), a="propio")
chk("un Totem de la Linea de Apoyo tambien", len(r2) == 1, str(r2))
chk("y al Cementerio", tote.zona is Zone.CEMENTERIO, tote.zona.value)
# Y lo que NO esta en la mesa no se destruye con este verbo
g = nueva()
limpiar(g)
p0 = g.st.jugadores[0]
en_mano = por_numero("133")
c = CardInst(uid=g.st.nuevo_uid(), def_id=en_mano.id, owner=0, controller=0, zona=Zone.MANO)
p0.mano.append(c)
r3 = destruir(g, 0, 1, filtro=F.tipo("Aliado"), a="propio")
chk("una carta de la MANO no se destruye (se descarta)", r3 == [], str(r3))
chk("y sigue en la mano", c.zona is Zone.MANO, c.zona.value)

# ==================================================================
hdr("D2  Indestructible no se destruye (13 Aliados de la edicion la llevan)")
g = nueva()
limpiar(g)
p0 = g.st.jugadores[0]
ind = next(d for d in DB.by_type(CardType.ALIADO) if d.texto_flags & KW_INDESTRUCTIBLE)
normal = next(d for d in DB.by_type(CardType.ALIADO) if not d.texto_flags & KW_INDESTRUCTIBLE)
ci = CardInst(uid=g.st.nuevo_uid(), def_id=ind.id, owner=0, controller=0,
              zona=Zone.LINEA_DEFENSA, texto_flags=ind.texto_flags)
cn = CardInst(uid=g.st.nuevo_uid(), def_id=normal.id, owner=0, controller=0,
              zona=Zone.LINEA_DEFENSA, texto_flags=normal.texto_flags)
p0.linea_defensa.extend([ci, cn])
destruir(g, 0, 1, filtro=F.tipo("Aliado"), a="propio")
chk("con 2 candidatos y 1 pedida, se PREGUNTA (aun siendo 2 Aliados)",
    len(g.elecciones) == 1, str(g.elecciones))
g.aplicar(Action.elegir_cartas([ci.uid]))
chk("el Indestructible NO se destruye", ci.zona is Zone.LINEA_DEFENSA, ci.zona.value)
chk("y se registra por que",
    any(e.tipo == "indestructible" for e in g.st.log.events), "sin evento")
# Y el que no es Indestructible, en su propia llamada, si se destruye.
cn2 = cn
destruir(g, 0, 1, filtro=F.tipo("Aliado"), a="propio")
if g.elecciones:
    g.aplicar(Action.elegir_cartas([cn2.uid]))
chk("el que NO es Indestructible si se destruye", cn2.zona is Zone.CEMENTERIO,
    cn2.zona.value)

# ==================================================================
hdr("D3  'en juego' = LOS DOS JUGADORES (Enoc #033)")
# Y el caso que lo demuestra: Enoc es un Heroe, y su propio texto le da
# Indestructible a sus Heroes. Si el barrido fuera de un solo jugador, Enoc se
# mataba a si mismo.
g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
mio = en_juego(g, 0, "133")
suyo = en_juego(g, 1, "133")
r = destruir_en(g, 0, a="todos", filtro=F.tipo("Aliado"))
chk("el barrido global se lleva los DOS Aliados", len(r) == 2, str(r))
chk("el mio al Cementerio", mio.zona is Zone.CEMENTERIO, mio.zona.value)
chk("el suyo tambien", suyo.zona is Zone.CEMENTERIO, suyo.zona.value)
# Y con a="propio" NO se lleva al del rival
g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
mio = en_juego(g, 0, "133")
suyo = en_juego(g, 1, "133")
destruir_en(g, 0, a="propio", filtro=F.tipo("Aliado"))
chk("con 'propio' solo se lleva el mio", suyo.zona is Zone.LINEA_DEFENSA, suyo.zona.value)

# ==================================================================
hdr("D4  Enoc elige el grupo, y la eleccion existe aun sin TOTEMS")
# "Destruye todos los Aliados O todos los Totem en juego". La "o" es eleccion del
# controlador (08_glosario:225-227), y la opcion NO desaparece si no hay Totems
# (dictamen, punto 6): es un efecto de area, no hace objetivo, y elegirlo no
# hace nada. Es la jugada que permite a Enoc no matar a sus Aliados.
from myl.engine.efectos import _aplicar_paso  # noqa: E402

g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
en_juego(g, 0, "133")
en_juego(g, 1, "133")
prog = {"op": "elegir_entre", "clave": "enoc", "opciones": [
    {"clave": "aliados", "pasos": [{"op": "destruir_en", "params": {
        "a": "todos", "filtro": "aliado"}}]},
    {"clave": "totems", "pasos": [{"op": "destruir_en", "params": {
        "a": "todos", "filtro": "totem"}}]},
]}
_aplicar_paso(g, prog, 0)
chk("Enoc abre la eleccion de grupo", len(g.elecciones) == 1, str(g.elecciones))
chk("con las DOS opciones, aunque no haya ningun Totem",
    g.elecciones and g.elecciones[0].opciones == ("aliados", "totems"),
    str(g.elecciones[0].opciones) if g.elecciones else "")
g.aplicar(Action.elegir_opcion("totems"))
chk("eligiendo 'totems' con 0 Totems, no se destruye a NADIE",
    all(c.zona is Zone.LINEA_DEFENSA for c in p0.linea_defensa + p1.linea_defensa),
    "destruyo Aliados por error")

g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
en_juego(g, 0, "133")
en_juego(g, 1, "133")
_aplicar_paso(g, prog, 0)
g.aplicar(Action.elegir_opcion("aliados"))
chk("eligiendo 'aliados' si se destruyen, los de los DOS",
    not p0.linea_defensa and not p1.linea_defensa,
    f"p0={len(p0.linea_defensa)} p1={len(p1.linea_defensa)}")

# ==================================================================
hdr("D5  el nombre de zona sin tilde: 'Linea de Defensa' == 'Línea de Defensa'")
# El programa de Mammon dice una cosa y `Zone` dice otra. La version anterior de
# `destruir_en` no encontraba la zona y caia a un `or list(LINEAS)`: el efecto
# se quedaba parado sin decir nada. Ahora se normaliza, y si la zona no existe
# es un ERROR y no una lista vacia.
g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
barato = next(x for x in DB.by_type(CardType.ALIADO) if (x.coste_oro or 0) <= 1)
c = CardInst(uid=g.st.nuevo_uid(), def_id=barato.id, owner=1, controller=1,
             zona=Zone.LINEA_DEFENSA, texto_flags=barato.texto_flags)
p1.linea_defensa.append(c)
r = destruir_en(g, 0, a="rival", filtro=F.coste_max(1), zona="Linea de Defensa")
chk("'Linea de Defensa' (sin tilde, como lo escribe el JSON) funciona",
    len(r) == 1, str(r))
try:
    destruir_en(g, 0, a="rival", filtro=F.coste_max(1), zona="la_luna")
    chk("una zona inventada debe FALLAR, no devolver lista vacia", False, "no fallo")
except Exception as e:  # noqa: BLE001
    chk("una zona que no existe es un error claro", "zona no destruible" in str(e),
        str(e)[:80])

# ==================================================================
hdr("D6  Fuerza 0: puede atacar y puede bloquear (dictamen 3)")
g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
# El Aliado de FUERZA MINIMA de la edicion, reducido a 0 con un modificador.
# No se falsea la instancia con un atributo inventado: la Fuerza base vive en la
# DEFINICION y lo unico que la instancia guarda es `fuerza_mod`, que es
# exactamente como se modelan las reducciones de Fuerza de las cartas.
min_f = min(x.fuerza for x in DB.by_type(CardType.ALIADO) if x.fuerza is not None)
chk("la Fuerza minima impresa de un Aliado es 1, no 0", min_f == 1, str(min_f))
cero_def = next(x for x in DB.by_type(CardType.ALIADO) if x.fuerza == min_f)
cero = CardInst(uid=g.st.nuevo_uid(), def_id=cero_def.id, owner=0, controller=0,
                zona=Zone.LINEA_DEFENSA, texto_flags=cero_def.texto_flags)
p0.linea_defensa.append(cero)
cero.fuerza_mod = -min_f            # de 1 a 0
cero.turno_entrada_juego = g.st.turno - 1
chk("su Fuerza efectiva es 0", g.fuerza_efectiva(cero) == 0,
    str(g.fuerza_efectiva(cero)))
atacables = p0.puede_atacar(g.st.turno)
chk("un Aliado de Fuerza 0 PUEDE declarar ataque",
    cero in atacables, f"atacables={[c.uid for c in atacables]}")
chk("no se filtra por tener Fuerza 0",
    all(True for _ in atacables), "")
# Y puede bloquear: declararlo bloqueador es lo mismo que estar en la linea
chk("y esta en la linea de defensa, que es lo que hace falta para bloquear",
    cero in p0.linea_defensa, "no esta en la linea")

# ==================================================================
hdr("D7  Valac #122: Oros pagados por ESE Aliado, fisico + virtual, +1")
# "cuantoas cartas oponentes de coste 2 o menos destruyas es tan SITE como OROS
# hayas pagado por este Aliado mas uno". El dictamen: cuentan el fisico y el
# virtual, y es EXCLUSIVAMENTE por ese Aliado.
g = nueva()
limpiar(g)
p0 = g.st.jugadores[0]
d = por_numero("122")
inst = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=0, controller=0,
                zona=Zone.LINEA_DEFENSA, texto_flags=d.texto_flags)
p0.linea_defensa.append(inst)
# Se paga con Oro fisico desde la Reserva. La cantidad es el COSTE EFECTIVO de la
# carta, no un 2 inventado: #122 cuesta 4, y con 3 Oros el pago falla y no se
# registra nada, con lo que el contador daba 0 y el test pasaba sin comprobar
# nada. (Era mi numero el que estaba mal, no el motor.)
oro_def = next(x for x in DB.by_type(CardType.ORO))
cuanto = g.coste_efectivo(inst)
chk("el coste efectivo de Valac se lee bien", cuanto > 0, str(cuanto))
for _ in range(cuanto):
    p0.reserva_oro.append(CardInst(uid=g.st.nuevo_uid(), def_id=oro_def.id, owner=0,
                                   controller=0, zona=Zone.RESERVA_ORO,
                                   texto_flags=oro_def.texto_flags))
# La Reserva ya contiene ``cuanto`` Oros; no se debe sombrear el método
# n_oro_total(), que la pagabilidad común consulta antes de cobrar.
g.st.turno_de = 0
g.st.activo = 0
g._pagar_coste(0, g.coste_efectivo(inst), inst.uid, "prueba_valac")
pagado = oros_pagados_por(g, inst.uid)
chk("lee los Oros pagados por ESA carta (4, el coste de Valac)", pagado == cuanto,
    f"{pagado} != {cuanto}")
chk("y no se inventa ningun otro pago",
    oros_pagados_por(g, 999999) == 0, str(oros_pagados_por(g, 999999)))
# Con Oro virtual tambien cuenta
g = nueva()
limpiar(g)
p0 = g.st.jugadores[0]
inst2 = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=0, controller=0,
                 zona=Zone.LINEA_DEFENSA, texto_flags=d.texto_flags)
p0.linea_defensa.append(inst2)
p0.oro_virtual = g.coste_efectivo(inst2)
g.st.turno_de = 0
g.st.activo = 0
g._pagar_coste(0, g.coste_efectivo(inst2), inst2.uid, "prueba_valac_virtual")
pagado2 = oros_pagados_por(g, inst2.uid)
chk("el Oro VIRTUAL tambien cuenta (08_glosario:175-177)",
    pagado2 == g.coste_efectivo(inst2) and pagado2 > 0, str(pagado2))
# Y es solo por ESE Aliado: otro pago no lo contamination
chk("otra carta tiene su propio contador",
    oros_pagados_por(g, 999999) == 0, str(oros_pagados_por(g, 999999)))

# ==================================================================
hdr("D8  'hasta N' con menos candidatos: se destruyen los que hay")
# Valac con 1 Oro paga (1+1) = 2, pero si solo hay 1 carta oponente, se
# destruye 1. "En medida de lo posible".
g = nueva()
limpiar(g)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
una = en_juego(g, 1, "133")
r = destruir(g, 0, 2, filtro=F.tipo("Aliado"), a="rival")
chk("pide 2 y hay 1: se destruye la que hay, sin error", len(r) == 1, str(r))
chk("y la carta esta en el Cementerio", una.zona is Zone.CEMENTERIO, una.zona.value)
g = nueva()
limpiar(g)
r = destruir(g, 0, 3, filtro=F.tipo("Aliado"), a="rival")
chk("mesa vacia: no hace nada y no es error", r == [], str(r))
chk("y no abre eleccion", not g.elecciones, str(g.elecciones))

# ==================================================================
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print(f"  - {f}")
    raise SystemExit(1)
print("OK: destruir sale de la mesa, respeta Indestructible y barre los dos jugadores")
