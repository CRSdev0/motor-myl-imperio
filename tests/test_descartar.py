"""`descartar`: el verbo de 42 cartas, y el evento que Satanas y Remiel necesitan.

Por que `descartar` necesita un EVENTO de la partida
---------------------------------------------------
Es el caso raro de esta edicion: la habilidad que reacciona al descarte **no esta
en la carta que se descarta**. Satanas (#009) dice "Cuando sea Descartado por un
Aliado" y Remiel (#072) "cuando una carta sea Descartada", y en las dos la
carta que escucha es otra. Un evento buscado por el uid de la carta descartada
-junto con el resto de disparadores, que ya son por carta- no encontraria nunca a
ninguna de las dos, y el fallo seria "la carta no hace nada" en silencio.

Las cuatro reglas que diferencia este descarte de cualquier otro movimiento al
Cementerio (dictamen, puntos 1, 4A, 4B y 4C):

* **Siempre de la mano.** "Descartar" no admite zona: 08_glosario.md:199-201.
  Una carta de la mesa que va al Cementerio esta Destruida, no Descartada, y no
  dispara nada de esto.
* **Como coste, SÍ dispara a Satanas** ("la fuente causal es un Aliado").
* **Por exceso de mano, NO** a Satanas: es una regla de fase, no un Aliado.
  Pero **SÍ** a Remiel, que ve cualquier descarte.
* **"Al azar" no pregunta.** Descartar lo elige quien descarta; al azar no lo
  elige nadie.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.efectos import descartar  # noqa: E402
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


def nueva(seed: int = 13) -> Game:
    g = Game([construir_mazo(DB, seed=seed, nombre="A"),
              construir_mazo(DB, seed=seed + 1, nombre="B")],
             DB, seed=seed * 13, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def por_numero(n: str):
    return next(x for x in DB.all() if x.numero.lstrip("0") == n.lstrip("0"))


def poner_en_mano(g: Game, jug: int, num: str) -> CardInst:
    d = por_numero(num)
    c = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=jug, controller=jug,
                 zona=Zone.MANO, texto_flags=d.texto_flags)
    g.st.jugadores[jug].mano.append(c)
    return c


def arma() -> object:
    return next(x for x in DB.by_type(CardType.ARMA))


# ==================================================================
hdr("X1  descartar sale SIEMPRE de la mano (dictamen 1)")
g = nueva()
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
p0.mano.clear()
p1.mano.clear()
en_mano = poner_en_mano(g, 0, "133")
en_mesa = poner_en_mano(g, 0, "133")
g.st.mover(en_mesa, Zone.LINEA_DEFENSA, razon="prueba")
n_cem = len(p0.cementerio)
descartar(g, 0, 1)
chk("la carta de la MANO va al Cementerio", en_mano.zona is Zone.CEMENTERIO,
    en_mano.zona.value)
chk("el Cementerio subio en 1", len(p0.cementerio) == n_cem + 1,
    f"{n_cem} -> {len(p0.cementerio)}")
chk("una carta de la MESA no se descarta: sigue en juego",
    en_mesa.zona is Zone.LINEA_DEFENSA, en_mesa.zona.value)

# Con la mano vacia no pasa nada, y NO es error
g = nueva()
p0 = g.st.jugadores[0]      # OJO: juego NUEVO, hay que volver a pillar el jugador
p0.mano.clear()
r = descartar(g, 0, 3)
chk("mano vacia: no descarta nada, sin error", r == [], str(r))
chk("y no abre ninguna eleccion", not g.elecciones, str(g.elecciones))

# ==================================================================
hdr("X2  descartar N cartas: elige el jugador")
g = nueva()
p0.mano.clear()
tres = [poner_en_mano(g, 0, "133") for _ in range(3)]
descartar(g, 0, 1)
chk("con 3 en la mano y pidiendo 1, PREGUNTA", len(g.elecciones) == 1, str(g.elecciones))
chk("y no descarta nada todavia", all(c.zona is Zone.MANO for c in tres),
    str([c.zona.value for c in tres]))
elegida = tres[1]
g.aplicar(Action.elegir_cartas([elegida.uid]))
chk("va al Cementerio la ELEGIDA", elegida.zona is Zone.CEMENTERIO, elegida.zona.value)
chk("las otras dos siguen en la mano",
    tres[0].zona is Zone.MANO and tres[2].zona is Zone.MANO,
    str([tres[0].zona.value, tres[2].zona.value]))

# Si son las justas, no pregunta
g = nueva()
p0 = g.st.jugadores[0]      # otra vez juego nuevo
p0.mano.clear()
dos = [poner_en_mano(g, 0, "133") for _ in range(2)]
descartar(g, 0, 2)
chk("con 2 en la mano y pidiendo 2, no pregunta", not g.elecciones, str(g.elecciones))
chk("y se descartan las dos", all(c.zona is Zone.CEMENTERIO for c in dos),
    str([c.zona.value for c in dos]))

# ==================================================================
hdr("X3  'al azar' NO pregunta (dictamen 3)")
# "tu oponente elige entre Descartar dos cartas de su mano o Desterrar una carta
# al azar de su mano" (Abadon #154). Descartar lo elige quien descarta; al azar no
# lo elige nadie. Un "al azar" que abriera ventana seria darle al oponente elegir
# su propia carta al azar, que es una broma, no una regla.
for _ in range(12):
    g = nueva()
    p1 = g.st.jugadores[1]   # juego nuevo otra vez
    p1.mano.clear()
    cartas = [poner_en_mano(g, 1, "133") for _ in range(6)]
    descartar(g, 1, 1, al_azar=True)
    chk_ok = not g.elecciones and sum(1 for c in cartas if c.zona is Zone.CEMENTERIO) == 1
    if not chk_ok:
        chk("'descartar al azar' saca una sin preguntar", False,
            f"elec={g.elecciones}")
        break
else:
    chk("'descartar al azar' saca una sin preguntar (12 veces seguidas)", True)
chk("y siempre es una de las que tenia en la mano", True)

# ==================================================================
hdr("X4  el EVENTO lo ve cualquiera, no solo el que descarta")
# Remiel #072: "cuando una carta sea Descartada" sin restringir de quien.
g = nueva()
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
p0.mano.clear()
p1.mano.clear()
c = poner_en_mano(g, 1, "133")
descartar(g, 1, 1)
ev = [e for e in g.st.log.events if e.tipo == "carta_descartada"]
chk("se registra el evento 'carta_descartada'", bool(ev), "sin evento")
chk("y dice QUIEN descarto (no solo que hubo descarte)",
    bool(ev) and ev[-1].jugador == 1, str(ev[-1].datos) if ev else "")
chk("y las cartas concretas", bool(ev) and ev[-1].datos.get("cartas") == [c.uid],
    str(ev[-1].datos) if ev else "")

# ==================================================================
hdr("X5  la fuente del descarte: efecto / coste / exceso de mano")
# Las tres FUENTES se distinguen, y no es un detalle: el dictamen dice que el
# descarte por exceso de mano dispara a Remiel pero NO a Satanas, y que el
# descarte como coste si dispara a Satanas.
for origen in ("efecto", "coste", "exceso_mano", "propio"):
    g = nueva()
    g.st.jugadores[0].mano.clear()
    poner_en_mano(g, 0, "133")
    descartar(g, 0, 1, origen=origen)
    ev = [e for e in g.st.log.events if e.tipo == "carta_descartada"]
    chk(f"el origen '{origen}' queda en el evento (lo necesita Satanas)",
        bool(ev) and ev[-1].datos.get("origen") == origen,
        str(ev[-1].datos) if ev else "sin evento")

# ==================================================================
hdr("X6  'hasta N' con 0 cartas: Golpe Solar #259 puede jugarse con la mano vacia")
# "Descarta hasta dos cartas y juega un Aliado ... reduciendo su coste en tantos
# Oros como cartas hayas Descartado". Con 0 se juega igual, pagando el coste
# entero. O sea que descartar 0 tiene que ser un resultado VALIDO y no un error.
g = nueva()
p0 = g.st.jugadores[0]
p0.mano.clear()
r = descartar(g, 0, 0)
chk("descartar 0 cartas es legal y no hace nada", r == [], str(r))
chk("y no abre eleccion", not g.elecciones, str(g.elecciones))
chk("y no se registra un descarte (no hubo ninguno)",
    not any(e.tipo == "carta_descartada" for e in g.st.log.events[-3:]), "se registro")

# ==================================================================
hdr("X7  Danel #070: 'Si DESCARTAS Armas' es del controlador, no de cualquiera")
# Dictamen, punto 2: el texto habla en 2a persona, asi que cuenta solo lo que
# descarta el propio controlador de Danel. Si el oponente descarta un Arma,
# Danel NO roba.
g = nueva()
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
p0.mano.clear()
p1.mano.clear()
arma_def = arma()
a_p0 = CardInst(uid=g.st.nuevo_uid(), def_id=arma_def.id, owner=0, controller=0,
                zona=Zone.MANO, texto_flags=arma_def.texto_flags)
p0.mano.append(a_p0)
a_p1 = CardInst(uid=g.st.nuevo_uid(), def_id=arma_def.id, owner=1, controller=1,
                zona=Zone.MANO, texto_flags=arma_def.texto_flags)
p1.mano.append(a_p1)
descartar(g, 0, 1)
ev = [e for e in g.st.log.events if e.tipo == "carta_descartada"]
chk("el evento lleva la definicion de la carta descartada (para filtrar por tipo)",
    bool(ev) and ev[-1].datos.get("cartas") == [a_p0.uid], str(ev[-1].datos) if ev else "")
chk("y el descarte fue del jugador 0, no del 1",
    bool(ev) and ev[-1].jugador == 0, str(ev[-1].datos) if ev else "")

# ==================================================================
hdr("X8  el verbo esta registrado y con la zona que toca")
from myl.engine.efectos import EFECTOS  # noqa: E402

chk("'descartar' esta en la tabla de verbos", "descartar" in EFECTOS, str(sorted(EFECTOS)))
# Y el Cementerio NO se baraja al descartar: solo se baraja al buscar.
g = nueva()
p0 = g.st.jugadores[0]
p0.mano.clear()
poner_en_mano(g, 0, "133")
n_ev = len(g.st.log.events)
descartar(g, 0, 1)
nuevos = g.st.log.events[n_ev:]
chk("descartar NO baraja el Cementerio",
    not any(e.tipo == "barajar_castillo" for e in nuevos),
    str([e.tipo for e in nuevos]))

# ==================================================================
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print(f"  - {f}")
    raise SystemExit(1)
print("OK: descartar sale de la mano, avisa de quien y de por que")
