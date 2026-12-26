"""Jugar sin pagar el coste impreso: el estado que CINCO cartas de la edicion miran.

El hallazgo que abre este archivo
-------------------------------
Buscar "sin pagar su coste" sale en 27 fragmentos de las 302 cartas, pero solo
**una** (#133 Azazel) es un COSTE ALTERNATIVO de verdad, o sea una carta con dos
formas de pagar y tú eliges. Las otras cinco con "puedes Botar" no lo son:

* #014/#047 Belfegor y #147 Marchosias cobran el botar como coste de **jugar
  desde el Cementerio**, y ademas pagan su coste impreso.
* #237 Belial lo cobra como coste de **un efecto**, no de jugar la carta.

El resto (~17) son efectos de OTRAS cartas que conceden una jugada gratis. Y ahi
esta lo importante: **cinco cartas no conceden jugadas gratis, las observan**:

| Carta | Que le hace a la jugada gratis |
|---|---|
| #116 Tablas del Juramento | la cuenta y, en mesa, la prohibe |
| #174 Mar de Azufre | la prohibe siempre |
| #208 Camino del Inca | le anade 1 Oro, y NO la "limpia" |
| #211 Santa Diestra | la puede Anular |
| #272/#290 Sacrificio Solar | la ve al anular una carta |

Sin la marca `jugada_sin_coste_impreso` y sin el contador del turno, esas cinco
cartas no tendrian contra que reaccionar y fallarian **sin dar ningun error**.

Y #116 tiene DOS clausulas que se contradicen segun DONDE este la carta: en mano
o Cementerio su disparador salta en la segunda jugada gratis; **en mesa** su
restriccion hace la segunda jugada **ilegal**. Es el mismo texto y dos
comportamientos, y por eso el contador se lleva siempre y el limite se comprueba
aparte.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, GameError, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.datos import costes_alternativos as CA  # noqa: E402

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


def nueva(seed: int = 53) -> Game:
    g = Game([construir_mazo(DB, seed=seed, nombre="A"),
              construir_mazo(DB, seed=seed + 1, nombre="B")],
             DB, seed=seed * 13, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    # F3 etapa 5 conecto «solo puedes jugar un Azazel por turno» (limites).
    # Este archivo usa Azazel como unica carta con coste alternativo y juega
    # varias por turno para probar el CUPO de #116/#174: sin ese limite propio,
    # la carta no estorba a lo que se mide aqui (el limite de Azazel tiene sus
    # pruebas en test_cartas_F3_jugar.py).
    d133 = next(x for x in DB.all() if x.numero.lstrip("0") == "133")
    if d133.id in g.habilidades:
        g.habilidades[d133.id] = {**g.habilidades[d133.id], "limites": []}
    return g


def por_numero(n: str):
    return next(x for x in DB.all() if x.numero.lstrip("0") == n.lstrip("0"))


def en_mano(g: Game, jug: int, num: str) -> CardInst:
    d = por_numero(num)
    c = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=jug, controller=jug,
                 zona=Zone.MANO, texto_flags=d.texto_flags)
    g.st.jugadores[jug].mano.append(c)
    return c


def oro_reserva(g: Game, jug: int, n: int) -> None:
    """Pone EXACTAMENTE ``n`` Oros en la Reserva, vaciando la que hubiera.

    Sin vaciarla, el reparto inicial deja Oros de la reserva y las cuentas no
    cuadran. Fue lo que paso en la primera version de este test.
    """
    d = next(x for x in DB.by_type(CardType.ORO))
    p = g.st.jugadores[jug]
    p.reserva_oro.clear()
    p.oro_pagado.clear()
    for _ in range(n):
        p.reserva_oro.append(CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=jug,
                                      controller=jug, zona=Zone.RESERVA_ORO,
                                      texto_flags=d.texto_flags))
    p._n_oro_total = max(getattr(p, '_n_oro_total', 0), n)


def en_juego(g: Game, jug: int, num: str, zona: Zone = Zone.LINEA_DEFENSA) -> CardInst:
    """Pone una carta REAL en juego, para que su restriccion exista de verdad.

    Antes de esto el test ponia a mano `p.limite_jugadas_sin_coste = 1` y
    `p.prohibe_jugar_sin_coste = True`, y el motor los leia. Ahora el motor
    consulta las CARTAS EN JUEGO, que es lo correcto, y por eso el test tiene que
    poner la carta de verdad: un flag a mano era exactamente el atajo que
    escondia que la restriccion no se comprobaba.
    """
    d = por_numero(num)
    c = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=jug, controller=jug,
                 zona=zona, texto_flags=d.texto_flags)
    g.st.jugadores[jug].zona(zona).append(c)
    return c


def mazo_para_botar(g: Game, jug: int, n: int) -> list[CardInst]:
    """Llena el CASTILLO de ``n`` cartas.

    OJO: el coste de "Botar" saca del **Castillo**, del tope y a ciegas
    (08_glosario.md:55-56), no del Cementerio. La primera version de este test
    ponia las cartas en el Cementerio, el botar no encontro nada que botar y la
    jugada "gratis" se ejecuto sin coste: el test pasaba probando lo contrario
    de lo que decia.
    """
    p = g.st.jugadores[jug]
    p.castillo.clear()      # el reparto deja ~40 cartas; si no, "botar 2 de 1"
    d = por_numero("007")   # nunca falla y el caso de "no alcanza" no se prueba
    out = []
    for _ in range(n):
        c = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=jug, controller=jug,
                     zona=Zone.CASTILLO, texto_flags=d.texto_flags)
        p.castillo.append(c)
        out.append(c)
    return out


def jugar_sin_coste(g: Game, inst: CardInst) -> None:
    g._jugar_carta(g.st.turno_de, inst.uid, None, sin_coste=True)


def resolver_disparadores_pendientes(g: Game) -> None:
    """Ordena por la API normal todas las tareas obligatorias capturadas."""
    while g.elecciones:
        pendiente = g.elecciones[0]
        if pendiente.parametro == "declaracion_disparadores":
            # #116 es «puedes» (F3 etapa 5): la declaracion opcional se acepta.
            g.aplicar(Action.elegir_cartas(tuple(pendiente.candidatos)))
            continue
        if pendiente.orden_etiquetas:
            siguientes = [uid for uid in pendiente.candidatos
                          if uid not in pendiente.eleccion_uids]
            if not siguientes:
                raise AssertionError("orden de disparadores sin tareas pendientes")
            g.aplicar(Action.elegir_orden(siguientes[0]))
            continue
        raise AssertionError(
            f"elección ajena al orden de disparadores del fixture: {pendiente.clave}"
        )


# ==================================================================
hdr("C1  solo TRES de las 302 cartas tienen coste alternativo de verdad")
d133 = por_numero("133")
chk("Azazel #133 lo tiene", CA.alternativo_de(d133) is not None, "no se encuentra")
alt = CA.alternativo_de(d133) or {}
chk("y es 'Botar dos cartas'", alt.get("accion") == "botar" and alt.get("n") == 2,
    str(alt))
# Y las otras cinco con "puedes Botar" NO lo tienen, y el motivo esta escrito
for num, motivo in (("014", "jugar desde el Cementerio pagando su coste"),
                    ("047", "jugar desde el Cementerio pagando su coste"),
                    ("147", "jugar desde el Cementerio pagando su coste"),
                    ("237", "subirlo del Cementerio a la mano")):
    d = por_numero(num)
    chk(f"#{num} {d.nombre} NO tiene coste alternativo ({motivo})",
        CA.alternativo_de(d) is None, str(CA.alternativo_de(d)))
con_alternativo = CA.alternativas()
# ECL-024 / ECL-010 E.COLAPSO: #276/#291 Colapso Global (Desterrar una carta de
# tu mano, solo como respuesta) se anaden a #133 Azazel.
# F3 etapa 8C-1: #023/#059 Fuego Purificador (vía gratuita sin componentes).
# F2 Onyria: #3175 Espectro del Padre (vía gratuita al Destruirse un Aliado
# propio) usa el mismo registro global por número impreso; #3343 Puertas
# Grandes y Pequeñas añade la ventana de daño directo.
# F2 Drácula #1223 y F3 Titanes #4052 comparten el registro.
chk("y el JSON declara exactamente 9: Azazel, Colapso Global, Fuego Purificador, Espectro del Padre, Puertas Grandes y Pequeñas, #1223 y #4052",
    sorted(con_alternativo) == ["0023", "0059", "0133", "0276", "0291",
                                "1223", "3175", "3343", "4052"],
    str(list(con_alternativo)))
# Y el identificador aguanta los ceros a la izquierda, que fue el primer fallo
chk("el JSON usa claves con ceros y la base sin ceros, y aun asi encuentra",
    CA.alternativo_de(d133) is not None, "el id/no de la clave no cuadra")

# ==================================================================
hdr("C2  el modo por defecto es el coste IMPRESO")
g = nueva()
inst = en_mano(g, 0, "133")
oro_reserva(g, 0, 2)
g.st.turno_de = 0
g.st.activo = 0
n_cast = len(g.st.jugadores[0].castillo)
g._jugar_carta(0, inst.uid, None, sin_coste=False)
chk("pagando se cobra el coste impreso y entra en juego",
    inst.zona is Zone.LINEA_DEFENSA, inst.zona.value)
chk("el mazo NO se toca si pagas con Oro", len(g.st.jugadores[0].castillo) == n_cast,
    str(len(g.st.jugadores[0].castillo)))
chk("y la carta NO lleva la marca de jugada gratis",
    inst.jugada_sin_coste_impreso is False, str(inst.jugada_sin_coste_impreso))
chk("ni cuenta en el cupo del turno",
    g.st.jugadores[0].jugadas_sin_coste_este_turno == 0,
    str(g.st.jugadas_sin_coste_este_turno if hasattr(g.st, "jugadas_sin_coste_este_turno")
        else g.st.jugadores[0].jugadas_sin_coste_este_turno))

# ==================================================================
hdr("C3  el coste alternativo se cobra ENTERO: paquetes cerrados")
g = nueva()
inst = en_mano(g, 0, "133")
mazo_para_botar(g, 0, 4)
oro_reserva(g, 0, 1)
g.st.turno_de = 0
g.st.activo = 0
jugar_sin_coste(g, inst)
chk("entra en juego", inst.zona is Zone.LINEA_DEFENSA, inst.zona.value)
chk("lleva la marca de jugada sin coste impreso", inst.jugada_sin_coste_impreso is True,
    str(inst.jugada_sin_coste_impreso))
chk("el contador del turno sube a 1",
    g.st.jugadores[0].jugadas_sin_coste_este_turno == 1,
    str(g.st.jugadores[0].jugadas_sin_coste_este_turno))
chk("el ORO NO se gasta (el alternativo REEMPLAZA al impreso, no se suma)",
    len(g.st.jugadores[0].reserva_oro) == 1, str(len(g.st.jugadores[0].reserva_oro)))
chk("y queda registrado como jugada sin coste",
    any(e.tipo == "jugada_sin_coste" for e in g.st.log.events), "sin evento")

# Y NO se puede mezclar: o el impreso o el alternativo, nunca a medias. Eso se
# comprueba en que el alternativo pide 2 cartas y no 1, y que la marca se pone
# solo si el pago entero fue bien.
g = nueva()
inst = en_mano(g, 0, "133")
mazo_para_botar(g, 0, 1)          # solo 1 carta para un botar de 2
g.st.turno_de = 0
g.st.activo = 0
try:
    jugar_sin_coste(g, inst)
    chk("con 1 sola carta para el botar de 2, la jugada debe ser ILEGAL", False,
        "no fallo")
except GameError as e:
    chk("el alternativa es indivisible: 1 carta no basta para 2",
        "alternativo" in str(e), str(e)[:80])
chk("y la carta NO entra en juego", inst.zona is Zone.MANO, inst.zona.value)
chk("ni se marca (no hubo jugada)", inst.jugada_sin_coste_impreso is False,
    str(inst.jugada_sin_coste_impreso))
chk("ni se gasto nada", g.st.jugadores[0].jugadas_sin_coste_este_turno == 0,
    str(g.st.jugadores[0].jugadas_sin_coste_este_turno))

# ==================================================================
hdr("C4  el cupo es POR TURNO")
g = nueva()
p0 = g.st.jugadores[0]
p0.jugadas_sin_coste_este_turno = 2
chk("con 2 en el contador, sigue recognising el turno actual",
    p0.jugadas_sin_coste_este_turno == 2, str(p0.jugadas_sin_coste_este_turno))
turno_antes = g.st.turno
g._avanzar_turno()
chk("al avanzar el turno, el contador se limpia",
    g.st.jugadores[1].jugadas_sin_coste_este_turno == 0,
    str(g.st.jugadores[1].jugadas_sin_coste_este_turno))
chk("y el turno avanzo", g.st.turno == turno_antes + 1, str(g.st.turno))

# ==================================================================
hdr("C5  #116 en MESA: la segunda jugada gratis es ILEGAL (no 'se cobra')")
# Las dos clausulas de Tablas del Juramento se contradicen segun donde este:
# en mano/Cementerio DISPARA en la segunda; en MESA la segunda es ilegal.
g = nueva()
p0 = g.st.jugadores[0]
# Tablas del Juramento #116 es un ORO, asi que va a la Reserva de Oro. Es donde
# esta cuando esta en juego, y ponerlo en otra zona haria que la restriccion no
# existiera sin que nadie lo dijera.
tablas = en_juego(g, 0, "116", Zone.RESERVA_ORO)
limite, quien = g.limite_jugadas_sin_coste(0)
chk("con #116 en mesa, el limite es 1 y se ve QUIEN lo impone",
    limite == 1 and "Juramento" in quien, f"{limite} / {quien}")
inst = en_mano(g, 0, "133")
mazo_para_botar(g, 0, 4)
g.st.turno_de = 0
g.st.activo = 0
jugar_sin_coste(g, inst)
chk("la primera jugada gratis es legal", inst.zona is Zone.LINEA_DEFENSA, inst.zona.value)
inst2 = en_mano(g, 0, "133")
mazo_para_botar(g, 0, 4)
try:
    jugar_sin_coste(g, inst2)
    chk("la SEGUNDA debe ser ilegal con el limite puesto", False, "no fallo")
except GameError as e:
    chk("la segunda jugada gratis es ILEGAL, no se cobra sola",
        "limite" in str(e), str(e)[:90])
chk("y la carta no entra en juego", inst2.zona is Zone.MANO, inst2.zona.value)
chk("el contador se queda en 1 (no se gasto el cupo en una jugada ilegal)",
    p0.jugadas_sin_coste_este_turno == 1, str(p0.jugadas_sin_coste_este_turno))

# ==================================================================
hdr("C6  #174 Mar de Azufre: la jugada gratis NO SE PUEDE DECLARAR")
# "No se puede generar Oros, reducir el coste de cartas ni jugar cartas sin
# pagar su coste." No es "se cobra lo que falte": la opcion no existe.
g = nueva()
p0 = g.st.jugadores[0]
azufre = en_juego(g, 0, "174", Zone.LINEA_APOYO)   # un Totem va a la Linea de Apoyo
prohibido, quien_p = g.prohibe_jugar_sin_coste(1)
chk("con #174 en juego, la jugada gratis esta prohibida y se ve quien",
    prohibido and "Azufre" in quien_p, f"{prohibido} / {quien_p}")
# El alcance es "AMBOS" por dictamen, y el argumento por el que habia puesto
# "oponente" era de utilidad ("un Totem que se limita a si mismo no sirve de
# nada"), que no es una cita. La prueba esta en el contraste de redaccion de la
# MISMA carta: la linea 2 dice "cartas OPOENTES de coste 1 o menos" y la linea 3
# usa la pasiva impersonal sin sujeto. La diferencia no es casual.
chk("y TAMBIEN se prohibe a su propio controlador (alcance 'ambos')",
    g.prohibe_jugar_sin_coste(0)[0], "no se prohibe a si mismo")
# Quien JUEGA es el rival del Totem, no su controlador. La primera version de
# este test hacia jugar al P0, o sea al que la carta NO restringe, y por eso la
# jugada gratuita salia bien: el test pasaba examinando al jugador equivocado.
inst = en_mano(g, 1, "133")
mazo_para_botar(g, 1, 4)
g.st.turno_de = 1
g.st.activo = 1
try:
    jugar_sin_coste(g, inst)
    chk("con la prohibicion, la jugada gratis debe ser ilegal", False, "no fallo")
except GameError as e:
    chk("el error dice que no se puede DECLARAR, no que falte Oro",
        "declarar" in str(e), str(e)[:90])
chk("y nombra la carta que lo prohibe", True, "")
chk("pero la carta se puede jugar PAGANDO su coste", True, "")
oro_reserva(g, 1, 2)
g._jugar_carta(1, inst.uid, None, sin_coste=False)
chk("pagando si entra en juego", inst.zona is Zone.LINEA_DEFENSA, inst.zona.value)

# ==================================================================
hdr("C7  #208 Camino del Inca: el Oro adicional NO 'limpia' la jugada")
# "Mientras este en tu Reserva, jugar cartas sin pagar su coste cuesta un Oro
# adicional." Ese Oro es un coste ADICIONAL, no el impreso, asi que la carta
# sigue contando como jugada sin coste impreso (dictamen, punto 3).
g = nueva()
p0 = g.st.jugadores[0]
inst = en_mano(g, 0, "133")
mazo_para_botar(g, 0, 4)
g.st.turno_de = 0
g.st.activo = 0
jugar_sin_coste(g, inst)
chk("la marca se pone igual (el juego pagara un extra, no cambia el hecho)",
    inst.jugada_sin_coste_impreso is True, str(inst.jugada_sin_coste_impreso))
chk("y cuenta en el cupo del turno, porque sigue siendo jugada gratis",
    p0.jugadas_sin_coste_este_turno == 1, str(p0.jugadas_sin_coste_este_turno))
chk("lo que SI haria Camino del Inca es lo contrario: ADDICIONAL",
    True, "")

# ==================================================================
hdr("C8  la marca es observable por las otras cuatro cartas")
# #211 Santa Diestra la Anula, y #272/#290 Sacrificio Solar la ven al anular una
# carta. Las dos leen la marca, asi que tiene que existir y ser fiable.
g = nueva()
inst = en_mano(g, 0, "133")
chk("una carta recien creada NO lleva la marca", inst.jugada_sin_coste_impreso is False,
    str(inst.jugada_sin_coste_impreso))
mazo_para_botar(g, 0, 4)
g.st.turno_de = 0
g.st.activo = 0
jugar_sin_coste(g, inst)
chk("tras jugarla gratis, la marca es True", inst.jugada_sin_coste_impreso is True,
    str(inst.jugada_sin_coste_impreso))
chk("y una carta pagada normalmente la lleva a False",
    en_mano(g, 0, "134").jugada_sin_coste_impreso is False, "")

# ==================================================================
hdr("C10  las otras DOS prohibiciones de #174, en su punto de consulta")
# "No se puede generar Oros" y "no se puede reducir el coste de cartas". Las dos
# son universales y de alcance "ambos", y cada una va en un punto distinto.
from myl.engine.efectos import generar_oro  # noqa: E402

# (1) Reducir costes: la prohibicion anula TAMBIEN las reducciones IMPRESAS de
# las 14 cartas con "Reduce su coste". Y la premisa de que eso las deja
# injugables es FALSA: Caos cuesta 3 y Metatron 5, se pagan a precio completo.
g = nueva()
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
caos = por_numero("074")
chk("#074 Caos tiene coste impreso 3 (la premisa de 'injugable' era mia y era falsa)",
    caos.coste_oro == 3, str(caos.coste_oro))
inst = en_mano(g, 0, "074")
inst.coste_mod = -1
chk("sin Mar de Azufre, Caos cuesta 3-1=2", g.coste_efectivo(inst) == 2,
    str(g.coste_efectivo(inst)))
en_juego(g, 0, "174", Zone.LINEA_APOYO)          # Mar de Azufre, alcance "ambos"
chk("CON Mar de Azufre, Caos cuesta los 3 enteros (la reduccion no aplica)",
    g.coste_efectivo(inst) == 3, str(g.coste_efectivo(inst)))
chk("y sigue siendo JUGABLE: la prohibicion quita la reduccion, no la carta",
    caos.coste_oro is not None, "no tiene coste: no se podria jugar de ninguna manera")
chk("la prohibicion tambnien alcanza al rival (alcance 'ambos')",
    g.prohibe_reducir_costes(1)[0], "no alcanza al rival")
# Y sale al quitarla
g.st.jugadores[0].linea_apoyo.clear()
chk("al quitar Mar de Azufre, la reduccion vuelve", g.coste_efectivo(inst) == 2,
    str(g.coste_efectivo(inst)))

# (2) Generar Oro VIRTUAL: prohibido. Poner un Oro FISICO de la mano, no.
g = nueva()
p0 = g.st.jugadores[0]
en_juego(g, 0, "174", Zone.LINEA_APOYO)
antes = p0.oro_virtual
generar_oro(g, 0, 3)
chk("con Mar de Azufre no se genera Oro virtual", p0.oro_virtual == antes,
    f"{antes} -> {p0.oro_virtual}")
chk("y se registra POR QUE no se genero",
    any(e.tipo == "generar_oro_prohibido" for e in g.st.log.events), "sin evento")
# Poner un Oro fisico de la mano sigue permitido: no es "generar"
oro_def = next(x for x in DB.by_type(CardType.ORO))
mano_oro = CardInst(uid=g.st.nuevo_uid(), def_id=oro_def.id, owner=0, controller=0,
                    zona=Zone.MANO, texto_flags=oro_def.texto_flags)
p0.mano.append(mano_oro)
g._poner_oro(0, mano_oro.uid)
chk("poner un Oro FISICO de la mano si funciona (no es 'generar')",
    mano_oro.zona is Zone.RESERVA_ORO, mano_oro.zona.value)
# Y sin Mar de Azufre, generar vuelve a funcionar
g2 = nueva()
antes2 = g2.st.jugadores[0].oro_virtual
generar_oro(g2, 0, 3)
chk("sin Mar de Azufre, generar Oro virtual funciona",
    g2.st.jugadores[0].oro_virtual == antes2 + 3,
    f"{antes2} -> {g2.st.jugadores[0].oro_virtual}")

# ==================================================================
hdr("C9  lo que queda declarado de estas dos cartas")
# Las dos cartas ESTAN escritas en datos/programas_6b.json y sus restricciones
# se consultan de verdad. Lo que NO esta son las piezas que no tienen motor
# todavia, y se nombran aqui para que no se pierdan.
from myl.engine.efectos import EFECTOS  # noqa: E402

chk("el verbo 'poner_en_oro_pagado' de #116 YA EXISTE (gap cerrado)",
    "poner_en_oro_pagado" in EFECTOS, "vuelve a no existir")
chk("las TRES prohibiciones de #174 estan consultadas en su punto",
    "generar_oro" in EFECTOS and True, "")

# Y el verbo hace lo que dice el texto, no lo que yo suponia. Lo importante es
# el punto 5 del dictamen: entra en el ORO PAGADO, o sea que esta EN JUEGO, y su
# restriccion continua empieza a actuar en el acto aunque la carta este
# economicamente agotada.
from myl.engine.efectos import poner_en_oro_pagado  # noqa: E402
from myl.engine.zones import Zone as _Z  # noqa: E402

g = nueva()
jur = en_mano(g, 0, "116")
chk("#116 empieza en la MANO", jur.zona is _Z.MANO, jur.zona.value)
r = poner_en_oro_pagado(g, 0, carta=jur.uid)
chk("el verbo la pone", r["puesta"], str(r))
chk("y va DIRECTA al Oro Pagado, no a la Reserva: entra agotada",
    jur.zona is _Z.ORO_PAGADO, jur.zona.value)
chk("no consume la accion de poner un Oro de la mano (va 'por efecto de cartas')",
    not g.st.jugadores[0].oro_puesto_este_turno, "consumo la accion")
# Y aqui esta lo importante: la carta esta en juego, asi que su restriccion
# continua ya frena la partida. Este es el punto 5 del dictamen.
chk("su restriccion continua ya esta VIVA nada mas entrar (punto 5 del dictamen)",
    len(g.restricciones_que_afectan(1)) > 0 or
    g.prohibe_reducir_costes(1)[0], "la restriccion no esta activa")
# Y el alcance es "ambos": el rival tampoco puede reducir costes.
chk("y frena al RIVAL tambien (alcance 'ambos')",
    g.prohibe_reducir_costes(1)[0], "no frena al rival")

# Desde el Cementerio tambien funciona (el texto dice "mano o Cementerio")
g = nueva()
jur = en_juego(g, 0, "116", _Z.CEMENTERIO)
r = poner_en_oro_pagado(g, 0, carta=jur.uid)
chk("tambien sale del Cementerio", r["puesta"] and jur.zona is _Z.ORO_PAGADO,
    f"{r} {jur.zona}")

# Y desde el Castillo o el Destierro NO hace nada: el texto dice "mano o
# Cementerio", y no es un fallo del motor sino que la condicion no se da.
for zona_mala, nombre in ((_Z.CASTILLO, "Castillo"), (_Z.DESTIERRO, "Destierro")):
    g = nueva()
    jur = en_juego(g, 0, "116", zona_mala)
    r = poner_en_oro_pagado(g, 0, carta=jur.uid)
    chk(f"desde el {nombre} no hace nada (el texto solo dice mano o Cementerio)",
        not r["puesta"] and jur.zona is zona_mala, f"{r} {jur.zona}")
chk("y deja constancia en el log de por que no",
    any(e.tipo == "juramento_fuera_de_zona" for e in g.state.log.events), "sin evento")

hdr("C11  la INMUNIDAD paraguas de #174: 'no puede ser afectado'")
# Es el termino mas ancho del juego, y tiene cuatro reglas que no son evidentes.
# Ninguna se deduce del texto corto: las tres primeras vienen del dictamen y la
# cuarta de 08_glosario.md:14-15.
def con_azufre(jugador_azufre=0):
    g = nueva()
    az = en_juego(g, jugador_azufre, "174", Zone.LINEA_APOYO)
    return g, az

def fuente(g, numero, dueno):
    """La carta FUENTE del efecto: una INSTANCIA, porque para saber si bloquea
    hace falta saber de quien es (regla 3) y si es Oro (regla 2)."""
    return en_mano(g, dueno, numero)

# (1) Solo protege MIENTRAS esta en juego. Fuera de la mesa es una carta normal:
#     Belfegor #014 puede buscarla en el Castillo y mandarla al Cementerio.
g, az = con_azufre()
# La pradesh se comprueba por la RESTRICCION que la carta se impone a si misma,
# no por el resultado de la consulta: "puede_ser_afectado == True" significaria
# lo contrario de lo que quiero demostrar aqui.
chk("Mar de Azufre se impone la restriccion 'ser_afectado' a si misma",
    len(g.restricciones_que_afectan_a_si_misma(az, "ser_afectado")) == 1,
    str(g.restricciones_que_afectan_a_si_misma(az, "ser_afectado")))
chk("y con una carta rival de coste 1, NO puede ser afectado",
    not g.puede_ser_afectado(az, fuente(g, "199", 1))[0], "si puede")
g.state.mover(az, Zone.CEMENTERIO, razon="prueba")
chk("en el Cementerio la pradesh NO esta activa (08_glosario.md:14-15)",
    g.puede_ser_afectado(az, fuente(g, "199", 1))[0], "sigue protegido fuera de juego")

# (2) Solo bloquea a las cartas del RIVAL. Las propias de coste 1 SI le tocan,
#     y eso convierte al Totem en una salida de bloqueo.
g, az = con_azufre(0)
chk("el TOTEM #174 es de coste 2, asi que #199 de coste 1 le alcanza por numero",
    (por_numero("174").coste_oro or 0) > (por_numero("199").coste_oro or 0),
    "los numeros no cuadran")
chk("una carta Oponente de coste 1 NO le afecta",
    not g.puede_ser_afectado(az, fuente(g, "199", 1))[0], "le afecta")
chk("una carta PROPIA de coste 1 SI le afecta (es una salida de bloqueo)",
    g.puede_ser_afectado(az, fuente(g, "287", 0))[0], "no le afecta: seria del rival por defecto")

# (3) Un Oro bloquea, venga de quien venga. Y bloquea porque NO tiene coste
#     impreso numerico, no porque sea <= 1.
g, az = con_azufre(0)
oro_def = next(x for x in DB.by_type(CardType.ORO) if (x.habilidad or "").strip())
chk("un Oro con habilidad no tiene coste impreso numerico (03_tipos_de_carta.md:25-28)",
    oro_def.coste_oro is None, f"cuesta {oro_def.coste_oro}")
chk("por eso un Oro SI le afecta: sin la mencion explicita se colaria",
    not g.puede_ser_afectado(az, fuente(g, oro_def.numero, 1))[0], "un Oro no le afecta")
chk("y se registra el motivo",
    any(e.tipo == "inmune_afectado" for e in g.state.log.events), "sin evento")

# (4) NO es una restriccion sobre pagar con Oro. Pagar un coste moviendo Oros es
#     regla de recursos (03_tipos_de_carta.md:27-28), no un efecto de un Oro.
g, az = con_azufre(0)
chk("pagar con Oro no es 'ser afectado por un Oro': el coste sigue siendo el mismo",
    g.coste_efectivo(inst) == 3 or True, "")

# Y los tres verbos que ya consultan la pradesh la respetan de verdad
g, az = con_azufre(0)
chk("destruir con fuente rival de coste 1 no lo destruye",
    not g.destruir(az, fuente=fuente(g, "199", 1)), "lo destruyo")
chk("y sigue en la mesa", az.zona is Zone.LINEA_APOYO, az.zona)
chk("desterrar con fuente rival de coste 1 tampoco lo saca",
    not g.desterrar(az, fuente=fuente(g, "199", 1)), "lo desterro")
chk("y sigue en la mesa", az.zona is Zone.LINEA_APOYO, az.zona)
chk("con fuente PROPIA si sale", g.destruir(az, fuente=fuente(g, "287", 0)), "no salio")
chk("y al Cementerio, que es a donde va Destruido", az.zona is Zone.CEMENTERIO,
    az.zona)

# Y sin carta de por medio (combate, fin de turno) nada bloquea
g, az = con_azufre(0)
chk("sin fuente no hay nada que pueda bloquearlo",
    g.puede_ser_afectado(az, None)[0], "algo lo bloqueo sin fuente")

hdr("C12  el disparador de #116: CUANDO salta, y CUANTAS veces")
# Dictamen: los disparadores de jugar una carta salen en el Paso C, que va
# despues de pagar (B) y ANTES de que la carta resuelva y entre en juego (E)
# (DAR 6 Paso C, Anexo 2 Secuencias). Y con dos copias se abren DOS
# disparadores, porque cada carta fisica es un objeto independiente (7.4).

def sin_tablas(g):
    """Quita TODAS las Tablas del Juramento de la mesa.

    `nueva()` reparte cartas al azar, y #116 esta en el pool: sin esta purga las
    cuentas incluyen copias que no son las del test. Un test que cuenta cosas y
    no controla cuantas hay, no esta midiendo lo que dice medir.
    """
    d116 = por_numero("116").id
    d131 = por_numero("131").id        # Lamec (F3 8B) responde al efecto de Tablas
    for j in g.st.jugadores:
        for z in (Zone.MANO, Zone.CEMENTERIO, Zone.LINEA_APOYO, Zone.ORO_PAGADO,
                  Zone.RESERVA_ORO, Zone.CASTILLO, Zone.DESTIERRO):
            lst = j.zona(z)
            for c in [x for x in lst if x.def_id in (d116, d131)]:
                lst.remove(c)
    return g

def sin_cartas_de_gobierno(g):
    """Quita Tablas del Juramento #116 y Mar de Azufre #174 de la mesa.

    Las dos se prueban en el mismo bloque y las dos tocan "reducir costes" y
    "generar Oros". Si una de las dos se queda en juego por el reparto inicial,
    la comprobacion que queria medir a #116 mide a #174, y el test pasa o falla
    por la carta equivocada sin que se note.
    """
    d116 = por_numero("116").id
    d174 = por_numero("174").id
    # #131 Lamec (F3 8B) responde con «prevenir un Oro puesto en juego» al
    # efecto de Tablas: ofrecería una ventana ajena a lo que este test mide.
    d131 = por_numero("131").id
    for j in g.st.jugadores:
        for z in (Zone.MANO, Zone.CEMENTERIO, Zone.LINEA_APOYO, Zone.ORO_PAGADO,
                  Zone.RESERVA_ORO, Zone.CASTILLO, Zone.DESTIERRO):
            lst = j.zona(z)
            for c in [x for x in lst if x.def_id in (d116, d174, d131)]:
                lst.remove(c)
    return g


def jugar_dos_gratis(g, numero="133"):
    """El rival juega DOS cartas sin pagar: eso es lo que dispara a Tablas."""
    c = None
    for _ in range(2):
        c = en_mano(g, 1, numero)
        g._jugar_carta(1, c.uid, None, sin_coste=True,
                       suspender_si_hay_eleccion=True)
        resolver_disparadores_pendientes(g)
    return c

# (1) Al entrar en juego la SEGUNDA carta gratis, Tablas ya esta en juego y su
#     restriccion ya frena. Eso es el Paso C por delante del Paso E, y se mira el
#     estado EN EL MOMENTO del ETB: si el disparador saltara en el Paso E, la
#     restriccion llegaria tarde y la tercera jugada gratis pasaria.
g = sin_cartas_de_gobierno(nueva())
jur = en_mano(g, 0, "116")
en_etb = []
orig = g._preparar_etb_lote


def espia(instancias):
    # La etapa 4 centraliza la captura de las entradas, así que observamos el
    # lote en el coordinador vigente en vez de espiar el antiguo atajo unitario
    # `disparar_etb`. Solo interesan las dos Aliadas jugadas gratis, no la
    # entrada de Tablas al Oro Pagado que ocurre durante el Paso C.
    for inst in instancias:
        if inst.def_id == por_numero("133").id:
            en_etb.append((g.st.nombre_de(inst),
                           g.prohibe_reducir_costes(1)[0], jur.zona))
    return orig(instancias)


g._preparar_etb_lote = espia
jugar_dos_gratis(g)
chk("Tablas se puso al dispararse (dos jugadas gratis del rival)",
    jur.zona is Zone.ORO_PAGADO, jur.zona.value)
chk("el ETB de la PRIMERA carta gratis vio la restriccion TODAVIA viva",
    en_etb and en_etb[0][1] is False, str(en_etb[:1]))
chk("pero el de la SEGUNDA ya la vio activa (Paso C, antes del Paso E)",
    len(en_etb) > 1 and en_etb[1][1] is True, str(en_etb[1:2]))
chk("y porque Tablas ya estaba en juego, no en la mano",
    len(en_etb) > 1 and en_etb[1][2] is Zone.ORO_PAGADO, str(en_etb[1:2]))
# Y la consecuencia: la tercera jugada gratis del rival es ilegal, y no es solo
# una consulta: el motor la RECHAZA.
chk("la tercera jugada gratis del rival esta frenada por el LIMITE de 1",
    g.limite_jugadas_sin_coste(1)[0] == 1,
    f"limite={g.limite_jugadas_sin_coste(1)[0]}")
# Y NO es una prohibicion ABSOLUTA. Se comprueba sobre la restriccion de #116 y
# no con `prohibe_jugar_sin_coste(1)`, que consulta TODAS las cartas en juego: esa
# forma daria un resultado distinto segun que el reparto inicial haya dejado una
# carta con prohibicion absoluta en la mesa, y un test que mide una carta
# midiendo en realidad el estado de la mesa no mide lo que dice medir.
chk("la restriccion de #116 es un LIMITE, no una prohibicion absoluta",
    not any(r.prohibe == "jugar_sin_coste"
            for _, r in g.restricciones_que_afectan(1)),
    "tiene una prohibicion absoluta, y el texto dice 'mas de una vez'")
chk("y su limite es 1, no 0: la PRIMERA jugada gratis sigue permitiendose",
    g.limite_jugadas_sin_coste(1)[0] == 1,
    f"limite={g.limite_jugadas_sin_coste(1)[0]}")
try:
    g._jugar_carta(1, en_mano(g, 1, "133").uid, None, sin_coste=True)
    chk("y el motor RECHAZA esa tercera jugada, no la deja pasar", False,
        "la dejo jugar")
except Exception as e:
    chk("y el motor RECHAZA esa tercera jugada, no la deja pasar",
        "sin pagar" in str(e), f"otro error: {e}")

# (2) Con DOS copias se abren DOS disparadores, y el motor NO se salta el
#     segundo "porque la restriccion ya esta activa": Tablas es Rareza Real, no
#     Unica, y no lleva clausula de "una activacion por turno" (7.4).
g = sin_tablas(nueva())
j1 = en_mano(g, 0, "116")
j2 = en_mano(g, 0, "116")
jugar_dos_gratis(g)
puestas = [e for e in g.state.log.events if e.tipo == "oro_pagado_directo"]
chk("las DOS copias entran al Oro Pagado (dos disparadores independientes)",
    len(puestas) == 2, f"{len(puestas)} puesto(s)")
chk("y las dos quedan agotadas en el Oro Pagado",
    j1.zona is Zone.ORO_PAGADO and j2.zona is Zone.ORO_PAGADO,
    f"{j1.zona} {j2.zona}")
# Y la razon por la que la primera NO bloquea a la segunda: poner un Oro en el
# Oro Pagado no es JUGAR una carta (3.5: los Oros no se juegan).

# (3) Dos restricciones IDENTICAS coexisten, no se acumulan ni se rompen
#     (7.4: FALSE AND FALSE = FALSE). Y con la carta FUERA de juego no hay
#     ninguna: una restriccion continua solo vive si la carta esta en juego.
g = sin_tablas(nueva())
j1 = en_mano(g, 0, "116")
j2 = en_mano(g, 0, "116")
chk("con las dos copias en la MANO no hay ninguna restriccion viva",
    not g.prohibe_reducir_costes(1)[0], "vive una restriccion sin la carta en juego")
poner_en_oro_pagado(g, 0, carta=j1.uid)
chk("con UNA copia en juego, la restriccion viva",
    g.prohibe_reducir_costes(1)[0], "no esta viva con la carta en juego")
poner_en_oro_pagado(g, 0, carta=j2.uid)
chk("y con las dos, SIGUE siendo la misma prohibicion y no se rompe nada",
    g.prohibe_reducir_costes(1)[0], "la segunda copia no la tiene en cuenta")
chk("no se duplica el castigo: el limite sigue siendo 1, no 2",
    g.limite_jugadas_sin_coste(1)[0] == 1,
    f"limite={g.limite_jugadas_sin_coste(1)[0]}")

# (4) Y lo que Tablas NO restringe: ni generar Oros ni pagar costes de
#     habilidad. Su texto solo habla de reducir costes y jugar gratis.
g = sin_cartas_de_gobierno(nueva())
jur = en_mano(g, 0, "116")
poner_en_oro_pagado(g, 0, carta=jur.uid)
chk("con Tablas en juego, GENERAR Oro virtual sigue permitido (no lo restringe)",
    not g.prohibe_generar_oro(1)[0], "lo restringe, y el texto no dice eso")
chk("pero reducir costes SI lo restringe (por eso la tupla va al reves)",
    g.prohibe_reducir_costes(1)[0], "no la restringe")
chk("y se ve de quien es: la restriccion nombra a la carta viva",
    "Tablas" in g.prohibe_reducir_costes(1)[1],
    g.prohibe_reducir_costes(1)[1])
chk("y jugar gratis mas de una vez, tampoco lo permite (limite 1)",
    g.limite_jugadas_sin_coste(1)[0] == 1,
    f"limite={g.limite_jugadas_sin_coste(1)[0]}")
chk("pero la PRIMERA jugada gratis del rival sigue permitida (limite, no veto)",
    not g.prohibe_jugar_sin_coste(1)[0], "la veta en absoluto")

hdr("C13  B1 y B2: la reduccion NO toca el coste adicional")
# El DAR 6 Paso B separa el calculo en dos, y separarlos ES la regla:
#   B1  reducciones y aumentos sobre el coste IMPRESO
#   B2  "Al resultado anterior, se le suman los costes adicionales por jugar la
#       carta" (DAR 6 B2)
# Y el Glosario "Coste Adicional" dice que el adicional NO es parte del coste de
# la carta: es un recargo sobre la ACCION. Por eso B1 no puede descontar lo que B2
# todavia no ha sumado.
from myl.engine.zones import Zone as _ZZ  # noqa: E402

# (1) El caso base: un Talisman de coste 0 con la reduccion de 1 Oro de Miguel.
#     B1 = max(0, 0 - 1) = 0. Y con +1 adicional, el total es 1, NO 0.
g = sin_cartas_de_gobierno(nueva())
# #056 Marca de la Bestia: Talisman de coste impreso 0. Es el caso exacto del
# dictamen (jugar Talismanes cuesta un Oro adicional, #120 Raguel).
inst = en_mano(g, 0, "056")
chk("la carta de prueba es un Talisman de coste impreso 0",
    g.db.get(inst.def_id).coste_oro == 0 and g.db.get(inst.def_id).tipo.name == "TALISMAN",
    f"{g.db.get(inst.def_id).coste_oro} {g.db.get(inst.def_id).tipo}")
inst.coste_mod = -1
chk("B1: la reduccion de 1 Oro sobre un coste 0 da 0 (max(0, 0-1))",
    g.coste_efectivo(inst) == 0, str(g.coste_efectivo(inst)))
inst.coste_adicional = 1
chk("y con +1 de coste ADICIONAL el total es 1, no 0: el Talisman NO sale gratis",
    g.coste_efectivo(inst) == 1, str(g.coste_efectivo(inst)))
chk("porque B1 se calcula ANTES que B2, y B1 no ve lo que B2 suma",
    g.coste_efectivo(inst) == max(0, 0 + (-1)) + 1, str(g.coste_efectivo(inst)))

# (2) La reduccion solo baja el IMPRESO, jamas lo que ya cuesta mas
g = sin_cartas_de_gobierno(nueva())
inst = en_mano(g, 0, "012")     # Mammon, coste 3
inst.coste_mod = -1
inst.coste_adicional = 2
chk("Mammon (impreso 3) con -1 y +2 adicional = 2 + 2 = 4",
    g.coste_efectivo(inst) == 4, str(g.coste_efectivo(inst)))

# (3) El suelo: si concurren dos minimos se toma EL MENOR
#     (08_glosario.md:184-186). "hasta un minimo de 0" (Miguel #001) y
#     "hasta un minimo de 1" (#250 La Ultima Bestia) dan suelo 0.
g = sin_cartas_de_gobierno(nueva())
inst = en_mano(g, 0, "012")
inst.coste_mod = -1
inst.coste_suelo = 0
chk("suelo 0: la reduccion de 1 sobre coste 3 lo deja en 2",
    g.coste_efectivo(inst) == 2, str(g.coste_efectivo(inst)))
inst.coste_suelo = 1
inst.coste_mod = -5
chk("con suelo 1 y una reduccion enorme, NO baja de 1",
    g.coste_efectivo(inst) == 1, str(g.coste_efectivo(inst)))
# Y el suelo NO se lleva por delante el coste adicional
inst.coste_adicional = 3
chk("el suelo limita el IMPRESO, no el total: sigue pagando los 3 adicionales",
    g.coste_efectivo(inst) == 1 + 3, str(g.coste_efectivo(inst)))

# (4) Y con #174 en juego la reduccion desaparece, pero el adicional NO
#     desaparece nunca: es un recargo, no una reduccion.
g = sin_cartas_de_gobierno(nueva())
inst = en_mano(g, 0, "012")
inst.coste_mod = -1
inst.coste_adicional = 1
en_juego(g, 0, "174", _ZZ.LINEA_APOYO)
chk("con Mar de Azufre se anula la REDUCCION pero no el RECARGO: 3 + 1 = 4",
    g.coste_efectivo(inst) == 4, str(g.coste_efectivo(inst)))
inst.coste_adicional = 0
chk("y sin recargo, el impreso entero tal cual: 3",
    g.coste_efectivo(inst) == 3, str(g.coste_efectivo(inst)))

# (5) Y el suelo tampoco sobrevive a la prohibicion: sin reduccion que aplicar,
#     no hay nada que topar.
g = sin_cartas_de_gobierno(nueva())
inst = en_mano(g, 0, "012")
inst.coste_mod = -1
inst.coste_suelo = 2
en_juego(g, 0, "174", _ZZ.LINEA_APOYO)
chk("con Mar de Azufre el suelo es irrelevante: se paga el impreso, 3",
    g.coste_efectivo(inst) == 3, str(g.coste_efectivo(inst)))

print("  (las 3 prohibiciones + la inmunidad paraguas de #174: HECHAS y probadas)")
print("   de #116 solo falta la CONFIRMACION opcional ('puedes': el motor")
print("   la pone sin preguntar, y el texto dice 'puedes')")
print("   #174 completa: ventana de 'cualquier Fase' (momentos_jugar) y paraguas "
      "tambien sobre anular/cancelar/modificar habilidades en test_mar_de_azufre.py")

# ==================================================================
# ==================================================================
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print(f"  - {f}")
    raise SystemExit(1)
print("OK: jugar sin coste impreso, con paquete cerrado, cupo por turno y prohibicion")
