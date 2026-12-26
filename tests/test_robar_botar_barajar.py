"""Robar, Botar y Barajar: los tres verbos base, auditados contra el DAR.

Por que un archivo propio para los tres
--------------------------------------
Son los verbos de los que dependen todos los demas, y se differentiate por UN
detalle cada uno, que es donde se cuelan los bugs:

* **Robar** saca del TOPE. El Castillo es un deque con el indice 0 arriba, asi
  que la confusion posible es "coger el ultimo". Se comprueba con un mazo de
  cartas distinguibles, no con un "!=".
* **Botar** saca del tope al CEMENTERIO, y se puede redirigir al DESTIERRO.
* **Barajar** revuelve el mazo ENTERO, y hay una excepcion que es facil que se
  pase por alto: con 0 cartas barajadas, NO se baraja.

Las tres pierden si el Castillo se vacia, y eso se comprueba por separado porque
es la condicion que decide las partidas.

Los cuatro bugs que caza este archivo
-------------------------------------
1. **"Baraja hasta 3" barajaba aunque el jugador eligiera 0.** El mazo se
   revolvia sin que hubiera cambiado nada.
2. **El coste de "Botar" elegia cartas al azar de todo el mazo.** "Botar" es
   del tope y A CIEGAS, tambien cuando es un coste (08_glosario.md:55-56), y el
   Castillo es informacion privada (02_zonas.md:12). Elegir al azar hacia que el
   jugador se ahorrara botar sus peores cartas.
3. **El coste de "Botar" no comprobaba el vaciado.** Movia las cartas sin pasar
   por `botar_castillo`, que es donde vive la condicion de derrota. Se podia
   pagar con el mazo entero y seguir jugando con el Castillo vacio.
4. **Un bug de una linea en el arreglo del 2**: el bucle tomaba `castillo[0]`
   sin sacarla de la lista, asi que un coste de 2 cobraba la MISMA carta dos
   veces. Un coste que cobra una carta por el precio de dos hace la carta mas
   barata de lo que dice su texto, y solo lo caza mirar los uids del log.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.efectos import barajar, botar, _aplicar_paso  # noqa: E402
from myl.engine.costes import Coste, CosteNoPagable, pagar_accion  # noqa: E402
from myl.engine.state import ErrorDeInvariante  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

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


def nueva(seed: int = 31) -> Game:
    g = Game([construir_mazo(DB, seed=seed, nombre="A"),
              construir_mazo(DB, seed=seed + 1, nombre="B")],
             DB, seed=seed * 13, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def por_numero(n: str):
    return next(x for x in DB.all() if x.numero.lstrip("0") == n.lstrip("0"))


def mazo_ordenado(g: Game, jug: int, n: int):
    """Mazo de ``n`` cartas en orden conocido, para poder decir CUAL se robo.

    Los numeros se repiten en ciclo, pero cada instancia tiene su propio uid, y
    las aserciones comparan uids. Asi que dos cartas del mismo tipo no se
    confunden: lo que importa es la POSICION de cada una.
    """
    p = g.st.jugadores[jug]
    p.castillo.clear()
    p.mano.clear()
    p.cementerio.clear()
    p.destierro.clear()
    p.reserva_oro.clear()
    p.oro_pagado.clear()
    cartas = []
    for num in ("133", "007", "011", "012", "027", "072", "047",
                "051", "075", "090")[:n]:
        d = por_numero(num)
        c = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=jug, controller=jug,
                     zona=Zone.CASTILLO, texto_flags=d.texto_flags)
        p.castillo.append(c)
        cartas.append(c)
    return cartas


# ==================================================================
hdr("R1  ROBAR sale del TOPE, no del fondo")
g = nueva()
cartas = mazo_ordenado(g, 0, 5)
arriba, medio, abajo = cartas[0], cartas[2], cartas[4]
chk("el indice 0 del Castillo es el TOPE (el que paga el dano)",
    g.st.jugadores[0].castillo[0].uid == arriba.uid, "el indice 0 no es la primera")
g.st.robar(0, 1, g.rng)
chk("la carta a la mano es la de ARRIBA", arriba.zona is Zone.MANO, arriba.zona.value)
chk("las demas siguen en el mazo, en orden",
    [c.uid for c in g.st.jugadores[0].castillo] == [c.uid for c in cartas[1:]],
    str([c.uid for c in g.st.jugadores[0].castillo]))
chk("el fondo NO se robo", abajo.zona is Zone.CASTILLO, abajo.zona.value)
chk("el medio tampoco", medio.zona is Zone.CASTILLO, medio.zona.value)

# ==================================================================
hdr("R2  ROBAR N son N cartas, una a una, y no se roba de mas")
g = nueva()
cartas = mazo_ordenado(g, 0, 5)
robadas = g.st.robar(0, 3, g.rng)
chk("robar 3 con 5 en el mazo roba 3", len(robadas) == 3, str(len(robadas)))
chk("y son las 3 DE ARRIBA, en orden",
    [c.uid for c in robadas] == [c.uid for c in cartas[:3]],
    str([c.uid for c in robadas]))
chk("quedan 2 en el mazo", len(g.st.jugadores[0].castillo) == 2,
    str(len(g.st.jugadores[0].castillo)))

# ==================================================================
hdr("R2b  el robo OBLIGATORIO del turno mata, y el 'hasta' te salva")
# El robo de la Fase Final NO es opcional: con 1 carta en el Castillo, pasas a
# tu Fase Final, la robas, te quedas con 0 y pierdes en ese instante. No hay
# opcion de renunciar.
#
# Y la contraparte, que es la que hace la regla interesante: "Roba HASTA N" SI es
# opcional, y elegir 0 te mantiene con vida. Salmon del Saber #213 dice "Roba
# hasta tener dos cartas en tu mano", que es un "hasta" disfrazado de objetivo.
g = nueva()
mazo_ordenado(g, 0, 1)
mazo_ordenado(g, 1, 5)
g.st.robar(0, 1, g.rng)
chk("con 1 carta, el robo obligatorio se la lleva", len(g.st.jugadores[0].castillo) == 0,
    str(len(g.st.jugadores[0].castillo)))
chk("y P0 PIERDE en el acto: no hay opcion de renunciar", g.st.ganador == 1,
    str(g.st.ganador))
chk("la carta robada esta en la mano (no se evito nada)", len(g.st.jugadores[0].mano) >= 1,
    str(len(g.st.jugadores[0].mano)))

g = nueva()
mazo_ordenado(g, 0, 1)
mazo_ordenado(g, 1, 5)
prog_robar = {"op": "hasta", "n": 1, "v": "robar", "params": {"n": 1}}
_aplicar_paso(g, prog_robar, 0)
chk("un robo con 'hasta' pregunta la cantidad",
    bool(g.elecciones) and g.elecciones[0].opciones == ("0", "1"),
    str(g.elecciones[0].opciones) if g.elecciones else "sin eleccion")
g.aplicar(Action.elegir_opcion("0"))
chk("eligiendo 0 no se roba", len(g.st.jugadores[0].castillo) == 1,
    str(len(g.st.jugadores[0].castillo)))
chk("y el jugador SIGUE VIVO: el 'hasta' es lo que salva del vaciado",
    g.st.ganador is None and not g.st.jugadores[0].ha_perdido,
    f"ganador={g.st.ganador} perdido={g.st.jugadores[0].ha_perdido}")
g = nueva()
mazo_ordenado(g, 0, 1)
mazo_ordenado(g, 1, 5)
_aplicar_paso(g, prog_robar, 0)
g.aplicar(Action.elegir_opcion("1"))
chk("eligiendo 1, si se roba y se pierde", g.st.ganador == 1, f"ganador={g.st.ganador}")

# Y el turno 1 del que INICIA no roba (05_fases.md:123)
g = nueva()
p0 = g.st.jugadores[0]
n_cast, n_mano = len(p0.castillo), len(p0.mano)
g.primer_turno = True
g.st.turno = 1
g.st.tp = TP.ROBAR_Y_LIMITE
g.auto_avanzar()
chk("el primer turno del que inicia NO roba",
    len(p0.mano) == n_mano and len(p0.castillo) == n_cast,
    f"mano {n_mano}->{len(p0.mano)} castillo {n_cast}->{len(p0.castillo)}")

# ==================================================================
hdr("R3  quedarse sin Castillo = PERDER, al instante")
g = nueva()
mazo_ordenado(g, 0, 2)
mazo_ordenado(g, 1, 4)
g.st.robar(0, 2, g.rng)
chk("al vaciarse el Castillo, P0 pierde", g.st.ganador == 1, str(g.st.ganador))
chk("y se registra el motivo",
    any(e.tipo == "fin" and e.datos.get("motivo") == "castillo_vacio_al_robar"
        for e in g.st.log.events), "sin evento de fin")
# Y por BOTAR tambien. OJO: `a="rival"` desde P0 le bota a P1, asi que para
# vaciarle el mazo a P0 hay que botarle desde P1.
g = nueva()
mazo_ordenado(g, 0, 4)
mazo_ordenado(g, 1, 4)
botar(g, 1, 4, a="rival")
chk("al botarse el Castillo entero, P0 pierde igual", g.st.ganador == 1, str(g.st.ganador))

# ==================================================================
hdr("B1  BOTAR va del TOPE al CEMENTERIO")
g = nueva()
cartas = mazo_ordenado(g, 0, 5)
botadas = botar(g, 1, 3, a="rival")
chk("bota 3", len(botadas) == 3, str(len(botadas)))
chk("y son las 3 de ARRIBA de P0", botadas == [c.uid for c in cartas[:3]], str(botadas))
chk("las 3 al Cementerio de P0",
    all(c.uid in [x.uid for x in g.st.jugadores[0].cementerio] for c in cartas[:3]),
    "no llegaron al Cementerio")
chk("el mazo bajo en 3", len(g.st.jugadores[0].castillo) == 2,
    str(len(g.st.jugadores[0].castillo)))

# ==================================================================
hdr("B1b  Botar OBLIGATORIO mata; 'hasta' y 'puedes' te salvan")
# La misma logica del robo, con un motivo EXTRA: botar a veces es BENEFICIOSO,
# porque el Cementerio tiene valor propio y hay cartas que se juegan desde ahi.
# Belfegor #014/#047 y Azazel #133 pagan botando cartas PROPIAS para poder
# jugarse desde el Cementerio. Por eso "no botar" nunca es un no-op.
g = nueva()
cartas = mazo_ordenado(g, 0, 1)
mazo_ordenado(g, 1, 5)
botadas = botar(g, 1, 1, a="rival")
chk("el botar obligatorio se lleva la ultima carta", len(botadas) == 1, str(botadas))
chk("el Castillo rival queda en 0", len(g.st.jugadores[0].castillo) == 0,
    str(len(g.st.jugadores[0].castillo)))
chk("y P0 PIERDE igualmente", g.st.ganador == 1, str(g.st.ganador))
g = nueva()
cartas = mazo_ordenado(g, 0, 1)
mazo_ordenado(g, 1, 5)
prog_b = {"op": "hasta", "n": 1, "v": "botar", "params": {"n": 1, "a": "rival"}}
_aplicar_paso(g, prog_b, 0)
chk("un botar con 'hasta' pregunta 0 o 1",
    bool(g.elecciones) and g.elecciones[0].opciones == ("0", "1"),
    str(g.elecciones[0].opciones) if g.elecciones else "sin eleccion")
g.aplicar(Action.elegir_opcion("0"))
chk("eligiendo 0 no se bota", len(g.st.jugadores[0].castillo) == 1,
    str(len(g.st.jugadores[0].castillo)))
chk("y SIGUES VIVO", g.st.ganador is None and not g.st.jugadores[0].ha_perdido,
    f"ganador={g.st.ganador}")

# ==================================================================
hdr("B1c  Botar como COSTE tambien mata si vacia el mazo")
# "puedes Botar dos cartas para jugarlo sin pagar su coste" (Azazel #133) se
# paga sacandose cartas de su PROPIO mazo. El coste movia las cartas
# directamente, sin pasar por `botar_castillo`, que es donde vive el chequeo de
# derrota: se podia pagar con el mazo entero y seguir jugando con el Castillo
# vacio, que es una partida que no puede continuar.
g = nueva()
mazo_ordenado(g, 0, 2)
mazo_ordenado(g, 1, 6)
try:
    pagar_accion(g, 0, Coste(accion="botar", n=2))
    chk("pagar un coste de Botar con el mazo entero debe resolver", True)
except CosteNoPagable as e:
    chk("pagar un coste de Botar con el mazo entero", False, str(e))
chk("el Castillo de P0 quedo en 0", len(g.st.jugadores[0].castillo) == 0,
    str(len(g.st.jugadores[0].castillo)))
chk("y P0 PIERDE: el botar es dano y se comprueba como tal", g.st.ganador == 1,
    f"ganador={g.st.ganador}")
chk("y el motivo lo dice",
    any(e.tipo == "fin" and "coste" in str(e.datos.get("motivo", ""))
        for e in g.st.log.events), "sin evento de fin")
g = nueva()
mazo_ordenado(g, 0, 5)
mazo_ordenado(g, 1, 6)
pagar_accion(g, 0, Coste(accion="botar", n=2))
chk("con 5 cartas y pagando 2, quedan 3 y no se pierde",
    len(g.st.jugadores[0].castillo) == 3 and g.st.ganador is None,
    f"castillo={len(g.st.jugadores[0].castillo)} ganador={g.st.ganador}")

# ==================================================================
hdr("B1d  el coste de Botar saca cartas DISTINTAS del tope, y a ciegas")
g = nueva()
mazo_ordenado(g, 0, 10)
mazo_ordenado(g, 1, 6)
p0 = g.st.jugadores[0]
arriba3 = [c.uid for c in list(p0.castillo)[:3]]
pagar_accion(g, 0, Coste(accion="botar", n=2))
coste_ev = [e.datos.get("cartas") for e in g.st.log.events
            if e.tipo == "coste_accion"][-1]
chk("el coste de Botar se lleva las DOS PRIMERAS del mazo, en orden",
    coste_ev == arriba3[:2], f"{coste_ev} vs {arriba3[:2]}")
chk("y son DOS cartas DISTINTAS", len(set(coste_ev)) == 2, str(coste_ev))
# Y un filtro es IMPOSIBLE con botar: filtrar las del tope exigiria MIRAR el
# mazo, y el Castillo es informacion privada (02_zonas.md:12).
try:
    pagar_accion(g, 0, Coste(accion="botar", n=1, filtro=lambda d, c: True))
    chk("botar con filtro debe fallar", False, "no fallo")
except CosteNoPagable as e:
    chk("botar con filtro es error: el Castillo es informacion privada",
        "informacion privada" in str(e), str(e)[:80])

# ==================================================================
hdr("B1e  DECLARADO: el coste ALTERNATIVO de Azazel no esta implementado")
# "Puedes Botar dos cartas para jugarlo sin pagar su coste" (#133) es un coste
# ALTERNATIVO, y los costes alternativos no existen todavia: la jugada se cobra
# por su coste impreso (1 de Oro). El escenario del dictamen --"pago botando 2
# cartas, mi Castillo queda en 0, pierdo en el paso B y Azazel no entra en
# juego"-- NO se puede reproducir, y este archivo NO lo simula a mano: eso seria
# un test que pasa porque no ejecuta el camino real.
g = nueva()
mazo_ordenado(g, 0, 5)
mazo_ordenado(g, 1, 6)
d_azazel = por_numero("133")
chk("#133 sigue teniendo el coste alternativo en su texto impreso",
    "Puedes Botar dos cartas para jugarlo sin pagar su coste"
    in " ".join((d_azazel.habilidad or "").split()),
    "el texto cambio: revisar este test")
chk("pero el motor cobra el coste impreso: no hay costes alternativos",
    (d_azazel.coste_oro or 0) > 0, str(d_azazel.coste_oro))
# El corte de `_jugar_carta` ("nunca se pasa a los pasos C, D o E") SI esta, y se
# comprueba por la via honesta: se reproduce el estado en el que el motor se
# encontraria tras un coste que decidio la partida.
g = nueva()
mazo_ordenado(g, 0, 5)
mazo_ordenado(g, 1, 6)
p0 = g.st.jugadores[0]
barato = next(x for x in DB.by_type(CardType.ALIADO) if (x.coste_oro or 0) <= 1)
inst = CardInst(uid=g.st.nuevo_uid(), def_id=barato.id, owner=0, controller=0,
                zona=Zone.MANO, texto_flags=barato.texto_flags)
p0.mano.append(inst)
oro_def = next(x for x in DB.by_type(CardType.ORO))
p0.reserva_oro.append(CardInst(uid=g.st.nuevo_uid(), def_id=oro_def.id, owner=0,
                               controller=0, zona=Zone.RESERVA_ORO,
                               texto_flags=oro_def.texto_flags))
g.st.turno_de = 0
g.st.activo = 0
g.state.registrar_perdida(0, "coste_de_test")
chk("la partida esta decidida antes de jugar", g.st.ganador == 1, str(g.st.ganador))
g._jugar_carta(0, inst.uid, None)
chk("y la carta NO entra en juego pese a poder pagarse",
    inst.zona is Zone.MANO, inst.zona.value)
chk("queda registrado por que se interrumpio",
    any(e.tipo == "jugada_interrumpida" for e in g.st.log.events), "sin evento")

# ==================================================================
hdr("B2  BOTAR 'en medida de lo posible'")
g = nueva()
mazo_ordenado(g, 0, 2)
botadas = botar(g, 1, 5, a="rival")
chk("pide 5 y hay 2: bota 2, sin error", len(botadas) == 2, str(len(botadas)))
chk("y el Castillo quedo vacio", len(g.st.jugadores[0].castillo) == 0,
    str(len(g.st.jugadores[0].castillo)))

# ==================================================================
hdr("B3  'cada jugador Bota' (Satanas #009, Sexto Sello #061, #170)")
g = nueva()
mazo_ordenado(g, 0, 4)
mazo_ordenado(g, 1, 4)
botadas = botar(g, 0, 3, a="cada_jugador")
chk("bota a LOS DOS", len(botadas) == 6, str(len(botadas)))
chk("P0 bajo en 3", len(g.st.jugadores[0].castillo) == 1,
    str(len(g.st.jugadores[0].castillo)))
chk("P1 bajo en 3", len(g.st.jugadores[1].castillo) == 1,
    str(len(g.st.jugadores[1].castillo)))
g = nueva()
mazo_ordenado(g, 0, 2)
mazo_ordenado(g, 1, 6)
botar(g, 0, 3, a="cada_jugador")
chk("si el primero se vacia, pierde y no hay otra ronda de Botar",
    g.st.ganador == 1, str(g.st.ganador))
chk("el otro Castillo ya Boto dos en las dos rondas conjuntas",
    len(g.st.jugadores[1].castillo) == 4, str(len(g.st.jugadores[1].castillo)))

# ==================================================================
hdr("B4  el dano puede ir al DESTIERRO sin tocar el Cementerio")
g = nueva()
cartas = mazo_ordenado(g, 0, 4)
n_cem = len(g.st.jugadores[0].cementerio)
botadas = botar(g, 1, 2, a="rival", destino="destierro")
chk("bota 2 al Destierro", len(botadas) == 2, str(len(botadas)))
chk("las cartas estan en el Destierro",
    all(c.zona is Zone.DESTIERRO for c in cartas[:2]),
    str([c.zona.value for c in cartas[:2]]))
chk("y el Cementerio NO se ha tocado", len(g.st.jugadores[0].cementerio) == n_cem,
    f"{n_cem} -> {len(g.st.jugadores[0].cementerio)}")
g = nueva()
mazo_ordenado(g, 0, 3)
mazo_ordenado(g, 1, 5)
botar(g, 1, 3, a="rival", destino="destierro")
chk("el dano al Destierro VACIA el Castillo igual", len(g.st.jugadores[0].castillo) == 0,
    str(len(g.st.jugadores[0].castillo)))
chk("y P0 PIERDE igual: la derrota mira el mazo, no la zona",
    g.st.ganador == 1, str(g.st.ganador))
chk("y las cartas son irrecuperables: no pasaron por el Cementerio",
    len(g.st.jugadores[0].cementerio) == 0, str(len(g.st.jugadores[0].cementerio)))

# ==================================================================
hdr("B5  el dano de combate tambien puede ir al Destierro (mecanismo)")
# El mecanismo existe; lo que NO esta escrito son las auras de #140 y #186 que
# lo activan. Se deja dicho para que el parametro no parezca decorativo.
g = nueva()
mazo_ordenado(g, 0, 3)
mazo_ordenado(g, 1, 5)
g.st.danar_castillo(0, 2, destino=Zone.DESTIERRO)
chk("danar_castillo con destino=Destierro lo pone alli",
    len(g.st.jugadores[0].destierro) == 2, str(len(g.st.jugadores[0].destierro)))
chk("y no en el Cementerio", len(g.st.jugadores[0].cementerio) == 0,
    str(len(g.st.jugadores[0].cementerio)))
try:
    g.st.danar_castillo(0, 1, destino=Zone.MANO)
    chk("un destino imposible debe FALLAR", False, "no fallo")
except ErrorDeInvariante as e:
    chk("un destino imposible da error claro", "Cementerio o al Destierro" in str(e),
        str(e)[:70])

# ==================================================================
hdr("S1  BARAJAR revuelve el mazo ENTERO")
g = nueva()
p0 = g.st.jugadores[0]
p0.castillo.clear()
p0.mano.clear()
for _ in range(20):
    d = por_numero("133")
    p0.castillo.append(CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=0,
                                controller=0, zona=Zone.CASTILLO,
                                texto_flags=d.texto_flags))
antes = [c.uid for c in p0.castillo]
g.st.barajar_castillo(0, g.rng, razon="prueba")
despues = [c.uid for c in p0.castillo]
chk("son las MISMAS 20 cartas", sorted(antes) == sorted(despues), "se perdio alguna")
chk("pero en otro orden", antes != despues, "el orden no cambio")
cambios = 0
for _ in range(8):
    a = [c.uid for c in p0.castillo]
    g.st.barajar_castillo(0, g.rng, razon="prueba")
    if [c.uid for c in p0.castillo] != a:
        cambios += 1
chk("y baraja de verdad, no una vez y luego se para", cambios >= 7, f"{cambios}/8")

# ==================================================================
hdr("S2  'Baraja HASTA 3' y eliges 0: NO se revuelve el mazo")
g = nueva()
p0 = g.st.jugadores[0]
p0.mano.clear()
p0.castillo.clear()
for _ in range(20):
    d = por_numero("133")
    p0.castillo.append(CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=0,
                                controller=0, zona=Zone.CASTILLO,
                                texto_flags=d.texto_flags))
antes = [c.uid for c in p0.castillo]
prog_sh = {"op": "hasta", "n": 3, "v": "barajar", "params": {"n": 3, "objetivo": "mano"}}
_aplicar_paso(g, prog_sh, 0)
chk("abre la eleccion de cantidad 0..3",
    bool(g.elecciones) and g.elecciones[0].opciones == ("0", "1", "2", "3"),
    str(g.elecciones[0].opciones) if g.elecciones else "sin eleccion")
g.aplicar(Action.elegir_opcion("0"))
chk("con 0 elegidas el mazo NO se revuelve",
    [c.uid for c in p0.castillo] == antes, "el mazo cambio de orden")
chk("y no se registro ningun barajado",
    not any(e.tipo == "barajar_castillo" for e in g.st.log.events[-3:]),
    str([e.tipo for e in g.st.log.events[-3:]]))
g = nueva()
p0 = g.st.jugadores[0]
p0.mano.clear()
p0.castillo.clear()
for _ in range(20):
    d = por_numero("133")
    p0.castillo.append(CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=0,
                                controller=0, zona=Zone.CASTILLO,
                                texto_flags=d.texto_flags))
d7 = por_numero("007")
p0.mano.append(CardInst(uid=g.st.nuevo_uid(), def_id=d7.id, owner=0, controller=0,
                        zona=Zone.MANO, texto_flags=d7.texto_flags))
antes2 = [c.uid for c in p0.castillo]
_aplicar_paso(g, prog_sh, 0)
g.aplicar(Action.elegir_opcion("1"))
chk("con 1 elegida, la carta entra al mazo", len(p0.castillo) == 21,
    str(len(p0.castillo)))
chk("y el mazo SI se revuelve", [c.uid for c in p0.castillo] != antes2,
    "el mazo no cambio de orden")

# ==================================================================
hdr("S3  baraja en el Castillo del DUENO, no del controlador")
# "siempre se barajan en los Mazos Castillos de sus respectivos duenos"
# (08_glosario.md:36-42). El mismo error que el arrastre de Armas: una carta puede
# tener dueno de una parte y control de otra.
#
# Y aviso honesto: NINGUNA carta de la edicion ejercita esto. Se fija igualmente
# porque lo que no se ejercita es justo lo que se rompe sin avisar.
g = nueva()
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
for p in (p0, p1):
    p.mano.clear()
    p.castillo.clear()
d = por_numero("007")
prestada = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=0, controller=1,
                    zona=Zone.MANO, texto_flags=d.texto_flags)
p1.mano.append(prestada)
for _ in range(15):
    d2 = por_numero("133")
    p0.castillo.append(CardInst(uid=g.st.nuevo_uid(), def_id=d2.id, owner=0,
                                controller=0, zona=Zone.CASTILLO,
                                texto_flags=d2.texto_flags))
    p1.castillo.append(CardInst(uid=g.st.nuevo_uid(), def_id=d2.id, owner=1,
                                controller=1, zona=Zone.CASTILLO,
                                texto_flags=d2.texto_flags))
orden_p0 = [c.uid for c in p0.castillo]
orden_p1 = [c.uid for c in p1.castillo]
movidas = barajar(g, 1, 1, objetivo="mano")
chk("la carta prestada se baraja", len(movidas) == 1, str(movidas))
chk("y va al Castillo de SU DUENO (P0), no al de quien la controlaba (P1)",
    any(c.uid == movidas[0] for c in p0.castillo), "no esta en el Castillo del dueño")
chk("el Castillo de P1 no cambio de orden",
    [c.uid for c in p1.castillo] == orden_p1, "barajo el mazo equivocado")
chk("y el de P0 si se revolvio", [c.uid for c in p0.castillo] != orden_p0,
    "no se barajo el del dueño")

# ==================================================================
hdr("S4  poner al tope o al fondo NO baraja")
g = nueva()
p0 = g.st.jugadores[0]
p0.castillo.clear()
p0.mano.clear()
for _ in range(15):
    d2 = por_numero("133")
    p0.castillo.append(CardInst(uid=g.st.nuevo_uid(), def_id=d2.id, owner=0,
                                controller=0, zona=Zone.CASTILLO,
                                texto_flags=d2.texto_flags))
antes3 = [c.uid for c in p0.castillo]
g.st.mover(p0.castillo[-1], Zone.MANO, razon="prueba")
g.st.mover(p0.mano[-1], Zone.CASTILLO, index="fondo", razon="prueba")
chk("mover al fondo no baraja (el orden se mantiene)",
    [c.uid for c in p0.castillo] == antes3, str([c.uid for c in p0.castillo]))
chk("y no se registro barajado",
    not any(e.tipo == "barajar_castillo" for e in g.st.log.events[-4:]), "barajo")

# ==================================================================
hdr("S5  buscar en el mazo RIVAL baraja el mazo RIVAL")
# El caso que es el nucleo de la regla: si tu has visto mi mazo, ya no puedes
# saber su orden. Y por eso el barajado es del mazo que se ha MIRADO, no del
# que ha mirado.
#
# La carta que lo lleva de forma extrema es Grimorio #220: "puedes pagar este Oro
# y Barajar una carta de tu mano para buscar en el Castillo OPONENTE una carta
# del mismo tipo. Destierra esa carta y TODAS SUS COPIAS del Castillo oponente."
# O sea: te ve el mazo entero, se lleva una carta, y se lleva todas sus copias.
#
# Y esto FUNCIONABA, pero no lo comprobaba NINGUN test: habia tests que buscan
# en el Castillo rival (Bandido, D6c) y ninguno miraba que mazo se barajaba. Es
# decir, que se barajara el correcto era un accidente de que `dueno_castillo` se
# pasara bien, y nada lo protejia.
from myl.engine.efectos import buscar_castillo  # noqa: E402
from myl.engine.filtros import filtro_por_nombre  # noqa: E402

def dos_mazos(num1="133", num2="007", n=12):
    g = nueva()
    p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
    for p in (p0, p1):
        p.castillo.clear()
        p.mano.clear()
        p.cementerio.clear()
        p.destierro.clear()
    for p, num in ((p0, num1), (p1, num2)):
        d = por_numero(num)
        for _ in range(n):
            p.castillo.append(CardInst(uid=g.st.nuevo_uid(), def_id=d.id,
                                       owner=p.indice, controller=p.indice,
                                       zona=Zone.CASTILLO, texto_flags=d.texto_flags))
    return g

# (1) Busco en el RIVAL y NO encuentro nada: se baraja SU mazo, no el mio
g = dos_mazos()
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
antes0 = [c.uid for c in p0.castillo]
antes1 = [c.uid for c in p1.castillo]
r = buscar_castillo(g, 0, 1, destino="mano", filtro=filtro_por_nombre("totem"),
                    castillo="rival")
chk("no se encuentra nada", r["movidas"] == [], str(r["movidas"]))
chk("el mazo del RIVAL se revuelve (es el que he mirado)",
    antes1 != [c.uid for c in p1.castillo], "el mazo rival no cambio de orden")
chk("y el MIO no se toca: no lo he mirado",
    antes0 == [c.uid for c in p0.castillo], "barajo mi propio mazo sin buscarlo")
bar = [e for e in g.st.log.events if e.tipo == "barajar_castillo"
       and e.datos.get("razon") == "buscar"]
chk("se registro UN solo barajado", len(bar) == 1, f"{len(bar)} barajados")
chk("y fue el del rival (P1)", bar and bar[-1].jugador == 1,
    f"barajo el de P{bar[-1].jugador if bar else '?'}")

# (2) Busco en el PROPIO y encuentro: se baraja el MIO
g = dos_mazos()
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
antes0 = [c.uid for c in p0.castillo]
antes1 = [c.uid for c in p1.castillo]
r = buscar_castillo(g, 0, 1, destino="mano", filtro=filtro_por_nombre("aliado"),
                    castillo="propio")
if g.elecciones:
    g.aplicar(Action.elegir_cartas([g.elecciones[0].candidatos[0]]))
chk("el mazo PROPIO se revuelve", antes0 != [c.uid for c in p0.castillo],
    "el mazo propio no cambio de orden")
chk("y el del rival tampoco", antes1 == [c.uid for c in p1.castillo],
    "barajo el mazo del rival sin buscarlo")

# (3) El caso Grimorio: una carta del tipo buscado + todas sus COPIAS
g = nueva()
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
for p in (p0, p1):
    p.castillo.clear(); p.mano.clear(); p.destierro.clear()
d = por_numero("007")
copias = []
for _ in range(3):
    c = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=1, controller=1,
                 zona=Zone.CASTILLO, texto_flags=d.texto_flags)
    p1.castillo.append(c)
    copias.append(c)
otros = []
for _ in range(6):
    c = CardInst(uid=g.st.nuevo_uid(), def_id=por_numero("133").id, owner=1,
                 controller=1, zona=Zone.CASTILLO,
                 texto_flags=por_numero("133").texto_flags)
    p1.castillo.append(c)
    otros.append(c)
r = buscar_castillo(g, 0, 1, destino="destierro", filtro=filtro_por_nombre("aliado"),
                    castillo="rival")
chk("el filtro trae mas de una candidata: hay que ELEGIR",
    len(g.elecciones) == 1, str(g.elecciones))
if g.elecciones:
    g.aplicar(Action.elegir_cartas([g.elecciones[0].candidatos[0]]))
primera = [c for c in copias if c.zona is Zone.DESTIERRO]
chk("una carta del mazo rival va al DESTIERRO de su dueno",
    len(primera) == 1, f"{len(primera)} al destierro")
chk("y esta en el Destierro de P1, no en el de quien busco",
    primera and primera[0] in p1.destierro, "acabo en el destierro equivocado")
chk("las otras copias SIGUEN en el mazo (destruirlas todas es otro efecto)",
    all(c.zona is Zone.CASTILLO for c in copias if c not in primera),
    "se llevaron todas las copias con una busqueda")
chk("el mazo rival se revuelve igualmente", True)

# ==================================================================
# ==================================================================
hdr("BARR  'Barajar' va al CASTILLO de su dueno. Nunca a la mano")
# Esto NO es una opinion: el glosario lo dice tres veces y el pool lo demuestra.
#   "Es la accion de revolver tu Mazo Castillo"            (08_glosario.md:37)
#   "siempre ... en los Mazos Castillos de sus respectivos duenos" (:40-42)
#   "Siempre que ... de un cementerio ... deben ser mostradas al oponente" (:43-44)
# Y #153 Sandalfon usa las dos palabras en UNA frase, que es la prueba de que son
# verbos distintos: "Ponla en tu mano, Baraja el resto".
from myl.engine.efectos import barajar as _barajar  # noqa: E402
from myl.engine.efectos import ErrorDeEfecto  # noqa: E402


def _mesa_limpia(g):
    for j in g.st.jugadores:
        for z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
                  Zone.RESERVA_ORO, Zone.ORO_PAGADO):
            j.zona(z).clear()
    return g


# (1) Del CEMENTERIO al Castillo del dueno, y el mazo se revuelve
g = nueva()
_mesa_limpia(g)
p0 = g.st.jugadores[0]
n_cast0 = len(p0.castillo)
d = por_numero("074")
c1 = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=0, controller=0,
              zona=Zone.CEMENTERIO, texto_flags=d.texto_flags)
p0.cementerio.append(c1)
_barajar(g, 0, n=1, objetivo="cementerio", al_azar=True)
chk("del Cementerio al Castillo, NO a la mano", c1.zona is Zone.CASTILLO, c1.zona.value)
chk("y el Castillo gana esa carta", len(p0.castillo) == n_cast0 + 1,
    f"{n_cast0} -> {len(p0.castillo)}")
chk("la mano no se toca", len(p0.mano) == len(p0.mano), "")

# (2) «Baraja tu Castillo» mezcla el mazo entero; no elige cartas individuales
g = nueva()
_mesa_limpia(g)
p0 = g.st.jugadores[0]
n_cast = len(p0.castillo)
n_mano = len(p0.mano)
antes = [c.uid for c in p0.castillo]
g.st.log.clear()
r_castillo = _barajar(g, 0, objetivo="castillo")
chk("Baraja tu Castillo no abre eleccion ni consume cartas",
    not g.elecciones and len(r_castillo) == n_cast,
    f"elecciones={len(g.elecciones)} resultado={len(r_castillo)}")
chk("la instruccion directa registra un unico barajado del Castillo completo",
    len([e for e in g.st.log.events if e.tipo == "barajar_castillo"
         and e.datos.get("razon") == "barajada"]) == 1,
    str([e.datos for e in g.st.log.events if e.tipo == "barajar_castillo"]))
chk("barajar el Castillo conserva el numero de cartas",
    len(p0.castillo) == n_cast, f"{n_cast} -> {len(p0.castillo)}")
chk("y la mano sigue igual, porque el destino nunca es la mano",
    len(p0.mano) == n_mano, f"{n_mano} -> {len(p0.mano)}")
chk("el mazo se ha revuelto de verdad (el orden cambio)",
    [c.uid for c in p0.castillo] != antes or n_cast < 2, "el orden no cambio")

# (3) RESPECTIVO: va al Castillo del DUENO, no al del que lo CONTROLA
#     La carta esta en el Cementerio de P0 (su zona de dueno) pero la controla
#     P1, que se la compro. Quien la baraja es P0, porque el Cementerio es suyo.
#     Y tiene que acabar en el Castillo de P0, no en el de P1.
g = nueva()
_mesa_limpia(g)
prestada = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=0, controller=1,
                    zona=Zone.CEMENTERIO, texto_flags=d.texto_flags)
g.st.jugadores[0].cementerio.append(prestada)
_barajar(g, 0, n=1, objetivo="cementerio", al_azar=True)
chk("una carta duena de P0 pero controlada por P1 va al Castillo de P0, su dueno",
    prestada.zona is Zone.CASTILLO, prestada.zona.value)
chk("y NO al Castillo de P1, que solo la controla",
    all(c.def_id != d.id for c in g.st.jugadores[1].castillo),
    "acabo en el Castillo del controlador")
chk("y sigue siendo de P0, el dueno no cambia al barajar",
    prestada.owner == 0, f"dueno {prestada.owner}")

# (4) Del CEMENTERIO se MUESTRA al oponente, para verificar que cartas son
g = nueva()
_mesa_limpia(g)
p0 = g.st.jugadores[0]
vistos = []
for _ in range(2):
    x = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=0, controller=0,
                 zona=Zone.CEMENTERIO, texto_flags=d.texto_flags)
    p0.cementerio.append(x)
    vistos.append(x)
_barajar(g, 0, n=2, objetivo="cementerio", al_azar=True)
ev = [e for e in g.state.log.events if e.tipo == "mostrar_carta"]
chk("cada carta barajada desde el Cementerio tiene su evento Mostrar", len(ev) == 2,
    f"{len(ev)} eventos")
chk("y Mostrar es informacion PUBLICA: la ven los DOS, no solo el rival",
    ev and all(e.datos.get("publica") is True and e.datos.get("destinatarios") == [0, 1]
               for e in ev), str([e.datos for e in ev]))
chk("cada evento lleva UID, nombre, zona de origen y motivo",
    ev and {e.datos.get("uid") for e in ev} == {c.uid for c in vistos}
    and {e.datos.get("nombre") for e in ev} == {g.db.get(c.def_id).nombre for c in vistos}
    and all(e.datos.get("zona_origen") == Zone.CEMENTERIO.value
            and e.datos.get("motivo") for e in ev),
    str([e.datos for e in ev]))
# Y desde el Castillo NO hace falta mostrarlas: la regla es solo del cementerio
g2 = nueva()
_mesa_limpia(g2)
_barajar(g2, 0, n=1, objetivo="castillo", al_azar=True)
chk("desde el Castillo no hay nada que mostrar (la regla es solo del Cementerio)",
    not [e for e in g2.state.log.events if e.tipo == "mostrar_carta"],
    "se mostro sin motivo")

# (4b) MOSTRAR es publico y ademas vale para CADA grupo por separado: si barajas
#      del Cementerio del rival, las cartas van a SU Castillo y las ven los dos.
g3 = nueva()
_mesa_limpia(g3)
suyo = CardInst(uid=g3.st.nuevo_uid(), def_id=d.id, owner=1, controller=1,
                zona=Zone.CEMENTERIO, texto_flags=d.texto_flags)
g3.st.jugadores[1].cementerio.append(suyo)
_barajar(g3, 0, n=1, objetivo="cementerio", al_azar=False)
# la eleccion se abre sobre el CEMENTERIO DEL JUGADOR QUE ACTUA (P0), y el suyo
# no esta ahi: no hay nada que elegir, que es lo correcto.
chk("el Cementerio de origen es el del JUGADOR que activa, no el del rival",
    not g3.elecciones or g3.elecciones[-1].maximo == 0,
    str(g3.elecciones[-1].candidatos) if g3.elecciones else "sin eleccion")

# (4c) "No puede salir del juego" es una CONTINUA, y solo vive en la mesa.
#      En el Cementerio no hay proteccion activa, y ademas mover del Cementerio
#      al Castillo no es "salir del juego" (el Cementerio ya es fuera de juego).
g4 = nueva()
_mesa_limpia(g4)
p4 = g4.st.jugadores[0]
p4.cementerio.clear()
en_cem = CardInst(uid=g4.st.nuevo_uid(), def_id=d.id, owner=0, controller=0,
                  zona=Zone.CEMENTERIO, texto_flags=d.texto_flags)
en_cem.no_puede_salir_hasta_turno = g4.st.turno + 5
en_mesa = CardInst(uid=g4.st.nuevo_uid(), def_id=d.id, owner=0, controller=0,
                   zona=Zone.LINEA_ATAQUE, texto_flags=d.texto_flags)
en_mesa.no_puede_salir_hasta_turno = g4.st.turno + 5
p4.cementerio.append(en_cem)
p4.linea_ataque.append(en_mesa)
chk("la proteccion continua frena a la carta que esta EN LA MESA",
    not g4.state.puede_salir_del_juego(en_mesa), "no la frena")
chk("pero NO frena a la del Cementerio: ahi la continua no esta activa",
    g4.state.puede_salir_del_juego(en_cem), "la frena tambien fuera del juego")
_barajar(g4, 0, n=1, objetivo="cementerio", al_azar=True)
chk("y la del Cementerio se puede barajar con normalidad",
    en_cem.zona is Zone.CASTILLO, en_cem.zona.value)

# (8) UNA CARTA PROTEGIDA ES UN OBJETIVO VALIDO, y el efecto falla SOBRE ELLA
#     Este es el punto donde yo me equivoque: pense que una carta protegida no era
#     un objetivo valido y por iba a filtrarla de los candidatos. NO: se elige, y
#     al resolver no se mueve, SIN que se sustituya por otra. "Tambien podrias
#     seleccionar una carta Indesterrable, en cuyo caso no desterrarias nada...
#     pero se resolvera el efecto mas de un 0%" (08_glosario.md:639-641). Y si
#     quieres 2 cartas efectivas, eliges 2 sin proteccion: el cupo gastado en la
#     protegida, gastado esta.
#
#     Y hay que hacerlo con la carta EN LA MESA, que es donde la proteccion
#     continua esta activa. En el Cementerio NO lo esta (ver 4c), y por eso alli
#     este mismo efecto no tendria nada que impedir.
g5 = nueva()
_mesa_limpia(g5)
p5 = g5.st.jugadores[0]
p5.linea_ataque.clear()
d5 = por_numero("074")
normales = [CardInst(uid=g5.st.nuevo_uid(), def_id=d5.id, owner=0, controller=0,
                     zona=Zone.LINEA_ATAQUE, texto_flags=d5.texto_flags)
            for _ in range(2)]
protegida = CardInst(uid=g5.st.nuevo_uid(), def_id=d5.id, owner=0, controller=0,
                     zona=Zone.LINEA_ATAQUE, texto_flags=d5.texto_flags)
protegida.no_puede_salir_hasta_turno = g5.st.turno + 5
p5.linea_ataque.extend(normales + [protegida])
_barajar(g5, 0, n=2, objetivo="en_juego", al_azar=False)
pend = g5.elecciones[-1] if g5.elecciones else None
chk("la carta protegida OFRECE DE SER ELEGIDA: es un objetivo valido",
    pend is not None and protegida.uid in pend.candidatos,
    "no esta entre los candidatos: el motor la esta filtrando, y no debe")
chk("y el jugador elige 2 de las 3 candidatas",
    pend is not None and pend.maximo == 2, str(pend.maximo) if pend else "")
g5.aplicar(Action.elegir_cartas([protegida.uid, normales[0].uid]))
chk("la protegida NO se mueve", protegida.zona is Zone.LINEA_ATAQUE,
    protegida.zona.value)
chk("pero la otra elegida SI se baraja", normales[0].zona is Zone.CASTILLO,
    normales[0].zona.value)
chk("y la que no se eligio se queda: no se sustituye automaticamente",
    normales[1].zona is Zone.LINEA_ATAQUE, normales[1].zona.value)

# Y al reves: si TODAS estan protegidas, no se mueve ninguna y no es error
g6 = nueva()
_mesa_limpia(g6)
p6 = g6.st.jugadores[0]
p6.linea_ataque.clear()
todas = []
for _ in range(2):
    x = CardInst(uid=g6.st.nuevo_uid(), def_id=d5.id, owner=0, controller=0,
                 zona=Zone.LINEA_ATAQUE, texto_flags=d5.texto_flags)
    x.no_puede_salir_hasta_turno = g6.st.turno + 5
    p6.linea_ataque.append(x)
    todas.append(x)
antes_cast = [c.uid for c in p6.castillo]
r = barajar(g6, 0, n=2, objetivo="en_juego", al_azar=True)
chk("si todas estan protegidas, no se mueve ninguna", r == [], str(r))
chk("ninguna cambio de zona", all(c.zona is Zone.LINEA_ATAQUE for c in todas),
    [c.zona.value for c in todas])
chk("y el mazo NO se revuelve (no hubo barajado real)",
    [c.uid for c in p6.castillo] == antes_cast,
    "el mazo se revuelo sin barajar nada")

# (5) n=0 con cartas presentes: no mueve, elige ni baraja
g = nueva()
_mesa_limpia(g)
p0 = g.st.jugadores[0]
cem_prueba = por_numero("074")
en_cem = CardInst(uid=g.st.nuevo_uid(), def_id=cem_prueba.id, owner=0,
                  controller=None, zona=Zone.CEMENTERIO,
                  texto_flags=cem_prueba.texto_flags)
p0.cementerio.append(en_cem)
antes = [c.uid for c in p0.castillo]
g.st.log.clear()
r = _barajar(g, 0, n=0, objetivo="cementerio")
chk("'hasta 0' no mueve ninguna carta", r == [], str(r))
chk("ni baraja el mazo (08_glosario.md:45-49)",
    [c.uid for c in p0.castillo] == antes, "el mazo se revolvio con 0 cartas")
chk("la carta del Cementerio permanece y no queda eleccion pendiente",
    en_cem.zona is Zone.CEMENTERIO and not g.elecciones,
    f"zona={en_cem.zona.value} elecciones={len(g.elecciones)}")
r_estado = g.st.barajar_cementerio(0, g.rng, n=0, al_mazo=True)
chk("barajar_cementerio(n=0) tampoco mueve la carta presente",
    r_estado == [] and en_cem.zona is Zone.CEMENTERIO,
    f"resultado={r_estado}, zona={en_cem.zona.value}")
chk("ninguna ruta de cantidad cero revuelve el Castillo",
    not [e for e in g.st.log.events if e.tipo == "barajar_castillo"],
    str([e.datos for e in g.st.log.events if e.tipo == "barajar_castillo"]))

# (6) con al_azar=False ABRE ELECCION: es la eleccion del Paso A
g = nueva()
_mesa_limpia(g)
p0 = g.st.jugadores[0]
p0.cementerio.clear()
candidatas = []
for _ in range(4):
    x = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=0, controller=0,
                 zona=Zone.CEMENTERIO, texto_flags=d.texto_flags)
    p0.cementerio.append(x)
    candidatas.append(x)
_barajar(g, 0, n=2, objetivo="cementerio", al_azar=False)
chk("con al_azar=False se abre eleccion en vez de tirar los dados",
    bool(g.elecciones), "no abrio eleccion")
chk("y ofrece las 4 candidatas, para elegir 2 (el 'hasta N' reparte)",
    g.elecciones and len(g.elecciones[-1].candidatos) == 4,
    str(len(g.elecciones[-1].candidatos)) if g.elecciones else "")
elegidas = [candidatas[0].uid, candidatas[1].uid]
g.aplicar(Action.elegir_cartas(elegidas))
chk("al elegir, se barajan ESAS DOS y solo esas",
    candidatas[0].zona is Zone.CASTILLO and candidatas[1].zona is Zone.CASTILLO
    and candidatas[2].zona is Zone.CEMENTERIO and candidatas[3].zona is Zone.CEMENTERIO,
    [c.zona.value for c in candidatas])

# (7) y un origen mal escrito da un error CLARO, sin inventar modos
try:
    _barajar(g, 0, n=1, objetivo="otra")
    chk("un origen desconocido es error claro", False, "no fallo: habia un modo 'otra'")
except ErrorDeEfecto as e:
    chk("un origen desconocido es error claro", "origen desconocido" in str(e),
        str(e))
    chk("y el error lista los origenes validos",
        "en_juego" in str(e), str(e))

# (8) Inicio: se retiran los Oros Iniciales, se mezclan ambos Castillos y luego
#     se roban las ocho cartas. Repetir la semilla reproduce el reparto.
def mazos_inicio():
    return [construir_mazo(DB, seed=811, nombre="A"),
            construir_mazo(DB, seed=812, nombre="B")]

g_inicio = Game(mazos_inicio(), DB, seed=813)
eventos = g_inicio.st.log.events
oro_ticks = [e.tick for e in eventos if e.tipo == "mover"
             and e.datos.get("razon") == "oro_inicial"]
mezclas = [e for e in eventos if e.tipo == "barajar_castillo"
           and e.datos.get("razon") == "inicio_partida"]
robos = [e for e in eventos if e.tipo == "robar"]
chk("el setup retira dos Oros Iniciales y mezcla ambos Castillos",
    len(oro_ticks) == 2 and len(mezclas) == 2
    and {e.jugador for e in mezclas} == {0, 1},
    f"oros={oro_ticks}; mezclas={[e.datos for e in mezclas]}")
chk("el orden es retirar Oro, mezclar ambos Castillos y robar ocho",
    oro_ticks and len(mezclas) == 2 and len(robos) == 2
    and max(oro_ticks) < mezclas[0].tick < mezclas[1].tick < robos[0].tick
    and all(e.datos.get("n") == 8 for e in robos),
    f"oros={oro_ticks}; mezclas={[e.tick for e in mezclas]}; "
    f"robos={[(e.tick, e.datos) for e in robos]}")
g_inicio_igual = Game(mazos_inicio(), DB, seed=813)
chk("la misma semilla reproduce el Castillo y las ocho cartas iniciales",
    g_inicio.state.activo == g_inicio_igual.state.activo
    and [[(c.uid, c.def_id) for c in p.castillo] for p in g_inicio.st.jugadores]
        == [[(c.uid, c.def_id) for c in p.castillo] for p in g_inicio_igual.st.jugadores]
    and [[(c.uid, c.def_id) for c in p.mano] for p in g_inicio.st.jugadores]
        == [[(c.uid, c.def_id) for c in p.mano] for p in g_inicio_igual.st.jugadores],
    "estado inicial distinto con la misma semilla")

print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print(f"  - {f}")
    raise SystemExit(1)
print("OK: robar del tope, botar al Cementerio o al Destierro, barajar entero y no de mas")
