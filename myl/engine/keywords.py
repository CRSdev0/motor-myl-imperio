"""Keywords de Mitos y Leyendas: deteccion data-driven sobre el texto de carta.

El catalogo NO esta inventado: sale de leer las 302 cartas de la edicion
(ver tools/exorar_keywords.py). Y hay tres trampas que un parser ingenuo no
ve, todas encontradas leyendo los datos reales:

1. **"Imbloquable" viene mal escrito** en la fuente (Beleth #052, Nimrod #084).
   Un ``\\bImbloqueable\\b`` se los pierde. De ahi la entrada con typo.

2. **"Indestructible" e "Indesterrable" NO son la misma keyword.** Es la
   trampa más cara de esta lista, porque parecen sinónimos y no lo son. El DAR
   Glosario las define por la ZONA que protegen:
       "Indestructible. Esta carta no puede ser Destruida."  -> Cementerio
       "Indesterrable.  Esta carta no puede ser Desterrada."   -> Destierro
   Antes este modulo las normalizaba a un solo flag, con la suposicion de que
   eran dos escrituras de lo mismo. Era falso: 8 cartas del pool real tienen
   Indesterrable y 2 de ellas (Semyazza #031, Shango #180) quedaban con la
   proteccion equivocada. Son dos flags y cada uno gobierna su zona.

3. **La posicion importa.** "Furia" aparece 53 veces pero solo 28 al inicio.
   Las otras 25 son REFERENCIAS ("cuando un Aliado con Furia entra en juego"):
   la carta habla de Furia ajena, no la tiene. Por eso se parsea la SECUENCIA
   INICIAL de palabras clave, no se busca la palabra suelta en cualquier parte.

Lo que este modulo NO hace: interpretar el significado de las habilidades.
Eso es el motor de efectos (Fase 6b). Acá solo se extraen las palabras clave
mecanicas que el combate necesita.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

# --- flags de CardInst (bitmask) -----------------------------------
KW_FURIA = 1 << 0
KW_IMBLOQUEABLE = 1 << 1
KW_INDESTRUCTIBLE = 1 << 2
KW_EXHUMAR = 1 << 3
KW_UNICA = 1 << 4
KW_AZI = 1 << 5
KW_BANDIDO = 1 << 6
KW_TITAN = 1 << 7
KW_NO_ATAQUE = 1 << 8
KW_NO_BLOQUEA = 1 << 9
#: "Indesterrable": no puede ser Desterrada (ir al Destierro). DISTINTA de
#: Indestructible, que impide ir al Cementerio. Ver la nota 2 del modulo.
KW_INDESTERRABLE = 1 << 10
#: ?Puede atacar cuando entra en juego?: rompe la espera de la Fase de
#: Agrupacion igual que Furia, pero NO es Furia para efectos que la consultan.
KW_ATAQUE_AL_ENTRAR = 1 << 11

#: Nombre legible de cada flag.
NOMBRE_FLAG: dict[int, str] = {
    KW_FURIA: "Furia",
    KW_IMBLOQUEABLE: "Imbloqueable",
    KW_INDESTRUCTIBLE: "Indestructible",
    KW_INDESTERRABLE: "Indesterrable",
    KW_EXHUMAR: "Exhumar",
    KW_UNICA: "Única",
    KW_AZI: "Azi",
    KW_BANDIDO: "Bandido",
    KW_TITAN: "Titán",
    KW_NO_ATAQUE: "No puede atacar",
    KW_NO_BLOQUEA: "No puede bloquear",
    KW_ATAQUE_AL_ENTRAR: "Ataque al entrar",
}

#: Texto -> flag. Se aceptan varias escrituras por keyword.
#: El orden NO importa: se matching por palabra completa.
KEYWORDS: dict[str, int] = {
    "Furia": KW_FURIA,
    "Imbloqueable": KW_IMBLOQUEABLE,
    "Exhumar": KW_EXHUMAR,
    "Indestructible": KW_INDESTRUCTIBLE,
    "Indesterrable": KW_INDESTERRABLE,
    "Única": KW_UNICA,
    "Unica": KW_UNICA,
}

#: Variantes con typo confirmadas en la fuente. Se listan explicitas para
#: documentar el problema, aunque la busqueda por distancia de edicion ya las
#: cubre. La edicion AyD Vigilantes tiene TRES escrituras distintas de
#: "Imbloqueable":
#:     "Imbloqueable"  7 cartas (correcta)
#:     "Imbloquable"   1 carta  (Cain #032)
#:     "Imbloqueble"   2 cartas (Beleth #052, Nimrod #084)
#: Si solo se aceptara la correcta, esas 3 cartas serian bloqueables.
#:
#: "Indesterrable" NO aparece aqui: no es un typo de "Indestructible", es otra
#: keyword. Estuvo mal puesta en esta tabla, que es exactamente como se
#: confundo durante meses.
KEYWORDS_TYPO: dict[str, int] = {
    "Imbloquable": KW_IMBLOQUEABLE,
    "Imbloqueble": KW_IMBLOQUEABLE,
}

#: Longitud minima para aceptar un typo por distancia de edicion. Palabras
#: cortas se exigen exactas: si no, "Furiosa" (distancia 2 de "Furia", pero
#: corta) o "Exhuma" (distancia 1, corta) producirian falsos positivos.
MIN_LEN_PARA_TYPO = 8


def _dist1(a: str, b: str) -> bool:
    """True si ``a`` y ``b`` difieren en a lo sumo una edicion.

    Implementacion de Levenshtein con corte temprano en 2: no hace falta la
    matriz completa y es O(len).
    """
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        return sum(1 for x, y in zip(a, b, strict=True) if x != y) <= 1
    # diferencia de 1: la mas larga debe tener un caracter sobrante
    if la < lb:
        a, b = b, a
    i = j = 0
    saltadas = 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            i += 1
            j += 1
        else:
            saltadas += 1
            if saltadas > 1:
                return False
            i += 1
    return True


def _buscar_keyword(token: str) -> int | None:
    """Busca el flag de un token: exacto, typo conocido, o distancia 1."""
    flag = KEYWORDS.get(token)
    if flag is not None:
        return flag
    flag = KEYWORDS_TYPO.get(token)
    if flag is not None:
        return flag
    if len(token) < MIN_LEN_PARA_TYPO:
        return None
    minus = token.lower()
    for nombre, f in KEYWORDS.items():
        if len(nombre) >= MIN_LEN_PARA_TYPO and _dist1(minus, nombre.lower()):
            return f
    return None


#: "Se considera X en todas las Zonas": cambia la Raza de la carta.
#: No son palabras clave sino una sustitucion, pero se parsean igual.
CAMBIOS_RAZA: dict[str, int] = {
    "Azi": KW_AZI,
    "Bandido": KW_BANDIDO,
    "Titán": KW_TITAN,
    "Titan": KW_TITAN,
}

#: Frases que son palabras clave aunque no sean un token suelto.
KEYWORDS_FRASE: list[tuple[str, int]] = [
    (r"No puede atacar", KW_NO_ATAQUE),
    (r"No puede bloquear", KW_NO_BLOQUEA),
    (r"Puede atacar cuando entra en juego", KW_ATAQUE_AL_ENTRAR),
]

#: Una keyword es un token. Se captura la PALABRA COMPLETA (todo lo que no sea
#: espacio ni puntuacion) y recien despues se busca en el catalogo.
#:
#: Antes era ``[A-Z][a-z]+``, que matcheaba "Furia" dentro de "FuriaX" y dejaba
#: la X suelta: "FuriaX. Cuando entra" se reconocia como Furia. Eso es un falso
#: positivo. Con ``[^\s.,;:()]+`` el token es "FuriaX" y no esta en el catalogo.
_TOKEN = r"[^\s.,;:()]+"
# El grupo 2 captura el separador, porque hace falta para saber si la keyword
# siguiente venia separada por punto ("Furia. Imbloqueable.") o pegada al
# texto ("Furia Cuando entre..."). Ojo: si el separador se consumiera sin
# capturarlo, despues no se podria distinguir y el bucle cortaria tras la
# primera keyword.
_RE_SEGMENTO = re.compile(rf"^({_TOKEN})(\s*[.,])?\s*")
_RE_RAZA = re.compile(r"Se considera ([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+) en todas las Zonas")


def _normalizar(s: str) -> str:
    return " ".join(s.split())


def parsear_keywords(texto_habilidad: str) -> int:
    """Devuelve el bitmask de keywords de una carta a partir de su texto.

    Solo mira la SECUENCIA INICIAL de palabras clave, separado por punto. Asi
    "cuando un Aliado con Furia entra en juego" no le da Furia a la carta: la
    palabra esta al medio, no al principio.
    """
    h = _normalizar(texto_habilidad or "")
    if not h:
        return 0
    flags = 0

    # "Se considera Azi en todas las Zonas" puede ir en cualquier parte.
    for encontrado in _RE_RAZA.finditer(h):
        flag = CAMBIOS_RAZA.get(encontrado.group(1))
        if flag:
            flags |= flag

    # Secuencia inicial de keywords: repetimos mientras el texto empiece por
    # una palabra clave seguida de punto o coma.
    resto = h
    for _ in range(8):  # tope defensivo
        m = _RE_SEGMENTO.match(resto)
        if not m:
            break
        palabra, separador = m.group(1), m.group(2)
        flag = _buscar_keyword(palabra)
        if flag is None:
            break  # ya no es una keyword: el resto es texto de habilidad
        flags |= flag
        resto = resto[m.end():]
        # la keyword siguiente solo cuenta si venia separada por punto o coma.
        if not separador or "." not in separador:
            break

    # Frases sueltas al inicio (No puede atacar / No puede bloquear).
    for patron, flag in KEYWORDS_FRASE:
        if re.match(patron, resto) or re.match(patron, h):
            flags |= flag
    return flags


def keywords_de(texto_habilidad: str) -> list[str]:
    """Los mismos flags, como nombres legibles (util para tests y UI)."""
    flags = parsear_keywords(texto_habilidad)
    return [NOMBRE_FLAG[f] for f in NOMBRE_FLAG if flags & f]


def describir(flags: int) -> str:
    """Flags -> 'Furia, Imbloqueable' para logs."""
    return ", ".join(NOMBRE_FLAG[f] for f in NOMBRE_FLAG if flags & f)


def describe_all(flags: int) -> str:
    """Como ``describir`` pero con las claves de flag, para diagnostico fino."""
    partes = [f"{NOMBRE_FLAG[f]}(0x{f:x})" for f in NOMBRE_FLAG if flags & f]
    return ", ".join(partes) if partes else "(ninguna)"


def tiene(flags: int, flag: int) -> bool:
    return bool(flags & flag)


def alguna(flags: Iterable[int]) -> bool:  # pragma: no cover - azucar
    return any(flags)
