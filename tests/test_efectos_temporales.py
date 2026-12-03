"""F3 etapa 0: ``CardInst.efectos_temporales`` y los accesores efectivos.

Contrato (F3_plan.md, fila 0; F3_adopciones.md, ECL-008 P1):

  * Una carta lleva una lista de efectos (clave, fuente, expiracion, datos).
  * Se conservan mientras la carta se mueve DENTRO del juego y se purgan en
    cuanto sale del juego (P1/A1). Un cambio de zona dentro del juego sigue
    renovando ``identidad_copia`` (ECL-006) y reiniciando "una vez por turno" (D3).
  * Expiran en los mismos puntos de turno que el Oro virtual: fin de turno,
    inicio del proximo turno del beneficiario ("hasta tu proximo turno") y
    nunca (permanente).
  * ``keywords_efectivas(inst)`` = keywords de la instancia + las concedidas.
  * ``tipo_efectivo(inst)`` = tipo impreso salvo una conversion vigente EN JUEGO.
  * Sin efectos temporales, el comportamiento es identico al previo.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import (  # noqa: E402
    CardInst, EFECTO_KEYWORDS, EFECTO_TIPO, EXP_FIN_TURNO, EXP_PERMANENTE,
    EXP_PROXIMO_TURNO, keywords_efectivas,
)
from myl.engine.keywords import KW_FURIA, KW_IMBLOQUEABLE  # noqa: E402

DB = CardDb.load()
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


def nueva(seed: int = 53) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 3, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def aliado_en_juego(g: Game, jugador: int = 0) -> CardInst:
    p = g.st.jugadores[jugador]
    c = next(c for c in p.castillo if DB.get(c.def_id).tipo is CardType.ALIADO)
    g.st.mover(c, Zone.LINEA_DEFENSA, razon="test", controlador=jugador)
    return c


hdr("E1  La instancia nace sin efectos y los accesores no cambian nada")
g = nueva()
c = aliado_en_juego(g)
chk("lista vacia por defecto", c.efectos_temporales == [], str(c.efectos_temporales))
chk("keywords_efectivas == texto_flags sin efectos",
    keywords_efectivas(c) == c.texto_flags, "")
chk("tipo_efectivo == tipo impreso sin efectos",
    g.st.tipo_efectivo(c) is CardType.ALIADO, "")
c2 = CardInst(uid=9999, def_id=c.def_id, owner=0, controller=None,
              zona=Zone.MANO)
chk("dos instancias no comparten la lista", c2.efectos_temporales is not c.efectos_temporales, "")

hdr("E2  Las keywords concedidas aparecen en keywords_efectivas")
g = nueva()
c = aliado_en_juego(g)
base = c.texto_flags
g.st.agregar_efecto_temporal(c, EFECTO_KEYWORDS, fuente=123,
                             expiracion=EXP_FIN_TURNO, flags=KW_FURIA)
chk("concede Furia", bool(keywords_efectivas(c) & KW_FURIA), "")
chk("conserva las impresas", (keywords_efectivas(c) & base) == base, "")
chk("no muta texto_flags de la instancia", c.texto_flags == base, "")
chk("es_con_furia lo ve (migrado)", g.es_con_furia(c), "")
g.st.agregar_efecto_temporal(c, EFECTO_KEYWORDS, fuente=124,
                             expiracion=EXP_FIN_TURNO, flags=KW_IMBLOQUEABLE)
chk("dos efectos se acumulan",
    bool(keywords_efectivas(c) & KW_FURIA) and bool(keywords_efectivas(c) & KW_IMBLOQUEABLE), "")
chk("es_imbloqueable lo ve (migrado)", g.es_imbloqueable(c), "")

hdr("E3  Purga: se conservan dentro del juego y se purgan al salir")
g = nueva()
c = aliado_en_juego(g)
g.st.agregar_efecto_temporal(c, EFECTO_KEYWORDS, expiracion=EXP_PERMANENTE,
                             flags=KW_FURIA)
ident = c.identidad_copia
g.st.mover(c, Zone.LINEA_ATAQUE, razon="test", controlador=0)
chk("mover dentro del juego conserva el efecto (ECL-008 P1)",
    len(c.efectos_temporales) == 1, str(c.efectos_temporales))
chk("...pero renueva identidad_copia (ECL-006 no cambia)",
    c.identidad_copia != ident, "")
g.st.mover(c, Zone.CEMENTERIO, razon="test")
chk("salir del juego purga", c.efectos_temporales == [], "")
chk("fuera del juego keywords_efectivas == texto_flags",
    keywords_efectivas(c) == c.texto_flags, "")
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test", controlador=0)
chk("al reentrar no reaparece", c.efectos_temporales == [], "")

hdr("E4  Purga por las rutas que no pasan por mover (robo, botar, mano)")
g = nueva()
c = aliado_en_juego(g)
g.st.agregar_efecto_temporal(c, EFECTO_KEYWORDS, expiracion=EXP_PERMANENTE,
                             flags=KW_FURIA)
g.st.mover(c, Zone.CASTILLO, index="tope", razon="test")
chk("al Castillo purga", c.efectos_temporales == [], "")
g.st.robar(0, 1)
chk("tras robarla sigue sin efectos", c.efectos_temporales == [], "")
# Efecto colocado a mano en una carta de Mano (fixture) se purga al robar.
g = nueva()
p = g.st.jugadores[0]
tope = p.castillo[0]
tope.efectos_temporales.append(object())
g.st.robar(0, 1)
chk("robo renueva copia y purga lo que hubiera",
    tope.efectos_temporales == [], "")

hdr("E5  Expiracion: fin de turno / hasta el proximo turno propio / permanente")
g = nueva()
c = aliado_en_juego(g, 0)
g.st.agregar_efecto_temporal(c, EFECTO_KEYWORDS, expiracion=EXP_FIN_TURNO,
                             flags=KW_FURIA)
g.st.agregar_efecto_temporal(c, EFECTO_KEYWORDS, expiracion=EXP_PROXIMO_TURNO,
                             jugador=0, flags=KW_IMBLOQUEABLE)
g.st.agregar_efecto_temporal(c, EFECTO_KEYWORDS, expiracion=EXP_PERMANENTE,
                             flags=KW_FURIA)
chk("3 efectos", len(c.efectos_temporales) == 3, "")
g.st.expirar_efectos_fin_turno()
claves = sorted(e.expiracion for e in c.efectos_temporales)
chk("el fin de turno quita solo el de fin de turno",
    claves == sorted([EXP_PROXIMO_TURNO, EXP_PERMANENTE]), str(claves))
g.st.registrar_inicio_turno_oro_virtual(1)
chk("el inicio de turno del RIVAL no expira 'hasta tu proximo turno'",
    any(e.expiracion == EXP_PROXIMO_TURNO for e in c.efectos_temporales), "")
g.st.registrar_inicio_turno_oro_virtual(0)
chk("el inicio de MI turno expira el 'hasta tu proximo turno'",
    [e.expiracion for e in c.efectos_temporales] == [EXP_PERMANENTE], "")
chk("el permanente sigue", bool(keywords_efectivas(c) & KW_FURIA), "")

hdr("E6  Expiracion integrada en el flujo real de turnos")
g = nueva()
turno_de = g.st.turno_de
c = aliado_en_juego(g, turno_de)
g.st.agregar_efecto_temporal(c, EFECTO_KEYWORDS, expiracion=EXP_FIN_TURNO,
                             flags=KW_FURIA)
g.st.agregar_efecto_temporal(c, EFECTO_KEYWORDS, expiracion=EXP_PROXIMO_TURNO,
                             jugador=turno_de, flags=KW_IMBLOQUEABLE)
g._concluir_efectos_de_turno()  # paso c (CP-056 / U2)
g._fase_final()
chk("tras _fase_final (fin + inicio del rival) cae el de fin de turno y queda el proximo",
    [e.expiracion for e in c.efectos_temporales] == [EXP_PROXIMO_TURNO],
    str(c.efectos_temporales))
g._concluir_efectos_de_turno()  # paso c (CP-056 / U2)
g._fase_final()
chk("tras el siguiente cambio de turno (vuelve a mi inicio) expira",
    c.efectos_temporales == [], str(c.efectos_temporales))

hdr("E7  tipo_efectivo solo respeta conversiones EN JUEGO")
g = nueva()
c = aliado_en_juego(g)
g.st.agregar_efecto_temporal(c, EFECTO_TIPO, expiracion=EXP_PERMANENTE,
                             tipo=CardType.ORO)
chk("en juego: tipo convertido", g.st.tipo_efectivo(c) is CardType.ORO, "")
chk("CardDef intacto", DB.get(c.def_id).tipo is CardType.ALIADO, "")
g.st.mover(c, Zone.MANO, razon="test")
chk("fuera del juego: tipo impreso", g.st.tipo_efectivo(c) is CardType.ALIADO, "")

hdr("E8  Validacion de entradas")
g = nueva()
c = aliado_en_juego(g)
for malo in ({"expiracion": "nunca_jamas"},
             {"expiracion": EXP_PROXIMO_TURNO, "jugador": None, "_sin_jugador": True}):
    try:
        kw = {k: v for k, v in malo.items() if not k.startswith("_")}
        if malo.get("_sin_jugador"):
            c.controller = None
        g.st.agregar_efecto_temporal(c, EFECTO_KEYWORDS, flags=KW_FURIA, **kw)
        chk(f"rechaza {malo}", False, "no lanzo")
    except Exception as exc:  # noqa: BLE001
        chk(f"rechaza {malo}", exc.__class__.__name__ in ("ErrorDeInvariante", "ValueError"),
            exc.__class__.__name__)

print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print("  - " + f)
    sys.exit(1)
print("OK: efectos_temporales, expiracion, purga y accesores efectivos")
