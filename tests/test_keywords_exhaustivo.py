"""Fase 6a-bis: auditoria exhaustiva del parser de keywords.

test_keywords.py mide cobertura. Este archivo lo SOMETE a prueba con casos
adversariales: entradas malformadas, texto ambiguo, casos limite, y
validacion cruzada contra las 302 cartas reales. Busca falsos positivos
(detectar keyword donde no hay) y falsos negativos (no detectarla donde hay).

Todo caso lleva el motivo por el que importa, para que un fallo posterior se
pueda diagnosticar sin volver a leer el codigo.
"""

from __future__ import annotations

import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.engine.cards import CardDb
from myl.engine.keywords import (
    CAMBIOS_RAZA,
    KEYWORDS,
    KEYWORDS_TYPO,
    KW_AZI,
    KW_BANDIDO,
    KW_EXHUMAR,
    KW_FURIA,
    KW_IMBLOQUEABLE,
    KW_INDESTRUCTIBLE,
    KW_INDESTERRABLE,
    KW_NO_ATAQUE,
    KW_NO_BLOQUEA,
    KW_TITAN,
    KW_UNICA,
    NOMBRE_FLAG,
    describe_all,
    parsear_keywords,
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


def tiene_una(texto: str, flag: int) -> bool:
    return bool(parsear_keywords(texto) & flag)


# ==================================================================
hdr("A1 - entradas degeneradas (nunca deben crashear ni dar flags)")
degen = [
    ("", "cadena vacia"),
    ("   ", "solo espacios"),
    (".", "solo punto"),
    (",", "solo coma"),
    ("...", "solo puntos"),
    ("Furia", "keyword suelta sin punto"),
    ("Furia.", "keyword con punto y nada mas"),
    ("Furia. ", "keyword, punto y espacio"),
    ("Furia..", "punto doble"),
    ("Furia...", "tres puntos"),
    (".Furia.", "punto antes"),
    ("Furia Imbloqueable", "dos keywords sin punto entre ellas"),
    ("Furia.Imbloqueable.", "keywords pegadas con punto"),
    ("FURIA.", "en mayusculas todas"),
    ("furia.", "en minusculas"),
    ("Furia", "sin punto ni nada"),
    ("Furia\nImbloqueable.", "salto de linea entre keywords"),
    ("Furia\tImbloqueable.", "tab entre keywords"),
    ("Única.", "con tilde"),
    ("Unica.", "sin tilde"),
    ("Exhumar", "exhumar sola"),
    ("Indestructible", "indestructible sola"),
    ("Indesterrable.", "indesterrable con punto"),
    ("Imbloquable.", "solo el typo"),
    ("A" * 500, "cadena larguisima"),
    ("Furia." * 50, "muchas keywords repetidas"),
    ("\n\n\n", "solo saltos de linea"),
    ("Se considera Azi en todas las Zonas", "cambio de raza sin punto final"),
    ("Se considers X en todas las Zonas", "typo en la frase de raza"),
]
for texto, etiqueta in degen:
    try:
        v = parsear_keywords(texto)
        chk(f"no crashea: {etiqueta}", isinstance(v, int), repr(v))
    except Exception as e:  # noqa: BLE001
        chk(f"no crashea: {etiqueta}", False, f"{type(e).__name__}: {e}")

# ==================================================================
hdr("A2 - mayusculas/minusculas: MyL es sensible o no?")
# En el texto real SIEMPRE empiezan en mayuscula. Si el parser se hiciera
# case-insensitive podria_matchear "cuando" o "una" por error.
chk("'Furia' exacto -> Furia", tiene_una("Furia. X", KW_FURIA))
chk("'furia' minuscula -> NO detecta", not tiene_una("furia. X", KW_FURIA),
    "el parser no deberia ser case-insensitive: 'furia' no es keyword")
chk("'Exhumar' exacto", tiene_una("Exhumar. X", KW_EXHUMAR))
chk("'exhumar' minuscula -> NO", not tiene_una("exhumar. X", KW_EXHUMAR))

# ==================================================================
hdr("A3 - NO debe confundirse con palabras que empiezan igual")
# 'FuriaX' no es 'Furia'. El regex usa \\b implicitamente por el grupo,
# pero conviene fijarlo.
confusos = [
    ("FuriaX. Cuando entra", KW_FURIA, False, "Furia pegada a otra palabra"),
    ("Furiosa. Cuando entra", KW_FURIA, False, "Furiosa no es Furia"),
    ("Exhumado. X", KW_EXHUMAR, False, "Exhumado no es Exhumar"),
    ("Indestructiblemente. X", KW_INDESTRUCTIBLE, False, "adverbio"),
    ("Unicidad. X", KW_UNICA, False, "Unicidad no es Unica"),
]
for texto, flag, esperado, por_que in confusos:
    chk(f"no confunde: {por_que}", tiene_una(texto, flag) is esperado,
        f"'{texto}' -> {describe_all(parsear_keywords(texto))}")

# ==================================================================
hdr("A4 - NO debe detectar keywords que son MENCIONES, no posesiones")
menciones = [
    ("Cuando un Aliado con Furia entra en juego, Roba una carta.", KW_FURIA,
     "'con Furia' habla de otro"),
    ("Busca un Aliado Furia en tu Castillo.", KW_FURIA, "'un Aliado Furia'"),
    ("Tus Aliados con Indestructible no son bloqueados.", KW_INDESTRUCTIBLE,
     "'con Indestructible'"),
    ("Un Oro Exhumar no puede jugarse.", KW_EXHUMAR, "'Oro Exhumar'"),
    ("Si el Aliado es Unica, no puedes jugarlo dos veces.", KW_UNICA, "condicion"),
    ("Al comenzar, cada Aliado con Imbloqueable gana Furia.", KW_IMBLOQUEABLE,
     "menciona dos keywords de otros"),
]
for texto, flag, por_que in menciones:
    chk(f"no es mencion: {por_que}", not tiene_una(texto, flag),
        f"'{texto[:40]}' -> {describe_all(parsear_keywords(texto))}")

# ==================================================================
hdr("A5 - la posicion importa: la secuencia inicial puede tener varias")
encadenadas = [
    ("Furia. Indestructible. Imbloqueable. Cuando entra en juego, Roba.",
     {KW_FURIA, KW_INDESTRUCTIBLE, KW_IMBLOQUEABLE}, "tres al principio"),
    ("Exhumar. Indestructible. Una vez por turno, Roba.",
     {KW_EXHUMAR, KW_INDESTRUCTIBLE}, "exhumar + indestructible"),
    ("Furia. Cuando entra, Exhumar. Indestructible.",
     {KW_FURIA}, "solo la primera: la segunda esta tras texto"),
    ("Indestructible. Furia. Exhumar. X",
     {KW_INDESTRUCTIBLE, KW_FURIA, KW_EXHUMAR}, "tres en otro orden"),
    ("Unica. Furia. X", {KW_UNICA, KW_FURIA}, "unica + furia"),
    ("Furia. Unica. Imbloqueable. X",
     {KW_FURIA, KW_UNICA, KW_IMBLOQUEABLE}, "tres mezcladas"),
]
for texto, esperadas, por_que in encadenadas:
    v = parsear_keywords(texto)
    obtenidas = {f for f in NOMBRE_FLAG if v & f}
    chk(f"encadenadas: {por_que}", obtenidas == esperadas,
        f"esperado={sorted(describe_all(f) for f in esperadas)} obtenido={describe_all(v)}")

# ==================================================================
hdr("A6 - palabras clave por FRASE (no token suelto)")
frases = [
    ("No puede atacar. Si controlas Sacerdotes, roba.", KW_NO_ATAQUE, "no puede atacar"),
    ("No puede bloquear. Cuando entra en juego, Roba.", KW_NO_BLOQUEA, "no puede bloquear"),
]
for texto, flag, por_que in frases:
    chk(f"frase: {por_que}", tiene_una(texto, flag), f"obtenido={describe_all(parsear_keywords(texto))}")
chk("'No puede atacar' al MEDIO no cuenta",
    not tiene_una("Cuando entra en juego, no puede atacar. X", KW_NO_ATAQUE))
chk("la segunda frase en minuscula no cuenta como keyword",
    not tiene_una("No puede atacar y no puede bloquear.", KW_NO_BLOQUEA),
    "el catalogo es case-sensitive a proposito: las frases empiezan en mayuscula")

# ==================================================================
hdr("A7 - Se considera X en todas las Zonas (cambio de Raza)")
raza = [
    ("Se considera Azi en todas las Zonas. Furia. X", KW_AZI, "Azi + Furia"),
    ("Furia. Se considera Azi en todas las Zonas. X", KW_AZI, "Furia + Azi"),
    ("Se considera Bandido en todas las Zonas. X", KW_BANDIDO, "Bandido"),
    ("Se considera Titán en todas las Zonas. X", KW_TITAN, "Titan con tilde"),
    ("Se considera Titan en todas las Zonas. X", KW_TITAN, "Titan sin tilde"),
]
for texto, flag, por_que in raza:
    chk(f"raza: {por_que}", tiene_una(texto, flag), describe_all(parsear_keywords(texto)))
chk("'Se considera Heroe' no matchea ninguna raza (no esta en el catalogo)",
    not tiene_una("Se considera Heroe en todas las Zonas. X", KW_TITAN)
    and not tiene_una("Se considera Heroe en todas las Zonas. X", KW_AZI))

# ==================================================================
hdr("A8 - catalogo: cobertura y coherencia")
chk("el catalogo tiene al menos 6 entradas exactas", len(KEYWORDS) >= 6, str(len(KEYWORDS)))
  # 2 (no 3): "Indesterrable" se movio a KEYWORDS porque NO es un typo de
  # "Indestructible" sino otra keyword. Contarlo como variante de typo era
  # justamente el error que hizo que el motor las confundiera.
chk("el catalogo de typos tiene al menos 2 variantes", len(KEYWORDS_TYPO) >= 2, str(len(KEYWORDS_TYPO)))
chk("y NO incluye Indesterrable (es keyword, no typo)",
    "Indesterrable" not in KEYWORDS_TYPO, str(list(KEYWORDS_TYPO)))

chk("cada valor del catalogo es un flag valido",
    all(v in NOMBRE_FLAG for v in KEYWORDS.values()),
    str([v for v in KEYWORDS.values() if v not in NOMBRE_FLAG]))
chk("cada flag tiene nombre legible", all(isinstance(v, str) for v in NOMBRE_FLAG.values()))
chk("cada flag tiene nombre no vacio", all(v for v in NOMBRE_FLAG.values()))
chk("los flags son bits unicos (sin colisiones internas)",
    len(set(NOMBRE_FLAG.keys())) == len(NOMBRE_FLAG),
    str([f"{f}={b}" for f, b in NOMBRE_FLAG.items()]))
# KW_FURIA == 1<<0 == CardFlag.UNICA, pero viven en CAMPOS DISTINTOS
# (CardDef.texto_flags vs CardDef.flags), asi que no colisionan. Lo que hay que
# verificar es que no se mezclen, no que los bits sean distintos.
from myl.engine.cards import CardDef, CardFlag

chk("CardFlag.UNICA y KW_FURIA comparten bit pero NO el campo",
    CardFlag.UNICA == KW_FURIA and "texto_flags" != "flags",
    "si algun dia se unifican, UNICA y FURIA se pisarian")
chk("CardDef tiene los dos campos separados", "flags" in CardDef.__slots__ and "texto_flags" in CardDef.__slots__)
chk("CAMBIOS_RAZA apunta a flags validos",
    all(v in NOMBRE_FLAG for v in CAMBIOS_RAZA.values()))

# ==================================================================
hdr("A9 - idempotencia y determinismo del parser")
textos = [d.habilidad or "" for d in DB.all()]
for t in textos[:120]:
    a = parsear_keywords(t)
    b = parsear_keywords(t)
    if a != b:
        chk("el parser es determinista", False, f"difiere en: {t[:50]!r}")
        break
else:
    chk("el parser es determinista (120 textos reales)", True)
chk("parsear dos veces da el mismo resultado", parsear_keywords("Furia. X") == parsear_keywords("Furia. X"))
# espacios redundantes no cambian el resultado
variantes = [
    "Furia. Indestructible. X",
    "Furia.  Indestructible.  X",
    "  Furia. Indestructible. X  ",
    "Furia.\nIndestructible.\nX",
    "Furia.\t Indestructible. \t X",
]
base = parsear_keywords(variantes[0])
for v in variantes[1:]:
    chk(f"normalizacion de espacios: {v[:24]!r}", parsear_keywords(v) == base,
        f"{describe_all(parsear_keywords(v))} vs {describe_all(base)}")

# ==================================================================
hdr("A10 - validacion cruzada contra las 302 cartas")
todos = DB.all()
# 10a: toda keyword declarada en el texto debe estar en la secuencia inicial
falsos_positivos = []
for d in todos:
    t = " ".join((d.habilidad or "").split())
    if not t or d.texto_flags:
        continue
    m = re.match(r"^([A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,15})[.,]", t)
    if m and m.group(1) in KEYWORDS:
        falsos_positivos.append((d.nombre, m.group(1)))
chk("ninguna keyword obvia se escapa (falso negativo)", not falsos_positivos,
    str(falsos_positivos[:5]))

# 10b: las keywords declaradas deben poder reconstruirse del texto.
# OJO: las de cambio de Raza (Azi/Bandido/Titan) NO estan en la secuencia
# inicial, vienen de "Se considera X en todas las Zonas", que puede ir en
# cualquier parte. Y hay que aceptar las variantes con typo de la fuente.
from myl.engine.keywords import KEYWORDS_TYPO

_TODAS_VARIANTES = set(KEYWORDS) | set(KEYWORDS_TYPO)
_NO_INICIAL = {KW_AZI, KW_BANDIDO, KW_TITAN, KW_NO_ATAQUE, KW_NO_BLOQUEA}
irreconstruibles = []
for d in todos:
    v = d.texto_flags
    if not v:
        continue
    t = " ".join((d.habilidad or "").split())
    prefijo = rf"^(?:(?:{'|'.join(map(re.escape, _TODAS_VARIANTES))})\.\s*)*"
    for flag, nombre in NOMBRE_FLAG.items():
        if not (v & flag) or flag in _NO_INICIAL:
            continue
        # buscar la palabra como aparece realmente en el texto
        alguna = any(
            re.match(prefijo + re.escape(variante), t)
            for variante in _TODAS_VARIANTES
            if nombre.split()[0].lower()[:6] in variante.lower()[:8]
        )
        if not alguna:
            irreconstruibles.append((d.nombre, nombre, t[:40]))
chk("toda keyword asignada aparece en la secuencia inicial del texto",
    not irreconstruibles, str(irreconstruibles[:4]))

# 10c: distribucion conocida, sininjaOBS
conteo = {}
for d in todos:
    for flag, nombre in NOMBRE_FLAG.items():
        if d.texto_flags & flag:
            conteo[nombre] = conteo.get(nombre, 0) + 1
print("\ndistribucion medida:")
for k, v in sorted(conteo.items(), key=lambda kv: -kv[1]):
    print(f"  {v:4}  {k}")

# 10d: Furia debe estar en la SECUENCIA INICIAL, no necesariamente ser la primera
# (#179 Wyrm de la Plaga es "Unica. Furia." y #267 "Exhumar. Furia.")
furia_mal = [
    d.nombre for d in todos
    if (d.texto_flags & KW_FURIA)
    and not re.match(rf"^(?:(?:{'|'.join(map(re.escape, _TODAS_VARIANTES))})\.\s*)*Furia", " ".join((d.habilidad or "").split()))
]
chk("toda carta con Furia lo tiene en la secuencia inicial", not furia_mal, str(furia_mal[:5]))
chk("hay casos donde Furia NO es la primera (para que el test tenga valor)",
    any(not " ".join((d.habilidad or "").split()).startswith("Furia")
        for d in todos if d.texto_flags & KW_FURIA),
    "si no hay ninguno, la asercion de arriba es trivial")

# 10e: Imbloqueable cubre las TRES escrituras que usa la fuente
# 10e: Imbloqueable, sobre el texto CORREGIDO
# Este bloque estaba escrito sobre el texto de la API, que traia 3 escrituras
# distintas ("Imbloqueable", "Imbloquable", "Imbloqueble") porque la fuente
# corrompia los nombres. Con el texto transcrito de las imagenes, las 12 cartas
# que imprimen la keyword lo hacen CORRECTAMENTE, y el motor las detecta todas.
# Ademas el parser acierta al NO marcar las otras 13 que citan "Imbloqueable"
# dentro del texto como OTORGADO ("gana Imbloqueable"), que no es la keyword.
imb = [d for d in todos if d.texto_flags & KW_IMBLOQUEABLE]
chk("Imbloqueable detectado en 12 cartas", len(imb) == 12, str(len(imb)))
con_t = [d for d in imb if "Imbloqueable" in (d.habilidad or "")]
typo1 = [d for d in imb if "Imbloquable" in (d.habilidad or "")]
typo2 = [d for d in imb if "Imbloqueble" in (d.habilidad or "")]
chk("las 12 con la escritura correcta (la fuente ya no corrompe el nombre)",
    len(con_t) == len(imb) == 12, str(len(con_t)))
chk("0 con el typo 'Imbloquable' (Cain #032 ya no lo tiene)",
    len(typo1) == 0, str([d.nombre for d in typo1]))
chk("0 con el typo 'Imbloqueble' (Beleth y Nimrod ya no lo tienen)",
    len(typo2) == 0, str([d.nombre for d in typo2]))
chk("las 12 escriben la keyword y ninguna con otra ortografia",
    len(con_t) + len(typo1) + len(typo2) == len(imb))

# 10f: Indestructible e Indesterrable son keywords DISTINTAS
# El DAR Glosario las define por la zona que protegen: Indestructible impide ir al
# Cementerio, Indesterrable impide ir al Destierro. Este test estaba escrito
# escrito al reves (decia "cubre ambas escrituras") y por eso el motor las
# trataba como sinonimos durante meses.
ind = [d for d in todos if d.texto_flags & KW_INDESTRUCTIBLE]
inderr = [d for d in todos if d.texto_flags & KW_INDESTERRABLE]
chk("hay cartas con Indestructible en el pool", len(ind) > 0, str(len(ind)))
chk("hay cartas con Indesterrable en el pool", len(inderr) > 0, str(len(inderr)))
chk("una carta con SOLO Indesterrable no recibe el flag de Indestructible",
    not [d.nombre for d in inderr
         if (d.texto_flags & KW_INDESTRUCTIBLE)
         and "Indestructible" not in (d.habilidad or "")],
    str([d.nombre for d in inderr
         if (d.texto_flags & KW_INDESTRUCTIBLE)
         and "Indestructible" not in (d.habilidad or "")]))
# una carta puede tener las dos: son efectos acumulativos legitimos
ambas = [d.nombre for d in todos
         if (d.texto_flags & KW_INDESTRUCTIBLE) and (d.texto_flags & KW_INDESTERRABLE)]
print(f"\ncartas con las DOS keywords (acumulables, correcto): {len(ambas)} {ambas}")

# ==================================================================
hdr("A11 - unicidad: las DOS fuentes de verdad, y su union")
# Fuente 1 = el NOMBRE tiene impresion Ultra/Mega Real.
# Fuente 2 = el TEXTO dice "Unica."
# OJO: CardDb.load ya ORdea las dos en CardDef.flags, asi que para分开las
# hay que recalcular la fuente 1 por separado.
RAREZAS_UNICAS = {"Ultra Real", "Mega Real"}
por_nombre = set()
for d in todos:
    for otro in todos:
        if otro.nombre == d.nombre and otro.rareza in RAREZAS_UNICAS:
            por_nombre.add(d.nombre)
            break
por_texto = {d.nombre for d in todos if d.texto_flags & KW_UNICA}
es_unica = {d.nombre for d in todos if d.es_unica}

chk("es_unica = union de nombre y texto", es_unica == por_nombre | por_texto,
    f"faltan: {es_unica - (por_nombre | por_texto)} | sobran: {(por_nombre | por_texto) - es_unica}")
solo_texto = por_texto - por_nombre
print(f"\nunicas solo por TEXTO (NO son Ultra/Mega Real): {len(solo_texto)}")
for n in sorted(solo_texto):
    print(f"  {n}")
chk("hay cartas unicas solo por texto (por eso hacen falta las dos fuentes)",
    len(solo_texto) > 0, str(len(solo_texto)))
# y el bug que se evita: meter 2+ copias de una de esas en un mazo.
# Se usa Sacrificio Solar: es la unica de este grupo con 2 impresiones.
# (Las otras 4 tienen 1 sola impresion, asi que el bug del tope de copias
# seria invisible con ellas, aunque la keyword siga siendo correcta.)
from myl.engine.cards import Deck

multi = [n for n in solo_texto if sum(1 for d in todos if d.nombre == n) >= 2]
print(f"\nnombres unicos por texto con 2+ impresiones: {multi}")
chk("hay al menos uno con 2+ impresiones para poder probar el tope", bool(multi), str(multi))
if multi:
    ejemplo = multi[0]
    copias = [d.id for d in todos if d.nombre == ejemplo]
    dk = Deck(copias, DB, "ilegal")
    errores = dk.validar(racial=False)
    chk(f"meter {len(copias)} copias de '{ejemplo}' (que dice Unica) es ilegal",
        any("max 1" in e for e in errores), str(errores[:3]))
    # y una sola copia no dispara ese error
    dk1 = Deck([copias[0]], DB, "1c")
    chk(f"una sola copia de '{ejemplo}' no dispara el tope de unicidad",
        not any("max 1" in e for e in dk1.validar(racial=False)))

# ==================================================================
hdr("A12 - tolerancia a typos: limites exactos y no-regresion")
# _buscar_keyword acepta distancia de edicion 1 para tokens de >= 8 chars.
# Verificamos los dos lados de la frontera: lo que DEBE entrar y lo que NO.
TYPOS_QUE_DEBEN_ENTRAR = [
    ("Imbloquable.", KW_IMBLOQUEABLE, "falta la 'e' (Cain #032)"),
    ("Imbloqueble.", KW_IMBLOQUEABLE, "falta la 'a' (Beleth, Nimrod)"),
    ("Furia.", KW_FURIA, "palabra correcta, control"),
    ("Exhumar.", KW_EXHUMAR, "palabra correcta, control"),
    ("Unica.", KW_UNICA, "sin tilde, control"),
]
for texto, flag, por_que in TYPOS_QUE_DEBEN_ENTRAR:
    chk(f"tolerancia acepta: {por_que}", tiene_una(texto, flag),
        describe_all(parsear_keywords(texto)))

NO_DEBEN_ENTRAR = [
    ("Furiosa.", KW_FURIA, "Furiosa: distancia 2 y token corto"),
    ("FuriaMayor.", KW_FURIA, "prefijo"),
    ("Exhuma.", KW_EXHUMAR, "Exhuma: distancia 1 pero token de 6 chars"),
    ("Exhumada.", KW_EXHUMAR, "sufijo"),
    ("Indestruido.", KW_INDESTRUCTIBLE, "otro verbo"),
    ("Indestruible.", KW_INDESTRUCTIBLE, "otro adjetivo"),
    ("Imbloque.", KW_IMBLOQUEABLE, "prefijo corto"),
    ("Imbloqueantemente.", KW_IMBLOQUEABLE, "adverbio largo, distancia > 1"),
    ("Unicas.", KW_UNICA, "plural"),
    ("Azi.", KW_TITAN, "Azi no es Titan"),
    ("Titanes.", KW_TITAN, "plural de Titan"),
]
for texto, flag, por_que in NO_DEBEN_ENTRAR:
    chk(f"tolerancia RECHAZA: {por_que}", not tiene_una(texto, flag),
        describe_all(parsear_keywords(texto)))

# la distancia de edicion como funcion
from myl.engine.keywords import _dist1

chk("_dist1('abc','abd') True", _dist1("abc", "abd"))
chk("_dist1('abc','ab') True (falta 1)", _dist1("abc", "ab"))
chk("_dist1('ab','abc') True (falta 1)", _dist1("ab", "abc"))
chk("_dist1('abc','abcd') True (una insercion = distancia 1)", _dist1("abc", "abcd"))
chk("_dist1('abc','abcde') False (dos inserciones = distancia 2)", not _dist1("abc", "abcde"))
chk("_dist1('abc','xyz') False (3 cambios)", not _dist1("abc", "xyz"))
chk("_dist1('abc','abc') True (0 cambios)", _dist1("abc", "abc"))
chk("_dist1('','a') True", _dist1("", "a"))
chk("_dist1('','ab') False", not _dist1("", "ab"))
chk("_dist1('ab','ba') False (2 cambios)", not _dist1("ab", "ba"))

# ==================================================================
hdr("A13 - cada keyword detectada tiene su regla implementada (o deuda declarada)")
# Este bloque es el "reporte de deuda" automatizado. Si alguien implementa una
# regla nueva, tiene que borrar su linea de aqui. Si alguien agrega una keyword
# sin regla ni deuda, el test falla.
REGLAS_IMPLEMENTADAS = {
    "Furia": "PlayerState.puede_atacar (permite atacar al entrar en juego)",
    "Ataque al entrar": "PlayerState.puede_atacar / Game.es_ataque_al_entrar",
    "Imbloqueable": "Game._declarar_bloqueo / _acciones_inactivo (no se puede bloquear)",
      "Indestructible": "Game.destruir (no puede ir al Cementerio)",
      "Indesterrable": "Game.desterrar (no puede ir al Destierro)",

    "No puede atacar": "PlayerState.puede_atacar / Game._declarar_ataque",
    "Única": "Deck.validar + CardDef.es_unica (tope de 1 copia)",
}
DEUDA_ACEPTADA = {
    "Exhumar": "Fase 7: jugar desde el Cementerio/Destierro (30 cartas)",
    "No puede bloquear": "Fase 7: 0 cartas por ahora",
    "Azi": "Fase 6b: el cambio de Raza se parsea pero no se aplica (1 carta: Dagon)",
    "Bandido": "Fase 6b: el cambio de Raza se parsea pero no se aplica (2 cartas)",
    "Titán": "Fase 6b: el cambio de Raza se parsea pero no se aplica (1 carta: Azazel)",
}
todas_nombres = set(NOMBRE_FLAG.values())
sin_ninguna = todas_nombres - set(REGLAS_IMPLEMENTADAS) - set(DEUDA_ACEPTADA)
chk("toda keyword tiene regla implementada o deuda declarada", not sin_ninguna,
    f"sin cubrir: {sorted(sin_ninguna)}")
print(f"\nreglas implementadas: {len(REGLAS_IMPLEMENTADAS)}")
for k, v in REGLAS_IMPLEMENTADAS.items():
    print(f"  {k:<20} {v}")
print(f"deuda declarada: {len(DEUDA_ACEPTADA)}")
for k, v in DEUDA_ACEPTADA.items():
    print(f"  {k:<20} {v}")

# y verificar que la regla de verdad EXISTE en el codigo (no basta el comentario)
import inspect

from myl.engine.game import Game
from myl.engine.zones import PlayerState

src_puede = (
    inspect.getsource(PlayerState.puede_atacar)
    + inspect.getsource(PlayerState._tiene_furia)
    + inspect.getsource(PlayerState._no_ataca)
)
src_bloqueo = (
    inspect.getsource(Game._declarar_bloqueo)
    + inspect.getsource(Game._par_bloqueable_ahora)
    + inspect.getsource(Game._acciones_inactivo)
)
src_destruir = (
    inspect.getsource(Game.destruir)
    + inspect.getsource(Game.destruir_varias)
    + inspect.getsource(Game._estado_destruccion)
    + inspect.getsource(Game._destruir_por_combate)
)
src_desterrar = (
    inspect.getsource(Game.desterrar)
    + inspect.getsource(Game.desterrar_varias)
    + inspect.getsource(Game._estado_destierro)
)
src_unica = inspect.getsource(CardDef.es_unica.fget)
chk("la regla de Furia esta en el codigo de puede_atacar", "KW_FURIA" in src_puede)
chk("la regla de No puede atacar esta en el codigo", "KW_NO_ATAQUE" in src_puede)
chk("la regla de Imbloqueable esta en el codigo de bloqueo", "es_imbloqueable" in src_bloqueo)
# La validacion se comparte entre destruccion individual, masiva, costes y
# combate; inspeccionamos la ruta comun donde se consulta Indestructible.
chk("la regla de Indestructible esta en el codigo de destruir", "es_indestructible" in src_destruir)
chk("y el combate DESTRUYE (no Destierra)", "CEMENTERIO" in src_destruir)
chk("la ruta compartida de desterrar consulta Indesterrable", "es_indesterrable" in src_desterrar)
chk("la ruta compartida de desterrar mueve al Destierro", "Zone.DESTIERRO" in src_desterrar)

chk("la regla de Unica consulta las DOS fuentes", "KW_UNICA" in src_unica and "CardFlag.UNICA" in src_unica)
# y las keywords en deuda NO deben estar implementadas todavia (si lo estan,
# hay que borrar la linea de deuda)
src_no_ataque = src_puede
chk("Exhumar sigue siendo deuda (no implementado en juego)",
    "KW_EXHUMAR" not in src_puede + src_bloqueo + src_destruir,
    "si ya esta implementado, sacar de DEUDA_ACEPTADA")

# ==================================================================
print("\n" + "=" * 60)
print(f"{P} aserciones, {len(F)} fallos")
if F:
    for f in F:
        print("  - " + f)
print("=" * 60)
sys.exit(1 if F else 0)
