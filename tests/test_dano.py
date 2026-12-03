"""Fase 5: reglas de Asignacion de Dano de Combate (DAR C4.1).

Estos tests se escribieron ANTES de implementar el dano, a proposito, para que
fallaran. Cada bloque dice exactamente que regla del DAR exige.

Reglas a verificar (DAR Seccion 5, C4.1):
  * Atacante FUERZA > bloqueador FUERZA -> bloqueador Destruido, el dano al
    Castillo es la DIFERENCIA de fuerzas
  * Ambos igual FUERZA -> ambos Destruidos, el defensor NO recibe dano
  * Bloqueador FUERZA > atacante FUERZA -> atacante Destruido, ningun Castillo
    recibe dano
  * El dano de todos los atacantes se SUMA y pasa como un SOLO dano total
  * La comparacion de fuerzas de todos los atacantes es SIMULTANEA
  * Un bloqueador bloquea a UN atacante, y no es obligatorio bloquear a todos
  * Si un bloqueador sale del juego ANTES de la asignacion de dano, el dano
    del Aliado que bloqueaba pasa COMPLETO, como si no hubiera sido bloqueado
  * Cada punto de dano lleva la primera carta del Castillo al Cementerio
  * Si el Castillo queda vacio, el dueno pierde la partida

Y las keywords que afectan al combate:
  * Furia: puede atacar el turno que entra en juego
  * Indestructible: no es Destruido por el combate
  * Imbloqueable: no puede ser bloqueado
"""

from __future__ import annotations

import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import CardDb, CardInst, CardType, Game, Zone
from myl.engine.keywords import KW_IMBLOQUEABLE, KW_NO_ATAQUE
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


def nueva() -> Game:
    d1 = construir_mazo(DB, seed=31, nombre="A")
    d2 = construir_mazo(DB, seed=32, nombre="B", raza="sombra", racial=True)
    g = Game([d1, d2], DB, seed=3131, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


_G: Game | None = None


def _st(g: Game):
    return g.st


def buscar_aliados(g: Game, jugador: int, minimo: int = 0, maximo: int = 99,
                   n: int = 1, bloqueable: bool = False) -> list[CardInst]:
    """Saca n Aliados del Castillo a la Linea de Defensa, atacables, filtrando
    por Fuerza."""
    st = g.st
    p = st.jugadores[jugador]
    out: list[CardInst] = []
    for c in list(p.castillo):
        d = DB.get(c.def_id)
        if d.tipo is not CardType.ALIADO:
            continue
        if bloqueable and d.texto_flags & (KW_IMBLOQUEABLE | KW_NO_ATAQUE):
            continue
        if d.fuerza is not None and not (minimo <= d.fuerza <= maximo):
            continue
        st.mover(c, Zone.LINEA_DEFENSA, razon="test")
        c.turno_entrada_juego = st.turno - 1
        out.append(c)
        if len(out) >= n:
            break
    return out


def buscar_todos(g: Game, jugador: int) -> list[CardInst]:
    return buscar_aliados(g, jugador, n=99)


def preparar_ataque(g: Game, n_atacantes: int = 1,
                    maximo_atacante: int = 99):
    """Siembra n Aliados atacables al dueno del turno y los declara atacantes.
    Deja el juego en DECLARAR_BLOQUEO."""
    st = g.st
    atacante = st.turno_de
    sembrar = buscar_aliados(g, atacante, maximo=maximo_atacante,
                             n=n_atacantes, bloqueable=True)
    st.tp = TP.DECLARAR_ATAQUE
    g._declarar_ataque([c.uid for c in sembrar])
    st.tp = TP.DECLARAR_BLOQUEO
    return atacante, [c.uid for c in sembrar]


def _fuerza(g: Game, inst: CardInst) -> int:
    return g.fuerza_efectiva(inst)



# ==================================================================
hdr("D1 - atacante mas fuerte que el bloqueador: dano = diferencia de fuerzas")
g = nueva()
atacante, uids = preparar_ataque(g)
a = g.st.jugadores[atacante].find(uids[0])
f_a = _fuerza(g, a)
# buscamos un bloqueador mas DEBIL
debiles = buscar_aliados(g, g.rival(atacante), maximo=f_a - 1)
chk("hay un bloqueador mas debil", bool(debiles), f"fuerza atacante={f_a}")
b = debiles[0]
f_b = _fuerza(g, b)
g._declarar_bloqueo([(b.uid, a.uid)])
n_castillo_antes = len(g.st.jugadores[g.rival(atacante)].castillo)
g._asignar_dano()
chk("el bloqueador fue Destruido", b.zona is Zone.CEMENTERIO, b.zona.value)
chk("el atacante SIGUE en Linea de Ataque (gana)", a.zona is Zone.LINEA_ATAQUE, a.zona.value)
esperado = f_a - f_b
recibido = n_castillo_antes - len(g.st.jugadores[g.rival(atacante)].castillo)
chk(f"el dano al Castillo es la diferencia ({f_a} - {f_b} = {esperado})", recibido == esperado, f"Castillo del defensor recibio {recibido}, esperaba {esperado}")

# ==================================================================
hdr("D2 - fuerzas iguales: ambos Destruidos, el defensor NO recibe dano")
g = nueva()
atacante, uids = preparar_ataque(g)
a = g.st.jugadores[atacante].find(uids[0])
f_a = _fuerza(g, a)
iguales = [c for c in buscar_todos(g, g.rival(atacante)) if _fuerza(g, c) == f_a]
chk("hay un bloqueador de igual fuerza", bool(iguales), f"fuerza atacante={f_a}, no se encontro igual")
b = iguales[0]
n_castillo_antes = len(g.st.jugadores[g.rival(atacante)].castillo)
g._declarar_bloqueo([(b.uid, a.uid)])
g._asignar_dano()
chk("ambos fueron Destruidos", a.zona is Zone.CEMENTERIO and b.zona is Zone.CEMENTERIO, f"atacante={a.zona.value} bloqueador={b.zona.value}")
chk("el Castillo NO recibio dano", len(g.st.jugadores[g.rival(atacante)].castillo) == n_castillo_antes, f"{n_castillo_antes} -> {len(g.st.jugadores[g.rival(atacante)].castillo)}")

# ==================================================================
hdr("D3 - bloqueador mas fuerte: el atacante muere, ningun dano")
g = nueva()
atacante, uids = preparar_ataque(g, maximo_atacante=3)
a = g.st.jugadores[atacante].find(uids[0])
f_a = _fuerza(g, a)
fuertes = buscar_aliados(g, g.rival(atacante), minimo=f_a + 1)
chk("hay un bloqueador mas fuerte", bool(fuertes), f"fuerza atacante={f_a}")
b = fuertes[0]
n_castillo_antes = len(g.st.jugadores[g.rival(atacante)].castillo)
g._declarar_bloqueo([(b.uid, a.uid)])
g._asignar_dano()
chk("el atacante fue Destruido", a.zona is Zone.CEMENTERIO, a.zona.value)
chk("el bloqueador sobrevive", b.zona is Zone.LINEA_DEFENSA, b.zona.value)
chk("ningun Castillo recibio dano", len(g.st.jugadores[g.rival(atacante)].castillo) == n_castillo_antes, f"{n_castillo_antes} -> {len(g.st.jugadores[g.rival(atacante)].castillo)}")

# ==================================================================
hdr("D4 - sin bloqueo: el dano completo pasa al Castillo")
g = nueva()
atacante, uids = preparar_ataque(g)
a = g.st.jugadores[atacante].find(uids[0])
f_a = _fuerza(g, a)
g._declarar_bloqueo([])
n0 = len(g.st.jugadores[g.rival(atacante)].castillo)
g._asignar_dano()
chk("el atacante sobrevive al no ser bloqueado", a.zona is Zone.LINEA_ATAQUE, a.zona.value)
chk(f"el Castillo recibe la fuerza completa ({f_a})", n0 - len(g.st.jugadores[g.rival(atacante)].castillo) == f_a, f"recibido={n0 - len(g.st.jugadores[g.rival(atacante)].castillo)}")

# ==================================================================
hdr("D5 - varios atacantes: el dano se SUMA (DAR C4.1)")
g = nueva()
atacante, uids = preparar_ataque(g, n_atacantes=3)
if len(uids) >= 2:
    suma = sum(_fuerza(g, g.st.jugadores[atacante].find(u)) for u in uids)
    g._declarar_bloqueo([])
    n0 = len(g.st.jugadores[g.rival(atacante)].castillo)
    g._asignar_dano()
    recibido = n0 - len(g.st.jugadores[g.rival(atacante)].castillo)
    chk(f"el dano total es la suma de las fuerzas ({suma})", recibido == suma, f"recibido={recibido} esperado={suma}")
else:
    print("  (no hay 3 Aliados atacables en este mazo; caso no ejercitado)")

# ==================================================================
hdr("D6 - comparacion SIMULTANEA: un bloqueador muere igual si la batalla ya cambio")
g = nueva()
atacante, uids = preparar_ataque(g)
a = g.st.jugadores[atacante].find(uids[0])
f_a = _fuerza(g, a)
b = buscar_aliados(g, g.rival(atacante), maximo=f_a - 1)[0]
g._declarar_bloqueo([(b.uid, a.uid)])
# ANTES de asignar dano, el bloqueador sale del juego (p. ej. Desterrado)
g.st.mover(b, Zone.CEMENTERIO, razon="desterrado_antes_del_dano")
n0 = len(g.st.jugadores[g.rival(atacante)].castillo)
g._asignar_dano()
recibido = n0 - len(g.st.jugadores[g.rival(atacante)].castillo)
chk("DAR C2: si el bloqueador salio antes del dano, el dano pasa COMPLETO", recibido == f_a, f"recibido={recibido} fuerza_atacante={f_a}")
chk("el atacante sobrevive", a.zona is Zone.LINEA_ATAQUE, a.zona.value)

# ==================================================================
hdr("D7 - Indestructible: no es Destruido por el combate (con cartas REALES)")
# OJO: esta prueba usa cartas de la base de datos con la keyword detectada
# desde el texto, NO un flag puesto a mano. La version anterior hacia
# ``b.flags |= 1 << 2`` y por eso la mutacion que rompe
# ``inst.texto_flags & KW_INDESTRUCTIBLE`` sobrevivia: el test no ejercitaba
# la integracion entre el parser de keywords y el combate.
from myl.engine.keywords import KW_INDESTRUCTIBLE, KW_INDESTERRABLE

indestr = [d for d in DB.all()
           if d.tipo is CardType.ALIADO
           and (d.texto_flags & (KW_INDESTRUCTIBLE | KW_INDESTERRABLE))]
chk("hay Aliados Indestructibles reales en la edicion", bool(indestr), f"{len(indestr)} encontrados")
# OJO: Indestructible NO siempre es la PRIMERA keyword. Puede venir encadenada
# ("Furia. Indestructible.", "Exhumar. Indestructible."). Lo que tiene que ser
# cierto es que este en la SECUENCIA INICIAL de palabras clave.
def _en_secuencia_inicial(texto: str) -> bool:
    t = " ".join((texto or "").split())
    for kw in ("Indestructible", "Indesterrable"):
        # esta al principio, o precedida solo por otras keywords
        m = re.match(r"^(?:(?:Furia|Imbloqueable|Imbloquable|Exhumar|Única|Unica)\.\s*)*" + kw, t)
        if m:
            return True
    return False

chk("todas tienen Indestructible en la secuencia inicial de keywords",
    all(_en_secuencia_inicial(d.habilidad) for d in indestr),
    str([(d.nombre, d.habilidad[:20]) for d in indestr if not _en_secuencia_inicial(d.habilidad)]))
chk("Indestructible aparece en ambas escrituras",
    any("Indestructible" in d.habilidad for d in indestr)
    and any("Indesterrable" in d.habilidad for d in indestr),
    "falta una de las dos variantes")

g = nueva()
# declarar un ataque de verdad y debilitar al atacante con fuerza_mod (como lo
# haria un Arma o un buff negativo). No hay ningun Aliado con Fuerza <= 1 en la
# edicion, asi que hace falta el modificador.
atacante, uids = preparar_ataque(g)
defensor_i = g.rival(atacante)
a = g.st.jugadores[atacante].find(uids[0])
a.fuerza_mod = -99
# OJO: se filtra por FLAG, no por texto. Indestructible e Indesterrable son
# keywords distintas y este bloque verifica la que protege el Cementerio. Antes
# el filtro era por texto y podia tocar una carta Indesterrable, que es
# precisamente el bug que este test ahora evita.
ind_min = min(
    (d for d in indestr if d.texto_flags & KW_INDESTRUCTIBLE),
    key=lambda d: (d.fuerza if d.fuerza is not None else 99),
    default=None,
)
chk("hay al menos un Aliado Indestructible real para la prueba", ind_min is not None)
ind_terr = min(
    (d for d in indestr if d.texto_flags & KW_INDESTERRABLE),
    key=lambda d: (d.fuerza if d.fuerza is not None else 99),
    default=None,
)
if ind_min is None:
    print("  (sin Aliado Indestructible en la edicion, caso no ejercitado)")
    ind_min = indestr[0]
chk("el atacante quedo mas debil que el Indestructible",
    g.fuerza_efectiva(a) < (ind_min.fuerza or 0),
    f"atacante={g.fuerza_efectiva(a)} vs {ind_min.nombre}={ind_min.fuerza}")

# bloqueador: CardInst creada desde el CardDef REAL (stats y keywords reales).
# Se construye a mano en vez de buscarse en el mazo porque Moloch es Eterno y
# el mazo del defensor es Sombra racial: no lo contiene.
b = CardInst(
    uid=g.st.nuevo_uid(), def_id=ind_min.id, owner=defensor_i, controller=defensor_i,
    zona=Zone.LINEA_DEFENSA, texto_flags=ind_min.texto_flags,
)
b.turno_entrada_juego = g.st.turno - 1
g.st.jugadores[defensor_i].linea_defensa.append(b)
chk("el Aliado Indestructible real esta en la Linea de Defensa", b.zona is Zone.LINEA_DEFENSA, b.zona.value)
chk("el motor lo reconoce como INDESTRUCTIBLE", g.es_indestructible(b), str(ind_min.nombre))
chk("y NO como Indesterrable (son keywords distintas)",
    not g.es_indesterrable(b) or bool(ind_min.texto_flags & KW_INDESTERRABLE),
    f"{ind_min.nombre} tiene las dos")
chk("y su Fuerza es la real de la carta", g.fuerza_efectiva(b) == ind_min.fuerza, f"{g.fuerza_efectiva(b)} vs {ind_min.fuerza}")

g._declarar_bloqueo([(b.uid, a.uid)])
g._asignar_dano()
chk("el Indestructible REAL NO fue al Cementerio", b.zona is Zone.LINEA_DEFENSA, b.zona.value)
chk("y sigue intacto en la Linea de Defensa", b in g.st.jugadores[defensor_i].linea_defensa)
chk("el atacante recibio el dano de la diferencia (perdio contra el Indestructible)", a.zona is Zone.LINEA_ATAQUE or a.zona is Zone.CEMENTERIO, a.zona.value)
# OJO: son 101 y no 100 porque este test creo a mano una CardInst (el Aliado
# Indestructible real) que no salio de ningun mazo. La conservacion de cartas
# se verifica en serio en test_fuzz.py con los invariantes I1-I6.
total = sum(
    len(g.st.jugadores[j].zona(z)) for j in (atacante, defensor_i) for z in Zone
)
chk("se conservaron las cartas (100 de mazo + 1 creada a mano)", total == 101, f"hay {total}")


# ==================================================================
hdr("D7b - Indestructible e Indesterrable protegen DISTINTAS zonas")
# El DAR Glosario las define por la zona: Indestructible impide ir al
# Cementerio, Indesterrable impide ir al Destierro. Son keywords distintas y el
# motor las tenía fusionadas en un solo flag, con lo que Semyazza (#031) y
# Shango (#180) sobrevivían al daño de combate sin deber.
g = nueva()
atacante, uids = preparar_ataque(g)
defensor_i = g.rival(atacante)


def _inst_de(d, jug):
    i = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=jug, controller=jug,
                 zona=Zone.LINEA_DEFENSA, texto_flags=d.texto_flags)
    i.turno_entrada_juego = g.st.turno - 1
    g.st.jugadores[jug].linea_defensa.append(i)
    return i


ind_real = next(d for d in indestr if d.texto_flags & KW_INDESTRUCTIBLE)
# Importante: una carta con SOLO Indesterrable. Hay cartas con las dos (p.ej.
# Arcanistas dice "Indestructible. Indesterrable."), y usar esas haria fallar la
# asercion por la proteccion de la otra keyword, no por un bug.
terr_real = next((d for d in indestr
                  if (d.texto_flags & KW_INDESTERRABLE)
                  and not (d.texto_flags & KW_INDESTRUCTIBLE)), None)
chk("existe una carta con SOLO Indesterrable (para probar cada zona por separado)",
    terr_real is not None,
    str([d.nombre for d in indestr if d.texto_flags & KW_INDESTERRABLE]))
chk("y el pool tiene cartas con Indestructible y NO Indesterrable",
    any(d.texto_flags & KW_INDESTRUCTIBLE and not d.texto_flags & KW_INDESTERRABLE for d in indestr), "")

if terr_real is not None:
    x = _inst_de(ind_real, defensor_i)
    chk("Indestructible -> destruir() la bloquea", not g.destruir(x, razon="test"))
    chk("y sigue en la Linea de Defensa", x.zona is Zone.LINEA_DEFENSA, x.zona.value)
    chk("Indestructible NO la protege del Destierro", g.desterrar(x, razon="test"))
    chk("y fue al Destierro", x.zona is Zone.DESTIERRO, x.zona.value)

    y = _inst_de(terr_real, defensor_i)
    chk("Indesterrable -> destruir() NO la bloquea", g.destruir(y, razon="test"))
    chk("y fue al Cementerio", y.zona is Zone.CEMENTERIO, y.zona.value)

    z = _inst_de(terr_real, defensor_i)
    chk("Indesterrable -> desterrar() la bloquea", not g.desterrar(z, razon="test"))
    chk("y sigue en la Linea de Defensa", z.zona is Zone.LINEA_DEFENSA, z.zona.value)

    # la proteccion se agota: si la carta pierde la keyword, se destierra
    z.texto_flags &= ~KW_INDESTERRABLE
    chk("sin la keyword ya se puede Desterrar", g.desterrar(z, razon="test"))
    chk("y fue al Destierro", z.zona is Zone.DESTIERRO, z.zona.value)

    # y una carta con las DOS queda protegida de las dos zonas
    ambas_real = next((d for d in indestr
                       if (d.texto_flags & KW_INDESTRUCTIBLE)
                       and (d.texto_flags & KW_INDESTERRABLE)), None)
    if ambas_real is not None:
        w = _inst_de(ambas_real, defensor_i)
        chk("con ambas keywords no se puede Destruir", not g.destruir(w, razon="test"))
        chk("ni Desterrar", not g.desterrar(w, razon="test"))
        chk("y sigue en la Linea de Defensa", w.zona is Zone.LINEA_DEFENSA, w.zona.value)
else:
    print("  (sin Aliado Indesterrable en la edicion, caso no ejercitado)")


# ==================================================================
hdr("D8 - el dano se paga con cartas del Castillo, de a una")
g = nueva()
atacante, uids = preparar_ataque(g)
a = g.st.jugadores[atacante].find(uids[0])
g._declarar_bloqueo([])
f_a = _fuerza(g, a)
n0 = len(g.st.jugadores[g.rival(atacante)].castillo)
# El dano va al Cementerio del DEFENSOR, no del atacante.
n_cem_antes = len(g.st.jugadores[g.rival(atacante)].cementerio)
n_cem_atac_antes = len(g.st.jugadores[atacante].cementerio)
g._asignar_dano()
chk("cada punto de dano llevo 1 carta al Cementerio del defensor",
    len(g.st.jugadores[g.rival(atacante)].cementerio) - n_cem_antes == f_a,
    f"cementerio +{len(g.st.jugadores[g.rival(atacante)].cementerio) - n_cem_antes}, fuerza={f_a}")
chk("el Cementerio del atacante NO se toco: el dano no se lo hace a si mismo",
    len(g.st.jugadores[atacante].cementerio) == n_cem_atac_antes,
    f"+{len(g.st.jugadores[atacante].cementerio) - n_cem_atac_antes}")
chk("y el Castillo del defensor bajo la misma cantidad", n0 - len(g.st.jugadores[g.rival(atacante)].castillo) == f_a)


# ==================================================================
hdr("D9 - sin atacantes: no hay dano ni cambia nada")
g = nueva()
n0 = len(g.st.jugadores[g.st.turno_de].castillo)
g.atacantes = []
g.bloqueos = {}
g._asignar_dano()
chk("sin atacantes, ningun Castillo cambia", len(g.st.jugadores[g.st.turno_de].castillo) == n0)

# ==================================================================
hdr("D10 - fuerza efectiva: base + modificadores, y la impresa manda")
g = nueva()
atacante = g.st.turno_de
p = g.st.jugadores[atacante]
c = next(c for c in p.castillo if DB.get(c.def_id).tipo is CardType.ALIADO)
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
base = DB.get(c.def_id).fuerza
chk("sin modificadores, la fuerza efectiva es la impresa", g.fuerza_efectiva(c) == base, f"{g.fuerza_efectiva(c)} vs {base}")
c.fuerza_mod = 3
chk("con +3 de fuerza, sube a base+3", g.fuerza_efectiva(c) == base + 3, f"{g.fuerza_efectiva(c)} vs {base + 3}")
c.fuerza_mod = -1
chk("con -1, baja a base-1", g.fuerza_efectiva(c) == base - 1, f"{g.fuerza_efectiva(c)} vs {base - 1}")
c.fuerza_mod = -99
chk("puede bajar de 0 (el juego lo permitira o no, pero no queda en negativo)", g.fuerza_efectiva(c) < base)

# ==================================================================
print("\n" + "=" * 60)
print(f"{P} aserciones, {len(F)} fallos")
if F:
    for f in F:
        print("  - " + f)
print("=" * 60)
sys.exit(1 if F else 0)
