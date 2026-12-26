"""Recorrido COMPLETO de la maquina de fases, incluida la Batalla Mitologica.

La cobertura mostraba que las transiciones de Batalla (INICIO_BATALLA ->
ATAQUE -> BLOQUEO -> GUERRA -> ASIGNACION_DE_DANO -> REACT_DANO) nunca se
ejecutaban en una partida real, porque sin poder jugar cartas no hay Aliados
en la Linea de Defense y nunca se declara un ataque. Por eso el combate entero
estaba sin ejercitar.

Aqui se SIEMBRA un Aliado atacable en la Linea de Defensa (y uno bloqueable en
la del defensor) y se corre el turno con auto_avanzar, verificando que:

  1. se recorre la secuencia completa de puntos de temporizacion
  2. la Guerra de Talismanes la empieza el DEFENSOR
  3. al terminar, la prioridad vuelve al dueno del turno
  4. se llega a Asignacion de Dano y a Fase Final
  5. el turno avanza correctamente al siguiente jugador
  6. Game.jugar() corre una partida entera sincrronicamente
"""

from __future__ import annotations

import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot import bot_primera
from myl.bot.deckbuilder import construir_mazo
from myl.engine import ActionType as A, CardDb, CardType, Game, Zone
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


def nueva(seed: int = 606) -> Game:
    d1 = construir_mazo(DB, seed=seed, nombre="A")
    d2 = construir_mazo(DB, seed=seed + 1, nombre="B", raza="sombra", racial=True)
    g = Game([d1, d2], DB, seed=seed, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def sembrar_aliado(g: Game, jugador: int, n: int = 1) -> list[int]:
    """Mete n Aliados en la Linea de Defense, atacables desde este momento."""
    st = g.st
    p = st.jugadores[jugador]
    uids: list[int] = []
    for _ in range(n):
        for c in list(p.castillo):
            if DB.get(c.def_id).tipo is CardType.ALIADO:
                st.mover(c, Zone.LINEA_DEFENSA, razon="sembrar")
                c.turno_entrada_juego = st.turno - 1  # ya estaba la Agrupacion pasada
                uids.append(c.uid)
                break
    return uids


def aplicar_tipo(g: Game, tipo: A, **campos):
    """Ejercita la decisión por semántica; el orden de la oferta no es contrato."""
    actor = g.quien_decide()
    opciones = g.acciones_legales(actor)
    accion = next((a for a in opciones if a.tipo is tipo
                   and all(getattr(a, k) == v for k, v in campos.items())), None)
    if accion is None:
        raise AssertionError(f"{tipo.value} ausente en {g.st.tp.name} para P{actor}; "
                             f"ofertas={opciones}")
    g.aplicar(accion)
    return accion


# ------------------------------------------------------------------
hdr("Recorrido completo: Vigilia -> Batalla -> Dano -> Fase Final")
g = nueva()
st = g.st
atacante = st.turno_de
defensor = g.rival(atacante)
sembrar_aliado(g, atacante, 2)
sembrar_aliado(g, defensor, 1)

visitados: list[str] = []
orig = g._resolver_no_decision


def instrumentado(tp, _o=orig, _v=visitados):
    _v.append(tp.name)
    return _o(tp)


g._resolver_no_decision = instrumentado  # type: ignore[method-assign]

# PONER_ORO -> VIGILIA_LIBRE -> salir de Vigilia -> INICIO_BATALLA
st.tp = TP.VIGILIA_LIBRE
aplicar_tipo(g, A.CERRAR_VIGILIA)  # Inicia combate si hay atacantes, no lo salta.
chk("salir de la Vigilia lleva a INICIO_BATALLA", st.tp is TP.INICIO_BATALLA, st.tp.name)

# ahora dejamos que auto_avanzar recorra ATAQUE
g.auto_avanzar()
# OJO: auto_avanzar avanza por TODOS los puntos automaticos hasta el
# siguiente punto de DECISION, asi que de INICIO_BATALLA cae directo en
# DECLARAR_ATAQUE. Los pasos intermedios se verifican por el log de la
# instrumentacion, no por el tp resultante.
chk("INICIO_BATALLA avanza hasta DECLARAR_ATAQUE", st.tp is TP.DECLARAR_ATAQUE, st.tp.name)
chk("...pasando por INICIO_BATALLA e INICIO_ATAQUE", {"INICIO_BATALLA", "INICIO_ATAQUE"} <= set(visitados), str(sorted(set(visitados))))

# declarar ataque: tomamos la PRIMERA accion (un solo Aliado)
acc = [a for a in g.acciones_legales(atacante) if a.tipo is A.DECLARAR_ATAQUE]
chk("hay acciones de declarar ataque", bool(acc), str(len(acc)))
chk("las acciones de ataque son no vacias", all(a.uids for a in acc), str([a.uids for a in acc][:3]))
elegida = next((a for a in acc if len(a.uids) == 1), None)
if elegida is None:
    raise AssertionError(f"El recorrido no ofrece un ataque individual: {acc}")
n_atacantes = elegida.uids
g.aplicar(elegida)
chk("tras declarar, tp = INICIO_BLOQUEO", st.tp is TP.INICIO_BLOQUEO, st.tp.name)
chk("los atacantes quedaron en Linea de Ataque", all(
    st.jugadores[atacante].find(u).zona is Zone.LINEA_ATAQUE for u in n_atacantes
), str([st.jugadores[atacante].find(u).zona.value for u in n_atacantes]))

# el defensor bloquea (o no)
g.auto_avanzar()
chk("llega a DECLARAR_BLOQUEO", st.tp is TP.DECLARAR_BLOQUEO, st.tp.name)
acc_b = [a for a in g.acciones_legales(defensor) if a.tipo is A.DECLARAR_BLOQUEO]
chk("el defensor puede omitir bloqueo", any(not a.pares for a in acc_b))
elegida = next((a for a in acc_b if a.pares), None)
if elegida is None:
    raise AssertionError(f"El defensor sembrado no pudo bloquear: {acc_b}")
g.aplicar(elegida)
chk("tras bloquear, tp = INICIO_GUERRA_TALISMANES", st.tp is TP.INICIO_GUERRA_TALISMANES, st.tp.name)

# Guerra de Talismanes: la prioridad la empieza el DEFENSOR
g.auto_avanzar()
chk("la prioridad la empieza el DEFENSOR", st.prioridad == defensor and g.quien_decide() == defensor, f"prioridad={st.prioridad} defensor={defensor}")
chk("activo sigue siendo el atacante durante la Guerra (F1 etapa 2)", st.activo == atacante, f"activo={st.activo}")
chk("el turno sigue siendo del atacante", st.turno_de == atacante, f"turno_de={st.turno_de}")
chk("tp = GUERRA_TALISMANES", st.tp is TP.GUERRA_TALISMANES, st.tp.name)

# dos cesiones cierran la guerra
aplicar_tipo(g, A.PASAR_PRIORIDAD)
chk("tras el primer pase decide el atacante", g.quien_decide() == atacante)
aplicar_tipo(g, A.PASAR_PRIORIDAD)
chk("la guerra cerro tras 2 cesiones", st.guerra_terminada, f"pases={st.pases_consecutivos}")
chk("la prioridad volvio al dueno del turno", st.activo == st.turno_de == atacante, f"activo={st.activo}")
chk("tp = INICIO_ASIGNACION_DANO", st.tp is TP.INICIO_ASIGNACION_DANO, st.tp.name)

# Recorre Asignación de Daño y Reacción por la API; el observador no altera el flujo.
inicio_dano = len(visitados)
turno_antes = st.turno
dueno_antes = st.turno_de
g.auto_avanzar()
# El catalogo conectado puede ofrecer disparadas opcionales en la Fase Final
# (p. ej. #248 o #064): se declinan para no bloquear el avance del turno.
from myl.engine import Action as _Action

while g.elecciones:
    g.aplicar(_Action.elegir_cartas(()))
    g.auto_avanzar()
seg = visitados[inicio_dano:]
esperados = ["INICIO_ASIGNACION_DANO", "ASIGNACION_DANO", "REACT_DANO", "INICIO_FASE_FINAL"]
actual = [x for x in seg if x in esperados]
chk("asigna, reacciona y comienza Fase Final en ese orden", actual == esperados, str(seg))
chk("el turno avanzo al siguiente jugador", st.turno == turno_antes + 1, f"{turno_antes} -> {st.turno}")
chk("y ahora es del rival", st.turno_de == g.rival(dueno_antes), f"{st.turno_de}")

secuencia_batalla = [t for t in visitados if "ATAQUE" in t or "BLOQUEO" in t or "GUERRA" in t or "DANO" in t or "BATALLA" in t]
chk("se recorrio la Batalla completa", len(set(secuencia_batalla)) >= 6, f"vistos={sorted(set(secuencia_batalla))}")

hdr("Omitir batalla con atacante legal")
g = nueva()
st = g.st
atacante = st.turno_de
uids = sembrar_aliado(g, atacante)
st.tp = TP.VIGILIA_LIBRE
chk("las dos ramas están disponibles con Aliado atacable",
    {A.CERRAR_VIGILIA, A.SALTAR_BATALLA} <= {a.tipo for a in g.acciones_legales(atacante)})
aplicar_tipo(g, A.SALTAR_BATALLA)
chk("saltar lleva directamente a Inicio de Fase Final", st.tp is TP.INICIO_FASE_FINAL, st.tp.name)
chk("no se mueven los Aliados al saltar", bool(uids) and all(
    st.jugadores[atacante].find(uid).zona is Zone.LINEA_DEFENSA for uid in uids))
chk("no hay declaración de ataque ni bloqueo", not any(
    e.tipo in ("declarar_ataque", "declarar_bloqueo") for e in st.log.events))
g.auto_avanzar()  # Los puntos automáticos no enumeran acciones de jugador.
chk("no quedan acciones de declarar ataque", not any(
    a.tipo is A.DECLARAR_ATAQUE for a in g.acciones_legales()))

hdr("quien_decide(): el motor sabe quien decide en cada punto")
g = nueva()
st = g.st
atacante = st.turno_de
defensor = g.rival(atacante)
sembrar_aliado(g, atacante, 1)
sembrar_aliado(g, defensor, 1)
st.tp = TP.VIGILIA_LIBRE
chk("en VIGILIA_LIBRE decide el activo", g.quien_decide() == st.activo)
aplicar_tipo(g, A.CERRAR_VIGILIA)
chk("tras salir de Vigilia, INICIO_BATALLA -> decide el atacante", g.quien_decide() == atacante, str(g.quien_decide()))
g.auto_avanzar()
chk("en DECLARAR_ATAQUE decide el atacante", g.quien_decide() == atacante, str(g.quien_decide()))
aplicar_tipo(g, A.DECLARAR_ATAQUE)
chk("tras declarar ataque, el punto es INICIO_BLOQUEO", st.tp is TP.INICIO_BLOQUEO, st.tp.name)
g.auto_avanzar()
chk("en DECLARAR_BLOQUEO decide el DEFENSOR, no el activo", st.tp is TP.DECLARAR_BLOQUEO and g.quien_decide() == defensor, f"tp={st.tp.name} quien={g.quien_decide()} activo={st.activo} defensor={defensor}")
chk("...y activo sigue siendo el atacante", st.activo == atacante)
chk("acciones_legales() sin argumento devuelve las del defensor", all(a.tipo.value in ("declarar_bloqueo",) for a in g.acciones_legales()), str([a.tipo.value for a in g.acciones_legales()][:3]))

# ------------------------------------------------------------------
hdr("Regla: si un Aliado sale del juego, sus Armas tambien")
g = nueva()
st = g.st
dueno = st.turno_de
p = st.jugadores[dueno]


def sacar_de_castillo(jug: int, tipo: CardType) -> object | None:
    pj = st.jugadores[jug]
    for c in list(pj.castillo):
        if DB.get(c.def_id).tipo is tipo:
            # NO se quita del Castillo aqui: lo hace `mover`, que ademas pone la
            # zona y limpia el controlador. Quitarla antes la dejaba declarando
            # una zona en la que ya no estaba, y el movimiento la rechazaba.
            return c
    return None


aliado = sacar_de_castillo(dueno, CardType.ALIADO)
arma = sacar_de_castillo(dueno, CardType.ARMA)
chk("hay un Aliado y un Arma en el Castillo", aliado is not None and arma is not None)
g.st.mover(aliado, Zone.LINEA_DEFENSA, razon="test")
g.st.mover(arma, Zone.LINEA_DEFENSA, razon="test")
aliado.armas.append(arma.uid)
chk("el Aliado porta el Arma", arma in st.jugadores[dueno].linea_defensa)
g.st.mover(aliado, Zone.CEMENTERIO, razon="test_portador_muerto")
chk("al salir el Aliado, el Arma tambien va al Cementerio", arma.zona is Zone.CEMENTERIO, arma.zona.value)
chk("y la lista de Armas del Aliado quedo vacia", aliado.armas == [], str(aliado.armas))
chk("el Arma no quedo huerfano en Linea de Defensa", arma not in st.jugadores[dueno].linea_defensa)
chk("se conservaron las 50 cartas", sum(len(p.zona(z)) for z in Zone) == 50)

hdr("...pero un Aliado sin Armas no rompe nada")
g = nueva()
st = g.st
dueno = st.turno_de
p = st.jugadores[dueno]
soltito = next(
    c for c in p.castillo if DB.get(c.def_id).tipo is CardType.ALIADO
)
g.st.mover(soltito, Zone.LINEA_DEFENSA, razon="test")
g.st.mover(soltito, Zone.CEMENTERIO, razon="test")
chk("sin Armas, mover a Cementerio funciona igual", soltito.zona is Zone.CEMENTERIO)
chk("se conservaron las 50 cartas", sum(len(p.zona(z)) for z in Zone) == 50)

# ------------------------------------------------------------------
hdr("Contrato con el bot: siempre se consulta al motor, nunca se adivina")
g = nueva()
st = g.st
atacante = st.turno_de
defensor = g.rival(atacante)
sembrar_aliado(g, atacante, 1)
sembrar_aliado(g, defensor, 1)
st.tp = TP.VIGILIA_LIBRE
aplicar_tipo(g, A.CERRAR_VIGILIA)
g.auto_avanzar()
aplicar_tipo(g, A.DECLARAR_ATAQUE)
g.auto_avanzar()
chk("el punto es DECLARAR_BLOQUEO y decide el defensor", st.tp is TP.DECLARAR_BLOQUEO and g.quien_decide() == defensor)
chk("acciones_legales() sin argumento = acciones del que decide", len(g.acciones_legales()) == len(g.acciones_legales(g.quien_decide())))
chk("y NO son las del activo", g.quien_decide() != st.activo)
# Pedirle acciones al que NO decide devuelve lista vacia, no excepcion.
# Antes lanzaba GameError; ahora el contrato es "si no decides, no tienes
# acciones": un cliente que consulta al jugador equivocado no ha roto nada,
# y un error ahi solo servia para tapar bugs de despacho.
chk("pedir acciones del que NO decide devuelve vacio, no lanza",
    g.acciones_legales(st.activo) == [], str(g.acciones_legales(st.activo))[:80])
chk("y el que decide si tiene acciones",
    len(g.acciones_legales(g.quien_decide())) > 0, "lista vacia")


# ------------------------------------------------------------------
hdr("Game.jugar() corre una partida entera de forma sincrona")
try:
    g2 = nueva(777)
    g2.jugar(bot_primera, bot_primera)
    chk("termino con un ganador", g2.st.ganador is not None, str(g2.st.ganador))
    chk("el ganador conserva cartas en Castillo", g2.st.ganador is not None and
        bool(g2.st.jugadores[g2.st.ganador].castillo))
    chk("el perdedor se quedo sin Castillo", len(g2.st.jugadores[1 - g2.st.ganador].castillo) == 0, str(len(g2.st.jugadores[1 - g2.st.ganador].castillo)))
except Exception as e:  # noqa: BLE001
    chk("Game.jugar() no lanza", False, f"{type(e).__name__}: {e}")

# ------------------------------------------------------------------
hdr("Batalla en partida real repetida (con Aliados sembrados cada turno)")
fallos = 0
for s in range(30):
    try:
        g3 = nueva(2000 + s)
        st3 = g3.st
        # OJO: se registran los TP OBSERVADOS, no los que pasan por
        # _resolver_no_decision. Los puntos de DECISION (DECLARAR_ATAQUE,
        # GUERRA_TALISMANES...) nunca pasan por ahi: auto_avanzar se detiene.
        tps: set[str] = set()
        # Puntos AUTOMATICOS: auto_avanzar los atraviesa sin detenerse, asi que
        # solo aparecen en la traza del resolver. Instrumentar ANTES del bucle.
        auto_vistos: set[str] = set()
        orig_r = g3._resolver_no_decision

        def inst_r(tp, _o=orig_r, _v=auto_vistos):
            _v.add(tp.name)
            return _o(tp)

        g3._resolver_no_decision = inst_r  # type: ignore[method-assign]

        n = 0
        while st3.ganador is None and n < 600:
            n += 1
            tps.add(st3.tp.name)
            # La siembra de la prueba muta Castillos directamente. No debe
            # interferir con cartas reservadas por una elecci?n pendiente
            # (por ejemplo, el ETB de #046), que debe resolverse primero.
            if not g3.elecciones:
                dueno = st3.turno_de
                for jug in (dueno, g3.rival(dueno)):
                    if len(st3.jugadores[jug].linea_defensa) < 2:
                        sembrar_aliado(g3, jug, 1)
            g3.auto_avanzar()
            if st3.ganador is not None:
                break
            tps.add(st3.tp.name)
            # OJO: se consulta al motor QUIEN decide, no se asume st.activo.
            # En DECLARAR_BLOQUEO decide el defensor aunque activo sea el atacante.
            quien = g3.quien_decide()
            acc = g3.acciones_legales(quien)
            if not acc:
                raise RuntimeError(f"sin acciones en {st3.tp.name}")
            elegida = next((a for a in acc if a.tipo is A.CERRAR_VIGILIA), None)
            g3.aplicar(elegida or bot_primera(st3, acc))
        # Puntos de DECISION: deben aparecer como tp observado.
        esperados_decision = {"DECLARAR_ATAQUE", "DECLARAR_BLOQUEO", "GUERRA_TALISMANES"}
        esperados_auto = {"ASIGNACION_DANO", "REACT_DANO"}
        faltantes = (esperados_decision - tps) | (esperados_auto - auto_vistos)
        if faltantes:
            print(f"  seed {2000+s}: nunca se recorrio {sorted(faltantes)}")
            fallos += 1
        # invariantes al final
        for pj in st3.jugadores:
            # Por DUENO (ECL-021: #094 puede jugar una carta del Cementerio rival)
            tot = sum(1 for q in st3.jugadores for z in Zone
                      for c in q.zona(z) if c.owner == pj.indice)
            if tot != 50:
                print(f"  seed {2000+s}: P{pj.indice} con {tot} cartas (esperado 50)")
                fallos += 1
    except Exception as e:  # noqa: BLE001
        print(f"  seed {2000+s}: {type(e).__name__}: {e}")
        fallos += 1
chk("30 partidas recorren los 5 puntos de la Batalla Mitologica", fallos == 0, f"{fallos} fallos")

# ------------------------------------------------------------------
print("\n" + "=" * 60)
print(f"{P} aserciones, {len(F)} fallos")
if F:
    for f in F:
        print("  - " + f)
print("=" * 60)
sys.exit(1 if F else 0)
