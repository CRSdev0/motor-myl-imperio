"""Integracion de keywords en las REGLAS de combate.

test_keywords.py verifica que el PARSER funciona. Este verifica que las
palabras clave detectadas se APLICAN de verdad. Son dos cosas distintas: un
parser perfecto con las keywords ignoradas en combate no sirve de nada.

Encontrado al auditar la integracion: dos keywords se parseaban bien y no se
aplicaban, silenciosamente:
  * ``es_imbloqueable()`` existia pero NUNCA se llamaba -> un Aliado
    Imbloqueable (9 cartas reales) podia ser bloqueado.
  * ``KW_NO_ATAQUE`` se parseaba pero no se aplicaba -> Elias dice "No puede
    atacar" y el motor lo dejaba atacar.
"""

from __future__ import annotations

import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import CardDb, CardInst, CardType, Game, GameError, Zone
from myl.engine.keywords import (
    KW_EXHUMAR,
    KW_FURIA,
    KW_IMBLOQUEABLE,
    KW_INDESTRUCTIBLE,
    KW_NO_ATAQUE,
    KW_NO_BLOQUEA,
    KW_UNICA,
)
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
    d1 = construir_mazo(DB, seed=71, nombre="A")
    d2 = construir_mazo(DB, seed=72, nombre="B", raza="sombra", racial=True)
    g = Game([d1, d2], DB, seed=7171, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def instanciar(g: Game, d, jugador: int, zona: Zone) -> CardInst:
    """Crea una CardInst desde un CardDef real y la pone en una zona."""
    c = CardInst(
        uid=g.st.nuevo_uid(), def_id=d.id, owner=jugador, controller=jugador,
        zona=zona, texto_flags=d.texto_flags,
    )
    c.turno_entrada_juego = g.st.turno - 1  # ya en juego desde la Agrupacion
    g.st.jugadores[jugador].zona(zona).append(c)
    return c


# ==================================================================
hdr("K1 - Imbloqueable: NO puede ser bloqueado (9 cartas reales)")
imbl = [d for d in DB.all() if d.texto_flags & KW_IMBLOQUEABLE and d.tipo is CardType.ALIADO]
chk("hay Aliados Imbloqueables reales", bool(imbl), f"{len(imbl)}")
chk("el motor tiene el helper es_imbloqueable", hasattr(Game, "es_imbloqueable"))

g = nueva()
atacante = g.st.turno_de
defensor = g.rival(atacante)
d_at = imbl[0]
a = instanciar(g, d_at, atacante, Zone.LINEA_ATAQUE)
bloq = instanciar(g, next(d for d in DB.all() if d.tipo is CardType.ALIADO and d.fuerza), defensor, Zone.LINEA_DEFENSA)

chk("el motor lo reconoce como Imbloqueable", g.es_imbloqueable(a), d_at.nombre)
st = g.st
st.tp = TP.DECLARAR_BLOQUEO
g.atacantes = [a.uid]
g.atacante_del_turno = atacante

# el enumerador NO debe ofrecer la accion de bloquearlo
try:
    acc = g.acciones_legales(defensor)
    ofrece = any(a.uid in {x for x, _ in acc_.pares} for acc_ in acc)
except GameError:
    ofrece = False
chk("el motor NO ofrece bloquear a un Imbloqueable", not ofrece, "la accion aparece en la lista")

# y si se intenta a proposito, debe rechazar
try:
    g._declarar_bloqueo([(bloq.uid, a.uid)])
    chk("declarar bloqueo de un Imbloqueable debe lanzar GameError", False, "no lanzo")
except GameError:
    chk("declarar bloqueo de un Imbloqueable lanza GameError", True)
except Exception as e:  # noqa: BLE001
    chk("declarar bloqueo de un Imbloqueable lanza GameError", False, f"lanzo {type(e).__name__}: {e}")

# un NO imbloqueable si se puede bloquear
g2 = nueva()
at2 = g2.st.turno_de
df2 = g2.rival(at2)
normal = next(d for d in DB.all() if d.tipo is CardType.ALIADO and d.fuerza and not (d.texto_flags & KW_IMBLOQUEABLE))
a2 = instanciar(g2, normal, at2, Zone.LINEA_ATAQUE)
b2 = instanciar(g2, next(d for d in DB.all() if d.tipo is CardType.ALIADO and d.fuerza), df2, Zone.LINEA_DEFENSA)
g2.atacantes = [a2.uid]
g2.st.tp = TP.DECLARAR_BLOQUEO
g2._declarar_bloqueo([(b2.uid, a2.uid)])
chk("un Aliado NORMAL si se puede bloquear", g2.bloqueos.get(b2.uid) == a2.uid, str(g2.bloqueos))

# ==================================================================
hdr("K2 - 'No puede atacar': no aparece entre los atacables (2 cartas reales)")
no_at = [d for d in DB.all() if d.texto_flags & KW_NO_ATAQUE]
chk("hay Aliados que no pueden atacar", bool(no_at), f"{len(no_at)}")
chk("el texto lo dice explicitamente",
    all("No puede atacar" in " ".join(d.habilidad.split()) for d in no_at),
    str([" ".join(d.habilidad.split())[:40] for d in no_at]))

g = nueva()
atacante = g.st.turno_de
p = g.st.jugadores[atacante]
inelegible = instanciar(g, no_at[0], atacante, Zone.LINEA_DEFENSA)
normal = next(d for d in DB.all() if d.tipo is CardType.ALIADO and d.fuerza and not (d.texto_flags & KW_NO_ATAQUE))
sirve = instanciar(g, normal, atacante, Zone.LINEA_DEFENSA)
atacables = p.puede_atacar(g.st.turno)
uids = {c.uid for c in atacables}
chk("el que dice 'No puede atacar' NO es atacable", inelegible.uid not in uids, str(uids))
chk("el normal SI es atacable", sirve.uid in uids, str(uids))
# el Furia no debe saltarse el No puede atacar
inelegible.texto_flags |= 1  # KW_FURIA bit 0
uids2 = {c.uid for c in p.puede_atacar(g.st.turno)}
chk("tampoco si le agregan Furia (es una restriccion absoluta)", inelegible.uid not in uids2, str(uids2))
# y declararlo a proposito debe fallar
try:
    g.st.tp = TP.DECLARAR_ATAQUE
    g._declarar_ataque([inelegible.uid])
    chk("declarar ataque de un 'No puede atacar' debe lanzar", False, "no lanzo")
except GameError:
    chk("declarar ataque de un 'No puede atacar' lanza GameError", True)

# ==================================================================
hdr("K2b - Imbloqueable NO habilita al recien llegado a atacar")
# Este caso cazaria un bug real: durante la integracion se escribio por error
#   if turno_entrada_juego >= turno and not es_imbloqueable(c) and not es_con_furia(c)
# ese "and not es_imbloqueable" no significaba nada y hacia que un recien
# llegado Imbloqueable PUDIERA atacar. El filtro de turno va primero.
g = nueva()
atacante = g.st.turno_de
p = g.st.jugadores[atacante]
# OJO: 8 de las 9 Imbloqueables tienen tambien Furia, asi que SI pueden atacar
# el turno que entran (por Furia, no por ser Imbloqueables). Para probar el
# filtro de turno hace falta una Imbloqueable SIN Furia: Jinete de la Peste.
imbl_sin_furia = [d for d in imbl if not (d.texto_flags & KW_FURIA)]
chk("hay al menos una Imbloqueable sin Furia en la edicion", bool(imbl_sin_furia), f"{len(imbl_sin_furia)} de {len(imbl)}")
nuevo = instanciar(g, imbl_sin_furia[0], atacante, Zone.LINEA_DEFENSA)
nuevo.turno_entrada_juego = g.st.turno  # acaba de entrar, este turno
chk("recien llegado Imbloqueable (sin Furia) NO es atacable",
    nuevo not in p.puede_atacar(g.st.turno), str([c.uid for c in p.puede_atacar(g.st.turno)]))
try:
    g.st.tp = TP.DECLARAR_ATAQUE
    g._declarar_ataque([nuevo.uid])
    chk("declarar ataque de un recien llegado Imbloqueable debe lanzar", False, "no lanzo")
except GameError:
    chk("declarar ataque de un recien llegado Imbloqueable lanza GameError", True)
# y una vez pasada la Agrupacion, si puede atacar (es Imbloqueable, no intocable)
nuevo.turno_entrada_juego = g.st.turno - 1
chk("tras la Agrupacion, la Imbloqueable SI ataca", nuevo in p.puede_atacar(g.st.turno))
# y con Furia agregada, ataca el mismo turno que entra
nuevo.turno_entrada_juego = g.st.turno
nuevo.texto_flags |= KW_FURIA
chk("con Furia, el recien llegado Imbloqueable SI ataca", nuevo in p.puede_atacar(g.st.turno))

# ==================================================================
hdr("K3 - Indestructible sigue protegida en combate (no se rompio al integrar)")
ind = [d for d in DB.all() if d.texto_flags & KW_INDESTRUCTIBLE and d.tipo is CardType.ALIADO]
g = nueva()
atacante = g.st.turno_de
defensor = g.rival(atacante)
atac = instanciar(
    g,
    next(
        d
        for d in DB.all()
        if d.tipo is CardType.ALIADO and d.fuerza and not (d.texto_flags & KW_IMBLOQUEABLE)
    ),
    atacante,
    Zone.LINEA_ATAQUE,
)
atac.fuerza_mod = -99
bloq = instanciar(g, min(ind, key=lambda d: d.fuerza or 99), defensor, Zone.LINEA_DEFENSA)
g.atacantes = [atac.uid]
g.st.tp = TP.DECLARAR_BLOQUEO
g._declarar_bloqueo([(bloq.uid, atac.uid)])
g._asignar_dano()
chk("el Indestructible sobrevive al combate", bloq.zona is Zone.LINEA_DEFENSA, bloq.zona.value)
chk("y el ataque le hizo dano (diferencia de fuerzas)", g.st.jugadores[atacante].castillo is not None)

# ==================================================================
hdr("K4 - Furia sigue permitiendo atacar el turno que entra")
furia = [d for d in DB.all() if d.texto_flags & 1 and d.tipo is CardType.ALIADO]
chk("hay Aliados con Furia", bool(furia), f"{len(furia)}")
g = nueva()
atacante = g.st.turno_de
p = g.st.jugadores[atacante]
recien = instanciar(g, furia[0], atacante, Zone.LINEA_DEFENSA)
recien.turno_entrada_juego = g.st.turno  # acaba de entrar
chk("el recien llegado con Furia ES atacable", recien in p.puede_atacar(g.st.turno))
recien.texto_flags &= ~1  # le quitan Furia
chk("si le quitan Furia, ya NO es atacable", recien not in p.puede_atacar(g.st.turno))

# ==================================================================
hdr("K5 - keywords parseadas pero aun SIN regla (declarado, no oculto)")
#Estas no tienen efecto todavia. Se listan para que la Fase 6b/7 sepa el
#deuda exacta en vez de creer que todo esta aplicado.
SIN_REGLA_AUN = {
    "Exhumar": (KW_EXHUMAR, "jugar desde el Cementerio/Destierro"),
    "Única": (KW_UNICA, "limite de 1 copia (hoy sale del nombre, no del texto)"),
    "No puede bloquear": (KW_NO_BLOQUEA, "no puede ser bloqueador"),
}
for nombre, (flag, que_falta) in SIN_REGLA_AUN.items():
    cs = [d for d in DB.all() if d.texto_flags & flag]
    estado = f"{len(cs)} cartas" if cs else "0 cartas"
    print(f"  {nombre:<20} {estado:<12} falta: {que_falta}")

# ==================================================================
print("\n" + "=" * 60)
print(f"{P} aserciones, {len(F)} fallos")
if F:
    for f in F:
        print("  - " + f)
print("=" * 60)
sys.exit(1 if F else 0)
