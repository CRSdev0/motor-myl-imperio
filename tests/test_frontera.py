"""Tests de frontera y de reglas que la suite anterior no cubria.

Cada bloque de este archivo existe porque una MUTACION sobrevivio a las suites
previas (ver tests/test_mutacion.py). Un test que no falla cuando el codigo
esta roto no sirve: estos son los que cierran esos huecos.

  B1  el limite de mano es EXACTAMENTE 8 (una mano de 9 debe bajar a 8)
  B2  el primer turno del juego NO roba (conteo exacto de cartas)
  B3  el mulligan de pago roba n-1; el gratis roba n
  B4  barajar_cementerio conserva las cartas (al mazo y a la mano)
  B5  el deckbuilder NUNCA produce 3 copias de una Unica
  B6  la prioridad vuelve al dueno del turno al terminar la Batalla
  B7  dano mayor que el Castillo disponible
  B8  Robo con el Castillo vacio
  B9  la Zona de Oro Pagado se agrupa a la Reserva
  B10 el turno de un Aliado que es movido entre zonas
"""

from __future__ import annotations

import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import CardDb, CardType, Game, Zone
from myl.engine.timing import TP

DB = CardDb.load()
F: list[str] = []
P = 0


def chk(nombre: str, cond: bool, det: str = "") -> None:
    global P
    P += 1
    if not cond:
        F.append(nombre)
        print(f"  [FALLA] {nombre}  {det}")


def hdr(t: str) -> None:
    print(f"\n{t}")


def nueva(seed: int = 4242) -> Game:
    d1 = construir_mazo(DB, seed=seed, nombre="A")
    d2 = construir_mazo(DB, seed=seed + 1, nombre="B", raza="sombra", racial=True)
    g = Game([d1, d2], DB, seed=seed)
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def agrandar_mano(g: Game, jugador: int, hasta: int) -> None:
    """Sube cartas del Castillo a la mano USANDO mover(), nunca pop().

    OJO: p.mano.pop() saca la carta de la lista sin cambiar su zona y la
    pierde. Eso ya causo un bug real en el motor; el mismo error aqui
    falsearia el test.
    """
    p = g.st.jugadores[jugador]
    while len(p.mano) < hasta and p.castillo:
        g.st.mover(p.castillo[0], Zone.MANO, razon="test_mano")


def vaciar_castillo(g: Game, jugador: int, dejar: int) -> None:
    """Deja el Castillo con exactamente ``dejar`` cartas, moviendo el resto
    al Cementerio con mover()."""
    p = g.st.jugadores[jugador]
    while len(p.castillo) > dejar:
        g.st.mover(p.castillo[0], Zone.CEMENTERIO, razon="test_vaciar")


# ==================================================================
hdr("B1 - El limite de mano es EXACTAMENTE 8 (no 9, no 10)")
g = nueva()
dueno = g.st.turno_de
p = g.st.jugadores[dueno]
agrandar_mano(g, dueno, 9)
chk("preparado: mano de 9", len(p.mano) == 9, f"hay {len(p.mano)}")
chk("exceso_mano == 1", g.st.exceso_mano(dueno) == 1, str(g.st.exceso_mano(dueno)))
g.st.tp = TP.DESCARTE_POR_LIMITE
acciones = g.acciones_legales(dueno)
chk("hay acciones de descarte", len(acciones) > 0, str(len(acciones)))
chk("cada accion descarta exactamente el exceso (1)", all(len(a.uids) == 1 for a in acciones), str([a.uids for a in acciones][:3]))
g.aplicar(acciones[0])
chk("la mano quedo en 8, no en 9", len(p.mano) == 8, f"quedo en {len(p.mano)}")
chk("exceso_mano ahora es 0", g.st.exceso_mano(dueno) == 0)

hdr("B1b - mano de 12 debe bajar a 8 (descartar varias a la vez)")
g = nueva()
dueno = g.st.turno_de
p = g.st.jugadores[dueno]
agrandar_mano(g, dueno, 12)
g.st.tp = TP.DESCARTE_POR_LIMITE
acciones = g.acciones_legales(dueno)
chk("cada accion descarta 4", all(len(a.uids) == 4 for a in acciones), str([len(a.uids) for a in acciones][:3]))
g.aplicar(acciones[0])
chk("la mano quedo en 8", len(p.mano) == 8, f"quedo en {len(p.mano)}")

# ==================================================================
hdr("B2 - El primer turno NO roba (conteo exacto, DAR 4.3)")


def jugar_turno(g: Game, jugadas_max: int = 400) -> int:
    """Juega hasta que termine el turno actual. Devuelve el numero de turno."""
    st = g.st
    objetivo = st.turno + 1
    for _ in range(jugadas_max):
        g.auto_avanzar()
        if st.turno >= objetivo or st.ganador is not None:
            return st.turno
        acc = g.acciones_legales()
        if acc:
            g.aplicar(acc[0])
    return st.turno


for seed in (11, 22, 33):
    g = nueva(seed)
    st = g.st
    dueno = st.turno_de
    n0 = len(st.jugadores[dueno].castillo)
    m0 = len(st.jugadores[dueno].mano)
    n_eventos = len(g.log.events)
    chk(f"seed {seed}: empieza en turno 1", st.turno == 1, str(st.turno))
    jugar_turno(g)
    n1 = len(st.jugadores[dueno].castillo)
    m1 = len(st.jugadores[dueno].mano)
    # Solo cuenta el robo OBLIGATORIO del paso de robo (tp ROBAR_Y_LIMITE).
    # Un efecto de carta (p. ej. el ETB de El Arca #022) SI puede hacer robar
    # en el turno 1: lo que el DAR 4.3 prohibe es el robo del paso de turno.
    robos_en_turno = [
        e for e in g.log.events[n_eventos:]
        if e.tipo == "robar" and e.datos.get("turno") == 1
        and e.datos.get("tp") == "ROBAR_Y_LIMITE"
    ]
    chk(
        f"seed {seed}: turno 1 NO hace el robo obligatorio (mano {m0} -> {m1})",
        not robos_en_turno,
        f"hubo {len(robos_en_turno)} robos obligatorios; Castillo {n0} -> {n1}",
    )
    # el turno 2 es del RIVAL: hay que medir el Castillo del nuevo dueno
    dueno2 = st.turno_de
    chk(f"seed {seed}: el turno 2 pertenece al rival", dueno2 != dueno, f"{dueno2} vs {dueno}")
    n2a = len(st.jugadores[dueno2].castillo)
    jugar_turno(g)
    n2b = len(st.jugadores[dueno2].castillo)
    chk(
        f"seed {seed}: turno 2 SI robo (Castillo {n2a} -> {n2b})",
        n2b < n2a,
        f"Castillo {n2a} -> {n2b}",
    )

# ==================================================================
hdr("B3 - Mulligan de pago roba n-1; el gratis roba n (DAR 4.3)")


def en_setup(seed: int = 77) -> Game:
    """Juego con el setup hecho pero SIN cerrar el mulligan de nadie."""
    d1 = construir_mazo(DB, seed=seed, nombre="A")
    d2 = construir_mazo(DB, seed=seed + 1, nombre="B", raza="sombra", racial=True)
    return Game([d1, d2], DB, seed=seed)


def fijar_oro_en_mano(g, p, n):
    """Deja EXACTAMENTE n Oros en la mano, de forma determinista.

    Los tests de mulligan dependen de cuantas cartas de Oro trae la mano
    inicial, y eso depende de la COMPOSICION DEL MAZO. Cuando la composicion
    cambia (p. ej. al excluir las 15 cartas con "Reduce su coste"), un test que
    supuestamente "asuma 2 Oros" pasa a depender del azar: sigue teniendo
    sentido logico pero se rompe sin avisar. Un test que no fija sus
    precondiciones no es un test, es una moneda.
    """
    for c in [c for c in p.mano if g.db.get(c.def_id).tipo is CardType.ORO]:
        g.st.mover(c, Zone.CEMENTERIO, razon="test_fijar_oro")
    pool = [c for c in p.castillo if g.db.get(c.def_id).tipo is CardType.ORO]
    assert len(pool) >= n, f"el Castillo solo tiene {len(pool)} Oros; se piden {n}"
    for c in pool[:n]:
        g.st.mover(c, Zone.MANO, razon="test_fijar_oro")
    got = sum(1 for c in p.mano if g.db.get(c.def_id).tipo is CardType.ORO)
    assert got == n, f"no se pudo fijar el Oro: hay {got}, se pidieron {n}"


# B3a: mulligan de pago -> n-1  (con 2 Oros: el gratis NO aplica)
g = en_setup()
p = g.st.jugadores[0]
fijar_oro_en_mano(g, p, 2)
n_antes = len(p.mano)
g._mul_cambiar(0, gratis=False)
chk("el mulligan de pago roba n-1", len(p.mano) == n_antes - 1, f"mano={len(p.mano)} (antes {n_antes})")
chk("el total de cartas se conserva (50)", sum(len(p.zona(z)) for z in Zone) == 50, str(sum(len(p.zona(z)) for z in Zone)))

# B3b: mulligan gratis -> n  (se dispara solo si la mano tiene <= 1 Oro)
g = en_setup()
p = g.st.jugadores[0]
fijar_oro_en_mano(g, p, 1)
n_antes = len(p.mano)
n_oro = sum(1 for c in p.mano if g.db.get(c.def_id).tipo is CardType.ORO)
g._mul_cambiar(0, gratis=False)
chk(f"con {n_oro} Oro(s) se activa el gratis automaticamente", p.mulligan_gratis_usado, f"Oros={n_oro}")
chk("el gratis roba la MISMA cantidad (n)", len(p.mano) == n_antes, f"mano={len(p.mano)} (antes {n_antes})")
chk("total conservado tras el gratis", sum(len(p.zona(z)) for z in Zone) == 50)

# B3c: con 2 Oros NO se activa el gratis
g = en_setup()
p = g.st.jugadores[0]
fijar_oro_en_mano(g, p, 2)
n_oro = sum(1 for c in p.mano if g.db.get(c.def_id).tipo is CardType.ORO)
n_antes = len(p.mano)
g._mul_cambiar(0, gratis=False)
chk(f"con {n_oro} Oros NO se activa el gratis", not p.mulligan_gratis_usado, str(p.mulligan_gratis_usado))
chk("entonces roba n-1", len(p.mano) == n_antes - 1, f"mano={len(p.mano)} (antes {n_antes})")

# B3d: el mulligan debe REBARAJAR. Sin shuffle, las cartas devueltas al
# Castillo se insertan por el FRENTE (appendleft), asi que las 8 volverian a
# quedar arriba y el mulligan devolveria 7 de las mismas 8: solapamiento = 7.
# Con shuffle sobre 41 cartas, el solapamiento esperado es ~7*8/41 = 1.4.
# Asi que: solapamiento medio <= 3 delata shuffle; ~7 delata que no la hay.
solapes: list[int] = []
PRUEBAS = 40
for s in range(PRUEBAS):
    g = en_setup(1000 + s)
    p = g.st.jugadores[0]
    antes = {c.uid for c in p.mano}
    g._mul_cambiar(0, gratis=False)
    solapes.append(len(antes & {c.uid for c in p.mano}))
medio = sum(solapes) / len(solapes)
chk(
    f"el mulligan REBARAJA: solapamiento medio {medio:.2f} <= 3 (sin shuffle seria ~7)",
    medio <= 3.0,
    f"solapes={solapes}  -> el Castillo probably no se rebaraja",
)
# y el log debe registrar el rebarajado
g = en_setup(7)
g._mul_cambiar(0, gratis=False)
chk("el mulligan registra el rebarajado del Castillo", any(e.tipo == "barajar_castillo" for e in g.log.events), str([e.tipo for e in g.log.events[:6]]))

# ==================================================================
hdr("B4 - barajar_cementerio conserva las cartas (al mazo y a la mano)")
for al_mazo in (True, False):
    g = nueva()
    p = g.st.jugadores[0]
    #.metemos 5 cartas al Cementerio de verdad
    for _ in range(5):
        c = p.castillo[0]
        g.st.mover(c, Zone.CEMENTERIO, razon="test")
    chk(f"al_mazo={al_mazo}: hay 5 en Cementerio", len(p.cementerio) == 5, str(len(p.cementerio)))
    total_antes = sum(len(p.zona(z)) for z in Zone)
    movidas = g.st.barajar_cementerio(0, g.rng, n=5, al_mazo=al_mazo)
    chk(f"al_mazo={al_mazo}: devolvio 5 cartas", len(movidas) == 5, str(len(movidas)))
    total_despues = sum(len(p.zona(z)) for z in Zone)
    chk(
        f"al_mazo={al_mazo}: NO se perdio ninguna carta ({total_antes} -> {total_despues})",
        total_antes == total_despues,
        f"{total_antes} -> {total_despues}",
    )
    destino = Zone.CASTILLO if al_mazo else Zone.MANO
    for c in movidas:
        chk(
            f"al_mazo={al_mazo}: uid {c.uid} quedo en {destino.value}",
            c.zona is destino and c in p.zona(destino),
            f"zona={c.zona.value}",
        )

hdr("B4b - barajar TODO el Cementerio, no solo N")
g = nueva()
p = g.st.jugadores[0]
for _ in range(12):
    c = p.castillo[0]
    g.st.mover(c, Zone.CEMENTERIO, razon="test")
total_antes = sum(len(p.zona(z)) for z in Zone)
movidas = g.st.barajar_cementerio(0, g.rng, al_mazo=True)
chk("barajar sin N mueve todo el Cementerio", len(movidas) == 12, str(len(movidas)))
chk("Cementerio vacio", len(p.cementerio) == 0, str(len(p.cementerio)))
chk("total conservado", sum(len(p.zona(z)) for z in Zone) == total_antes)

# ==================================================================
hdr("B5 - El deckbuilder nunca produce 3 copias de una Unica")
unicas = {d.nombre for d in DB.all() if d.es_unica}
from collections import Counter

malos = 0
for s in range(60):
    dk = construir_mazo(DB, seed=s, nombre=f"t{s}")
    c = Counter(DB.get(i).nombre for i in dk.main)
    for nombre, k in c.items():
        if nombre in unicas and k > 1:
            malos += 1
        if k > 3:
            malos += 1
    if dk.validar(racial=False):
        malos += 1
chk("60 mazos heuristicos: ninguno con Unicas repetidas ni >3 copias", malos == 0, f"{malos} violaciones")
for raza in ("caballero", "sombra", "heroe", "guerrero", "sacerdote", "eterno", "bestia", "dragon", "faerie"):
    dk = construir_mazo(DB, seed=99, raza=raza, racial=True, nombre=f"r-{raza}")
    chk(f"racial {raza}: Deck.validar() sin errores", dk.validar(racial=True) == [], str(dk.validar(racial=True)[:2]))

# ==================================================================
hdr("B6 - Al terminar la Batalla, la prioridad vuelve al dueno del turno")
g = nueva()
st = g.st
atacante = st.turno_de
defensor = g.rival(atacante)
# metemos un Aliado atacable al atacante y uno bloqueable al defensor
for jug, zona_dest in ((atacante, Zone.LINEA_DEFENSA), (defensor, Zone.LINEA_DEFENSA)):
    pj = st.jugadores[jug]
    for c in list(pj.castillo):
        if DB.get(c.def_id).tipo is CardType.ALIADO:
            st.mover(c, zona_dest, razon="test")
            c.turno_entrada_juego = 0
            break
st.tp = TP.DECLARAR_ATAQUE
g.aplicar(g.acciones_legales(atacante)[0])          # declara un ataque
st.tp = TP.DECLARAR_BLOQUEO
bloqueos = [a for a in g.acciones_legales(defensor) if a.pares]
g.aplicar(bloqueos[0] if bloqueos else g.acciones_legales(defensor)[0])
chk("tp llega a INICIO_GUERRA_TALISMANES", st.tp is TP.INICIO_GUERRA_TALISMANES, st.tp.name)
st.activo, st.inactivo = atacante, defensor
st.pases_consecutivos = 0
# dos cesiones -> la guerra cierra
g._resolver_no_decision(TP.INICIO_GUERRA_TALISMANES)
g.aplicar(g.acciones_legales()[0])
g.aplicar(g.acciones_legales()[0])
chk("la guerra de Talismanes cerro", st.guerra_terminada, f"pases={st.pases_consecutivos}")
chk("activo == turno_de tras la Batalla", st.activo == st.turno_de, f"activo={st.activo} turno_de={st.turno_de}")
chk("turno_de nunca cambio durante la Batalla", st.turno_de == atacante, f"{st.turno_de} vs {atacante}")
g._resolver_no_decision(TP.INICIO_ASIGNACION_DANO)
chk("activo sigue siendo turno_de en Asignacion de Dano", st.activo == st.turno_de)

# ==================================================================
hdr("B7 - Dano mayor que las cartas disponibles en el Castillo")
g = nueva()
p = g.st.jugadores[0]
vaciar_castillo(g, 0, dejar=3)   # 3 cartas, pedimos 10 de dano
n_cas = len(p.castillo)
chk("preparado: Castillo de 3", n_cas == 3, str(n_cas))
aplicado = g.st.danar_castillo(0, 10)
chk("el dano se limita a las cartas disponibles", aplicado == n_cas, f"aplicado={aplicado} castillo={n_cas}")
chk("el Castillo quedo vacio", len(p.castillo) == 0, str(len(p.castillo)))
chk("el jugador que se queda sin Castillo PIERDE", g.st.ganador == 1, str(g.st.ganador))
chk("el ganador no es el que perdio", g.st.jugadores[0].ha_perdido and not g.st.jugadores[1].ha_perdido)

# ==================================================================
hdr("B8 - Robar con el Castillo vacio")
g = nueva()
p = g.st.jugadores[0]
p.castillo.clear()
robadas = g.st.robar(0, 3, g.rng)
chk("robar de un Castillo vacio devuelve 0 cartas", len(robadas) == 0, str(len(robadas)))
chk("y el jugador pierde la partida", g.st.ganador == 1, str(g.st.ganador))
chk("registrar_perdida es idempotente", (g.st.registrar_perdida(0, "otra"), g.st.ganador == 1)[1])

# ==================================================================
hdr("B9 - La Zona de Oro Pagado se agrupa a la Reserva (DAR 5.A)")
g = nueva()
p = g.st.jugadores[0]
oro = p.reserva_oro[0]
g.st.mover(oro, Zone.ORO_PAGADO, razon="pago")
chk("el Oro esta en Oro Pagado", len(p.oro_pagado) == 1, str(len(p.oro_pagado)))
p.oro_puesto_este_turno = True
g.st.agrupar(0)
chk("tras Agrupacion vuelve a la Reserva", len(p.reserva_oro) == 1 and len(p.oro_pagado) == 0, f"reserva={len(p.reserva_oro)} pagado={len(p.oro_pagado)}")
chk("Agrupacion resetea oro_puesto_este_turno", p.oro_puesto_este_turno is False)

hdr("B10 - turno_entrada_juego se actualiza al mover a una zona de juego")
g = nueva()
st = g.st
p = st.jugadores[0]
turno_antes = st.turno
c = p.castillo[0]
chk("una carta del Castillo tiene turno_entrada_juego == 0", c.turno_entrada_juego == 0, str(c.turno_entrada_juego))
st.mover(c, Zone.LINEA_DEFENSA, razon="test")
chk("al entrar a Linea de Defensa se marca el turno actual", c.turno_entrada_juego == st.turno, f"{c.turno_entrada_juego} vs {st.turno}")
chk("por eso NO puede atacar en el mismo turno", c not in p.puede_atacar(st.turno))
st.mover(c, Zone.CEMENTERIO, razon="test")
st.mover(c, Zone.LINEA_DEFENSA, razon="test")
chk("al reentrar se vuelve a marcar", c.turno_entrada_juego == st.turno)

# ==================================================================
print("\n" + "=" * 60)
print(f"{P} aserciones, {len(F)} fallos")
if F:
    for f in F:
        print("  - " + f)
print("=" * 60)
sys.exit(1 if F else 0)
