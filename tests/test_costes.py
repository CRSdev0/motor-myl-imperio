"""Costes no-Oro: estricto al 100%, y con referencia.

Cada seccion cita el DAR que respalda la regla. Lo que mas importa aqui es lo
que NO se implementa, y por que: este modulo no decide si una carta concreta
puede pagarse, solo QUE es un coste no-Oro. Esa separacion evita que el motor
"adivine" un coste a partir del texto de la carta, que es como seMeterian
costes que el juego no permite.

Dato de por que esto existe: 36 de las 200 cartas reales de la edicion tienen
un coste que no es un numero de Oros.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.costes import (  # noqa: E402
    Coste,
    CosteNoPagable,
    coste_activacion_declarado,
    puede_pagar_accion,
    pagar_accion,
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


def nueva(seed: int = 71) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"), construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 9, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


# ==================================================================
hdr("C1  Un coste numerico se comporta como antes")
g = nueva()
p = g.st.jugadores[0]
c = Coste(oro=3, texto="cuesta 3")
puede, motivo = puede_pagar_accion(g, 0, c)
chk("sin Oros no se puede", not puede, motivo)
chk("el motivo cita la cantidad y lo que hay", "3" in motivo and "tiene" in motivo, motivo)
p.reserva_oro.clear()
for _ in range(3):
    g.st.oro_de_prueba(0)
puede, _ = puede_pagar_accion(g, 0, c)
chk("con 3 Oros si", puede)
n_castillo = len(p.castillo)
res = pagar_accion(g, 0, c)
chk("pago ok", res.oro == 3, str(res.oro))
chk("3 Oros al Oro Pagado", len(p.oro_pagado) == 3, str(len(p.oro_pagado)))
chk("el Castillo no se toco", len(p.castillo) == n_castillo, "")
chk("es un coste numerico", c.es_numerico, "no lo es")
chk("y no dejo referencia", res.referencia is None, str(res.referencia))

# ==================================================================
hdr("C2  Costes ACCION, no numeros")
g = nueva()
p = g.st.jugadores[0]
# C2a: descartar 1 de la mano
n_mano = len(p.mano)
carta_elegida = p.mano[-1]
c = Coste(accion="descartar", n=1, seleccion=(carta_elegida.uid,),
          texto="Descarta una carta")
puede, _ = puede_pagar_accion(g, 0, c)
chk("descartar 1 es pagable si tienes mano", puede)
res = pagar_accion(g, 0, c)
chk("se consumio 1 carta de la mano", len(res.cartas) == 1, str(res.cartas))
chk("la mano bajo en 1", len(p.mano) == n_mano - 1, f"{n_mano} -> {len(p.mano)}")
chk("y la carta fue al Cementerio",
    p.find(res.cartas[0]) is not None and p.find(res.cartas[0]).zona is Zone.CEMENTERIO, "")

# C2b: descartar cuando la mano esta vacia -> ILEGAL, no se paga a medias
g = nueva()
p = g.st.jugadores[0]
while p.mano:
    g.st.mover(p.mano[0], Zone.CEMENTERIO, razon="test")
n_castillo = len(p.castillo)
c = Coste(accion="descartar", n=1, texto="Descarta una carta")
puede, motivo = puede_pagar_accion(g, 0, c)
chk("sin cartas en la mano NO es pagable", not puede, motivo)
chk("el motivo dice cuantas faltan", "0" in motivo, motivo)
try:
    pagar_accion(g, 0, c)
    chk("pagar sin recursos debe lanzar", False, "no lanzo")
except CosteNoPagable as e:
    chk("y lanza CosteNoPagable con motivo util", "exige" in str(e), str(e)[:70])
chk("el Castillo no se toco al fallar el pago", len(p.castillo) == n_castillo, "")

# ==================================================================
hdr("C3  El coste es ESTRICTO al 100% (DAR 7.1), no parcial")
g = nueva()
p = g.st.jugadores[0]
# vaciamos la mano y ponemos 1 carta
while p.mano:
    g.st.mover(p.mano[0], Zone.CEMENTERIO, razon="test")
una = p.castillo[0]
g.st.mover(una, Zone.MANO, razon="test")
chk("hay exactamente 1 carta en la mano", len(p.mano) == 1, str(len(p.mano)))
c = Coste(accion="descartar", n=2, texto="Descarta dos cartas")
puede, motivo = puede_pagar_accion(g, 0, c)
chk("exigir 2 con 1 disponible NO es pagable (no es parcial)", not puede, motivo)
n_cem = len(p.cementerio)
try:
    pagar_accion(g, 0, c)
    chk("debe lanzar", False, "no lanzo")
except CosteNoPagable:
    chk("lanza CosteNoPagable", True)
chk("y la carta que HABA no se descarto (no se paga a medias)",
    len(p.mano) == 1 and len(p.cementerio) == n_cem,
    f"mano={len(p.mano)} cem={len(p.cementerio)}")

# ==================================================================
hdr("C4  El filtro del coste cuenta para la legalidad")
g = nueva()
p = g.st.jugadores[0]
# Mano vacia y controlada: el test no puede depender de lo que salio en el
# reparto, porque un mazo puede traer un Arma y entonces el caso "no hay Arma"
# no se ejercitaria y pareceria que pasa.
while p.mano:
    g.st.mover(p.mano[0], Zone.CEMENTERIO, razon="test")
c = Coste(accion="desterrar", n=1, filtro=F.filtro_por_nombre("arma"),
          texto="Destierra un Arma de tu mano")
puede, motivo = puede_pagar_accion(g, 0, c)
chk("si no hay nada en la mano, el coste no se puede pagar", not puede, motivo)
chk("y el motivo habla de la cantidad (la mano esta vacia)",
    "tiene 0" in motivo, motivo)
# con cartas en la mano pero NINGUNA Arma: el binding constraint es el filtro,
# no la cantidad. Asi se ejercita de verdad la rama del filtro.
from myl.engine.cards import CardInst  # noqa: E402

for _ in range(2):
    def_id = next(d.id for d in DB.by_type(CardType.ORO))
    p.mano.append(CardInst(uid=g.st.nuevo_uid(), def_id=def_id, owner=0, controller=0, zona=Zone.MANO))
puede, motivo = puede_pagar_accion(g, 0, c)
chk("hay cartas pero ninguna es Arma: el filtro lo impide", not puede, motivo)
chk("y el motivo habla del FILTRO, no de la cantidad", "filtro" in motivo, motivo)
# ahora si hay un Arma
arma = next((c_ for c_ in p.mano if DB.get(c_.def_id).tipo is CardType.ARMA), None)
if arma is None:
    def_id = next(d.id for d in DB.by_type(CardType.ARMA))
    arma = CardInst(uid=g.st.nuevo_uid(), def_id=def_id, owner=0, controller=0, zona=Zone.MANO)
    p.mano.append(arma)
puede, motivo = puede_pagar_accion(g, 0, c)
chk("con un Arma en la mano, si se puede", puede, motivo)
res = pagar_accion(g, 0, c)
chk("se consumio el Arma", res.cartas == [arma.uid], str(res.cartas))
chk("y fue al Destierro (no al Cementerio)", arma.zona is Zone.DESTIERRO, arma.zona.value)

# ==================================================================
hdr("C5  Grimorio: el coste deja REFERENCIA (el filtro la hereda)")
# 'Barajar una carta de tu mano para buscar una carta del mismo tipo'
g = nueva()
p = g.st.jugadores[0]
elegida = p.mano[0]
c = Coste(accion="barajar", n=1, deja_referencia=True, seleccion=(elegida.uid,), texto="Barajar una carta de tu mano")
n_castillo = len(p.castillo)
res = pagar_accion(g, 0, c)
chk("el coste se pago", len(res.cartas) == 1, str(res.cartas))
chk("se barajó la carta seleccionada", res.cartas == [elegida.uid], str(res.cartas))
consumida = p.find(res.cartas[0])
chk("la carta consumida fue al Castillo (barajar = mezclar)",
    consumida is not None and consumida.zona is Zone.CASTILLO,
    consumida.zona.value if consumida else "no encontrada")
chk("el Castillo subio en 1", len(p.castillo) == n_castillo + 1, f"{n_castillo} -> {len(p.castillo)}")
chk("Y DEJO REFERENCIA", res.referencia is not None, "sin referencia")
if res.referencia is not None:
    chk("la referencia es la carta que se barajo", res.referencia.nombre == DB.get(consumida.def_id).nombre,
        f"{res.referencia.nombre} vs {DB.get(consumida.def_id).nombre}")
    chk("y su tipo es el que se buscara", res.referencia.tipo is DB.get(consumida.def_id).tipo, "")
    # el filtro "mismo tipo" con esa referencia debe aceptar solo ese tipo
    f = F.misma_clase_que()
    ctx = F.Contexto(referencia=res.referencia)
    chk("el filtro 'mismo tipo' acepta cartas del tipo de la referencia",
        f(DB.by_type(res.referencia.tipo)[0], ctx), "")
    otro_tipo = next(d for d in DB.all() if d.tipo is not res.referencia.tipo)
    chk("y rechaza las de otro tipo", not f(otro_tipo, ctx), otro_tipo.nombre)
    ev = [e for e in g.st.log.events if e.tipo == "coste_accion"]
    chk("se logueo la referencia", ev and ev[-1].datos.get("referencia") == res.referencia.nombre,
        str(ev[-1].datos) if ev else "sin evento")

# ==================================================================

hdr("C6  'Barajar' es mezclar, NO es 'poner en el Castillo'")
# Es la distincion que hace que Grimorio sea Grimorio. Un coste de 'barajar'
# que solo metiera la carta en el Castillo sin mezclar seria otro efecto.
g = nueva()
p = g.st.jugadores[0]
while p.mano:
    g.st.mover(p.mano[0], Zone.CEMENTERIO, raison="test") if False else g.st.mover(p.mano[0], Zone.CEMENTERIO, razon="test")
for _ in range(5):
    g.st.mover(p.castillo[-1], Zone.MANO, razon="test")
n_mano = len(p.mano)
antes = [c_.uid for c_ in p.castillo]
g.st.barajar_castillo(0, g.rng)
despues = [c_.uid for c_ in p.castillo]
chk("barajar el Castillo conserva las cartas", sorted(antes) == sorted(despues), "cambio el conjunto")
chk("pero cambia el orden (eso es barajar)", antes != despues, "el orden no cambio")

# ==================================================================
hdr("C7  Un coste con ORO y ACCION paga las dos, o ninguna")
g = nueva()
p = g.st.jugadores[0]
p.reserva_oro.clear()
p.oro_virtual = 0
for _ in range(2):
    g.st.oro_de_prueba(0)
c = Coste(oro=5, accion="descartar", n=1, texto="5 de Oro y Descarta una carta")
puede, motivo = puede_pagar_accion(g, 0, c)
chk("faltando Oro, no es pagable aunque la accion si lo sea", not puede, motivo)
chk("y el motivo habla del Oro, no de la accion", "Oro" in motivo, motivo)
n_mano = len(p.mano)
try:
    pagar_accion(g, 0, c)
    chk("debe lanzar", False, "no lanzo")
except CosteNoPagable:
    chk("lanza", True)
chk("y NO se descarto nada (no se paga una parte)", len(p.mano) == n_mano, str(len(p.mano)))
chk("ni se gasto Oro", len(p.reserva_oro) == 2, str(len(p.reserva_oro)))

# y con las dos partes disponibles, paga las dos
p.reserva_oro.clear()
for _ in range(5):
    g.st.oro_de_prueba(0)
c.seleccion = (p.mano[-1].uid,)
puede, _ = puede_pagar_accion(g, 0, c)
chk("con 5 Oros y mano, si se puede", puede)
n_mano = len(p.mano)
res = pagar_accion(g, 0, c)
chk("pago 5 Oros", len(p.oro_pagado) == 5, str(len(p.oro_pagado)))
chk("y descarto 1 carta", len(p.mano) == n_mano - 1, f"{n_mano} -> {len(p.mano)}")
chk("la referencia NO se deja si no se pide", res.referencia is None, str(res.referencia))

# ==================================================================
hdr("C8  El coste ACCION puede usar Oro VIRTUAL para su parte de Oro")
g = nueva()
p = g.st.jugadores[0]
p.reserva_oro.clear()
g.st.generar_oro_virtual(0, 4)
c = Coste(oro=3, accion="descartar", n=1, texto="3 (virtual) y descarta 1")
c.seleccion = (p.mano[-1].uid,)
puede, motivo = puede_pagar_accion(g, 0, c)
chk("el Oro virtual cuenta para el coste", puede, motivo)
n_mano = len(p.mano)
res = pagar_accion(g, 0, c)
chk("se gastaron 3 virtuales", p.oro_virtual == 1, str(p.oro_virtual))
chk("y se descarto 1 carta", len(p.mano) == n_mano - 1, str(len(p.mano)))
chk("no se movio ningun Oro fisico", len(p.oro_pagado) == 0, str(len(p.oro_pagado)))

# ==================================================================
hdr("C9  Regresión Fallo 1: Desterrar carta protegida en Castillo no gasta Oro")
g = nueva()
p = g.st.jugadores[0]
for z in Zone:
    p.zona(z).clear()
d_talisman = next(x for x in DB.all() if x.tipo == CardType.TALISMAN)
talisman = CardInst(uid=g.st.nuevo_uid(), def_id=d_talisman.id, owner=0, controller=None, zona=Zone.CASTILLO)
p.castillo.append(talisman)
talisman.jugandose = True
g.st.generar_oro_virtual(0, 1)

c_desterrar = Coste(oro=1, accion="desterrar", n=1, zona=Zone.CASTILLO, seleccion=(talisman.uid,))
puede, motivo = puede_pagar_accion(g, 0, c_desterrar)
chk("desterrar carta protegida no es pagable", not puede, motivo)
chk("el motivo señala que no hay elegibles", "elegibles" in motivo or "0" in motivo, motivo)
try:
    pagar_accion(g, 0, c_desterrar)
    chk("pagar_accion con carta protegida debe lanzar", False, "no lanzo")
except CosteNoPagable:
    chk("pagar_accion lanza CosteNoPagable", True)
chk("el Oro virtual no se consumió", p.oro_virtual == 1, str(p.oro_virtual))
chk("el Talismán permanece en el Castillo", talisman.zona is Zone.CASTILLO, talisman.zona.value)

# Caso con selección mixta (carta legal + protegida)
aliado_legal = CardInst(uid=g.st.nuevo_uid(), def_id=next(x for x in DB.all() if x.tipo == CardType.ALIADO).id, owner=0, controller=None, zona=Zone.CASTILLO)
p.castillo.append(aliado_legal)
c_mixto = Coste(oro=1, accion="desterrar", n=2, zona=Zone.CASTILLO, seleccion=(talisman.uid, aliado_legal.uid))
puede_m, _ = puede_pagar_accion(g, 0, c_mixto)
chk("selección mixta con carta protegida no es pagable", not puede_m)
try:
    pagar_accion(g, 0, c_mixto)
    chk("pagar selección mixta lanza", False, "no lanzo")
except CosteNoPagable:
    chk("pagar selección mixta lanza CosteNoPagable", True)
chk("el Oro virtual sigue intacto", p.oro_virtual == 1, str(p.oro_virtual))

# Caso carta protegida en Mano / Cementerio / Destierro
carta_mano_prot = CardInst(uid=g.st.nuevo_uid(), def_id=d_talisman.id, owner=0, controller=None, zona=Zone.MANO)
p.mano.append(carta_mano_prot)
carta_mano_prot.jugandose = True
c_mano_dest = Coste(oro=1, accion="desterrar", n=1, zona=Zone.MANO, seleccion=(carta_mano_prot.uid,))
puede_md, _ = puede_pagar_accion(g, 0, c_mano_dest)
chk("desterrar carta protegida en Mano no es pagable", not puede_md)

# ==================================================================
hdr("C10  Regresión Fallo 2: Descartar alinea consulta y pago para cartas protegidas")
g = nueva()
p = g.st.jugadores[0]
for z in Zone:
    p.zona(z).clear()
talisman_m = CardInst(uid=g.st.nuevo_uid(), def_id=d_talisman.id, owner=0, controller=None, zona=Zone.MANO)
p.mano.append(talisman_m)
talisman_m.jugandose = True
g.st.generar_oro_virtual(0, 1)

c_descartar = Coste(oro=1, accion="descartar", n=1, zona=Zone.MANO, seleccion=(talisman_m.uid,))
puede_desc, motivo_desc = puede_pagar_accion(g, 0, c_descartar)
chk("descartar única carta protegida en Mano devuelve False", not puede_desc, motivo_desc)
try:
    pagar_accion(g, 0, c_descartar)
    chk("pagar_accion descarte protegido debe lanzar", False, "no lanzo")
except CosteNoPagable:
    chk("pagar_accion descarte protegido lanza CosteNoPagable", True)
chk("el Oro virtual sigue en 1", p.oro_virtual == 1, str(p.oro_virtual))
chk("el Talismán sigue en Mano", talisman_m.zona is Zone.MANO, talisman_m.zona.value)

# Selección mixta de descarte: carta legal + carta protegida
carta_legal_m = CardInst(uid=g.st.nuevo_uid(), def_id=next(x for x in DB.all() if x.tipo == CardType.ALIADO).id, owner=0, controller=None, zona=Zone.MANO)
p.mano.append(carta_legal_m)
c_desc_mixto = Coste(oro=1, accion="descartar", n=2, zona=Zone.MANO, seleccion=(talisman_m.uid, carta_legal_m.uid))
puede_dm, _ = puede_pagar_accion(g, 0, c_desc_mixto)
chk("descarte mixto con protegida no es pagable", not puede_dm)
try:
    pagar_accion(g, 0, c_desc_mixto)
    chk("pagar descarte mixto debe lanzar", False, "no lanzo")
except CosteNoPagable:
    chk("pagar descarte mixto lanza CosteNoPagable", True)
chk("Oro virtual no consumido", p.oro_virtual == 1, str(p.oro_virtual))

# Pago con carta legal funciona correctamente
c_legal = Coste(oro=1, accion="descartar", n=1, zona=Zone.MANO, seleccion=(carta_legal_m.uid,))
puede_leg, _ = puede_pagar_accion(g, 0, c_legal)
chk("descarte de carta legal sí es pagable", puede_leg)
res_leg = pagar_accion(g, 0, c_legal)
chk("descarte legal descuenta Oro virtual", p.oro_virtual == 0, str(p.oro_virtual))
chk("descarte legal mueve carta a Cementerio", carta_legal_m.zona is Zone.CEMENTERIO, carta_legal_m.zona.value)
chk("carta protegida permanece en Mano", talisman_m.zona is Zone.MANO, talisman_m.zona.value)

# ==================================================================
hdr("C11  Protección en rutas afines: Destruir, Barajar y Botar")
g = nueva()
p = g.st.jugadores[0]
for z in Zone:
    p.zona(z).clear()
d_aliado = next(x for x in DB.all() if x.tipo == CardType.ALIADO)
aliado_def = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=0, zona=Zone.LINEA_DEFENSA)
p.linea_defensa.append(aliado_def)
aliado_def.jugandose = True
g.st.generar_oro_virtual(0, 1)

# Destruir
c_destruir = Coste(oro=1, accion="destruir", n=1, zona=Zone.LINEA_DEFENSA, seleccion=(aliado_def.uid,))
puede_dest, motivo_dest = puede_pagar_accion(g, 0, c_destruir)
chk("destruir permanente protegido no es pagable", not puede_dest, motivo_dest)
try:
    pagar_accion(g, 0, c_destruir)
    chk("pagar destruir protegido debe lanzar", False, "no lanzo")
except CosteNoPagable:
    chk("pagar destruir protegido lanza CosteNoPagable", True)
chk("Oro virtual intacto tras fallo destruir", p.oro_virtual == 1, str(p.oro_virtual))
chk("Aliado protegido no se destruyó", aliado_def.zona is Zone.LINEA_DEFENSA, aliado_def.zona.value)

# Barajar desde Mano con carta protegida
aliado_mano = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.MANO)
p.mano.append(aliado_mano)
aliado_mano.jugandose = True
c_barajar = Coste(oro=1, accion="barajar", n=1, zona=Zone.MANO)
puede_bar, motivo_bar = puede_pagar_accion(g, 0, c_barajar)
chk("barajar desde Mano con solo carta protegida no es pagable", not puede_bar, motivo_bar)
try:
    pagar_accion(g, 0, c_barajar)
    chk("pagar barajar protegido lanza", False, "no lanzo")
except CosteNoPagable:
    chk("pagar barajar protegido lanza CosteNoPagable", True)
chk("Oro virtual intacto tras fallo barajar", p.oro_virtual == 1, str(p.oro_virtual))

# Botar desde Castillo con solo carta protegida
talisman_cas = CardInst(uid=g.st.nuevo_uid(), def_id=d_talisman.id, owner=0, controller=None, zona=Zone.CASTILLO)
p.castillo.append(talisman_cas)
talisman_cas.jugandose = True
c_botar = Coste(oro=1, accion="botar", n=1, zona=Zone.CASTILLO)
puede_bot, motivo_bot = puede_pagar_accion(g, 0, c_botar)
chk("botar desde Castillo con solo carta protegida no es pagable", not puede_bot, motivo_bot)
try:
    pagar_accion(g, 0, c_botar)
    chk("pagar botar protegido lanza", False, "no lanzo")
except CosteNoPagable:
    chk("pagar botar protegido lanza CosteNoPagable", True)
chk("Oro virtual intacto tras fallo botar", p.oro_virtual == 1, str(p.oro_virtual))

# ==================================================================
hdr("C12  Descarte de carta ajena en Mano y destino a Cementerio del dueño")
g = nueva()
p0 = g.st.jugadores[0]
p1 = g.st.jugadores[1]
for z in Zone:
    p0.zona(z).clear()
    p1.zona(z).clear()
# Carta cuyo dueño es P1 colocada físicamente en Mano de P0
carta_ajena = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=1, controller=None, zona=Zone.MANO)
p0.mano.append(carta_ajena)
g.st.generar_oro_virtual(0, 1)

c_ajena = Coste(oro=1, accion="descartar", n=1, zona=Zone.MANO, seleccion=(carta_ajena.uid,))
puede_ajena, _ = puede_pagar_accion(g, 0, c_ajena)
chk("carta ajena en Mano es pagable para descarte", puede_ajena)
res_ajena = pagar_accion(g, 0, c_ajena)
chk("descarte de carta ajena descuenta Oro virtual de P0", p0.oro_virtual == 0, str(p0.oro_virtual))
chk("carta ajena descartada va al Cementerio de P1 (su dueño)", carta_ajena.zona is Zone.CEMENTERIO, carta_ajena.zona.value)
chk("carta ajena está físicamente en cementerio de P1", carta_ajena in p1.cementerio, "no esta en p1.cementerio")
chk("carta ajena no está en cementerio de P0", carta_ajena not in p0.cementerio, "esta en p0.cementerio")

# Si la carta ajena está jugándose, queda protegida
g.st.generar_oro_virtual(0, 1)
carta_ajena_prot = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=1, controller=None, zona=Zone.MANO)
p0.mano.append(carta_ajena_prot)
carta_ajena_prot.jugandose = True
c_ajena_prot = Coste(oro=1, accion="descartar", n=1, zona=Zone.MANO, seleccion=(carta_ajena_prot.uid,))
puede_ap, _ = puede_pagar_accion(g, 0, c_ajena_prot)
chk("carta ajena protegida en Mano no es pagable", not puede_ap)

# ==================================================================
hdr("C13  Pureza de consultas y demostración de escasez")
g = nueva()
p0 = g.st.jugadores[0]
for z in Zone:
    p0.zona(z).clear()
c_prot = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.MANO)
p0.mano.append(c_prot)
c_prot.jugandose = True
g.st.generar_oro_virtual(0, 2)

c_check = Coste(oro=1, accion="descartar", n=1, zona=Zone.MANO, seleccion=(c_prot.uid,))
log_len_antes = len(g.st.log.events)
rng_antes = g.rng.getstate()
for _ in range(5):
    p_ok, _ = puede_pagar_accion(g, 0, c_check)
    chk("consulta repetida consistente", not p_ok)
chk("consulta es pura: no muta log", len(g.st.log.events) == log_len_antes, str(len(g.st.log.events)))
chk("consulta es pura: no muta RNG", g.rng.getstate() == rng_antes, "rng muto")
chk("consulta es pura: no consume Oro virtual", p0.oro_virtual == 2, str(p0.oro_virtual))

# Demostración de escasez al fallar pagar_accion de desterrar desde Mano
c_dest_mano = Coste(oro=1, accion="desterrar", n=1, zona=Zone.MANO)
try:
    pagar_accion(g, 0, c_dest_mano)
except CosteNoPagable:
    pass
# Al fallar pagar_accion en Mano sin candidatas válidas, demuestra escasez
ev_escasez = [e for e in g.st.log.events if e.tipo == "coste_insuficiente_verificado"]
chk("fallo de pago en Mano demuestra escasez en log", len(ev_escasez) > 0)
chk("Oro virtual no fue descontado tras fallo de escasez", p0.oro_virtual == 2, str(p0.oro_virtual))

# ==================================================================
hdr("C14  Validación estricta y selección en el coste de Barajar")
g = nueva()
p0 = g.st.jugadores[0]
for z in Zone:
    p0.zona(z).clear()

# Regresión Fallo Confirmado: Selección protegida sustituida por otra carta
a_prot = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.MANO)
b_legal = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.MANO)
p0.mano.extend([a_prot, b_legal])
a_prot.jugandose = True
g.st.generar_oro_virtual(0, 1)

c_bar_prot = Coste(oro=1, accion="barajar", n=1, zona=Zone.MANO, seleccion=(a_prot.uid,))
puede_bp, mot_bp = puede_pagar_accion(g, 0, c_bar_prot)
chk("barajar seleccionando carta protegida no es pagable", not puede_bp, mot_bp)
try:
    pagar_accion(g, 0, c_bar_prot)
    chk("pagar barajar carta protegida debe lanzar", False, "no lanzo")
except CosteNoPagable:
    chk("pagar barajar carta protegida lanza CosteNoPagable", True)
chk("Oro virtual no fue consumido al fallar barajar con carta protegida", p0.oro_virtual == 1, str(p0.oro_virtual))
chk("carta protegida no fue movida", a_prot.zona is Zone.MANO, a_prot.zona.value)
chk("carta legal alternativa NO fue sustituida indebidamente", b_legal.zona is Zone.MANO, b_legal.zona.value)

# Regresión: Selección explícita legal respetada con múltiples candidatas
c_bar_legal = Coste(oro=1, accion="barajar", n=1, zona=Zone.MANO, seleccion=(b_legal.uid,))
puede_bl, mot_bl = puede_pagar_accion(g, 0, c_bar_legal)
chk("barajar seleccionando carta legal es pagable", puede_bl, mot_bl)
res_bl = pagar_accion(g, 0, c_bar_legal)
chk("barajar consumió el Oro virtual", p0.oro_virtual == 0, str(p0.oro_virtual))
chk("se consumió exactamente la carta seleccionada", res_bl.cartas == [b_legal.uid], str(res_bl.cartas))
chk("la carta seleccionada fue al Castillo", b_legal.zona is Zone.CASTILLO, b_legal.zona.value)
chk("la carta protegida sigue en Mano", a_prot.zona is Zone.MANO, a_prot.zona.value)

# Múltiples candidatas sin selección explícita: pagable en consulta, rechaza en pago síncrono
p0.mano.clear()
c1 = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.MANO)
c2 = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.MANO)
p0.mano.extend([c1, c2])
g.st.generar_oro_virtual(0, 1)
c_sin_sel = Coste(oro=1, accion="barajar", n=1, zona=Zone.MANO)
puede_ss, mot_ss = puede_pagar_accion(g, 0, c_sin_sel)
chk("con múltiples candidatas sin selección, consulta informa que es pagable con elección", puede_ss and "el jugador debe elegir" in mot_ss, mot_ss)
try:
    pagar_accion(g, 0, c_sin_sel)
    chk("pagar_accion sin selección entre múltiples candidatas debe lanzar", False, "no lanzo")
except CosteNoPagable:
    chk("pagar_accion sin selección entre múltiples candidatas lanza CosteNoPagable", True)
chk("Oro virtual no se cobró al faltar selección", p0.oro_virtual == 1, str(p0.oro_virtual))

# Candidatas insuficientes / selección inválida / duplicada / tipo no entero
c_sel_dup = Coste(oro=1, accion="barajar", n=2, zona=Zone.MANO, seleccion=(c1.uid, c1.uid))
puede_dup, _ = puede_pagar_accion(g, 0, c_sel_dup)
chk("selección con duplicados no es pagable", not puede_dup)
try:
    pagar_accion(g, 0, c_sel_dup)
    chk("pagar selección duplicada debe lanzar", False)
except CosteNoPagable:
    chk("pagar selección duplicada lanza CosteNoPagable", True)

c_sel_str = Coste(oro=1, accion="barajar", n=1, zona=Zone.MANO, seleccion="invalido")
puede_str, _ = puede_pagar_accion(g, 0, c_sel_str)
chk("selección con string no es pagable", not puede_str)
try:
    pagar_accion(g, 0, c_sel_str)
    chk("pagar selección string debe lanzar", False)
except CosteNoPagable:
    chk("pagar selección string lanza CosteNoPagable", True)

# n=0 en Barajar
c_cero = Coste(oro=1, accion="barajar", n=0, zona=Zone.MANO)
puede_cero, _ = puede_pagar_accion(g, 0, c_cero)
chk("barajar n=0 es pagable", puede_cero)
res_cero = pagar_accion(g, 0, c_cero)
chk("barajar n=0 no mueve cartas", res_cero.cartas == [], str(res_cero.cartas))
chk("barajar n=0 descontó el Oro", p0.oro_virtual == 0, str(p0.oro_virtual))

# Carta ajena en Mano barajada al Castillo de su dueño
p1 = g.st.jugadores[1]
for z in Zone: p1.zona(z).clear()
c_ajena_bar = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=1, controller=None, zona=Zone.MANO)
p0.mano.append(c_ajena_bar)
g.st.generar_oro_virtual(0, 1)
c_bar_aj = Coste(oro=1, accion="barajar", n=1, zona=Zone.MANO, seleccion=(c_ajena_bar.uid,))
res_bar_aj = pagar_accion(g, 0, c_bar_aj)
chk("carta ajena en Mano barajada va al Castillo de su dueño (P1)", c_ajena_bar in p1.castillo, "no esta en p1.castillo")
chk("carta ajena no está en Castillo de P0", c_ajena_bar not in p0.castillo, "esta en p0.castillo")

# ==================================================================
# ==================================================================
hdr("C15  Costes desde el tope del Castillo: omisión de cartas protegidas (DAR 6 y 8)")
g = nueva()
p0 = g.st.jugadores[0]
for z in Zone: p0.zona(z).clear()
talisman_tope = CardInst(uid=g.st.nuevo_uid(), def_id=d_talisman.id, owner=0, controller=None, zona=Zone.CASTILLO)
aliado_sub1 = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.CASTILLO)
aliado_sub2 = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.CASTILLO)
p0.castillo.extend([talisman_tope, aliado_sub1, aliado_sub2])
talisman_tope.jugandose = True
g.st.generar_oro_virtual(0, 1)

# 1. Botar n=1 omite la carta protegida en el tope y toma la siguiente legal (aliado_sub1)
c_botar_tope = Coste(oro=1, accion="botar", n=1, zona=Zone.CASTILLO)
puede_bt, mot_bt = puede_pagar_accion(g, 0, c_botar_tope)
chk("botar n=1 con carta protegida en tope es pagable si C-1 >= N", puede_bt, mot_bt)

res_bt = pagar_accion(g, 0, c_botar_tope)
chk("botar cobró el Oro virtual", p0.oro_virtual == 0, str(p0.oro_virtual))
chk("carta protegida en tope permanece intacta en Castillo", talisman_tope.zona is Zone.CASTILLO and talisman_tope.jugandose)
chk("aliado subsiguiente fue botado al Cementerio", aliado_sub1.zona is Zone.CEMENTERIO)
chk("segundo aliado subsiguiente permanece en Castillo", aliado_sub2.zona is Zone.CASTILLO)
chk("res_bt reporta UID del aliado botado", res_bt.cartas == [aliado_sub1.uid], str(res_bt.cartas))

# 2. Desterrar n=1 omite la carta protegida en el tope y toma la siguiente legal (aliado_sub2)
g.st.generar_oro_virtual(0, 1)
c_dest_tope = Coste(oro=1, accion="desterrar", n=1, zona=Zone.CASTILLO)
puede_dt, mot_dt = puede_pagar_accion(g, 0, c_dest_tope)
chk("desterrar n=1 con carta protegida en tope es pagable si C-1 >= N", puede_dt, mot_dt)

res_dt = pagar_accion(g, 0, c_dest_tope)
chk("desterrar cobró el Oro virtual", p0.oro_virtual == 0, str(p0.oro_virtual))
chk("carta protegida en tope permanece intacta en Castillo", talisman_tope.zona is Zone.CASTILLO and talisman_tope.jugandose)
chk("segundo aliado subsiguiente fue desterrado a Destierro", aliado_sub2.zona is Zone.DESTIERRO)
chk("res_dt reporta UID del aliado desterrado", res_dt.cartas == [aliado_sub2.uid], str(res_dt.cartas))

# 3. Selección explícita de la carta protegida es rechazada sin cobro de Oro
g.st.generar_oro_virtual(0, 1)
c_bot_sel_prot = Coste(oro=1, accion="botar", n=1, zona=Zone.CASTILLO, seleccion=(talisman_tope.uid,))
c_dest_sel_prot = Coste(oro=1, accion="desterrar", n=1, zona=Zone.CASTILLO, seleccion=(talisman_tope.uid,))

puede_bsp, _ = puede_pagar_accion(g, 0, c_bot_sel_prot)
puede_dsp, _ = puede_pagar_accion(g, 0, c_dest_sel_prot)
chk("botar con selección explícita de carta protegida no es pagable", not puede_bsp)
chk("desterrar con selección explícita de carta protegida no es pagable", not puede_dsp)

try:
    pagar_accion(g, 0, c_bot_sel_prot)
    chk("pagar botar seleccionando carta protegida debe lanzar", False)
except CosteNoPagable:
    chk("pagar botar seleccionando carta protegida lanza CosteNoPagable", True)

try:
    pagar_accion(g, 0, c_dest_sel_prot)
    chk("pagar desterrar seleccionando carta protegida debe lanzar", False)
except CosteNoPagable:
    chk("pagar desterrar seleccionando carta protegida lanza CosteNoPagable", True)

chk("Oro virtual intacto tras selecciones protegidas rechazadas", p0.oro_virtual == 1, str(p0.oro_virtual))

# 4. Escasez cuando C - 1 < N: Castillo solo tiene la carta protegida (C=1, N=1 -> C-1 < N)
p0.castillo.clear()
p0.castillo.append(talisman_tope)
puede_esc_b, _ = puede_pagar_accion(g, 0, c_botar_tope)
puede_esc_d, _ = puede_pagar_accion(g, 0, c_dest_tope)
chk("botar no es pagable si solo queda la carta protegida (C-1 < N)", not puede_esc_b)
chk("desterrar no es pagable si solo queda la carta protegida (C-1 < N)", not puede_esc_d)

try:
    pagar_accion(g, 0, c_botar_tope)
    chk("pagar botar con C-1 < N debe lanzar", False)
except CosteNoPagable:
    chk("pagar botar con C-1 < N lanza CosteNoPagable", True)

chk("Oro virtual no se cobró con C-1 < N", p0.oro_virtual == 1, str(p0.oro_virtual))
chk("carta protegida permanece en Castillo", talisman_tope.zona is Zone.CASTILLO)

# ==================================================================
hdr("C16  Validación estricta de selección en el coste de Botar")
g = nueva()
p0 = g.st.jugadores[0]
for z in Zone: p0.zona(z).clear()
cA = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.CASTILLO)
cB = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.CASTILLO)
p0.castillo.extend([cA, cB])
g.st.generar_oro_virtual(0, 1)

# Regresión fallo reproducido: selección duplicada (cA.uid, cA.uid) para n=2
c_bot_dup = Coste(oro=1, accion="botar", n=2, zona=Zone.CASTILLO, seleccion=(cA.uid, cA.uid))
puede_dup, mot_dup = puede_pagar_accion(g, 0, c_bot_dup)
chk("botar con selección duplicada devuelve puede_pagar_accion False", not puede_dup, f"devolvio True: {mot_dup}")

try:
    pagar_accion(g, 0, c_bot_dup)
    chk("pagar botar con selección duplicada debe lanzar CosteNoPagable", False)
except CosteNoPagable:
    chk("pagar botar con selección duplicada lanza CosteNoPagable", True)

chk("Oro virtual intacto tras intento de botar con selección duplicada", p0.oro_virtual == 1, str(p0.oro_virtual))
chk("ninguna carta fue botada tras selección duplicada", cA.zona is Zone.CASTILLO and cB.zona is Zone.CASTILLO)

# UID como texto (string solo o en tupla)
c_txt1 = Coste(oro=1, accion="botar", n=1, zona=Zone.CASTILLO, seleccion="invalido")
c_txt2 = Coste(oro=1, accion="botar", n=1, zona=Zone.CASTILLO, seleccion=(str(cA.uid),))
chk("UID como texto string solo no es pagable", not puede_pagar_accion(g, 0, c_txt1)[0])
chk("UID como texto en tupla no es pagable", not puede_pagar_accion(g, 0, c_txt2)[0])
try:
    pagar_accion(g, 0, c_txt1)
    chk("pagar UID como texto debe lanzar", False)
except CosteNoPagable:
    chk("pagar UID como texto lanza CosteNoPagable", True)

# UID como flotante
c_flt = Coste(oro=1, accion="botar", n=1, zona=Zone.CASTILLO, seleccion=(float(cA.uid),))
chk("UID como flotante no es pagable", not puede_pagar_accion(g, 0, c_flt)[0])
try:
    pagar_accion(g, 0, c_flt)
    chk("pagar UID como flotante debe lanzar", False)
except CosteNoPagable:
    chk("pagar UID como flotante lanza CosteNoPagable", True)

# UID como booleano
c_bool1 = Coste(oro=1, accion="botar", n=1, zona=Zone.CASTILLO, seleccion=True)
c_bool2 = Coste(oro=1, accion="botar", n=1, zona=Zone.CASTILLO, seleccion=(True,))
chk("UID booleano solo no es pagable", not puede_pagar_accion(g, 0, c_bool1)[0])
chk("UID booleano en tupla no es pagable", not puede_pagar_accion(g, 0, c_bool2)[0])
try:
    pagar_accion(g, 0, c_bool1)
    chk("pagar UID booleano debe lanzar", False)
except CosteNoPagable:
    chk("pagar UID booleano lanza CosteNoPagable", True)

# Cantidad insuficiente o excedida de UIDs
c_cant_ins = Coste(oro=1, accion="botar", n=2, zona=Zone.CASTILLO, seleccion=(cA.uid,))
c_cant_exc = Coste(oro=1, accion="botar", n=1, zona=Zone.CASTILLO, seleccion=(cA.uid, cB.uid))
chk("cantidad insuficiente en selección no es pagable", not puede_pagar_accion(g, 0, c_cant_ins)[0])
chk("cantidad excedida en selección no es pagable", not puede_pagar_accion(g, 0, c_cant_exc)[0])
try:
    pagar_accion(g, 0, c_cant_ins)
    chk("pagar selección insuficiente debe lanzar", False)
except CosteNoPagable:
    chk("pagar selección insuficiente lanza CosteNoPagable", True)

# UID inexistente o de otra zona
cMano = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.MANO)
p0.mano.append(cMano)
c_inex = Coste(oro=1, accion="botar", n=1, zona=Zone.CASTILLO, seleccion=(999999,))
c_otra_zona = Coste(oro=1, accion="botar", n=1, zona=Zone.CASTILLO, seleccion=(cMano.uid,))
chk("UID inexistente no es pagable", not puede_pagar_accion(g, 0, c_inex)[0])
chk("UID de otra zona no es pagable para botar", not puede_pagar_accion(g, 0, c_otra_zona)[0])
try:
    pagar_accion(g, 0, c_otra_zona)
    chk("pagar UID de otra zona debe lanzar", False)
except CosteNoPagable:
    chk("pagar UID de otra zona lanza CosteNoPagable", True)

# Selección que omite una carta del tope legal y añade otra más profunda
cC = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.CASTILLO)
p0.castillo.append(cC)  # Castillo: [cA, cB, cC]
c_salta = Coste(oro=1, accion="botar", n=2, zona=Zone.CASTILLO, seleccion=(cA.uid, cC.uid))
chk("selección que omite carta del tope legal y toma más profunda no es pagable", not puede_pagar_accion(g, 0, c_salta)[0])
try:
    pagar_accion(g, 0, c_salta)
    chk("pagar selección que salta tope legal debe lanzar", False)
except CosteNoPagable:
    chk("pagar selección que salta tope legal lanza CosteNoPagable", True)
chk("ninguna carta fue movida al fallar selección profunda", list(p0.castillo) == [cA, cB, cC])

# Selección exacta válida (en orden o en orden inverso: se trata como conjunto, pero mueve en orden de Castillo)
c_val_inv = Coste(oro=1, accion="botar", n=2, zona=Zone.CASTILLO, seleccion=(cB.uid, cA.uid))
puede_vi, mot_vi = puede_pagar_accion(g, 0, c_val_inv)
chk("selección exacta válida es pagable (independiente del orden de UIDs)", puede_vi, mot_vi)
res_vi = pagar_accion(g, 0, c_val_inv)
chk("pagar botar con selección válida descuenta Oro virtual", p0.oro_virtual == 0, str(p0.oro_virtual))
chk("movimiento conserva orden físico del Castillo ([cA, cB])", res_vi.cartas == [cA.uid, cB.uid], str(res_vi.cartas))
chk("cA y cB están en Cementerio", cA.zona is Zone.CEMENTERIO and cB.zona is Zone.CEMENTERIO)
chk("cC permanece en Castillo", cC.zona is Zone.CASTILLO and list(p0.castillo) == [cC])

# Selección ausente (seleccion=None): pago automático del tope legal
g.st.generar_oro_virtual(0, 1)
cD = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.CASTILLO)
p0.castillo.append(cD)  # Castillo: [cC, cD]
c_sin_sel_bot = Coste(oro=1, accion="botar", n=1, zona=Zone.CASTILLO, seleccion=None)
chk("botar sin selección es pagable automáticamente", puede_pagar_accion(g, 0, c_sin_sel_bot)[0])
res_ssb = pagar_accion(g, 0, c_sin_sel_bot)
chk("botar sin selección consumió el tope legal (cC)", res_ssb.cartas == [cC.uid], str(res_ssb.cartas))
chk("cC está en Cementerio", cC.zona is Zone.CEMENTERIO)
chk("cD permanece en Castillo", cD.zona is Zone.CASTILLO)

# Cartas protegidas intercaladas: se toman las disponibles correctas en orden físico
p0.castillo.clear()
cP1 = CardInst(uid=g.st.nuevo_uid(), def_id=d_talisman.id, owner=0, controller=None, zona=Zone.CASTILLO)
cP2 = CardInst(uid=g.st.nuevo_uid(), def_id=d_talisman.id, owner=0, controller=None, zona=Zone.CASTILLO)
cE = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.CASTILLO)
cF = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.CASTILLO)
cP1.jugandose = True
cP2.jugandose = True
p0.castillo.extend([cP1, cE, cP2, cF])  # Intercaladas: P1, E, P2, F
g.st.generar_oro_virtual(0, 1)

# UID protegida en selección es rechazada
c_sel_p1 = Coste(oro=1, accion="botar", n=2, zona=Zone.CASTILLO, seleccion=(cP1.uid, cE.uid))
chk("selección que incluye carta protegida intercalada no es pagable", not puede_pagar_accion(g, 0, c_sel_p1)[0])
try:
    pagar_accion(g, 0, c_sel_p1)
    chk("pagar con carta protegida en selección debe lanzar", False)
except CosteNoPagable:
    chk("pagar con carta protegida en selección lanza CosteNoPagable", True)

# Selección válida de las legales disponibles intercaladas (cE, cF)
c_sel_disp = Coste(oro=1, accion="botar", n=2, zona=Zone.CASTILLO, seleccion=(cE.uid, cF.uid))
chk("selección válida de disponibles intercaladas es pagable", puede_pagar_accion(g, 0, c_sel_disp)[0])
res_inter = pagar_accion(g, 0, c_sel_disp)
chk("botar intercaladas consumió cE y cF en orden", res_inter.cartas == [cE.uid, cF.uid], str(res_inter.cartas))
chk("cartas protegidas cP1 y cP2 permanecen intactas en Castillo", cP1.zona is Zone.CASTILLO and cP2.zona is Zone.CASTILLO)
chk("cE y cF están en Cementerio", cE.zona is Zone.CEMENTERIO and cF.zona is Zone.CEMENTERIO)

# Escasez de cartas disponibles: rechazo completo
p0.castillo = [cP1, cP2]  # Solo quedan protegidas, disponibles = 0
g.st.generar_oro_virtual(0, 1)
c_esc_b = Coste(oro=1, accion="botar", n=1, zona=Zone.CASTILLO)
chk("escasez de disponibles (0 < 1) no es pagable", not puede_pagar_accion(g, 0, c_esc_b)[0])
try:
    pagar_accion(g, 0, c_esc_b)
    chk("pagar con escasez debe lanzar", False)
except CosteNoPagable:
    chk("pagar con escasez lanza CosteNoPagable", True)
chk("Oro virtual intacto tras escasez", p0.oro_virtual == 1, str(p0.oro_virtual))

# n=0 y sus selecciones válidas e inválidas
c_n0_none = Coste(oro=1, accion="botar", n=0, zona=Zone.CASTILLO, seleccion=None)
c_n0_vacia = Coste(oro=1, accion="botar", n=0, zona=Zone.CASTILLO, seleccion=())
c_n0_inval = Coste(oro=1, accion="botar", n=0, zona=Zone.CASTILLO, seleccion=(cP1.uid,))

chk("n=0 con seleccion=None es pagable", puede_pagar_accion(g, 0, c_n0_none)[0])
chk("n=0 con seleccion=() es pagable", puede_pagar_accion(g, 0, c_n0_vacia)[0])
chk("n=0 con selección no vacía no es pagable", not puede_pagar_accion(g, 0, c_n0_inval)[0])

try:
    pagar_accion(g, 0, c_n0_inval)
    chk("pagar n=0 con selección no vacía debe lanzar", False)
except CosteNoPagable:
    chk("pagar n=0 con selección no vacía lanza CosteNoPagable", True)
chk("Oro virtual no cobrado tras n=0 inválido", p0.oro_virtual == 1, str(p0.oro_virtual))

res_n0 = pagar_accion(g, 0, c_n0_none)
chk("n=0 válido cobró el Oro", p0.oro_virtual == 0, str(p0.oro_virtual))
chk("n=0 no consumió cartas", res_n0.cartas == [], str(res_n0.cartas))

# Pago mixto de Oro virtual/físico y Botar
cG = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.CASTILLO)
p0.castillo.append(cG)
g.st.generar_oro_virtual(0, 1)  # 1 virtual
o_fisico = g.st.oro_de_prueba(0)  # 1 físico en Reserva
c_mixto = Coste(oro=2, accion="botar", n=1, zona=Zone.CASTILLO, seleccion=(cG.uid,))
chk("pago mixto (virtual + físico + botar) es pagable", puede_pagar_accion(g, 0, c_mixto)[0])
res_mix = pagar_accion(g, 0, c_mixto)
chk("pago mixto consumió Oro virtual", p0.oro_virtual == 0, str(p0.oro_virtual))
chk("pago mixto movió Oro físico a Pagado", o_fisico.zona is Zone.ORO_PAGADO)
chk("pago mixto botó cG al Cementerio", cG.zona is Zone.CEMENTERIO and res_mix.cartas == [cG.uid])

# Consulta repetida pura sin cambios de estado, log o RNG
eventos_antes = len(g.st.log.events)
rng_state_antes = g.rng.getstate()
for _ in range(5):
    puede_pagar_accion(g, 0, c_mixto)
    puede_pagar_accion(g, 0, c_salta)
    puede_pagar_accion(g, 0, c_bot_dup)
chk("consulta repetida no alteró log", len(g.st.log.events) == eventos_antes)
chk("consulta repetida no alteró RNG", g.rng.getstate() == rng_state_antes)

# Rechazos sin filtración en eventos públicos
eventos_pre_fallo = len(g.st.log.events)
c_fallo_priv = Coste(oro=0, accion="botar", n=1, zona=Zone.CASTILLO, seleccion="erroneo")
try:
    pagar_accion(g, 0, c_fallo_priv)
except CosteNoPagable:
    pass
chk("rechazo de botar no generó eventos en log", len(g.st.log.events) == eventos_pre_fallo)

# ==================================================================
# F3 etapa 8C-3 (#245): Barajar «de tu mano o que controles» (o_en_juego)
# ==================================================================
from myl.engine.costes import candidatas_de_coste  # noqa: E402

g = nueva()
p0 = g.st.jugadores[0]
p1 = g.st.jugadores[1]
for z in Zone:
    p0.zona(z).clear()
    p1.zona(z).clear()
d_arma = next(d for d in DB.by_type(CardType.ARMA))
w_mano = CardInst(uid=g.st.nuevo_uid(), def_id=d_arma.id, owner=0, controller=None, zona=Zone.MANO)
w_mesa = CardInst(uid=g.st.nuevo_uid(), def_id=d_arma.id, owner=0, controller=0, zona=Zone.LINEA_APOYO)
w_rival = CardInst(uid=g.st.nuevo_uid(), def_id=d_arma.id, owner=1, controller=1, zona=Zone.LINEA_APOYO)
al_mesa = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=0, zona=Zone.LINEA_DEFENSA)
p0.mano.append(w_mano)
p0.linea_apoyo.append(w_mesa)
p1.linea_apoyo.append(w_rival)
p0.linea_defensa.append(al_mesa)
g.st.generar_oro_virtual(0, 1)

c_ej = Coste(oro=1, accion="barajar", n=1, filtro="arma", o_en_juego=True)
c_sin = Coste(oro=1, accion="barajar", n=1, filtro="arma")
ok_ej, _ = puede_pagar_accion(g, 0, c_ej)
chk("o_en_juego: consulta confirma pago con alternativas", ok_ej)
chk("sin o_en_juego el Arma de la mesa no cuenta",
    [c.uid for c in candidatas_de_coste(g, 0, c_sin)] == [w_mano.uid])
pre_ev, pre_rng = len(g.st.log.events), g.rng.getstate()
puede_pagar_accion(g, 0, c_ej)
chk("o_en_juego: la consulta es pura (log y RNG)",
    len(g.st.log.events) == pre_ev and g.rng.getstate() == pre_rng)
# Rechazos antes de cobrar: sin selección, ajena, no Arma, duplicados, tipos inválidos
malas = [None, (w_rival.uid,), (al_mesa.uid,), (w_mesa.uid, w_mesa.uid), (True,),
         (float(w_mesa.uid),), (str(w_mesa.uid),), ()]
for sel in malas:
    pre_ev = len(g.st.log.events)
    try:
        pagar_accion(g, 0, Coste(oro=1, accion="barajar", n=1, filtro="arma",
                                 o_en_juego=True, seleccion=sel))
        chk(f"o_en_juego: selección {sel!r} debía rechazarse", False, "no lanzo")
    except CosteNoPagable:
        chk(f"o_en_juego: selección {sel!r} rechazada", True)
    chk(f"o_en_juego: {sel!r} no cobró Oro ni movió cartas",
        p0.oro_virtual == 1 and w_mesa.zona is Zone.LINEA_APOYO and w_mano.zona is Zone.MANO
        and len(g.st.log.events) == pre_ev)
# carta siendo jugada no es recurso
w_mesa.jugandose = True
chk("o_en_juego: un Arma jugándose no es candidata",
    [c.uid for c in candidatas_de_coste(g, 0, c_ej)] == [w_mano.uid])
w_mesa.jugandose = False
# pago correcto desde la mesa
res_ej = pagar_accion(g, 0, Coste(oro=1, accion="barajar", n=1, filtro="arma",
                                  o_en_juego=True, seleccion=(w_mesa.uid,)))
chk("o_en_juego: pagó con el Arma de la mesa",
    w_mesa.zona is Zone.CASTILLO and w_mesa in p0.castillo and res_ej.cartas == [w_mesa.uid])
chk("o_en_juego: cobró un Oro virtual", p0.oro_virtual == 0, str(p0.oro_virtual))
chk("o_en_juego: el Arma de la mano sigue en la Mano", w_mano.zona is Zone.MANO)
# N=0 con selección no vacía se rechaza antes de cobrar
g.st.generar_oro_virtual(0, 1)
try:
    pagar_accion(g, 0, Coste(oro=1, accion="barajar", n=0, filtro="arma",
                             o_en_juego=True, seleccion=(w_mano.uid,)))
    chk("o_en_juego: N=0 con selección debía rechazarse", False, "no lanzo")
except CosteNoPagable:
    chk("o_en_juego: N=0 con selección rechazado", True)
chk("o_en_juego: N=0 rechazado no cobró Oro", p0.oro_virtual == 1, str(p0.oro_virtual))

# ==================================================================
# ECL-026 P2 (#151): «No puede salir del juego» concedido no es candidata de
# costes que la saquen del juego ni puede pagarlos; consulta pura, rechazo sin
# mutar; el silencio de la carta lo quita (el marcador no).
# ==================================================================
hdr("C17  ECL-026: «No puede salir del juego» concedido y los costes")
from myl.engine import efectos as E026  # noqa: E402

g = nueva()
p0 = g.st.jugadores[0]
for pl in g.st.jugadores:
    for z in Zone:
        pl.zona(z).clear()
azi = next(d for d in DB.all() if d.numero.lstrip("0") == "151")
azi_i = CardInst(uid=g.st.nuevo_uid(), def_id=azi.id, owner=0, controller=0,
                 zona=Zone.LINEA_DEFENSA, texto_flags=azi.texto_flags)
p0.linea_defensa.append(azi_i)
E026.convertir(g, 0, carta=azi_i.uid, a="oro", duracion="proximo_turno",
               zona="oro_pagado", fuente=azi_i, habilidad={"restricciones": [{
                   "clave": "restr:nsj", "texto": "No puede salir del juego",
                   "objetivo": "propia", "prohibe": "salir_del_juego"}]})
chk("ECL-026: Azi convertido está en el Oro Pagado sin poder salir",
    azi_i.zona is Zone.ORO_PAGADO and not g.st.puede_salir_del_juego(azi_i))
g.st.generar_oro_virtual(0, 1)
pre_zonas = [(z.value, tuple(c.uid for c in pl.zona(z)))
             for pl in g.st.jugadores for z in Zone]
for accion in ("subir", "destruir", "poner_en_castillo"):
    coste_26 = Coste(oro=1, accion=accion, n=1, seleccion=(azi_i.uid,))
    pre_ev, pre_rng = len(g.st.log.events), g.rng.getstate()
    ok_26, _ = puede_pagar_accion(g, 0, coste_26)
    chk(f"ECL-026: {accion} con el Azi concedido no es pagable", not ok_26)
    chk(f"ECL-026: la consulta de {accion} es pura",
        len(g.st.log.events) == pre_ev and g.rng.getstate() == pre_rng)
    try:
        pagar_accion(g, 0, coste_26)
        chk(f"ECL-026: pagar {accion} debía rechazarse", False, "no lanzo")
    except CosteNoPagable:
        chk(f"ECL-026: pagar {accion} con el Azi rechazado", True)
    chk(f"ECL-026: el rechazo de {accion} no cobró Oro ni movió la carta",
        p0.oro_virtual == 1 and azi_i.zona is Zone.ORO_PAGADO)
c_ej26 = Coste(oro=1, accion="barajar", n=1, o_en_juego=True)
chk("ECL-026: Barajar de tu mano o que controles no ofrece al Azi",
    azi_i.uid not in [c.uid for c in candidatas_de_coste(g, 0, c_ej26)])
chk("ECL-026: ninguna carta cambió de zona",
    pre_zonas == [(z.value, tuple(c.uid for c in pl.zona(z)))
                  for pl in g.st.jugadores for z in Zone])
# Silenciada pierde la habilidad y ya puede pagar un coste que la saque.
E026.perder_habilidad(g, 1, carta=azi_i.uid, duracion="fin_de_turno")
ok_26, _ = puede_pagar_accion(
    g, 0, Coste(oro=1, accion="subir", n=1, seleccion=(azi_i.uid,)))
chk("ECL-026: silenciada, el Azi vuelve a poder pagar Subir", ok_26)

# ==================================================================
hdr("COSTE desterrar_castillo (#010/#055): fondo de un Castillo, atómico")

g = nueva(91)
p0, p1 = g.st.jugadores
fondo_rival = list(p1.castillo)[-3:]
decl = {"tipo": "accion", "accion": "desterrar_castillo", "n": 3,
        "de": "rival"}
coste_fondo = coste_activacion_declarado(
    decl, seleccion=tuple(c.uid for c in fondo_rival))
ok_fondo, motivo_fondo = puede_pagar_accion(g, 0, coste_fondo)
chk("desterrar_castillo: pagable con el fondo de un Castillo",
    ok_fondo, motivo_fondo)
pagado = pagar_accion(g, 0, coste_fondo)
chk("desterrar_castillo: paga las tres del fondo",
    pagado.cartas == [c.uid for c in fondo_rival], str(pagado.cartas))
chk("desterrar_castillo: van al Destierro de su dueño",
    all(c.zona is Zone.DESTIERRO for c in fondo_rival),
    str([c.zona.value for c in fondo_rival]))

g = nueva(92)
p0, p1 = g.st.jugadores
fondo_rival = list(p1.castillo)[-3:]
no_fondo = [c for c in p1.castillo if c not in fondo_rival][:3]
coste_malo = coste_activacion_declarado(
    decl, seleccion=tuple(c.uid for c in no_fondo))
try:
    pagar_accion(g, 0, coste_malo)
    movido_malo = True
except CosteNoPagable:
    movido_malo = False
chk("desterrar_castillo: una selección que no es el fondo se rechaza",
    not movido_malo)
chk("desterrar_castillo: el rechazo no mueve nada",
    all(c.zona is Zone.CASTILLO for c in no_fondo),
    str([c.zona.value for c in no_fondo]))

g = nueva(93)
p0, p1 = g.st.jugadores
coste_amb = coste_activacion_declarado(
    {"tipo": "accion", "accion": "desterrar_castillo", "n": 3,
     "de": "cualquiera"})
ok_amb, motivo_amb = puede_pagar_accion(g, 0, coste_amb)
try:
    pagar_accion(g, 0, coste_amb)
    pago_amb = True
except CosteNoPagable:
    pago_amb = False
chk("desterrar_castillo: dos Castillos exigen selección explícita",
    ok_amb and not pago_amb and "elegir" in motivo_amb, motivo_amb)

g = nueva(94)
p1 = g.st.jugadores[1]
p1.castillo.clear()
coste_corto = coste_activacion_declarado(decl)
ok_corto, motivo_corto = puede_pagar_accion(g, 0, coste_corto)
chk("desterrar_castillo: sin tres en el fondo no es pagable",
    not ok_corto, motivo_corto)

# ==================================================================
hdr("C-MOSTRAR  Mostrar como coste admite Mano y Cementerio")
g = nueva(95)
p = g.st.jugadores[0]
coste_mostrar = coste_activacion_declarado({
    "tipo": "accion", "accion": "mostrar", "n": 1,
    "zona": ["mano", "cementerio"],
})
chk("mostrar con dos zonas se normaliza a Mano+Cementerio",
    set(coste_mostrar.zona) == {Zone.MANO, Zone.CEMENTERIO},
    str(coste_mostrar.zona))
en_mano = p.mano[-1]
en_cementerio = p.mano[0]
g.st.mover(en_cementerio, Zone.CEMENTERIO, razon="prueba_mostrar")
ok_mostrar, motivo_mostrar = puede_pagar_accion(g, 0, coste_mostrar)
chk("mostrar es pagable con una carta en Mano o Cementerio",
    ok_mostrar, motivo_mostrar)
coste_cementerio = coste_activacion_declarado({
    "tipo": "accion", "accion": "mostrar", "n": 1,
    "zona": ["mano", "cementerio"],
}, seleccion=(en_cementerio.uid,))
res_mostrar = pagar_accion(g, 0, coste_cementerio)
chk("mostrar una carta del Cementerio no la mueve",
    en_cementerio.zona is Zone.CEMENTERIO,
    en_cementerio.zona.value)
chk("mostrar deja registrada la carta mostrada",
    list(res_mostrar.cartas) == [en_cementerio.uid],
    str(res_mostrar.cartas))
chk("la carta de la Mano sigue en la Mano",
    en_mano.zona is Zone.MANO, en_mano.zona.value)
try:
    coste_malo = coste_activacion_declarado({
        "tipo": "accion", "accion": "mostrar", "n": 1,
        "zona": ["reserva_oro"],
    })
    zona_mala = False
except CosteNoPagable:
    zona_mala = True
chk("mostrar no admite zonas fuera de Mano/Cementerio", zona_mala)

# ==================================================================
hdr("C-COMPUESTO  Atomicidad de costes compuestos (AGENTS 2.2)")
decl_comp = {
    "tipo": "compuesto",
    "seleccion_en": 1,
    "acciones": [
        {"tipo": "accion", "accion": "botar", "n": 3},
        {"tipo": "accion", "accion": "desterrar", "n": 1, "o_en_juego": True},
    ],
}

# 1) Selección ausente con 2 candidatas en Mano -> rechaza sin mover Castillo ni log
g = nueva(96)
p = g.st.jugadores[0]
p.reserva_oro.clear()
while len(p.mano) < 2:
    p.mano.append(p.castillo.popleft())
castillo_0 = list(p.castillo)
cementerio_0 = list(p.cementerio)
mano_0 = list(p.mano)
destierro_0 = list(p.destierro)
log_0 = len(g.st.log.events)
coste_sin_sel = coste_activacion_declarado(decl_comp, seleccion=None)
try:
    pagar_accion(g, 0, coste_sin_sel)
    sin_sel_rechazado = False
except CosteNoPagable:
    sin_sel_rechazado = True
chk("compuesto sin seleccion (2 candidatas) lanza CosteNoPagable", sin_sel_rechazado)
chk("compuesto sin seleccion deja Castillo intacto",
    list(p.castillo) == castillo_0, f"{len(castillo_0)} vs {len(p.castillo)}")
chk("compuesto sin seleccion deja Cementerio/Mano/Destierro intactos",
    list(p.cementerio) == cementerio_0 and list(p.mano) == mano_0
    and list(p.destierro) == destierro_0)
chk("compuesto sin seleccion no emite eventos en log",
    len(g.st.log.events) == log_0, f"{log_0} vs {len(g.st.log.events)}")

# 2) Selecciones inválidas (UID inexistente, str, bool) -> rechaza sin mutar
for bad_sel, etiqueta in (((999999,), "inexistente"), (("101",), "str"), ((True,), "bool")):
    g_b = nueva(97)
    p_b = g_b.st.jugadores[0]
    while len(p_b.mano) < 2:
        p_b.mano.append(p_b.castillo.popleft())
    cast_b = list(p_b.castillo)
    log_b = len(g_b.st.log.events)
    try:
        pagar_accion(g_b, 0, coste_activacion_declarado(decl_comp, seleccion=bad_sel))
        bad_ok = False
    except CosteNoPagable:
        bad_ok = True
    chk(f"compuesto seleccion {etiqueta} rechaza CosteNoPagable", bad_ok)
    chk(f"compuesto seleccion {etiqueta} deja Castillo y log intactos",
        list(p_b.castillo) == cast_b and len(g_b.st.log.events) == log_b)

# 3) Castillo insuficiente (2 cartas) -> rechaza sin mutar Mano ni log
g_c = nueva(98)
p_c = g_c.st.jugadores[0]
while len(p_c.castillo) > 2:
    p_c.cementerio.append(p_c.castillo.pop())
if not p_c.mano:
    p_c.mano.append(p_c.cementerio.pop())
mano_c = list(p_c.mano)
cast_c = list(p_c.castillo)
log_c = len(g_c.st.log.events)
try:
    pagar_accion(g_c, 0, coste_activacion_declarado(decl_comp, seleccion=(mano_c[0].uid,)))
    corto_ok = False
except CosteNoPagable:
    corto_ok = True
chk("compuesto con Castillo insuficiente rechaza", corto_ok)
chk("compuesto insuficiente deja Mano, Castillo y log intactos",
    list(p_c.mano) == mano_c and list(p_c.castillo) == cast_c
    and len(g_c.st.log.events) == log_c)

# 4) Pago compuesto válido -> bota 3 del Castillo y destierra elegida
g_ok = nueva(99)
p_ok = g_ok.st.jugadores[0]
if not p_ok.mano:
    p_ok.mano.append(p_ok.castillo.pop())
elegida = p_ok.mano[0]
tope_3 = list(p_ok.castillo)[:3]
res_comp = pagar_accion(g_ok, 0, coste_activacion_declarado(decl_comp, seleccion=(elegida.uid,)))
chk("compuesto valido destierra la elegida y bota 3 del Castillo",
    elegida.zona is Zone.DESTIERRO
    and all(c.zona is Zone.CEMENTERIO for c in tope_3)
    and len(res_comp.cartas) == 4, str(len(res_comp.cartas)))

# ==================================================================
# Mostrar propia fuente desde Mano + Oro (#3088 Duque Glauru)
# ==================================================================
g_m = nueva(100)
p_m = g_m.st.jugadores[0]
for z in Zone:
    p_m.zona(z).clear()
fuente_m = CardInst(uid=g_m.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.MANO)
otra_m = CardInst(uid=g_m.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=None, zona=Zone.MANO)
p_m.mano.extend([fuente_m, otra_m])
coste_mf = Coste(oro=1, accion="mostrar", n=1, fuente_propia=True)

# Sin Oro suficiente -> rechazo atomico sin revelar ni alterar log
ev_pre = len(g_m.st.log.events)
chk("mostrar fuente + 1 Oro sin Oro no es pagable", not puede_pagar_accion(g_m, 0, coste_mf, fuente=fuente_m)[0])
try:
    pagar_accion(g_m, 0, coste_mf, fuente=fuente_m)
    mf_fallo = False
except CosteNoPagable:
    mf_fallo = True
chk("mostrar fuente sin Oro lanza CosteNoPagable sin revelar ni loguear",
    mf_fallo and len(g_m.st.log.events) == ev_pre)

# Fuente fuera de la Mano -> rechazado
oro_m = g_m.st.oro_de_prueba(0)
fuente_mesa = CardInst(uid=g_m.st.nuevo_uid(), def_id=d_aliado.id, owner=0, controller=0, zona=Zone.LINEA_DEFENSA)
p_m.linea_defensa.append(fuente_mesa)
chk("mostrar fuente en mesa no es pagable", not puede_pagar_accion(g_m, 0, coste_mf, fuente=fuente_mesa)[0])
try:
    pagar_accion(g_m, 0, coste_mf, fuente=fuente_mesa)
    mf_mesa_fallo = False
except CosteNoPagable:
    mf_mesa_fallo = True
chk("mostrar fuente en mesa rechaza CosteNoPagable y no debita Oro",
    mf_mesa_fallo and oro_m.zona is Zone.RESERVA_ORO)

# Pago valido desde Mano -> revela fuente y cobra 1 Oro
chk("mostrar fuente en Mano con 1 Oro es pagable", puede_pagar_accion(g_m, 0, coste_mf, fuente=fuente_m)[0])
res_mf = pagar_accion(g_m, 0, coste_mf, fuente=fuente_m)
mostradas_mf = [e.datos.get("uid") for e in g_m.st.log.events if e.tipo == "mostrar_carta"]
chk("mostrar fuente revela solo la fuente, cobra 1 Oro y deja otra_m oculta",
    res_mf.cartas == [fuente_m.uid]
    and fuente_m.zona is Zone.MANO
    and mostradas_mf == [fuente_m.uid]
    and oro_m.zona is Zone.ORO_PAGADO)

# 5) Compuesto cuya primera parte vacía el Castillo (D17) -> corta sin RuntimeError
g_d17 = nueva(101)
p_d17 = g_d17.st.jugadores[0]
while len(p_d17.castillo) > 3:
    p_d17.cementerio.append(p_d17.castillo.pop())
if not p_d17.mano:
    p_d17.mano.append(p_d17.cementerio.pop())
elegida_d17 = p_d17.mano[0]
res_d17 = pagar_accion(
    g_d17, 0, coste_activacion_declarado(decl_comp, seleccion=(elegida_d17.uid,)),
)
chk("compuesto D17 termina en pagado_derrota sin RuntimeError",
    g_d17.st.ganador == 1
    and res_d17.estado == "pagado_derrota"
    and len(p_d17.castillo) == 0
    and elegida_d17.zona is Zone.MANO)

# 6) puede_pagar_accion compuesto con sub-acción 1 o 2 insuficiente -> False
g_ins = nueva(102)
p_ins = g_ins.st.jugadores[0]
while len(p_ins.castillo) > 2:
    p_ins.cementerio.append(p_ins.castillo.pop())
if not p_ins.mano:
    p_ins.mano.append(p_ins.cementerio.pop())
chk("puede_pagar_accion compuesto con botar 3 e 2 en Castillo -> False",
    not puede_pagar_accion(g_ins, 0, coste_activacion_declarado(decl_comp))[0])

g_sin_des = nueva(103)
p_sd = g_sin_des.st.jugadores[0]
for z in (Zone.MANO, Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
          Zone.RESERVA_ORO, Zone.ORO_PAGADO):
    p_sd.zona(z).clear()
chk("puede_pagar_accion compuesto sin cartas para desterrar -> False",
    not puede_pagar_accion(g_sin_des, 0, coste_activacion_declarado(decl_comp))[0])

# ==================================================================
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print("  - " + f)
    sys.exit(1)
print("OK: los costes no-Oro funcionan y son estrictos al 100%")
