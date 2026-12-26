"""Auto-prueba del auditor semantico.

"SIN HALLAZGOS" no demuestra nada: un auditor roto que nunca dispara tambien
reporta cero. Este archivo inyecta violaciones SINTETICAS en logs y verifica
que el auditor las detecta. Es el mutation testing del propio auditor.

Dos lessons que costaron sangre al escribir esto:
  * El log limpio de referencia tenia un error PROPIO (dos Oros iniciales
    para el mismo jugador). El auditor lo detecto. Si el fixture esta mal, la
    auto-prueba no sirve.
  * Las violaciones tienen que insertarse ANTES del evento "fin": si se
    agregan despues, la regla R01 dispara y enmascara todo lo demas.
"""

from __future__ import annotations

import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

sys.path.insert(0, os.path.join(RAIZ, "tools"))

from auditar_partidas import Auditor

from myl.bot.deckbuilder import cartas_pendientes
from myl.engine import CardDb, CardType, Zone
from myl.engine.log import Event

P = 0
F: list[str] = []


def chk(nombre: str, cond: bool, det: str = "") -> None:
    global P
    P += 1
    if not cond:
        F.append(nombre)
        print(f"  [FALLA] {nombre}  {det}")


def ev(tipo: str, jugador=None, **d) -> Event:
    return Event(tick=0, tipo=tipo, jugador=jugador, datos=dict(d))


def reglas_de(eventos: list[Event]) -> tuple[set[str], list]:
    a = Auditor()
    a.revisar(eventos)
    return {h.regla for h in a.hallazgos}, a.hallazgos


# ------------------------------------------------------------------
# Log limpio de referencia: partida minima SIN violaciones.
LIMPIO = [
    ev("setup", None, turno=0, tp="INICIO_DE_TURNO", semilla=1, jugadores=2),
    ev("elegir_turno", 0, turno=0, tp="INICIO_DE_TURNO", metodo="random"),
    ev("mover", 0, turno=0, tp="INICIO_DE_TURNO", carta=1, nombre="Oro Inicial",
       de=Zone.CASTILLO.value, a=Zone.RESERVA_ORO.value, razon="oro_inicial"),
    ev("mover", 1, turno=0, tp="INICIO_DE_TURNO", carta=31, nombre="Oro Inicial",
       de=Zone.CASTILLO.value, a=Zone.RESERVA_ORO.value, razon="oro_inicial"),
    ev("robar", 0, turno=0, tp="INICIO_DE_TURNO", n=8, cartas=list(range(10, 18))),
    ev("robar", 1, turno=0, tp="INICIO_DE_TURNO", n=8, cartas=list(range(30, 38))),
    ev("comienza_partida", 0, turno=1, tp="INICIO_DE_VIGILIA", nota="salta Agrupacion"),
    ev("inicio_vigilia", 0, turno=1, tp="INICIO_DE_VIGILIA"),
    ev("mover", 0, turno=1, tp="PONER_ORO", carta=12, nombre="Oro",
       de=Zone.MANO.value, a=Zone.RESERVA_ORO.value, razon="oro_turno"),
    ev("sin_batalla", 0, turno=1, tp="PONER_ORO", motivo="sin Aliados atacables"),
    ev("fin_turno", 0, turno=1, tp="ROBAR_Y_LIMITE"),
    ev("agrupar", 1, turno=2, tp="AGRUPACION", aliados_a_defensa=[], oros_a_reserva=[]),
    ev("inicio_turno", 1, turno=2, tp="AGRUPACION", oros=1),
    ev("inicio_vigilia", 1, turno=2, tp="INICIO_DE_VIGILIA"),
    ev("fin_turno", 1, turno=2, tp="ROBAR_Y_LIMITE"),
    ev("agrupar", 0, turno=3, tp="AGRUPACION", aliados_a_defensa=[], oros_a_reserva=[]),
    ev("fin_turno", 0, turno=3, tp="ROBAR_Y_LIMITE"),
    ev("danar_castillo", 0, turno=3, tp="ASIGNACION_DANO", pedido=3, aplicado=3,
       cartas=[40, 41, 42], castillo_restante=30),
    ev("fin", 1, turno=3, tp="DESCARTE_POR_LIMITE", perdedor=0, motivo="castillo_vacio"),
]

FIN = LIMPIO[-1]
PREVIO = LIMPIO[:-1]


def con_violacion(extra: list[Event]) -> list[Event]:
    """Log limpio con la violation insertada ANTES de que termine la partida."""
    return PREVIO + extra + [FIN]


print("Auto-prueba del auditor semantico")
print("=" * 66)

# 0. el fixture limpio no debe producir hallazgos
r, hs = reglas_de(LIMPIO)
chk("un log LIMPIO no produce hallazgos", not hs,
    "; ".join(str(h) for h in hs[:3]))

# 1. cada regla detecta su violacion
# Cartas reales usadas por los casos sinteticos: los def_id NO son inventados,
# asi que R19 contrasta contra el coste impreso de la DB de verdad. Si el
# scraper cambiara estos costes, el test avisaria en vez de mentir.
_DB_AUD = CardDb.load()
#: def_id REALES: R19 contrasta contra el coste impreso de la DB, asi que un
#: def_id inventado haria que la regla reventara con KeyError en vez de
#: comprobar nada. Si el scraper cambiara estos costes, el test avisaria.
_PEND_AUD = set(cartas_pendientes(_DB_AUD))
#: El auditor excluye de su lista negra las cartas cuyo `coste_propio` ya está
#: implementado (#033 Enoc desde D.DANO/D.COSTE). El caso sintético debe usar
#: una que SIGA pendiente para probar R19.
from auditar_partidas import (  # noqa: E402
    COSTE_PROPIO_IDS as _COSTE_PROPIO_AUD,
    PENDIENTES_COSTE as _PEND_REALES_AUD,
)
_PEND_AUD = set(_PEND_REALES_AUD)
#: Desde F4 D.COSTE todas las cartas con "Reduce su coste" tienen coste efectivo
#: y ya no estan en la lista negra del auditor: `PENDIENTES_COSTE` es vacio. El
#: caso sintetico usa una carta CON coste propio para probar que R19 acepta su
#: coste reducido y sigue denunciando un sobrepago.
COSTE_PROPIO_ID = next(
    i for i in sorted(_COSTE_PROPIO_AUD)
    if _DB_AUD.get(i).tipo is CardType.ALIADO
    and (_DB_AUD.get(i).coste_oro or 0) >= 1
)
COSTE_PROPIO = _DB_AUD.get(COSTE_PROPIO_ID).coste_oro or 0
#: Allies REALES y NO pendientes: usar una carta con 'Reduce su coste'
#: haria que R19 disparara por la lista negra en vez de por el coste, y el
#: test probaria dos reglas a la vez sin querer. Los dos de coste 5 de la
#: edicion (Metatron, Sandalfon) estan en la lista negra, asi que elegimos
#: por presencia y no por coste: lo que importa es que el coste sea el REAL.
ALID_BARATO = next(
    d.id for d in _DB_AUD.by_type(CardType.ALIADO)
    if (d.coste_oro or 0) <= 3 and d.id not in _PEND_AUD
)
ALID_COSTE_5 = next(
    d.id for d in _DB_AUD.by_type(CardType.ALIADO)
    if (d.coste_oro or 0) > 3 and d.id not in _PEND_AUD
)
PENDIENTE_ID = None
COSTE_5 = _DB_AUD.get(ALID_COSTE_5).coste_oro or 0
COSTE_BARATO = _DB_AUD.get(ALID_BARATO).coste_oro or 0
COSTE_PEND = 0

CASOS: list[tuple[str, str, list[Event]]] = [
    ("R02", "robo en el turno 1 (DAR 4.3)",
     con_violacion([ev("robar", 0, turno=1, tp="ROBAR_Y_LIMITE", n=1, cartas=[50])])),
    ("R03", "dos Oros de la mano en el mismo turno",
     con_violacion([
         ev("mover", 0, turno=3, tp="PONER_ORO", carta=60, nombre="Oro",
            de=Zone.MANO.value, a=Zone.RESERVA_ORO.value, razon="oro_turno"),
         ev("mover", 0, turno=3, tp="PONER_ORO", carta=61, nombre="Oro",
            de=Zone.MANO.value, a=Zone.RESERVA_ORO.value, razon="oro_turno"),
     ])),
    ("R04", "dos Oros iniciales para el mismo jugador",
     con_violacion([ev("mover", 0, turno=0, tp="INICIO_DE_TURNO", carta=70,
                       nombre="Oro Inicial", de=Zone.CASTILLO.value,
                       a=Zone.RESERVA_ORO.value, razon="oro_inicial")])),
    # La mano de P0 en este punto vale 8 (robo del setup) - 1 (oro_turno) = 7.
    # Subirla a 9 momentaneamente es LEGAL (el DAR 5.D roba y luego descarta);
    # lo ilegal es cerrar el turno con 9.
    ("R05", "se cierra el turno con 9 cartas en mano",
     con_violacion([ev("mover", 0, turno=3, tp="ROBAR_Y_LIMITE", carta=80 + i, nombre="X",
                       de=Zone.CASTILLO.value, a=Zone.MANO.value, razon="robo") for i in range(2)]
                  + [ev("fin_turno", 0, turno=4, tp="ROBAR_Y_LIMITE")])),
    ("R06", "los turnos saltan (3 -> 5)",
     con_violacion([ev("fin_turno", 1, turno=5, tp="ROBAR_Y_LIMITE")])),
    ("R07", "el turno retrocede",
     con_violacion([ev("fin_turno", 1, turno=1, tp="ROBAR_Y_LIMITE")])),
    ("R08", "descarte fuera de la Fase Final",
     con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=90, nombre="X",
                       de=Zone.MANO.value, a=Zone.CEMENTERIO.value, razon="descarte")])),
    ("R09", "dos Agrupaciones en el mismo turno",
     con_violacion([ev("agrupar", 0, turno=3, tp="AGRUPACION",
                       aliados_a_defensa=[], oros_a_reserva=[])])),
    ("R10", "el dano del plan no cuadra con el detalle",
     con_violacion([ev("plan_dano", 0, turno=3, tp="ASIGNACION_DANO", dano_total=5,
                       a_destruir=[],
                       detalle=[{"atacante": 1, "fuerza": 3,
                                 "bloqueador": 2, "dano": 1}])])),
    ("R11", "un Indestructible es destruido",
     con_violacion([
         ev("indestructible", 0, turno=3, tp="ASIGNACION_DANO", carta=77, nombre="Y"),
         ev("mover", 0, turno=3, tp="ASIGNACION_DANO", carta=77, nome="Y",
            de="Linea de Defesa", a=Zone.CEMENTERIO.value, razon="destruido_combate"),
     ])),
    ("R12", "un atacante bloqueado por dos bloqueadores",
     con_violacion([ev("declarar_bloqueo", 1, turno=3, tp="INICIO_GUERRA_TALISMANES",
                       bloqueos={10: 20, 11: 20})])),
    ("R12b", "un bloqueador bloquea a dos",
     con_violacion([ev("declarar_bloqueo", 1, turno=3, tp="INICIO_GUERRA_TALISMANES",
                       bloqueos={10: 21},
                       bloqueos_lista=[(10, 20), (10, 21)])])),
    ("R13", "el Castillo no pudo pagar todo el dano",
     con_violacion([ev("danar_castillo", 0, turno=3, tp="ASIGNACION_DANO", pedido=10,
                       aplicado=2, cartas=[1, 2], castillo_restante=7)])),
    ("R14", "la Guerra de Talismanes sigue tras cerrarse",
     con_violacion([ev("pasar_prioridad", 0, turno=3, tp="GUERRA_TALISMANES", pases=3)])),
    ("R15", "la misma carta se paga dos veces",
     con_violacion([ev("danar_castillo", 0, turno=3, tp="ASIGNACION_DANO", pedido=2,
                       aplicado=2, cartas=[55, 55], castillo_restante=20)])),
     ("R16", "la partida termina por un motivo desconocido",
      con_violacion([ev("fin", 1, turno=3, tp="DESCARTE_POR_LIMITE",
                        perdedor=0, motivo="magia")])),
     # ---- Fase 7a: reglas del sistema de Oro y de jugada de Permanentes ----
     ("R17", "un Oro se paga dos veces en el mismo coste",
      con_violacion([ev("coste_pagado", 0, turno=3, tp="VIGILIA_LIBRE", carta=200,
                        coste=2, oros=[70, 70], motivo="x")])),
     ("R17", "los Oros movidos no igualan el coste",
      con_violacion([ev("coste_pagado", 0, turno=3, tp="VIGILIA_LIBRE", carta=200,
                        coste=3, oros=[70, 71], motivo="x")])),
     ("R18", "un Oro pagado no quedo en Oro Pagado",
      con_violacion([ev("coste_pagado", 0, turno=3, tp="VIGILIA_LIBRE", carta=200,
                        coste=1, oros=[70], motivo="x"),
                     ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=70, def_id=5,
                        nombre="Oro", de=Zone.RESERVA_ORO.value, a=Zone.MANO.value, razon="otro")])),

     ("R19", "el coste pagado no es el coste impreso",
      con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=201, def_id=ALID_COSTE_5,
                        nombre="A", de=Zone.MANO.value, a=Zone.LINEA_DEFENSA.value, razon="aliado_jugado"),
                     ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=201, nombre="A",
                        tipo_carta="aliado", objetivo=None, coste=1, habilidad_no_implementada=True)])),
     ("R19", "una carta con coste propio pagada POR ENCIMA del impreso",
      con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=202, def_id=COSTE_PROPIO_ID,
                        nombre="B", de=Zone.MANO.value, a=Zone.LINEA_DEFENSA.value, razon="aliado_jugado"),
                     ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=202, nombre="B",
                        tipo_carta="aliado", objetivo=None, coste=COSTE_PROPIO + 1, habilidad_no_implementada=True)])),
     ("R20", "una carta de Oro se juega (no se puede)",
      con_violacion([ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=203, nombre="Oro X",
                        tipo_carta="oro", objetivo=None, coste=0, habilidad_no_implementada=False)])),
     ("R20", "un Talisman queda en una zona de juego como Permanente (no se puede)",
      con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=204, def_id=ALID_BARATO,
                        nombre="Tal", de=Zone.MANO.value, a=Zone.LINEA_APOYO.value, razon="bug"),
                     ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=204, nombre="Tal",
                        tipo_carta="talisman", objetivo=None, coste=3, habilidad_no_implementada=True)])),
     ("R21", "un Aliado jugado no queda en la Linea de Defensa",
      # El motor mueve PRIMERO y loguea carta_jugada DESPUES, asi que la
      # zona se consulta tras el 'mover'. El bug que R21 caza es: la carta se
      # movio a donde no tocaba y aun asi se logueo como jugada.
      con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=205, def_id=ALID_BARATO,
                        nombre="C", de=Zone.MANO.value, a=Zone.CEMENTERIO.value, razon="bug"),
                     ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=205, nombre="C",
                        tipo_carta="aliado", objetivo=None, coste=COSTE_BARATO, habilidad_no_implementada=True)])),
     ("R22", "el Oro de turno se pone DESPUES de jugar una carta (DAR 5.B)",
      con_violacion([ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=206, nombre="D",
                       tipo_carta="aliado", objetivo=None, coste=COSTE_BARATO, habilidad_no_implementada=True),
                     ev("mover", 0, turno=3, tp="PONER_ORO", carta=75, def_id=5, nombre="Oro",
                        de=Zone.MANO.value, a=Zone.RESERVA_ORO.value, razon="oro_turno")])),
     # Limpieza F1 etapa 2: el log real escribe CardType.value ("Aliado",
     # "Oro", "Talismán"); R19/R20/R21 deben dispararse tambien con esos valores.
     ("R19", "tipo_carta real ('Aliado'): el coste pagado no es el impreso",
      con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=211, def_id=ALID_COSTE_5,
                        nombre="A", de=Zone.MANO.value, a=Zone.LINEA_DEFENSA.value, razon="aliado_jugado"),
                     ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=211, nombre="A",
                        tipo_carta=CardType.ALIADO.value, objetivo=None, coste=1)])),
     ("R20", "tipo_carta real ('Oro'): una carta de Oro se juega",
      con_violacion([ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=213, nombre="Oro X",
                        tipo_carta=CardType.ORO.value, objetivo=None, coste=0)])),
     ("R20", "tipo_carta real ('Talismán'): un Talisman queda en zona de juego",
      con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=214, def_id=ALID_BARATO,
                        nombre="Tal", de=Zone.MANO.value, a=Zone.LINEA_APOYO.value, razon="bug"),
                     ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=214, nombre="Tal",
                        tipo_carta=CardType.TALISMAN.value, objetivo=None, coste=3)])),
     ("R21", "tipo_carta real ('Aliado'): no queda en la Linea de Defensa",
      con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=215, def_id=ALID_BARATO,
                        nombre="C", de=Zone.MANO.value, a=Zone.CEMENTERIO.value, razon="bug"),
                     ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=215, nombre="C",
                        tipo_carta=CardType.ALIADO.value, objetivo=None, coste=COSTE_BARATO)])),
     # R01 es el unico que va DESPUES del fin: es literalmente lo que detecta.
     ("R01", "evento despues del fin de la partida",
      LIMPIO + [ev("danar_castillo", 0, turno=9, tp="ASIGNACION_DANO", pedido=1,
                   aplicado=1, cartas=[99], castillo_restante=10)]),
]


for esperado, descripcion, eventos in CASOS:
    reglas, hall = reglas_de(eventos)
    chk(f"detecta {esperado} ({descripcion})", esperado in reglas,
        f"reglas detectadas: {sorted(reglas)}")

# 2. reglas que NO deben disparar (sin falsos positivos)
NEGATIVOS = [
    ("R02", "el setup (turno 0) roba 8 y es legal", LIMPIO),
    ("R02", "un robo por EFECTO en el turno 1 es legal (solo el natural esta prohibido)",
     con_violacion([ev("robar", 0, turno=1, tp="VIGILIA_LIBRE", n=1, cartas=[51])])),
    ("R19", "tipo_carta real ('Aliado') pagando el coste impreso es legal",
     con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=216, def_id=ALID_COSTE_5,
                       nombre="A", de=Zone.MANO.value, a=Zone.LINEA_DEFENSA.value, razon="aliado_jugado"),
                    ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=216, nombre="A",
                       tipo_carta=CardType.ALIADO.value, objetivo=None, coste=COSTE_5)])),
    ("R20", "tipo_carta real ('Talismán') que va al Cementerio es legal",
     con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=217, def_id=ALID_BARATO,
                       nombre="Tal", de=Zone.MANO.value, a=Zone.CEMENTERIO.value, razon="talisman_resuelto"),
                    ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=217, nombre="Tal",
                       tipo_carta=CardType.TALISMAN.value, objetivo=None, coste=3)])),
    # ---- Fase 7a: los caminos LEGALES no deben disparar nada ----
    ("R17", "pagar 2 Oros con 2 uids distintos es legal",
     con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=70, def_id=5, nombre="Oro",
                       de=Zone.RESERVA_ORO.value, a=Zone.ORO_PAGADO.value, razon="coste"),
                    ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=71, def_id=5, nombre="Oro",
                       de=Zone.RESERVA_ORO.value, a=Zone.ORO_PAGADO.value, razon="coste"),
                    ev("coste_pagado", 0, turno=3, tp="VIGILIA_LIBRE", carta=200,
                       coste=2, oros=[70, 71], motivo="jugar X")])),
    ("R19", "jugar un Aliado pagando su coste IMPRESO es legal",
     con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=201, def_id=ALID_COSTE_5,
                       nombre="A", de=Zone.MANO.value, a=Zone.LINEA_DEFENSA.value, razon="aliado_jugado"),
                    ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=201, nombre="A",
                       tipo_carta="aliado", objetivo=None, coste=COSTE_5, habilidad_no_implementada=True)])),
    ("R19", "pagar REDUCIDO el coste propio de una carta es legal (F4 D.COSTE)",
     con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=208, def_id=COSTE_PROPIO_ID,
                       nombre="E", de=Zone.MANO.value, a=Zone.LINEA_DEFENSA.value, razon="aliado_jugado"),
                    ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=208, nombre="E",
                       tipo_carta="aliado", objetivo=None, coste=max(0, COSTE_PROPIO - 1),
                       habilidad_no_implementada=True)])),
    ("R20", "F1 etapa 1: un Talisman jugado que resuelve y va al Cementerio es legal",
     con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=204, def_id=ALID_BARATO,
                       nombre="Tal", de=Zone.MANO.value, a=Zone.CEMENTERIO.value, razon="talisman_resuelto"),
                    ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=204, nombre="Tal",
                       tipo_carta="talisman", objetivo=None, coste=3, resolucion_completa=True,
                       destino_final=Zone.CEMENTERIO.value)])),
    ("R21", "un Aliado jugado en la Linea de Defensa es legal",
     con_violacion([ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=205, def_id=ALID_BARATO,
                       nombre="C", de=Zone.MANO.value, a=Zone.LINEA_DEFENSA.value, razon="aliado_jugado"),
                    ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=205, nombre="C",
                       tipo_carta="aliado", objetivo=None, coste=COSTE_BARATO, habilidad_no_implementada=True)])),
    ("R22", "poner el Oro de turno ANTES de jugar una carta es legal (DAR 5.B)",
     con_violacion([ev("mover", 0, turno=3, tp="PONER_ORO", carta=75, def_id=5, nombre="Oro",
                       de=Zone.MANO.value, a=Zone.RESERVA_ORO.value, razon="oro_turno"),
                    ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=206, def_id=ALID_BARATO,
                       nombre="D", de=Zone.MANO.value, a=Zone.LINEA_DEFENSA.value, razon="aliado_jugado"),
                    ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=206, nombre="D",
                       tipo_carta="aliado", objetivo=None, coste=COSTE_BARATO, habilidad_no_implementada=True)])),
    ("R22", "jugar una carta y poner el Oro en OTRO turno es legal",
     con_violacion([ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=206, nombre="D",
                       tipo_carta="aliado", objetivo=None, coste=COSTE_BARATO, habilidad_no_implementada=True),
                    ev("mover", 0, turno=4, tp="PONER_ORO", carta=75, def_id=5, nombre="Oro",
                       de=Zone.MANO.value, a=Zone.RESERVA_ORO.value, razon="oro_turno")])),
    ("R03", "un solo Oro por turno es legal",
     con_violacion([ev("mover", 0, turno=3, tp="PONER_ORO", carta=60, nombre="Oro",
                       de=Zone.MANO.value, a=Zone.RESERVA_ORO.value, razon="oro_turno")])),
    ("R04", "un Oro inicial por jugador es legal", LIMPIO),
    ("R05", "mano de 8 exactos al cerrar el turno es legal",
     con_violacion([ev("mover", 0, turno=3, tp="ROBAR_Y_LIMITE", carta=80, nombre="X",
                       de=Zone.CASTILLO.value, a=Zone.MANO.value, razon="robo")]
                  + [ev("fin_turno", 0, turno=4, tp="ROBAR_Y_LIMITE")])),
    ("R05", "pasar por 9 en el turno es LEGAL (roba y luego descarta)",
     con_violacion([ev("mover", 0, turno=3, tp="ROBAR_Y_LIMITE", carta=80 + i, nombre="X",
                       de=Zone.CASTILLO.value, a=Zone.MANO.value, razon="robo") for i in range(2)]
                  + [ev("mover", 0, turno=3, tp="DESCARTE_POR_LIMITE", carta=85, nombre="X",
                         de=Zone.MANO.value, a=Zone.CEMENTERIO.value, razon="descarte")]
                  + [ev("fin_turno", 0, turno=4, tp="ROBAR_Y_LIMITE")])),

    ("R06", "turnos consecutivos son legales", LIMPIO),
    ("R08", "descarte en DESCARTE_POR_LIMITE es legal",
     con_violacion([ev("mover", 0, turno=3, tp="DESCARTE_POR_LIMITE", carta=90, nombre="X",
                       de=Zone.MANO.value, a=Zone.CEMENTERIO.value, razon="descarte")])),
    ("R13", "dano aplicado completo es legal",
     con_violacion([ev("danar_castillo", 0, turno=3, tp="ASIGNACION_DANO", pedido=2,
                       aplicado=2, cartas=[1, 2], castillo_restante=30)])),
    ("R13", "el Escudo de Daño corta el daño con Castillo restante",
     con_violacion([ev("danar_castillo", 0, turno=3, tp="ASIGNACION_DANO", pedido=5,
                       aplicado=3, cartas=[1, 2, 3], castillo_restante=27,
                       corte_escudo=True, carta_escudo=3)])),
    ("R13b", "Castillo vacio tras el dano es legal",
     con_violacion([ev("danar_castillo", 0, turno=3, tp="ASIGNACION_DANO", pedido=5,
                       aplicado=5, cartas=[1, 2, 3, 4, 5], castillo_restante=0)])),
    ("R16", "botar que vacia el Castillo es un motivo de fin valido",
     [ev("fin", 1, turno=3, tp="ASIGNACION_DANO", perdedor=0,
         motivo="castillo_vacio_al_botar")]),
    ("R14", "2 cesiones cierran la guerra (legal)",
     con_violacion([ev("pasar_prioridad", 0, turno=3, tp="GUERRA_TALISMANES", pases=2)])),
]
for no_esperada, descripcion, eventos in NEGATIVOS:
    reglas, hall = reglas_de(eventos)
    chk(f"NO dispara {no_esperada} ({descripcion})", no_esperada not in reglas,
        f"detectadas: {sorted(reglas)}")

# 2b. Auditoria R01/R11/R16 (falsos positivos del auditor, no defectos del motor)
CIERRE = [
    ev("programa_interrumpido", 0, turno=3, tp="DESCARTE_POR_LIMITE", paso=1, pasos=1, ganador=1),
    ev("etb_efecto", 0, turno=3, tp="DESCARTE_POR_LIMITE", carta=1, clave="x"),
    ev("carta_jugada", 0, turno=3, tp="DESCARTE_POR_LIMITE", carta=300, nombre="Z",
       tipo_carta="talisman", objetivo=None, coste=0),
]
chk("R01 no se dispara por los registros de cierre de la resolucion que decidio la partida",
    "R01" not in reglas_de(LIMPIO + CIERRE[:2])[0], str(reglas_de(LIMPIO + CIERRE[:2])[0]))
chk("R01 se dispara si tras `fin` hay una accion nueva en el mismo punto de control",
    "R01" in reglas_de(LIMPIO + [ev("accion", 0, turno=3, tp="DESCARTE_POR_LIMITE", acc="x")])[0])
chk("R11: la proteccion de un aura NO persiste a otro turno (Libro de Enoc)",
    "R11" not in reglas_de(con_violacion([
        ev("indestructible", 0, turno=3, tp="ASIGNACION_DANO", carta=77, nombre="Y"),
        ev("inicio_turno", 0, turno=4, tp="AGRUPACION", oros=1),
        ev("mover", 0, turno=4, tp="ASIGNACION_DANO", carta=77, de=Zone.LINEA_ATAQUE.value,
           a=Zone.CEMENTERIO.value, razon="destruido_combate"),
    ]))[0])
chk("R11: la proteccion no persiste si el aura (Oro Pagado) sale de la zona",
    "R11" not in reglas_de(con_violacion([
        ev("indestructible", 0, turno=3, tp="ASIGNACION_DANO", carta=77, nombre="Y"),
        ev("mover", 0, turno=3, tp="ASIGNACION_DANO", carta=15, de=Zone.ORO_PAGADO.value,
           a=Zone.RESERVA_ORO.value, razon="agrupar"),
        ev("mover", 0, turno=3, tp="ASIGNACION_DANO", carta=77, de=Zone.LINEA_ATAQUE.value,
           a=Zone.CEMENTERIO.value, razon="destruido_combate"),
    ]))[0])
for mot in ("castillo_vacio_al_mirar", "castillo_vacio_por_botar_como_coste",
            "castillo_vacio_por_desterrar"):
    chk(f"R16: el motivo real '{mot}' es valido",
        "R16" not in reglas_de([ev("fin", 1, turno=3, tp="ASIGNACION_DANO",
                                   perdedor=0, motivo=mot)])[0])

# F3 etapa 8C-1 (#041): un Talisman que se Baraja en el Castillo al resolverse
# vuelve como otra copia y puede jugarse de nuevo; uno que va al Cementerio no.
def _jugada_talisman(uid, destino):
    return [
        ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=uid, def_id=ALID_BARATO,
           nombre="Tal", de=Zone.MANO.value, a=destino, razon="talisman_resuelto"),
        ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=uid, nombre="Tal",
           tipo_carta=CardType.TALISMAN.value, objetivo=None, coste=0,
           destino_final=destino),
    ]


chk("R19: un Talisman barajado en el Castillo al resolverse puede jugarse otra vez",
    "R19" not in reglas_de(con_violacion(
        _jugada_talisman(901, Zone.CASTILLO.value)
        + _jugada_talisman(901, Zone.CASTILLO.value)))[0])
chk("R19: un Talisman que fue al Cementerio no se juega dos veces",
    "R19" in reglas_de(con_violacion(
        _jugada_talisman(902, Zone.CEMENTERIO.value)
        + _jugada_talisman(902, Zone.CEMENTERIO.value)))[0])

# F3 etapa 9: R23 (lo prevenido no se afecta) y R24 (Talisman exhumado -> Destierro).
def _prevenida(uid, **extra):
    return ev("accion_prevenida", 1, turno=3, tp="VIGILIA_LIBRE", objeto=uid,
              nombre="P", fuente=500, evento="afectar_carta", marco=1, **extra)


def _mueve(uid, razon, destino=Zone.CEMENTERIO.value, origen=Zone.LINEA_DEFENSA.value):
    return ev("mover", 1, turno=3, tp="VIGILIA_LIBRE", carta=uid, def_id=ALID_BARATO,
              nombre="P", de=origen, a=destino, razon=razon)


chk("R23: la carta prevenida y destruida en la misma resolucion se detecta",
    "R23" in reglas_de(con_violacion(
        [_mueve(700, "aliado_jugado", Zone.LINEA_DEFENSA.value, Zone.MANO.value),
         _prevenida(700), _mueve(700, "destruida")]))[0])
chk("R23: tambien si el efecto prevenido la Baraja, la Destierra o la convierte",
    all("R23" in reglas_de(con_violacion(
        [_mueve(701, "aliado_jugado", Zone.LINEA_DEFENSA.value, Zone.MANO.value),
         _prevenida(701), _mueve(701, razon)]))[0]
        for razon in ("barajada", "desterrada", "subida_a_mano", "convertir",
                      "destruida_en_masa")))
chk("R23: prevenir una carta que ya no esta en juego se detecta",
    "R23" in reglas_de(con_violacion(
        [_mueve(702, "destruida"), _prevenida(702)]))[0])
chk("R23: la carta prevenida que se mueve en una accion posterior es legal",
    "R23" not in reglas_de(con_violacion(
        [_mueve(703, "aliado_jugado", Zone.LINEA_DEFENSA.value, Zone.MANO.value),
         _prevenida(703),
         ev("accion", 0, turno=3, tp="VIGILIA_LIBRE", acc="x"),
         _mueve(703, "destruida")]))[0])
chk("R23: tras el cierre del Talisman prevenido otro efecto puede afectarla",
    "R23" not in reglas_de(con_violacion(
        [_mueve(704, "aliado_jugado", Zone.LINEA_DEFENSA.value, Zone.MANO.value),
         _prevenida(704),
         ev("talisman_resolucion_finalizada", 0, turno=3, tp="VIGILIA_LIBRE",
            carta=500),
         _mueve(704, "destruida")]))[0])
chk("R23: un coste que mueve la carta prevenida no es una afectacion",
    "R23" not in reglas_de(con_violacion(
        [_mueve(705, "aliado_jugado", Zone.LINEA_DEFENSA.value, Zone.MANO.value),
         _prevenida(705), _mueve(705, "coste_desterrar", Zone.DESTIERRO.value)]))[0])
chk("R23: una prevencion de evento sin carta (un Oro) no exige objeto en juego",
    "R23" not in reglas_de(con_violacion(
        [ev("accion_prevenida", 1, turno=3, tp="VIGILIA_LIBRE", objeto=None,
            nombre=None, fuente=500, evento="oro_puesto_en_juego", marco=1)]))[0])


def _exhumada(uid, destino, anulada=False):
    return [
        ev("jugada_declarada", 0, turno=3, tp="VIGILIA_LIBRE", carta=uid, nombre="T",
           tipo_carta=CardType.TALISMAN.value, origen=Zone.CEMENTERIO.value,
           exhumada=True),
        ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=uid, def_id=ALID_BARATO,
           nombre="T", de=Zone.CEMENTERIO.value, a=destino, razon="talisman_resuelto"),
        ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=uid, nombre="T",
           tipo_carta=CardType.TALISMAN.value, objetivo=None, coste=0,
           destino_final=destino, **({"anulada": True} if anulada else {})),
    ]


chk("R24: un Talisman exhumado que acaba en el Cementerio se detecta",
    "R24" in reglas_de(con_violacion(_exhumada(710, Zone.CEMENTERIO.value)))[0])
chk("R24: un Talisman exhumado que acaba en el Destierro es legal",
    "R24" not in reglas_de(con_violacion(_exhumada(711, Zone.DESTIERRO.value)))[0])
chk("R24: tambien anulado debe acabar en el Destierro",
    "R24" in reglas_de(con_violacion(
        _exhumada(712, Zone.CEMENTERIO.value, anulada=True)))[0]
    and "R24" not in reglas_de(con_violacion(
        _exhumada(713, Zone.DESTIERRO.value, anulada=True)))[0])
chk("R24: un Talisman jugado desde la Mano no esta sujeto a R24",
    "R24" not in reglas_de(con_violacion(
        [ev("carta_jugada", 0, turno=3, tp="VIGILIA_LIBRE", carta=714, nombre="T",
            tipo_carta=CardType.TALISMAN.value, objetivo=None, coste=0,
            destino_final=Zone.CEMENTERIO.value)]))[0])

# R19 mixto: la base y las reducciones deben venir del mismo catálogo.
_ONY_AUD = CardDb.load(os.path.join(RAIZ, "myl_onyria.sqlite"))
_MIX_AUD = CardDb.combinar(_DB_AUD, _ONY_AUD)
_JAB_AUD = next(d for d in _MIX_AUD.by_type(CardType.ALIADO)
                if d.nombre == "Jabberwocky" and int(d.numero) == 3020)
assert _JAB_AUD.coste_oro == 2


def _r19_mixto(pagado, declarado, esperado=None):
    uid = 815
    extra = [
        ev("jugada_declarada", 0, turno=3, tp="VIGILIA_LIBRE", carta=uid),
        ev("coste_pagado", 0, turno=3, tp="VIGILIA_LIBRE", carta=uid,
           coste=pagado, oros=[], virtual=pagado, motivo="jugar Jabberwocky"),
        ev("mover", 0, turno=3, tp="VIGILIA_LIBRE", carta=uid,
           def_id=_JAB_AUD.id, de=Zone.MANO.value, a=Zone.LINEA_DEFENSA.value,
           razon="aliado_jugado"),
        Event(tick=100, tipo="carta_jugada", jugador=0, datos={
            "carta": uid, "turno": 3, "tipo_carta": "Aliado", "coste": declarado,
        }),
    ]
    auditor = Auditor(db=_MIX_AUD)
    auditor.revisar(con_violacion(extra),
                    oro_esperado_por_tick={100: esperado} if esperado is not None else None)
    return auditor


_audit = _r19_mixto(1, 1)
chk("R19 mixto no exige coste impreso si la carta tiene una reducción propia",
    not any(h.regla == "R19" for h in _audit.hallazgos)
    and len(_audit.costes_no_verificados) == 1)
_audit = _r19_mixto(1, 1, esperado=1)
chk("R19 mixto acepta B1+B2 respaldado por un oráculo independiente",
    not any(h.regla == "R19" for h in _audit.hallazgos)
    and not _audit.costes_no_verificados)
chk("R19 mixto detecta subpago aun con una reducción declarada",
    any("esperado=2" in h.detalle for h in _r19_mixto(1, 1, esperado=2).hallazgos))
chk("R19 mixto detecta que el cobro y la jugada no coinciden",
    any("debito=1" in h.detalle for h in _r19_mixto(1, 2).hallazgos))
chk("R19 mixto conserva la alerta por exceso sin un B2 que lo justifique",
    any("pagado=3" in h.detalle for h in _r19_mixto(3, 3).hallazgos))

# Partidas reales que antes disparaban R01/R11 (semillas del auditor).
sys.path.insert(0, os.path.join(RAIZ, "tools"))
import auditar_partidas as _A  # noqa: E402

for _s in (1, 9, 10, 82, 93, 103, 206, 276):
    _g = _A.jugar_partida(_s)
    _a = Auditor()
    _a.revisar(_g.log.events)
    chk(f"partida real semilla {_s}: sin R01/R11",
        not {h.regla for h in _a.hallazgos} & {"R01", "R11"},
        "; ".join(str(h) for h in _a.hallazgos[:2]))

# 3. la limitacion conocida del formato de log
print()
print("LIMITACION RESUELTA:")
print("  R12b no se podia verificar porque el campo 'bloqueos' es un dict y las")
print("  claves duplicadas se colapsan. El motor ahora loguea tambien")
print("  'bloqueos_lista' (lista de pares), que preserva la informacion.")

print()
print("=" * 66)
print(f"{P} aserciones, {len(F)} fallos")
for f in F:
    print(f"  - {f}")
print("=" * 66)
sys.exit(1 if F else 0)
