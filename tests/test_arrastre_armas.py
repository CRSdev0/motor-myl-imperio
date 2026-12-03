"""El arrastre de Armas: cuando un Aliado se va, su Arma va a SU MISMA zona.

El bug que este archivo caza
---------------------------
El motor arrastraba las Armas **solo** cuando el Aliado iba al Cementerio, y
las mandaba **al Cementerio del controlador del portador**. Las dos mitadas
estaban mal, y las dos fallaban en silencio:

* Si el Aliado se Destierra o se Baraja, el arrastre no pasaba. Las Armas se
  quedaban colgando de una carta fuera de juego: ni en la mano de nadie, ni en
  el Castillo, ni en ninguna zona. La invariante de 50 cartas se cumplia porque
  la carta seguia en *alguna* lista de Python, no porque estuviera bien.
* Si el Arma era del rival (la Ballesta jugada en mi Aliado) y mi Aliado se iba,
  el Arma iba al Cementerio **de mi**, no al de su dueno. Que es exactamente el
  caso que el Ejemplo Oficial del DAR pone como ejemplo.

La regla (Regla de Arrastre de Zona de Destino, 03_tipos_de_carta.md:12-15): "el
Arma es enviada a la misma Zona de destino que ese Aliado, pero correspondiente
al **dueno del Arma**".

Y una tercera cosa que este test fija por ausencia: **arrastrar no es destruir**.
Un Arma enviada al Destierro no dispara "cuando un Arma sea destruida" (#231).
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402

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


def nueva(seed: int = 17) -> Game:
    g = Game([construir_mazo(DB, seed=seed, nombre="A"),
              construir_mazo(DB, seed=seed + 1, nombre="B")],
             DB, seed=seed * 13, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def por_numero(n: str):
    return next(x for x in DB.all() if x.numero.lstrip("0") == n.lstrip("0"))


def escenario(dueno_arma: int, dueno_portador: int):
    """Un Aliado con un Arma anexada, y devuelve (game, portador, arma)."""
    g = nueva()
    p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
    for p in (p0, p1):
        p.castillo.clear()
        p.mano.clear()
        p.linea_defensa.clear()
    d_aliado = por_numero("133")
    portador = CardInst(uid=g.st.nuevo_uid(), def_id=d_aliado.id, owner=dueno_portador,
                        controller=dueno_portador, zona=Zone.LINEA_DEFENSA,
                        texto_flags=d_aliado.texto_flags)
    # En la linea de SU controlador. La primera version lo metia siempre en la
    # de P1, y como `mover` busca la carta por `controller`, la carta no se
    # quitaba de ningun sitio y aparecia DUPLICADA. El sintoma era "4 cartas
    # antes, 5 despues", que parece un bug del arrastre y era del escenario.
    g.st.jugadores[dueno_portador].linea_defensa.append(portador)
    d_arma = next(x for x in DB.by_type(CardType.ARMA))
    # El Arma va a la LINEA del controlador, que no es necesariamente su dueno:
    # un Arma se juega en un Aliado de CUALQUIER jugador, y ahi cambia de
    # controlador sin cambiar de dueno. Es el caso de la Ballesta del DAR.
    ctrl = dueno_portador
    arma = CardInst(uid=g.st.nuevo_uid(), def_id=d_arma.id, owner=dueno_arma,
                    controller=ctrl, zona=Zone.LINEA_DEFENSA,
                    texto_flags=d_arma.texto_flags)
    g.st.jugadores[ctrl].linea_defensa.append(arma)
    portador.armas.append(arma.uid)
    return g, portador, arma


# ==================================================================
hdr("A1  Aliado destruido -> el Arma va al CEMENTERIO de SU DUEÑO")
g, portador, arma = escenario(dueno_arma=0, dueno_portador=0)
g.st.mover(portador, Zone.CEMENTERIO, razon="prueba")
chk("el portador al Cementerio", portador.zona is Zone.CEMENTERIO, portador.zona.value)
chk("el Arma tambien al Cementerio", arma.zona is Zone.CEMENTERIO, arma.zona.value)
chk("y al Cementerio de SU dueño, que aqui es el mismo",
    arma in g.st.jugadores[0].cementerio, "no esta en el cementerio del dueño")
chk("el portador se queda sin Armas", not portador.armas, str(portador.armas))

# ==================================================================
hdr("A2  Aliado DESTRERRADO -> el Arma va al DESTIERRO, no al Cementerio")
# Este es el caso que el codigo viejo no cubria: al Destierro NO se arrastraba,
# y el Arma se quedaba colgando de una carta fuera de juego.
g, portador, arma = escenario(dueno_arma=0, dueno_portador=0)
g.st.mover(portador, Zone.DESTIERRO, index="fondo", razon="prueba")
chk("el portador al Destierro", portador.zona is Zone.DESTIERRO, portador.zona.value)
chk("el Arma al DESTIERRO y no al Cementerio",
    arma.zona is Zone.DESTIERRO, f"arma en {arma.zona.value}")
chk("y esta en el Destierro de su dueño",
    arma in g.st.jugadores[0].destierro, "no esta en el destierro del dueño")
chk("el Cementerio del dueño sigue vacio",
    not any(c.uid == arma.uid for c in g.st.jugadores[0].cementerio),
    "el Arma acabo en el Cementerio")

# ==================================================================
hdr("A3  Aliado BARAJADO -> el Arma va al CASTILLO de SU DUEÑO, y se baraja")
g, portador, arma = escenario(dueno_arma=0, dueno_portador=0)
g.st.mover(portador, Zone.CASTILLO, index="fondo", razon="prueba")
chk("el portador al Castillo", portador.zona is Zone.CASTILLO, portador.zona.value)
chk("el Arma al Castillo", arma.zona is Zone.CASTILLO, arma.zona.value)
chk("y en el Castillo de SU dueño", arma in g.st.jugadores[0].castillo,
    "no esta en el castillo del dueño")
chk("y se barajo el mazo entero (no quedo arriba del todo)",
    any(e.tipo == "barajar_castillo" for e in g.st.log.events[-6:]), "sin barajado")

# ==================================================================
hdr("A4  Aliado a la MANO -> el Arma a la MANO de SU DUEÑO")
g, portador, arma = escenario(dueno_arma=0, dueno_portador=0)
g.st.mover(portador, Zone.MANO, razon="prueba")
chk("el portador a la mano", portador.zona is Zone.MANO, portador.zona.value)
chk("el Arma tambien a la mano", arma.zona is Zone.MANO, arma.zona.value)
chk("y sigue siendo jugable: es una carta de mano normal",
    arma in g.st.jugadores[0].mano, "no esta en la mano de su dueño")

# ==================================================================
hdr("A5  el dueo del Arma manda, no el controlador del portador")
# El Ejemplo Oficial del DAR (Ballesta): un Arma del rival jugada en mi Aliado.
# Si mi Aliado se va, el Arma vuelve a la mano de SU DUEÑO, que no soy yo.
g, portador, arma = escenario(dueno_arma=0, dueno_portador=1)
# El Arma es de P0 pero la controla P1 (esta jugada en su Aliado): eso ya lo
# monto `escenario`, porque el Arma va a la linea de quien la controla.
chk("el Arma esta en la LINEA de quien la controla, no en la de su dueno",
    arma in g.st.jugadores[1].linea_defensa, "no esta en la linea del controlador")
g.st.mover(portador, Zone.MANO, razon="prueba")
chk("el Arma es de P0", arma.owner == 0, f"owner={arma.owner}")
# Y al llegar a la mano, que es zona FUERA del juego, la carta se queda SIN
# controlador: "en las zonas fuera del juego no hay controlador, solo dueno"
# (Glosario). Esta asercion decia `controller == 1` y codificaba el modelo
# anterior, en el que el campo se conservaba aunque ya no significara nada.
chk("y al salir de juego se queda SIN controlador", arma.controller is None,
    f"controller={arma.controller}")
chk("pero el dueno no cambia nunca", arma.owner == 0, f"owner={arma.owner}")
chk("al irse el Aliado, el Arma va a la mano de SU DUEÑO (P0)",
    arma in g.st.jugadores[0].mano, "no esta en la mano del dueño del Arma")
chk("y NO a la de quien la controlaba (P1)",
    arma not in g.st.jugadores[1].mano, "acabo en la mano del controlador")

# ==================================================================
hdr("A6  arrastrar NO es destruir")
# Dictamen: un Arma enviada al Destierro "no activa habilidades de 'cuando un Arma
# sea destruida'... porque fue desterrada". #231 es la unica Arma de la edicion
# con esa habilidad, y por eso el caso no es teorico.
texto = " ".join((por_numero("0231").habilidad or "").split())
chk("#231 Espada del Orden tiene 'Cuando sea Destruida' (el caso es real)",
    "Cuando sea Destruida" in texto, texto[:100])
g, portador, arma = escenario(dueno_arma=0, dueno_portador=0)
n_ev = len(g.st.log.events)
g.st.mover(portador, Zone.DESTIERRO, index="fondo", razon="prueba")
nuevos = [e.tipo for e in g.st.log.events[n_ev:]]
chk("el arrastre al Destierro NO emite 'carta_destruida'",
    "carta_destruida" not in nuevos, str(nuevos))
chk("ni ningun evento de destruccion",
    not any("destru" in t and "carta" in t for t in nuevos), str(nuevos))
# Y al Cementerio tampoco lo emite: se "envia", no se destruye.
g, portador, arma = escenario(dueno_arma=0, dueno_portador=0)
n_ev = len(g.st.log.events)
g.st.mover(portador, Zone.CEMENTERIO, razon="prueba")
nuevos = [e.tipo for e in g.st.log.events[n_ev:]]
chk("ni al Cementerio: el Arma se envia, no se destruye",
    "carta_destruida" not in nuevos, str(nuevos))

# ==================================================================
hdr("A7  dos Armas, y el portador se queda sin la lista de Armas")
g, portador, arma = escenario(dueno_arma=0, dueno_portador=0)
d_arma2 = DB.by_type(CardType.ARMA)[3]
arma2 = CardInst(uid=g.st.nuevo_uid(), def_id=d_arma2.id, owner=0, controller=0,
                 zona=Zone.LINEA_DEFENSA, texto_flags=d_arma2.texto_flags)
g.st.jugadores[0].linea_defensa.append(arma2)
portador.armas.append(arma2.uid)
g.st.mover(portador, Zone.CEMENTERIO, razon="prueba")
chk("las DOS Armas siguen al portador",
    arma.zona is Zone.CEMENTERIO and arma2.zona is Zone.CEMENTERIO,
    f"{arma.zona.value} / {arma2.zona.value}")
chk("y la lista queda vacia", not portador.armas, str(portador.armas))

# ==================================================================
hdr("A8  la invariante de 50 cartas: el arrastre no pierde nada")
# Este es el invariante que el bug de "no arrastrar al Destierro" rompia en
# silencio: la carta existia en Python, pero en ninguna zona del juego.
for zona_destino in (Zone.CEMENTERIO, Zone.DESTIERRO, Zone.CASTILLO, Zone.MANO):
    g, portador, arma = escenario(dueno_arma=0, dueno_portador=0)
    total_antes = sum(len(j.zona(z)) for j in g.st.jugadores for z in Zone)
    g.st.mover(portador, zona_destino, index=("fondo" if zona_destino is Zone.CASTILLO else None),
               razon="prueba")
    total_despues = sum(len(j.zona(z)) for j in g.st.jugadores for z in Zone)
    chk(f"hacia {zona_destino.value}: siguen siendo las mismas cartas",
        total_antes == total_despues, f"{total_antes} -> {total_despues}")
    chk(f"  y el Arma esta en alguna zona", arma.zona is not None, str(arma.zona))

# ==================================================================
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print(f"  - {f}")
    raise SystemExit(1)
print("OK: el Arma sigue al Aliado a la misma zona, y al dueño que le toca")
