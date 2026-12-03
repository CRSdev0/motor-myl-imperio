"""D7-D16: las habilidades continuas, verificadas punto por punto del dictamen.

Este archivo comprueba UNA COSA POR RESPUESTA del dictamen 02. No una vaguely
"las continuas funcionan": cada bloque dice que pregunta del dictamen esta
cubierta, con el caso de prueba que el propio especialista escribio.

La razon de ser tan explicito es que estas reglas se parecen mucho entre si. Si
"2 Humanos + 2 Azi no cumple" y "3 Humanos si cumple" estan en el mismo test que
"el bonus desaparece al salir el Oro", un fallo dice "las continuas fallan" y no
dice cual. Y hay una tentacion permanente aqui: arrancar un +1 de Fuerza es
facil, y arranca el +5 equivocado es igual de facil de escribir.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402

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
        DB, seed=seed * 7, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def num(n: str):
    return next(x for x in DB.all() if str(x.numero).lstrip("0").zfill(3) == n)


def poner(g: Game, jug: int, def_id: int, zona: Zone, rival: bool = False) -> CardInst:
    """Coloca una carta REAL en una zona, sin pasar por el coste ni por el turno."""
    dueno = jug
    p = g.st.jugadores[dueno]
    inst = CardInst(uid=g.st.nuevo_uid(), def_id=def_id, owner=dueno, controller=dueno,
                    zona=zona, texto_flags=DB.get(def_id).texto_flags)
    p.zona(zona).append(inst)
    return inst


def aliado_de_raza(g: Game, jug: int, raza: str, fuerza: int = 3) -> CardInst | None:
    """Un Aliado REAL de la raza pedida, para no inventarse cartas de prueba."""
    objetivo = F.de_raza(raza)
    ctx = F.Contexto(nombre_referencia="")
    for d in DB.all():
        if d.tipo is CardType.ALIADO and objetivo(d, ctx) and d.fuerza:
            return poner(g, jug, d.id, Zone.LINEA_DEFENSA)
    return None


def oro_normal(g: Game, jug: int) -> CardInst:
    """Un Oro real cualquiera, de los que no son Azi."""
    return poner(g, jug, next(x.id for x in DB.by_type(CardType.ORO)), Zone.RESERVA_ORO)


def oro_azi_en_juego(g: Game, jug: int) -> CardInst | None:
    """Un Oro REAL que ya es Azi.

    Y hay que decir aqui algo incomodo: en el pool canonico de 200 cartas NO
    EXISTE ningun Oro que sea Azi. La raza se declara de dos formas, el icono
    impreso y la clausula "Se considera X en todas las Zonas", y ningun Oro
    tiene ninguna de las dos. Asi que esta funcion devuelve None, y el test lo
    comprueba en vez de disimularlo.

    D10.2 del dictamen menciona tres mecanismos, y solo uno es real aqui:

    1. "contiene Azi en el nombre (Escamas de Azi)" -> NO SE IMPLEMENTA, y es
       una decisionorrecta. #175 Escamas de Azi es un Oro que lleva el nombre
       del PERSONAJE Azi, como Cain o Seth; su texto habla de "una carta Azi" y
       de "Aliados Azi", pero nunca dice de si mismo que sea Azi. Inferir la
       raza por el nombre inventaria un sistema de razas que el juego no tiene, y
       el fallo seria invisible: la carta simplemente contaria de mas.
    2. "su texto dice Se considera Azi" -> IMPLEMENTADO, pero ningun Oro lo
       cumple.
    3. "un estado temporal de Oro Azi (Zahhak #067)" -> la carta #067 NO EXISTE
       en la base de datos, y la conversion de un Oro a Azi todavia no esta en el
       motor.

    La consecuencia es que la continua de Dagon esta CORRECTAMENTE implementada y
    a la vez INERTE en este pool: sin ninguna carta que convierta un Oro en Azi,
    cuenta cero siempre. Marcarlo como carta completa seria mentir.
    """
    from myl.engine.keywords import KW_AZI

    for d in DB.all():
        if d.tipo is CardType.ORO and (d.texto_flags & KW_AZI):
            return poner(g, jug, d.id, Zone.RESERVA_ORO)
    return None


# ==================================================================
hdr("D7.3  'tus Aliados' = los que CONTROLAS, no los que te pertenecen")
g = nueva()
trono = poner(g, 0, num("026").id, Zone.RESERVA_ORO)
x1 = aliado_de_raza(g, 0, "guerrero")
x2 = aliado_de_raza(g, 0, "guerrero")
x3 = aliado_de_raza(g, 0, "guerrero")
chk("3 Aliados propios activan la continua de P0",
    any(a.clave == "cont:trono_3_raza" for a in C.auras_de(g, 0)))
f_con = g.fuerza_efectiva(x1)
# un Aliado de P0 va a la Linea de Defensa de P1: lo controla P1
g.st.mover(x3, Zone.LINEA_DEFENSA, razon="prueba_control")
x3.controller = 1
g.st.jugadores[0].linea_defensa.remove(x3)
g.st.jugadores[1].linea_defensa.append(x3)
chk("con solo 2 Aliados controlados la continua de P0 se apaga",
    not C.auras_de(g, 0), f"auras={[a.clave for a in C.auras_de(g, 0)]}")
chk("y el Aliado que se fue recupera su Fuerza",
    g.fuerza_efectiva(x1) == f_con - 1, f"{f_con} -> {g.fuerza_efectiva(x1)}")
chk("el Aliado traspasado NO recibe la aura de P0 (lo controla P1)",
    not C.tiene_keyword_por_aura(g, x3, "indestructible")
    and C.fuerza_de_aura(
        g, C.Aura(clave="x", fuente_uid=1, jugador=0, texto="", fuerza=1), x3) == 1,
    "el ambito se evalua sobre el controlador de la carta")

# ==================================================================
hdr("D9.1 / D9.3  Libro de Enoc en Oro Pagado: +1 Fuerza e Indestructible")
g = nueva()
eno = poner(g, 0, num("045").id, Zone.RESERVA_ORO)
ali = aliado_de_raza(g, 0, "guerrero")
chk("en la RESERVA la continua del Oro Pagado NO esta activa",
    not C.auras_de(g, 0), f"auras={[a.clave for a in C.auras_de(g, 0)]}")
f0 = g.fuerza_efectiva(ali)
chk("y el Aliado NO es Indestructible", not g.es_indestructible(ali))

# Moverlo al Oro Pagado: es la misma carta, cambia su zona, y la continua cambia.
g.st.mover(eno, Zone.ORO_PAGADO, razon="pago")
chk("al moverlo al ORO PAGADO la continua se activa",
    any(a.clave == "cont:eno_oro_pagado" for a in C.auras_de(g, 0)),
    f"auras={[a.clave for a in C.auras_de(g, 0)]}")
chk("el Aliado gana +1 de Fuerza", g.fuerza_efectiva(ali) == f0 + 1,
    f"{f0} -> {g.fuerza_efectiva(ali)}")
chk("y gana Indestructible", g.es_indestructible(ali))
# D9.1 dice que funciona EXACTAMENTE igual que la impresa: se comprueba que la
# destruccion en masa lo respeta igual que a una keyword impresa.
g2 = nueva()
eno2 = poner(g2, 0, num("045").id, Zone.ORO_PAGADO)
a2 = aliado_de_raza(g2, 0, "guerrero")
a2.turno_entrada_juego = g2.st.turno - 1
n_antes = len(g2.st.jugadores[0].linea_defensa)
from myl.engine.efectos import destruir_en as _dest_en
_dest_en(g2, 0, a="propio", filtro=F.de_raza("guerrero"), zona=Zone.LINEA_DEFENSA)
chk("la destruccion en masa respeta la Indestructible OTORGADA (D9.1)",
    a2.zona is Zone.LINEA_DEFENSA and len(g2.st.jugadores[0].linea_defensa) == n_antes,
    f"{a2.zona.value} n={n_antes}->{len(g2.st.jugadores[0].linea_defensa)}")

# Y al salir del Oro Pagado, el efecto desaparece: no hay estado que limpiar.
g.st.mover(eno, Zone.CEMENTERIO, razon="prueba")
chk("al salir del Oro Pagado la continua se apaga sola",
    not C.auras_de(g, 0), f"auras={[a.clave for a in C.auras_de(g, 0)]}")
chk("y el Aliado pierde el +1 y la Indestructible",
    g.fuerza_efectiva(ali) == f0 and not g.es_indestructible(ali))

# ==================================================================
hdr("D10.1 / D10.2 / D10.3 / D10.4  Dagon: 2 de Fuerza por cada Oro Azi")
g = nueva()
dagon = poner(g, 0, num("073").id, Zone.LINEA_DEFENSA)
f_impresa = DB.get(num("073").id).fuerza
chk("sin Oros Azi, Dagon tiene su Fuerza impresa",
    g.fuerza_efectiva(dagon) == f_impresa, f"{g.fuerza_efectiva(dagon)} vs {f_impresa}")

# D10.2, mecanismo 1: por nombre. NO se implementa, y el test lo fija.
oro_175 = next(d for d in DB.all() if str(d.numero).lstrip("0") == "175")
chk("#175 Escamas de Azi es un Oro real del pool", oro_175.tipo is CardType.ORO)
poner(g, 0, oro_175.id, Zone.RESERVA_ORO)
chk("y NO cuenta como Oro Azi: su nombre es el del personaje, no una raza",
    g.fuerza_efectiva(dagon) == f_impresa,
    f"{g.fuerza_efectiva(dagon)} vs {f_impresa}")
chk("su texto nunca dice de si mismo que sea Azi",
    "se considera azi" not in " ".join((oro_175.habilidad or "").split()).lower(),
    "si lo dice")

# D10.2, mecanismos 2 y 3: no hay ninguna carta del pool que los habilite, y eso
# hay que comprobarlo, no suponerlo.
chk("ningun Oro del pool se declara Azi por texto",
    oro_azi_en_juego(g, 0) is None, "ha aparecido uno: revisa este test")
chk("ningun Oro del pool tiene la raza Azi por ninguna via",
    not any(d.tipo is CardType.ORO and "azi" in F.razas_de(d) for d in DB.all()))
chk("y la carta que el dictamen cita como fuente de Oro Azi no existe",
    not any("zahhak" in d.nombre.lower() for d in DB.all()), "#067 Zahhak aparece")
print("  [AVISO] La continua de Dagon esta INERTE en este pool: cuenta 0 siempre.")
print("           No se marca como carta completa por eso.")

# La multiplicacion "2 por cada X" se prueba con un contador sustituto, porque
# la rama POSITIVA es inalcanzable con cartas reales (ver arriba). Lo que se
# verifica aqui es la aritmetica del motor, no la existencia de la carta.
def _contador_falso(_g, _j, _raza, _zonas):
    return 3

C.CONTADORES["oro_raza_falso"] = _contador_falso
aura = C.Aura(clave="x", fuente_uid=1, jugador=0, texto="")
C._aplicar_efecto(aura, {"tipo": "fuerza_por", "valor": 2,
                         "contar": {"tipo": "oro_raza_falso", "raza": "azi"}})
chk("un contador que devuelve 3 aporta 3 x 2 = 6 de Fuerza",
    C.fuerza_de_aura(g, aura, dagon) == 6, str(C.fuerza_de_aura(g, aura, dagon)))
del C.CONTADORES["oro_raza_falso"]

# Y el contador REAL, sobre cartas reales, da cero: que es el dato real del pool.
g2 = nueva()
for _ in range(3):
    oro_normal(g2, 0)
chk("el contador real de Oros Azi da 0 con 3 Oros normales del pool",
    C.contar_oro_raza(g2, 0, "azi", C.ZONAS_ORO_EN_JUEGO) == 0,
    str(C.contar_oro_raza(g2, 0, "azi", C.ZONAS_ORO_EN_JUEGO)))
chk("y el ambito de Dagon es solo_fuente: no reparte su bonus a otros Aliados",
    C.auras_de(g2, 0) == [] or all(
        a.ambito == "solo_fuente" for a in C.auras_de(g2, 0)), "ambito inesperado")

# D10.2: un Oro NORMAL no cuenta, aunque su dueno controle un Aliado Azi.
g = nueva()
dagon = poner(g, 0, num("073").id, Zone.LINEA_DEFENSA)
oro_normal(g, 0)
oro_normal(g, 0)
chk("D10.2 Oros que no son Azi no cuentan aunque controles un Aliado Azi",
    g.fuerza_efectiva(dagon) == f_impresa,
    f"{g.fuerza_efectiva(dagon)} vs {f_impresa}")

# ==================================================================
hdr("D16.1 / D16.3  Dos fuentes identicas se SUMAN (no es 'el mayor valor')")
g = nueva()
t1 = poner(g, 0, num("026").id, Zone.RESERVA_ORO)
ali = aliado_de_raza(g, 0, "guerrero")
for _ in range(2):
    aliado_de_raza(g, 0, "guerrero")
aliado_de_raza(g, 0, "guerrero")
# una segunda fuente +1, de OTRO tipo de carta, para no depender de 2 Tronos
f_1 = g.fuerza_efectiva(ali)
chk("una sola fuente +1", f_1 == DB.get(ali.def_id).fuerza + 1, f"{f_1}")
extra = C.Aura(clave="x", fuente_uid=1, jugador=0, texto="", fuerza=1)
base = DB.get(ali.def_id).fuerza
a_mas1 = C.Aura(clave="a", fuente_uid=1, jugador=0, texto="", fuerza=1)
a_mas2 = C.Aura(clave="b", fuente_uid=2, jugador=0, texto="", fuerza=2)
chk("dos auras de +1 y +2 suman 3 sobre el Aliado (D16.3: es una SUMA)",
    C.fuerza_de_aura(g, a_mas1, ali) + C.fuerza_de_aura(g, a_mas2, ali) == base + 1 + 2 - base,
    f"base={base}")
chk("y NO es un maximo: el total es 3, no 2",
    max(C.fuerza_de_aura(g, a_mas1, ali), C.fuerza_de_aura(g, a_mas2, ali)) == 2)
# Dos Tronos del Dragón de verdad: dos copias de la MISMA carta.
g = nueva()
poner(g, 0, num("026").id, Zone.RESERVA_ORO)
t2 = poner(g, 0, num("026").id, Zone.RESERVA_ORO)
for _ in range(3):
    aliado_de_raza(g, 0, "guerrero")
ali = aliado_de_raza(g, 0, "guerrero")
fuentes = [a for a in C.auras_de(g, 0) if a.clave == "cont:trono_3_raza"]
chk("dos copias de Trono del Dragon producen DOS auras", len(fuentes) == 2, str(len(fuentes)))
chk("y el Aliado gana +2, no +1 (D16.1: se acumulan)",
    g.fuerza_efectiva(ali) == DB.get(ali.def_id).fuerza + 2,
    f"{g.fuerza_efectiva(ali)} vs {DB.get(ali.def_id).fuerza + 2}")

# ==================================================================
hdr("D15.1 / D15.2  No hay paso de recalculo: se consulta al instante")
# D15.2 dice que no hay paso de recalculo: la Fuerza se consulta cuando se
# necesita. La prueba es que un cambio de estado se refleja en la SIGUIENTE
# consulta sin que nadie llame a ningun refresh. Se usa el Trono del Dragon
# porque su condicion (3 Aliados de una misma raza) se puede cambiar con cartas
# REALES, que es justo lo que no se puede con la de Dagon (ver D10.2).
g = nueva()
poner(g, 0, num("026").id, Zone.RESERVA_ORO)
a1 = aliado_de_raza(g, 0, "guerrero")
aliado_de_raza(g, 0, "guerrero")
f_antes = g.fuerza_efectiva(a1)
chk("con 2 Aliados de la misma raza no hay bonus",
    f_antes == DB.get(a1.def_id).fuerza, str(f_antes))
aliado_de_raza(g, 0, "guerrero")          # el tercero: la condicion se cumple
f_despues = g.fuerza_efectiva(a1)
chk("al meter un tercero, la MISMA carta consultada de nuevo ya vale +1",
    f_despues == f_antes + 1, f"{f_antes} -> {f_despues}")
chk("sin ninguna llamada a refresh que lo provoque",
    f_despues == DB.get(a1.def_id).fuerza + 1, str(f_despues))
# Y al quitarlo, desaparece igual de inmediato (D15.3: en el instante de la
# mutacion, no al final de la fase).
a3 = g.st.jugadores[0].linea_defensa[-1]
g.st.mover(a3, Zone.CEMENTERIO, razon="prueba")
chk("y al sacarlo de juego el bonus desaparece en la siguiente consulta",
    g.fuerza_efectiva(a1) == f_antes, str(g.fuerza_efectiva(a1)))

# ==================================================================
hdr("D7.2  Default conservador: la FUERZA es general, la proteccion solo al atacar")
# D7.2 quedo NO DETERMINADO POR EL DAR. Lo que se implemento, y que este test
# fija, es: +1 de Fuerza a TODOS tus Aliados, y la proteccion de habilidades
# fuera del juego SOLO mientras atacan. Si la Fe de Erratas lo resuelve al reves,
# este test es el que hay que cambiar, y por eso esta escrito.
g = nueva()
trono = poner(g, 0, num("026").id, Zone.RESERVA_ORO)
for _ in range(3):
    aliado_de_raza(g, 0, "guerrero")
ali_def = aliado_de_raza(g, 0, "guerrero")
chk("un Aliado que NO ataca recibe igualmente el +1 de Fuerza",
    g.fuerza_efectiva(ali_def) == DB.get(ali_def.def_id).fuerza + 1,
    str(g.fuerza_efectiva(ali_def)))
chk("pero NO esta protegido de habilidades fuera del juego",
    not C.es_inmune_fuera_del_juego(g, ali_def))
g.st.mover(ali_def, Zone.LINEA_ATAQUE, razon="declarar_ataque")
chk("al estar en la Linea de Ataque SI esta protegido",
    C.es_inmune_fuera_del_juego(g, ali_def))
g.st.mover(ali_def, Zone.LINEA_DEFENSA, razon="fin_combate")
chk("al volver a la Linea de Defensa pierde la proteccion",
    not C.es_inmune_fuera_del_juego(g, ali_def))

# El caso histórico D7.1 se revisa por separado: la condición agrupa por raza,
# no suma razas distintas. Esta es evidencia del comportamiento implementado;
# la atribución retrospectiva del especialista no es un dictamen oficial.
hdr("D7.1  Dos grupos de dos no forman un grupo de tres")
g = nueva()
poner(g, 0, num("026").id, Zone.RESERVA_ORO)
aliado_de_raza(g, 0, "guerrero")
aliado_de_raza(g, 0, "guerrero")
aliado_de_raza(g, 0, "sombra")
aliado_de_raza(g, 0, "sombra")
chk("2 Guerreros + 2 Sombras no cumplen tres de una misma raza",
    not any(a.clave == "cont:trono_3_raza" for a in C.auras_de(g, 0)))
aliado_de_raza(g, 0, "guerrero")
chk("el tercer Guerrero sí cumple su grupo, sin sumar las Sombras",
    any(a.clave == "cont:trono_3_raza" for a in C.auras_de(g, 0)))

# D20.1-D20.3: cada Aliado multirracial aporta a todas sus razas; el orden
# impreso no tiene precedencia y la consulta no se restringe a la primera.
hdr("D20.1-D20.3  Custodios cuenta en sus tres razas para Trono")
g = nueva()
poner(g, 0, num("026").id, Zone.RESERVA_ORO)
caballero = aliado_de_raza(g, 0, "caballero")
aliado_de_raza(g, 0, "caballero")
custodios = num("245")
chk("#245 Custodios es un Aliado del conjunto probado",
    custodios.tipo is CardType.ALIADO, str(custodios.tipo))
razas_custodios = set(F.razas_de(custodios))
chk("Custodios mantiene las tres razas declaradas como conjunto",
    {"caballero", "guerrero", "heroe"}.issubset(razas_custodios),
    str(sorted(razas_custodios)))
poner(g, 0, custodios.id, Zone.LINEA_DEFENSA)
for raza in ("caballero", "guerrero", "heroe"):
    filtro_raza = F.de_raza(raza)
    chk(f"Custodios satisface el filtro {raza}",
        filtro_raza(custodios, F.Contexto(nombre_referencia="")), raza)
chk("dos Caballeros y Custodios activan el grupo Caballero de Trono",
    any(a.clave == "cont:trono_3_raza" for a in C.auras_de(g, 0)),
    f"fuerza={g.fuerza_efectiva(caballero)}")

# D22.2: una carta que no es Aliado no completa el umbral aunque esté en juego.
hdr("D22.2  Un Tótem no se suma como Aliado para Trono")
g = nueva()
poner(g, 0, num("026").id, Zone.RESERVA_ORO)
aliado_de_raza(g, 0, "dragon")
aliado_de_raza(g, 0, "dragon")
totem = next(d for d in DB.all() if d.tipo is CardType.TOTEM)
poner(g, 0, totem.id, Zone.LINEA_APOYO)
chk("dos Aliados Dragón y un Tótem no alcanzan tres Aliados Dragon",
    not any(a.clave == "cont:trono_3_raza" for a in C.auras_de(g, 0)),
    totem.nombre)

# ==================================================================
hdr("Robustez: una condicion o un efecto desconocido NO se inventa")
g = nueva()
d = C._Declaracion(clave="mala", texto="x",
                   condiciones=[{"tipo": "no_existe", "n": 1}],
                   efectos=[{"tipo": "fuerza", "valor": 99}])
chk("una condicion desconocida desactiva la aura, no la da por cumplida",
    not C._cumple(g, 0, 1, d.condiciones))
chk("y queda registrado en el log (no es un fallo silencioso)",
    any(e.tipo == "continua_condicion_desconocida" for e in g.st.log.events))
aura = C.Aura(clave="x", fuente_uid=1, jugador=0, texto="")
C._aplicar_efecto(aura, {"tipo": "efecto_inventado", "valor": 5})
chk("un efecto desconocido se ignora en silencio (el programa se marca incompleto)",
    aura.fuerza == 0 and not aura.keywords)

# ==================================================================
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print("  - " + f)
    sys.exit(1)
print("OK: las continuas cumplen el dictamen 02")
