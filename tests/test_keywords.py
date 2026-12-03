"""Fase 6a: keywords, con medicion real sobre las 302 cartas.

Este test NO asume que el parser funciona. Mide cuantas cartas detecta, muestra
cuales se le escapan, y fija un piso (floor) razonable. Si el parser se rompe,
el piso baja. Si se queda corto, el reporte lo dice explicitamente en vez de
dar por buena una cobertura falsa.

Las tres trampas documentadas en keywords.py estan testeadas una por una:
  T1  "Imbloquable" mal escrito debe igual detectarse como Imbloqueable
  T2  "Indestructible" e "Indesterrable" son keywords DISTINTAS (protegen zonas distintas)
  T3  una MENCION a Furia al medio del texto NO da la keyword
"""

from __future__ import annotations

import os
import re
import sys
from collections import Counter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.engine.cards import CardDb
from myl.engine.keywords import (
    CAMBIOS_RAZA,
    KEYWORDS_TYPO,
    KW_FURIA,
    KW_IMBLOQUEABLE,
    KW_INDESTRUCTIBLE,
    KW_INDESTERRABLE,
    KW_TITAN,
    describe_all,
    describir,
    keywords_de,
    parsear_keywords,
    tiene,
)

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


# ==================================================================
hdr("Parser: casos basicos")
chk("texto vacio -> 0", parsear_keywords("") == 0)
chk("texto None -> 0", parsear_keywords(None or "") == 0)
chk("texto sin keywords -> 0", parsear_keywords("Cuando entra en juego, Roba una carta.") == 0)
chk("Furia sola", tiene(parsear_keywords("Furia."), KW_FURIA))
chk("Furia seguida de texto", tiene(parsear_keywords("Furia. Cuando entra en juego, Roba."), KW_FURIA))
chk("dos keywords encadenadas", tiene(parsear_keywords("Furia. Imbloqueable. Cuando ataca."), KW_FURIA) and tiene(parsear_keywords("Furia. Imbloqueable. Cuando ataca."), KW_IMBLOQUEABLE))
chk("tres keywords encadenadas", tiene(parsear_keywords("Furia. Indestructible. Imbloqueable. X"), KW_INDESTRUCTIBLE))
chk("keywords_de devuelve nombres legibles", keywords_de("Furia. Imbloqueable.") == ["Imbloqueable", "Furia"] or sorted(keywords_de("Furia. Imbloqueable.")) == ["Furia", "Imbloqueable"], str(keywords_de("Furia. Imbloqueable.")))

# ==================================================================
hdr("T1 - el typo 'Imbloquable' de la fuente")
chk("'Imbloquable' (typo) mapea a Imbloqueable", tiene(parsear_keywords("Furia. Imbloquable."), KW_IMBLOQUEABLE), str(keywords_de("Furia. Imbloquable.")))
chk("'Imbloqueable' (correcto) tambien", tiene(parsear_keywords("Furia. Imbloqueable."), KW_IMBLOQUEABLE))
chk("el catalogo tiene entradas explicitas para los typos",
    "Imbloquable" in KEYWORDS_TYPO and "Imbloqueble" in KEYWORDS_TYPO,
    str(sorted(KEYWORDS_TYPO)))

# ==================================================================
hdr("T2 - Indestructible != Indesterrable (keywords DISTINTAS)")
a = parsear_keywords("Indestructible. En tu Vigilia, puedes Barajar.")
b = parsear_keywords("Indesterrable. En tu Vigilia, puedes Barajar.")
chk("Indestructible da la keyword Indestructible", tiene(a, KW_INDESTRUCTIBLE), str(describe_all(a)))
chk("Indesterrable da la keyword Indesterrable", tiene(b, KW_INDESTERRABLE), str(describe_all(b)))
chk("y NO son el mismo bitmask", a != b, f"{a} vs {b}")
chk("Indesterrable NO activa Indestructible",
    not tiene(b, KW_INDESTRUCTIBLE), str(describe_all(b)))
chk("Indestructible NO activa Indesterrable",
    not tiene(a, KW_INDESTERRABLE), str(describe_all(a)))


# ==================================================================
hdr("T3 - una MENCION a Furia al medio NO da la keyword")
casos_mencion = [
    "Cuando un Aliado con Furia entra en juego, tu oponente Descarta dos cartas.",
    "Busca un Aliado en tu Castillo que tenga Furia y ponlo en tu mano.",
    "Tus Aliados con Furia no pueden ser bloqueados este turno.",
]
for i, t in enumerate(casos_mencion, 1):
    chk(f"mencion #{i}: NO le da Furia a la carta", not tiene(parsear_keywords(t), KW_FURIA), str(keywords_de(t)))
chk("pero si aparece al principio, si", tiene(parsear_keywords("Furia. Cuando un Aliado con Furia entre, Roba."), KW_FURIA))

# ==================================================================
hdr("Se considera X en todas las Zonas (cambio de Raza)")
chk("Azi", tiene(parsear_keywords("Furia. Se considera Azi en todas las Zonas. Cuando entra en juego, busca."), KW_FURIA))
chk("Bandido", tiene(parsear_keywords("Se considera Bandido en todas las Zonas. X"), CAMBIOS_RAZA["Bandido"]))
chk("Titan sin tilde", tiene(parsear_keywords("Se considera Titan en todas las Zonas. X"), KW_TITAN))
chk("Titán con tilde", tiene(parsear_keywords("Se considera Titán en todas las Zonas. X"), KW_TITAN))

# ==================================================================
hdr("MEDICION sobre las 302 cartas reales")
todos = DB.all()
con_kw = [d for d in todos if d.texto_flags]
print(f"cartas cargadas            : {len(todos)}")
print(f"con al menos una keyword   : {len(con_kw)} ({len(con_kw)/len(todos)*100:.1f}%)")
print(f"sin ninguna keyword        : {len(todos)-len(con_kw)}")

conteo = Counter()
for d in con_kw:
    for kw in keywords_de(d.texto_flags_str):
        conteo[kw] += 1
print("\ndistribucion de keywords:")
for k, v in conteo.most_common():
    print(f"  {v:4}  {k}")

# --- pisos (floors) -----------------------------------------------------
# NO son un objetivo: son un piso de regresion. Estan fijados a la realidad
# MEDIDA, no a un numero inventado. Verificandolo contra las cartas reales:
# 59 de los 128 Aliados NO tienen palabra clave mecanica, y es correcto. Sus
# textos empiezan con "Una vez por turno", "Si controlas Sacerdotes",
# "Cuando entra en juego", "Puedes jugarlo de tu Destierro pagando su coste".
# Eso son habilidades CONDICIONALES, que implementa el motor de efectos
# (Fase 6b), no palabras clave. Por eso el piso es ~50% y no 100%.
#
# Si el parser se rompe, estos pisos bajan y el test falla.
PISO_ALIADOS = 0.50
PISO_TOTAL = 0.28

aliados = [d for d in todos if d.tipo.value == "Aliado"]
aliados_kw = [d for d in aliados if d.texto_flags]
chk(
    f">= {PISO_ALIADOS:.0%} de los Aliados tienen keyword (hay {len(aliados_kw)}/{len(aliados)} = {len(aliados_kw)/len(aliados)*100:.1f}%)",
    len(aliados_kw) / len(aliados) >= PISO_ALIADOS,
    f"se detecto {len(aliados_kw)/len(aliados)*100:.1f}%, piso {PISO_ALIADOS:.0%}",
)
chk(
    f">= {PISO_TOTAL:.0%} de todas las cartas tienen keyword (hay {len(con_kw)}/{len(todos)} = {len(con_kw)/len(todos)*100:.1f}%)",
    len(con_kw) / len(todos) >= PISO_TOTAL,
    f"se detecto {len(con_kw)/len(todos)*100:.1f}%, piso {PISO_TOTAL:.0%}",
)

# Mecanicas reales que NO son palabras clave y quedan para el motor de
# efectos. Se cuentan y se listan: es la entrada de la Fase 6b.
MECANICAS_NO_KEYWORD = {
    "No puede ser Barajado": r"No puede ser Barajado",
    "jugable desde el Destierro pagando": r"jugarlo de tu Destierro pagando",
    "jugable desde el Cementerio pagando": r"jugarlo desde tu Cementerio pagando",
    "No puede ser Anulado": r"No puede ser Anulado",
    "No puede perder su habilidad": r"No puede perder su habilidad",
}
print("\nMecanicas detectadas que NO son palabras clave (van a la Fase 6b):")
for nombre, patron in MECANICAS_NO_KEYWORD.items():
    n = sum(1 for d in todos if re.search(patron, d.habilidad or ""))
    if n:
        print(f"  {n:4}  {nombre}")

# ==================================================================
hdr("Cartas con keyword que el parser NO detectó (reporte honesto)")
# Extraer candidatos: texto que empieza en mayuscula y noDetectado.
escapadas = []
for d in todos:
    h = " ".join((d.habilidad or "").split())
    if not h or d.texto_flags:
        continue
    m = re.match(r"^([A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,14})[.,]", h)
    if m and m.group(1) not in ("Cuando", "Una", "En", "Si", "No", "Puedes", "Reduce", "Se", "Busca", "Tus", "Elige", "Muestra", "Juega", "Bota", "Destierra", "Solo", "Sólo", "Habilidades"):
        escapadas.append((d.nombre, m.group(1)))

print(f"cartas cuyo texto empieza con un token desconocido: {len(escapadas)}")
for nom, tok in escapadas[:18]:
    print(f"  {nom[:30]:<30} empieza con '{tok}'")
if len(escapadas) > 18:
    print(f"  ... y {len(escapadas)-18} mas")

# las que empiezan con una palabra clave OBVIA y aun asi se escapan = bug real
obvias = {"Furia", "Indestructible", "Indesterrable", "Exhumar", "Imbloqueable", "Imbloquable", "Única"}
fugas = [(n, t) for n, t in escapadas if t in obvias]
chk("ninguna keyword obvia se escapa", not fugas, str(fugas))

# ==================================================================
hdr("Integracion: CardDb carga los flags")
chk("CardDb.expone texto_flags", all(hasattr(d, "texto_flags") for d in todos))
chk("las 302 cartas tienen el atributo", len(todos) == 302)
# consistencia: si texto_flags tiene Furia, el texto debe contenerla
inconsistentes = [
    d.nombre for d in todos
    if (d.texto_flags & KW_FURIA) and not re.search(r"\bFuria\b", d.habilidad or "")
]
chk("flags y texto son consistentes", not inconsistentes, str(inconsistentes[:5]))

# ==================================================================
hdr("Integracion: Furia cambia de verdad la regla de ataque (DAR C1c)")
from myl.bot.deckbuilder import construir_mazo
from myl.engine import CardType, Game, Zone
from myl.engine.timing import TP

# una carta con Furia y otra sin ella
con_furia = next((d for d in DB.all() if d.texto_flags & KW_FURIA and d.tipo is CardType.ALIADO), None)
sin_furia = next(
    (d for d in DB.all() if not d.texto_flags and d.tipo is CardType.ALIADO and d.fuerza), None
)
chk("hay un Aliado con Furia en la edicion", con_furia is not None, str(con_furia))
chk("hay un Aliado sin keyword para comparar", sin_furia is not None, str(sin_furia))

d1 = construir_mazo(DB, seed=5, nombre="A")
d2 = construir_mazo(DB, seed=6, nombre="B", raza="sombra", racial=True)
g = Game([d1, d2], DB, seed=505)
while g.pendientes_mul:
    g.aplicar(g.acciones_legales()[0])
st = g.st
dueno = st.turno_de
p = st.jugadores[dueno]

# ponemos un Aliado con Furia recien llegado (turno_entrada_juego == turno)
from myl.engine.cards import CardInst

aliado_f = CardInst(
    uid=st.nuevo_uid(), def_id=con_furia.id, owner=dueno, controller=dueno,
    zona=Zone.LINEA_DEFENSA, texto_flags=con_furia.texto_flags,
)
aliado_f.turno_entrada_juego = st.turno
p.linea_defensa.append(aliado_f)
# y uno sin keyword, tambien recien llegado
aliado_s = CardInst(
    uid=st.nuevo_uid(), def_id=sin_furia.id, owner=dueno, controller=dueno,
    zona=Zone.LINEA_DEFENSA, texto_flags=sin_furia.texto_flags,
)
aliado_s.turno_entrada_juego = st.turno
p.linea_defensa.append(aliado_s)

atacables = p.puede_atacar(st.turno)
uids = {c.uid for c in atacables}
chk("el recien llegado SIN Furia NO puede atacar", aliado_s.uid not in uids, f"atacables={uids}")
chk("el recien llegado CON Furia SI puede atacar", aliado_f.uid in uids, f"atacables={uids}")
chk("el flag de Furia es real en la definicion", tiene(con_furia.texto_flags, KW_FURIA), str(describir(con_furia.texto_flags)))
chk("el texto de la carta menciona Furia al inicio", con_furia.habilidad.strip().startswith("Furia"), con_furia.habilidad[:40])
chk("el texto de la carta menciona Furia al inicio", con_furia.habilidad.strip().startswith("Furia"), con_furia.habilidad[:40])

# y la declaracion de ataque lo acepta
st.tp = TP.DECLARAR_ATAQUE
try:
    acc = g.acciones_legales(dueno)
    uids_acc = {u for a in acc for u in a.uids}
    chk("acciones_legales incluye al Aliado con Furia", aliado_f.uid in uids_acc, str(uids_acc))
    chk("y NO incluye al que no tiene Furia", aliado_s.uid not in uids_acc, str(uids_acc))
except Exception as e:  # noqa: BLE001
    chk("acciones_legales en DECLARAR_ATAQUE funciona", False, f"{type(e).__name__}: {e}")

# ==================================================================
print("\n" + "=" * 60)
print(f"{P} aserciones, {len(F)} fallos")
if F:
    for f in F:
        print("  - " + f)
print("=" * 60)
sys.exit(1 if F else 0)
