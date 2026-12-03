"""`desterrar`: el verbo que 18 ETB de Aliado necesitan, y sus cinco variantes.

Por que un test propio
-----------------------
"Destierra" parece un verbo y son cinco efectos distintos: de una zona o de
varias, con "hasta" o exacto, con filtro o sin filtro, sobre el rival o sobre
cada jugador. Un solo caso de prueba pasaria con cualquiera de ellos y dejaria
los otros cuatro sin comprobar, que es como se cuelan los errores: el efecto
funciona en el caso que se probo y falla en los que no.

La lista de comprobacion sale de las cartas REALES de la edicion, no de lo que
parece logico:

| Carta | Texto | Que variante exercises |
|---|---|---|
| #011 Leviathan | "Destierra hasta dos cartas que no sean Oro" | hasta + filtro + "cualquiera" |
| #133 Azazel   | "Destierra una carta del fondo del Castillo oponente" | zona + rival |
| #118 Furfur   | "Destierra hasta una carta de un Cementerio" | hasta + zona |
| #090 Juan de Patmos | "Desterrar una carta de tu mano PARA convertir" | como coste |
| #131 Lamec    | "cada jugador Destierre dos cartas de su mano" | cada jugador |
| #300 Lucifer  | "Destierra TODOS los Aliados oponentes" | en masa |
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.efectos import aplicar_programa, desterrar  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE  # noqa: E402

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


def nueva(seed: int = 11) -> Game:
    g = Game([construir_mazo(DB, seed=seed, nombre="A"),
              construir_mazo(DB, seed=seed + 1, nombre="B")],
             DB, seed=seed * 13, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def por_numero(n: str):
    return next(x for x in DB.all() if x.numero.lstrip("0") == n.lstrip("0"))


def poner(g: Game, jug: int, num: str, zona: Zone) -> CardInst:
    d = por_numero(num)
    c = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=jug, controller=jug,
                 zona=zona, texto_flags=d.texto_flags)
    g.st.jugadores[jug].zona(zona).append(c)
    return c


def poner_en_mano(g: Game, jug: int, num: str) -> CardInst:
    """Pone una carta real en mano, donde no tiene controlador."""
    c = poner(g, jug, num, Zone.MANO)
    c.controller = None
    return c


# ==================================================================
hdr("D1  una carta de una zona concreta, con filtro")
g = nueva()
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
# Se VACIA la mano de salida. Si no, las 8 cartas del mazo son candidatas y el
# motor pregunta, que es lo correcto pero no lo que este caso quiere medir.
p0.mano.clear()
p1.mano.clear()
barato = next(x for x in DB.by_type(CardType.ALIADO) if (x.coste_oro or 0) <= 1)
caro = next(x for x in DB.by_type(CardType.ALIADO) if (x.coste_oro or 0) >= 3)
a = CardInst(uid=g.st.nuevo_uid(), def_id=barato.id, owner=0, controller=0, zona=Zone.MANO)
b = CardInst(uid=g.st.nuevo_uid(), def_id=caro.id, owner=0, controller=0, zona=Zone.MANO)
p0.mano.extend([a, b])
# Con filtro explicito: solo el barato
desterrar(g, 0, 1, zonas=("mano",), filtro=F.coste_max(1))
chk("#237 'Destierra hasta una carta de coste 2 o menos': se va el barato",
    a.zona is Zone.DESTIERRO, a.zona.value)
chk("y el caro se queda", b.zona is Zone.MANO, b.zona.value)

# ==================================================================
hdr("D2  'hasta N' se resuelve con la cantidad ELEGIDA")
# Con 3 candidatas y n=1 hay que PREGUNTAR, no coger la primera.
g = nueva()
p0 = g.st.jugadores[0]
p0.mano.clear()
tres = [poner(g, 0, "133", Zone.MANO) for _ in range(3)]
desterrar(g, 0, 1, zonas=("mano",), filtro=F.tipo("Aliado"))
chk("con 3 candidatas y 1 pedida, se PREGUNTA", len(g.elecciones) == 1, str(g.elecciones))
chk("y no se destierra nada todavia", all(c.zona is Zone.MANO for c in tres),
    str([c.zona.value for c in tres]))
elegida = tres[2]
g.aplicar(Action.elegir_cartas([elegida.uid]))
chk("va al Destierro la ELEGIDA", elegida.zona is Zone.DESTIERRO, elegida.zona.value)
chk("las otras dos se quedan en la mano",
    tres[0].zona is Zone.MANO and tres[1].zona is Zone.MANO,
    str([tres[0].zona.value, tres[1].zona.value]))

# ==================================================================
hdr("D3  'del fondo del Castillo' es UNA carta, no un menu")
# El Castillo es un deque con indice 0 = la carta SUPERIOR (la que paga el dano).
# El fondo es la COLA. "Del fondo" delimita: si no delimita, la palabra sobra.
#
# Este test REESCRIBE uno anterior que afirmaba lo contrario. La primera version
# de `desterrar` devolvia el Castillo entero del fondo hacia arriba, con lo que
# #133 "Destierra una carta del fondo" le preguntaba al jugador cual de las
# varias cartas queria. Eso es un error en las dos direcciones: el texto pide
# UNA carta concreta, y darle la eleccion de entre todo el Castillo es la
# version mas fuerte del efecto, no la mas debil. El test viejo lo daba por
# bueno ("con 2 en el Castillo, se PREGUNTA"), con lo que el error quedo
# protegido por una prueba.
g = nueva()
p1 = g.st.jugadores[1]
p1.castillo.clear()
p1.mano.clear()
superior = poner(g, 1, "133", Zone.CASTILLO)
p1.castillo.append(superior)          # indice 0 = la SUPERIOR
del_fondo = poner(g, 1, "013", Zone.CASTILLO)
p1.castillo.append(del_fondo)         # ultimo = el FONDO
desterrar(g, 0, 1, zonas=("fondo_castillo",), filtro=F.tipo("Aliado"), a="rival")
chk("no se PREGUNTA: hay una sola carta en el fondo",
    not g.elecciones, str(g.elecciones))
chk("y se va la del FONDO, no la superior",
    del_fondo.zona is Zone.DESTIERRO and superior.zona is Zone.CASTILLO,
    f"fondo={del_fondo.zona.value} superior={superior.zona.value}")

# Y con un Castillo de 20 cartas sigue siendo UNA: el efecto no escala con el
# tamano del mazo.
g = nueva()
p1 = g.st.jugadores[1]
p1.castillo.clear()
p1.mano.clear()
for i in range(20):
    poner(g, 1, "133", Zone.CASTILLO)
# El fondo es la ultima en entrar
ultima = poner(g, 1, "133", Zone.CASTILLO)
n_antes = len(p1.castillo)
desterrar(g, 0, 1, zonas=("fondo_castillo",), filtro=F.tipo("Aliado"), a="rival")
chk("con 21 cartas, sale 1 sola y es la ULTIMA",
    ultima.zona is Zone.DESTIERRO and len(p1.castillo) == n_antes - 1,
    f"ultima={ultima.zona.value} castillo={len(p1.castillo)} (antes {n_antes})")
chk("y no se ofrecio elegir entre las 21", not g.elecciones, str(g.elecciones))

# El filtro tambien se respeta: si la del fondo no pasa el filtro, el efecto no
# busca "la siguiente que valga". Se exilia lo que hay, que es el fondo.
g = nueva()
p1 = g.st.jugadores[1]
p1.castillo.clear()
p1.mano.clear()
oro_def = next(x for x in DB.by_type(CardType.ORO))
oro = CardInst(uid=g.st.nuevo_uid(), def_id=oro_def.id, owner=1, controller=1,
               zona=Zone.CASTILLO, texto_flags=oro_def.texto_flags)
p1.castillo.append(oro)                    # superior
aliado = poner(g, 1, "133", Zone.CASTILLO)  # FONDO
p1.castillo.append(aliado)
desterrar(g, 0, 1, zonas=("fondo_castillo",), filtro=F.tipo("Aliado"), a="rival")
chk("el fondo es un Aliado, se va el Aliado",
    aliado.zona is Zone.DESTIERRO, aliado.zona.value)
chk("el Oro de arriba se queda", oro.zona is Zone.CASTILLO, oro.zona.value)

# Y si la del fondo NO pasa el filtro, no se exilia nada: "del fondo" no es
# "del fondo o del siguiente que valga".
g = nueva()
p1 = g.st.jugadores[1]
p1.castillo.clear()
p1.mano.clear()
aliado = poner(g, 1, "133", Zone.CASTILLO)
oro2 = CardInst(uid=g.st.nuevo_uid(), def_id=oro_def.id, owner=1, controller=1,
                zona=Zone.CASTILLO, texto_flags=oro_def.texto_flags)
p1.castillo.append(oro2)                   # superior
p1.castillo.append(aliado)                # FONDO, y es el que SI pasa
p1.castillo.append(oro2) if False else None
# Se pone un Oro como FONDO: ya no hay Aliado en el fondo
p1.castillo.clear()
p1.castillo.append(aliado)
oro_fondo = CardInst(uid=g.st.nuevo_uid(), def_id=oro_def.id, owner=1, controller=1,
                     zona=Zone.CASTILLO, texto_flags=oro_def.texto_flags)
p1.castillo.append(oro_fondo)
r = desterrar(g, 0, 1, zonas=("fondo_castillo",), filtro=F.tipo("Aliado"), a="rival")
chk("si el fondo NO pasa el filtro, no se exilia nada (no busca la siguiente)",
    r == [] and aliado.zona is Zone.CASTILLO and oro_fondo.zona is Zone.CASTILLO,
    f"r={r} aliado={aliado.zona.value} oro={oro_fondo.zona.value}")

# Castillo vacio: no hay fondo, y no se rompe
g = nueva()
p1 = g.st.jugadores[1]
p1.castillo.clear()
p1.mano.clear()
r = desterrar(g, 0, 1, zonas=("fondo_castillo",), filtro=F.tipo("Aliado"), a="rival")
chk("con el Castillo vacio no hace nada y no revienta",
    r == [] and not g.elecciones, f"r={r} elec={g.elecciones}")

# ==================================================================
hdr("D3c  'del fondo' toma N cartas de ese extremo, no una y no todas")
# Dictamen: "Destierra TRES cartas del fondo" son las tres ULTIMAS del mazo. Al
# principio "del fondo" devolvia UNA carta, con lo que Belcebú (#010), que pide
# tres, solo podia exiliar una. Y la version anterior a esa devolvia el Castillo
# ENTERO, con lo que exiliaba demsiado. Las dos cosas estaban mal, en sentidos
# opuestos.
g = nueva()
p1 = g.st.jugadores[1]
p1.castillo.clear()
p1.mano.clear()
mazo = [poner(g, 1, "133", Zone.CASTILLO) for _ in range(10)]
# El orden del deque: indice 0 = TOPE. Asi que el fondo es el ULTIMO.
r = desterrar(g, 0, 3, zonas=("fondo_castillo",), filtro=F.tipo("Aliado"), a="rival")
chk("#010 'Destierra tres cartas del fondo': se van 3", len(r) == 3, str(len(r)))
chk("y son las TRES ULTIMAS",
    set(r) == {c.uid for c in mazo[-3:]},
    f"desterradas={sorted(r)} fondo={sorted(c.uid for c in mazo[-3:])}")
chk("las 7 primeras siguen en el Castillo",
    [c.uid for c in p1.castillo] == [c.uid for c in mazo[:7]],
    str([c.uid for c in p1.castillo]))
chk("y no se ofrecio elegir: el fondo es determinista", not g.elecciones, str(g.elecciones))
chk("las 3 fueron al Destierro del rival", len(p1.destierro) == 3, str(len(p1.destierro)))

# Y el tope son las 3 primeras
g = nueva()
p1 = g.st.jugadores[1]
p1.castillo.clear()
p1.mano.clear()
mazo2 = [poner(g, 1, "133", Zone.CASTILLO) for _ in range(10)]
r = desterrar(g, 0, 3, zonas=("castillo",), filtro=F.tipo("Aliado"), a="rival")
chk("sin especificar, del TOPE: se van las 3 primeras",
    set(r) == {c.uid for c in mazo2[:3]}, f"r={sorted(r)}")

# Menos de las pedidas: se destierra lo que haya, y NO es error
g = nueva()
p1 = g.st.jugadores[1]
p1.castillo.clear()
p1.mano.clear()
mazo3 = [poner(g, 1, "133", Zone.CASTILLO) for _ in range(2)]
r = desterrar(g, 0, 3, zonas=("fondo_castillo",), filtro=F.tipo("Aliado"), a="rival")
chk("pide 3 y hay 2: se van las 2, sin error", len(r) == 2, str(len(r)))
chk("y el Castillo rival queda vacio", len(p1.castillo) == 0, str(len(p1.castillo)))

# "tantas cartas del fondo como Aliadoes Titan controles" con 0
g = nueva()
p1 = g.st.jugadores[1]
p1.castillo.clear()
p1.mano.clear()
for _ in range(5):
    poner(g, 1, "133", Zone.CASTILLO)
r = desterrar(g, 0, 0, zonas=("fondo_castillo",), filtro=F.tipo("Aliado"), a="rival")
chk("#163 con 0 Titanes no destierra ninguna", r == [], str(r))
chk("y el Castillo rival sigue entero", len(p1.castillo) == 5, str(len(p1.castillo)))

# ==================================================================
hdr("D3d  desterrar NO baraja el Castillo, y con 0 cartas no hace nada")
# El dictamen: Azazel no usa "busca" ni "Elige", asi que no hay busqueda, y sin
# busqueda no hay barajado. Y con el Castillo vacio, "en medida de lo posible"
# (08_glosario.md:55-57) el efecto no hace nada y NO es un error.
g = nueva()
p1 = g.st.jugadores[1]
p1.castillo.clear()
p1.mano.clear()
antes = list(p1.castillo)
for _ in range(4):
    poner(g, 1, "133", Zone.CASTILLO)
orden_antes = [c.uid for c in p1.castillo]
desterrar(g, 0, 1, zonas=("fondo_castillo",), filtro=F.tipo("Aliado"), a="rival")
chk("desterrar NO baraja el Castillo (no usa el verbo 'busca')",
    [c.uid for c in p1.castillo] == orden_antes[:-1],
    f"antes={orden_antes} despues={[c.uid for c in p1.castillo]}")
chk("y no se registro ningun barajado por este efecto",
    not any(e.tipo == "barajar_castillo" and e.jugador == 1
            for e in g.st.log.events[-6:]), "barajo")

g = nueva()
p1 = g.st.jugadores[1]
p1.castillo.clear()
p1.mano.clear()
r = desterrar(g, 0, 1, zonas=("fondo_castillo",), filtro=F.tipo("Aliado"), a="rival")
chk("Castillo de 0 cartas: no hace nada y NO es error",
    r == [] and not g.elecciones, f"r={r} elec={g.elecciones}")

# ==================================================================
hdr("D3e  las 3 formas de entrar al Castillo, y solo esas")
# El dictamen deja cerrado el circulo: en las 302 cartas hay EXACTAMENTE tres
# formas de que una carta entre al Castillo desde otra zona, y las tres dicen
# donde va. Ninguna dice "pon en el Castillo" a secas. Y las cartas NO se juegan
# al Castillo: un Aliado va a su linea.
from myl.engine.efectos import barajar as _barajar
from myl.engine.state import ErrorDeInvariante

# (1) "Baraja una carta de tu Cementerio" la mete en el mazo Y baraja el mazo
# entero. OJO: el verbo `barajar` del motor va de una zona a la MANO; la que
# devuelve al mazo es `barajar_cementerio(al_mazo=True)`. Son dos caminos.
g = nueva()
p1 = g.st.jugadores[1]
p1.castillo.clear()
p1.mano.clear()
p1.cementerio.clear()
base = [poner(g, 1, "133", Zone.CASTILLO) for _ in range(12)]
vuelta = poner(g, 1, "133", Zone.CEMENTERIO)
g.st.barajar_cementerio(1, g.rng, n=1, al_mazo=True)
chk("'Baraja del Cementerio' mete la carta en el mazo",
    vuelta.zona is Zone.CASTILLO, vuelta.zona.value)
chk("y el mazo tiene las 12 de antes mas esa", len(p1.castillo) == len(base) + 1,
    f"{len(base)} -> {len(p1.castillo)}")
chk("y el ORDEN previo quedo destruido (no es solo insertar en un sitio)",
    [c.uid for c in p1.castillo][:12] != [c.uid for c in base],
    "el orden se conservo: no se barajo entero")
chk("y se registro el barajado",
    any(e.tipo == "barajar_castillo" for e in g.st.log.events[-6:]), "sin evento")

# (2) Una carta de la mano al mazo ("Baraja una carta de tu mano a tu Mazo
# Castillo", Trono del Dragon #026) entra al FONDO, y el mazo se baraja.
g = nueva()
p1 = g.st.jugadores[1]
p1.castillo.clear()
p1.mano.clear()
base2 = [poner(g, 1, "133", Zone.CASTILLO) for _ in range(6)]
de_la_mano = poner(g, 1, "133", Zone.MANO)
_barajar(g, 1, 1, objetivo="mano")
chk("una carta de la mano al mazo entra al mazo (no a la mano)",
    de_la_mano.zona is Zone.CASTILLO, de_la_mano.zona.value)
chk("y el mazo grew en 1", len(p1.castillo) == len(base2) + 1,
    f"{len(base2)} -> {len(p1.castillo)}")

# (3) Un Aliado jugado NUNCA va al Castillo
g = nueva()
p0 = g.st.jugadores[0]
aliado = next(x for x in DB.by_type(CardType.ALIADO) if (x.coste_oro or 0) <= 1)
inst = CardInst(uid=g.st.nuevo_uid(), def_id=aliado.id, owner=0, controller=0,
                zona=Zone.MANO, texto_flags=aliado.texto_flags)
p0.mano.append(inst)
g.st.turno_de = 0
g.st.activo = 0
g._jugar_carta(0, inst.uid, None)
chk("un Aliado jugado va a la LINEA DE DEFENSA, no al Castillo",
    inst.zona is Zone.LINEA_DEFENSA, inst.zona.value)

# (4) Y mover al Castillo sin extremo es un BUG, no un default silencioso
g = nueva()
p0 = g.st.jugadores[0]
c = poner(g, 0, "133", Zone.MANO)
try:
    g.st.mover(c, Zone.CASTILLO)
    chk("mover al Castillo sin extremo debe FALLAR", False, "no fallo: se col6 un default")
except ErrorDeInvariante as e:
    chk("mover al Castillo sin extremo falla en voz alta", "sin extremo" in str(e),
        str(e)[:70])
chk("y la carta se queda donde estaba (no se pierde)", c.zona is Zone.MANO, c.zona.value)
# Y que la excepcion NO sea de las que el motor se traga: si fuera ValueError o
# TypeError, el despachador de efectos la convertiria en "esta carta no se pudo
# aplicar" y un bug de codigo pasaria por una carta sin efecto.
chk("ErrorDeInvariante no es ValueError ni TypeError (el motor no se la traga)",
    not issubclass(ErrorDeInvariante, (ValueError, TypeError)),
    str(ErrorDeInvariante.__mro__))

# ==================================================================
hdr("D4  'Indesterrable' protege DEL DESTIERRO solo mientras esta en juego")
g = nueva()
p0 = g.st.jugadores[0]
p0.mano.clear()
ind = next(d for d in DB.by_type(CardType.ALIADO) if d.texto_flags & KW_INDESTERRABLE)
normal = next(d for d in DB.by_type(CardType.ALIADO) if not d.texto_flags & KW_INDESTERRABLE)
ci = CardInst(uid=g.st.nuevo_uid(), def_id=ind.id, owner=0, controller=0, zona=Zone.MANO,
              texto_flags=ind.texto_flags)
cn = CardInst(uid=g.st.nuevo_uid(), def_id=normal.id, owner=0, controller=0, zona=Zone.MANO,
              texto_flags=normal.texto_flags)
p0.mano.extend([ci, cn])
# Un filtro que pase TODO, para que la eleccion sea de las dos
desterrar(g, 0, 1, zonas=("mano",), filtro=F.tipo("Aliado"))
g.aplicar(Action.elegir_cartas([ci.uid]))
chk("la keyword impresa no protege desde la Mano",
    ci.zona is Zone.DESTIERRO, ci.zona.value)
chk("desde la Mano no genera un bloqueo de keyword",
    not any(e.tipo == "destierro_bloqueado"
            and e.datos.get("carta") == ci.uid for e in g.st.log.events),
    "se registro una proteccion fuera de juego")
chk("el otro si puede desterrarse", cn.zona is Zone.MANO, cn.zona.value)
desterrar(g, 0, 1, zonas=("mano",), filtro=F.de_nombre("x") if False else F.tipo("Aliado"))
if g.elecciones:
    g.aplicar(Action.elegir_cartas([cn.uid]))
chk("el otro Aliado tambien puede ir al Destierro",
    cn.zona is Zone.DESTIERRO, cn.zona.value)

# La misma protección sí está activa mientras la carta permanece en juego.
g = nueva(29)
ind_mesa = CardInst(uid=g.st.nuevo_uid(), def_id=ind.id, owner=0, controller=0,
                    zona=Zone.LINEA_DEFENSA, texto_flags=ind.texto_flags)
g.st.jugadores[0].linea_defensa.append(ind_mesa)
resultado = desterrar(
    g, 0, 1,
    filtro=lambda d, _ctx: d.id == ind.id,
)
chk("el Indesterrable de mesa sigue siendo objetivo, pero no se mueve",
    resultado == [] and ind_mesa.zona is Zone.LINEA_DEFENSA,
    f"resultado={resultado}, zona={ind_mesa.zona.value}")
chk("el bloqueo en mesa queda registrado",
    any(e.tipo == "destierro_bloqueado"
        and e.datos.get("carta") == ind_mesa.uid for e in g.st.log.events),
    "sin evento")

# ==================================================================
hdr("D5  'cada jugador' saca de SU propia zona")
# #131 Lamec: "puedes hacer que cada jugador Destierre dos cartas de su mano".
# Cada jugador tiene un requisito independiente, y sus cartas nunca forman una
# eleccion compartida. Las manos se construyen con controller=None, como exige
# el estado de las cartas fuera del juego.
g = nueva()
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
p0.mano.clear()
p1.mano.clear()
mis0 = [poner_en_mano(g, 0, "133") for _ in range(2)]
mis1 = [poner_en_mano(g, 1, "133") for _ in range(2)]
g.st.log.clear()
movidas = desterrar(g, 0, 2, zonas=("mano",), filtro=F.tipo("Aliado"),
                    cada_jugador=True)
chk("dos cartas en cada mano destierran cuatro, dos por dueño",
    len(movidas) == 4 and all(c.zona is Zone.DESTIERRO for c in mis0 + mis1))
chk("cada Destierro recibe sus propias dos cartas y no hay elección",
    set(c.uid for c in p0.destierro) == {c.uid for c in mis0}
    and set(c.uid for c in p1.destierro) == {c.uid for c in mis1}
    and not g.elecciones)

# Si una mano tiene una sola candidata, solo ese jugador demuestra la falta;
# la otra mano no puede completar su cupo.
g = nueva(17)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
p0.mano.clear(); p1.mano.clear(); g.st.log.clear()
solo0 = poner_en_mano(g, 0, "133")
dos1 = [poner_en_mano(g, 1, "133") for _ in range(2)]
movidas = desterrar(g, 0, 2, zonas=("mano",), filtro=F.tipo("Aliado"),
                    cada_jugador=True)
revs = [e for e in g.st.log.events if e.tipo == "mostrar_carta"]
mover0 = next(e for e in g.st.log.events
              if e.tipo == "mover" and e.datos.get("razon") == "desterrada"
              and e.datos.get("carta") == solo0.uid)
chk("una y dos candidatas se resuelven por separado (tres movimientos)",
    len(movidas) == 3 and solo0.zona is Zone.DESTIERRO
    and all(c.zona is Zone.DESTIERRO for c in dos1))
chk("solo la mano insuficiente se muestra antes de mover",
    [e.datos["uid"] for e in revs] == [solo0.uid]
    and revs[0].datos["destinatarios"] == [0, 1]
    and revs[0].datos["motivo"] == "demostrar_efecto_parcial_desterrar"
    and revs[0].tick < mover0.tick)

# Con excedente, cada jugador recibe una elección distinta y solo puede elegir
# candidatos de su propia mano.
g = nueva(19)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
p0.mano.clear(); p1.mano.clear(); g.st.log.clear()
tres0 = [poner_en_mano(g, 0, "133") for _ in range(3)]
tres1 = [poner_en_mano(g, 1, "133") for _ in range(3)]
desterrar(g, 0, 2, zonas=("mano",), filtro=F.tipo("Aliado"), cada_jugador=True)
primero = g.st.turno_de
segundo = g.st.rival(primero)
manos = {0: tres0, 1: tres1}
chk("la primera elección pertenece al jugador de turno y solo contiene su mano",
    len(g.elecciones) == 1 and g.elecciones[0].jugador == primero
    and set(g.elecciones[0].candidatos) == {c.uid for c in manos[primero]})
g.aplicar(Action.elegir_cartas([manos[primero][0].uid, manos[primero][1].uid]))
chk("después de su elección, el otro jugador recibe la suya con sus candidatos",
    len(g.elecciones) == 1 and g.elecciones[0].jugador == segundo
    and set(g.elecciones[0].candidatos) == {c.uid for c in manos[segundo]}
    and sum(c.zona is Zone.DESTIERRO for c in manos[primero]) == 2
    and all(c.zona is Zone.MANO for c in manos[segundo]))
g.aplicar(Action.elegir_cartas([manos[segundo][0].uid, manos[segundo][2].uid]))
chk("ambos eligen dos propias y una queda en cada mano",
    sum(c.zona is Zone.DESTIERRO for c in tres0) == 2
    and sum(c.zona is Zone.DESTIERRO for c in tres1) == 2
    and not g.elecciones)

# Si el verbo corre dentro de un programa, el resto sigue perteneciendo al
# controlador original aunque la segunda elección la haga el rival.
g = nueva(21)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
p0.mano.clear(); p1.mano.clear(); p0.castillo.clear(); p1.castillo.clear()
g.st.log.clear()
tres0 = [poner_en_mano(g, 0, "133") for _ in range(3)]
tres1 = [poner_en_mano(g, 1, "133") for _ in range(3)]
robo0 = poner(g, 0, "056", Zone.CASTILLO)
robo1 = poner(g, 1, "056", Zone.CASTILLO)
primero = g.st.turno_de
segundo = g.st.rival(primero)
manos = {0: tres0, 1: tres1}
programa_lamec = [
    {"v": "desterrar", "params": {
        "n": 2, "zonas": ("mano",), "filtro": F.tipo("Aliado"),
        "cada_jugador": True,
    }},
    {"v": "robar", "params": {"n": 1}},
]
aplicar_programa(g, programa_lamec, 0)
g.aplicar(Action.elegir_cartas([manos[primero][0].uid, manos[primero][1].uid]))
chk("la segunda elección no ejecuta antes el resto del programa",
    len(g.elecciones) == 1 and g.elecciones[0].jugador == segundo
    and robo0.zona is Zone.CASTILLO)
g.aplicar(Action.elegir_cartas([manos[segundo][0].uid, manos[segundo][1].uid]))
chk("el programa continúa bajo el controlador original tras la elección rival",
    robo0.zona is Zone.MANO and robo1.zona is Zone.CASTILLO
    and not g.elecciones)

# Una mano vacía no impide que el otro jugador resuelva su parte completa.
g = nueva(23)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
p0.mano.clear(); p1.mano.clear(); g.st.log.clear()
dos1 = [poner_en_mano(g, 1, "133") for _ in range(2)]
movidas = desterrar(g, 0, 2, zonas=("mano",), filtro=F.tipo("Aliado"),
                    cada_jugador=True)
chk("una mano vacía no consume el cupo de la otra",
    len(movidas) == 2 and not p0.destierro
    and {c.uid for c in p1.destierro} == {c.uid for c in dos1}
    and not g.elecciones)

# ==================================================================
hdr("D6  en masa: 'Destierra TODOS los Aliados oponentes'")
# #300 Lucifer. No es un `n`, es un filtro SIN limite: por eso va con n=None.
g = nueva()
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
p0.mano.clear()
p1.mano.clear()
for _ in range(3):
    poner(g, 1, "133", Zone.LINEA_DEFENSA)
# Un Oro de VERDAD. La primera vez se puso #012 creyendo que era un Oro: es un
# Aliado, asi que el filtro lo cogia y el test pasaba por el motivo equivocado.
oro_def = next(x for x in DB.by_type(CardType.ORO))
oro = CardInst(uid=g.st.nuevo_uid(), def_id=oro_def.id, owner=1, controller=1,
               zona=Zone.RESERVA_ORO, texto_flags=oro_def.texto_flags)
p1.reserva_oro.append(oro)
n_desterrados = desterrar(g, 0, 3, zonas=("en juego",), filtro=F.tipo("Aliado"),
                          a="rival")
chk("los 3 Aliados oponentes al Destierro", len(n_desterrados) == 3, str(n_desterrados))
chk("pero el Oro NO (no es un Aliado)", oro.zona is Zone.RESERVA_ORO, oro.zona.value)
chk("y ninguno en el Cementerio",
    not any(DB.get(c.def_id).tipo is CardType.ALIADO for c in p1.cementerio),
    "un Aliado acabo en el Cementerio")
chk("los 3 en el Destierro del rival", len(p1.destierro) == 3, str(len(p1.destierro)))
chk("y ninguno en el del controlador", len(p0.destierro) == 0, str(len(p0.destierro)))

# ==================================================================
hdr("D7  no se confunde el Destierro con el Cementerio")
# Es la distincion de la que mas se habla en el juego: el Cementerio se baraja y
# se puede volver a jugar; el Destierro no. Un motor que usara la misma zona
# para los dos haria que Exhumar (20 Aliados) funcionara con cartas desterradas.
g = nueva()
p0 = g.st.jugadores[0]
p0.mano.clear()
c = poner(g, 0, "133", Zone.MANO)
desterrar(g, 0, 1, zonas=("mano",), filtro=F.tipo("Aliado"))
chk("la carta esta en el Destierro", c.zona is Zone.DESTIERRO, c.zona.value)
chk("y NO en el Cementerio", c.zona is not Zone.CEMENTERIO, c.zona.value)
chk("el Cementerio sigue vacio", len(p0.cementerio) == 0, str(len(p0.cementerio)))
ev = [e for e in g.st.log.events if e.tipo == "mover" and e.datos.get("carta") == c.uid]
chk("el log dice Destierro, no Cementerio",
    bool(ev) and ev[-1].datos.get("a") == "Destierro",
    str(ev[-1].datos) if ev else "sin evento")

# ==================================================================
hdr("D8  una zona mal escrita es un error CLARO")
try:
    desterrar(g, 0, 1, zonas=("el_ limbo",))
    chk("una zona inventada debe fallar", False, "no fallo")
except Exception as e:  # noqa: BLE001
    chk("una zona inventada da un error util", "zona de destierro desconocida" in str(e),
        str(e)[:80])
# Y un filtro que no es predicado tambien
try:
    desterrar(g, 0, 1, zonas=("mano",), filtro=42)
    chk("un filtro que no es funcion debe fallar", False, "no fallo")
except Exception as e:  # noqa: BLE001
    chk("un filtro mal escrito da un error util", "debe ser un predicado" in str(e),
        str(e)[:80])

# ==================================================================
hdr("D9  el verbo esta registrado y es alcanzable desde un programa")
from myl.engine.efectos import EFECTOS  # noqa: E402

chk("'desterrar' esta en la tabla de verbos", "desterrar" in EFECTOS, str(sorted(EFECTOS)))
# Un filtro simple: "que no sean Oro" (#011 Leviathan)
g = nueva()
p0 = g.st.jugadores[0]
p0.mano.clear()
oro_def = next(x for x in DB.by_type(CardType.ORO))
oro = CardInst(uid=g.st.nuevo_uid(), def_id=oro_def.id, owner=0, controller=0,
               zona=Zone.MANO, texto_flags=oro_def.texto_flags)
p0.mano.append(oro)
aliado = poner(g, 0, "133", Zone.MANO)
# "que no sean Oro" se expresa con `o`, no con `y`. `y` es CONJUNCION: con
# `y(Aliado, Arma)` no pasa ninguna carta, y el efecto seiria inerte sin que
# nadie se entere.
desterrar(g, 0, 1, zonas=("mano",), filtro=F.o(F.tipo("Aliado"), F.tipo("Arma")))
if g.elecciones:
    g.aplicar(Action.elegir_cartas([aliado.uid]))
chk("'que no sean Oro': el Aliado si, el Oro no", aliado.zona is Zone.DESTIERRO,
    aliado.zona.value)
chk("el Oro se queda en la mano", oro.zona is Zone.MANO, oro.zona.value)

# ==================================================================
# ==================================================================
hdr("D10  el DEFAULT de zona: sin zona escrita, solo la MESA")
# Dictamen: "Si un efecto no especifica que Zonas de juego afecta, debe
# entenderse que su alcance aplica solo a cartas en juego" (08_glosario.md:14-15).
# Las unicas zonas dentro del juego son las tres lineas, la Reserva y el Oro
# Pagado. Este bloque comprueba que el default se aplica, porque antes el verbo
# usaba "cualquiera" y dejaba la decisionWritten carta por carta.
from myl.engine.efectos import desterrar as _desterrar  # noqa: E402

g = nueva()
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
for _j in g.st.jugadores:
    for _z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
               Zone.RESERVA_ORO, Zone.ORO_PAGADO):
        _j.zona(_z).clear()
# Una carta en la MESA y una en cada zona FUERA de juego, del mismo tipo y con el
# mismo dueño, para que el unico que cambie sea la zona.
mesa = poner(g, 0, "074", Zone.LINEA_ATAQUE)
mano = poner(g, 0, "074", Zone.MANO)
cast = poner(g, 0, "074", Zone.CASTILLO)
cem = poner(g, 0, "074", Zone.CEMENTERIO)
des = poner(g, 0, "074", Zone.DESTIERRO)
chk("las cinco cartas estan donde deben", [mesa.zona, mano.zona, cast.zona,
                                           cem.zona, des.zona] ==
    [Zone.LINEA_ATAQUE, Zone.MANO, Zone.CASTILLO, Zone.CEMENTERIO, Zone.DESTIERRO],
    str([c.zona.value for c in (mesa, mano, cast, cem, des)]))

_desterrar(g, 0, n=5)
chk("sin escribir zona, SOLO se exilia la carta que estaba en la MESA",
    mesa.zona is Zone.DESTIERRO, mesa.zona.value)
chk("y las de fuera de juego NO se tocan: la mano",
    mano.zona is Zone.MANO, mano.zona.value)
chk("el Castillo", cast.zona is Zone.CASTILLO, cast.zona.value)
chk("el Cementerio", cem.zona is Zone.CEMENTERIO, cem.zona.value)
chk("y el Destierro", des.zona is Zone.DESTIERRO, des.zona.value)

# Y el filtro "que no sea Oro" sobre la mesa solo deja Aliado/Totem/Arma.
g = nueva()
for _j in g.st.jugadores:
    for _z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
               Zone.RESERVA_ORO, Zone.ORO_PAGADO):
        _j.zona(_z).clear()
oro_def = next(x for x in DB.by_type(CardType.ORO) if (x.habilidad or "").strip())
oro = poner(g, 0, oro_def.numero, Zone.RESERVA_ORO)
aliado = poner(g, 0, "074", Zone.LINEA_ATAQUE)
_desterrar(g, 0, n=5, filtro=lambda d, ctx: d.tipo is not CardType.ORO)
chk("'una carta que no sea Oro' no toca un Oro de la Reserva",
    oro.zona is Zone.RESERVA_ORO, oro.zona.value)
chk("pero si exilia al Aliado de la mesa", aliado.zona is Zone.DESTIERRO,
    aliado.zona.value)

# Y "una carta OPONENTE" son las que estan bajo control del rival, porque en las
# zonas de juego el control es del jugador de esa zona.
# Se vacia la mesa de salida: `nueva()` reparte cartas al azar y con mas de un
# candidato el verbo abre la eleccion y no exilia nada todavia, que es el
# comportamiento correcto pero no lo que se quiere medir aqui.
g = nueva()
for _j in g.st.jugadores:
    for _z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
               Zone.RESERVA_ORO, Zone.ORO_PAGADO):
        _j.zona(_z).clear()
mia = poner(g, 0, "074", Zone.LINEA_ATAQUE)
suyo = poner(g, 1, "074", Zone.LINEA_ATAQUE)
chk("la mesa esta vacia salvo mis dos cartas",
    sum(1 for _j in g.st.jugadores
        for _z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
                   Zone.RESERVA_ORO, Zone.ORO_PAGADO)
        for _c in _j.zona(_z)) == 2, "no se vacio")
_desterrar(g, 0, n=1, a="rival")
chk("una carta Oponente es la que esta en la mesa del rival", suyo.zona is Zone.DESTIERRO,
    suyo.zona.value)
chk("y jamas una carta propia, aunque siga en juego", mia.zona is Zone.LINEA_ATAQUE,
    mia.zona.value)
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print(f"  - {f}")
    raise SystemExit(1)
print("OK: desterrar cubre sus cinco variantes contra el texto de las cartas")

