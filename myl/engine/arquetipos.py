"""Arquetipos por concordancia de nombre (DAR Furia Extendido 4.9).

Que es un arquetipo
-------------------
No es una Raza. Las 9 razas del juego son Sombra, Caballero, Eterno, Bestia,
Sacerdote, Dragón, Faerie, Guerrero y Héroe, y vienen del icono. Azi, Titán,
Bandido y Sello son **raíces léxicas del nombre**: "una carta Azi" es una elipsis
de "una carta cuyo nombre concuerda con la raíz Azi".

Esto NO es lo mismo que una raza adquirida. La cláusula "Se considera X en todas
las Zonas" que el dictamen 02 daba por buena **no existe en ninguna de las 302
cartas**; era una invención de la API de la que se copió la base, y el dictamen 03
(D21.1) la revocó expresamente.

Por que una lista y no una regla
--------------------------------
Porque la regla lexical que propone el dictamen NO reproduce su propia
clasificacion. Dice evaluar tokens de palabra completa, "\\bAzi\\b", y eso:

  - #163 Nephilim **Titánico**  -> NO coincide, pero el dictamen lo INCLUYE.
  - #114 Los Siete **Sellos**   -> NO coincide, pero el dictamen lo INCLUYE.

Las dos entran por un motivo semantico, no lexico: en #163 el texto dice "Tus
DEMAS Aliados Titan", y solo puedes excluirte de un grupo si perteneces a el; en
#114 el texto distingue "cartas Sello" (que incluye a esta) de "Talismanes
Sello" (los siete). Y las otras dos excepciones que la lista descarta SI son
decidibles por la raiz:

  - #123 Angel **Razi**el -> "azi" es interior a un lema hebreo indivisible.
  - #275 Aniquilar **Titanes** -> plural flexionado, y hostile al arquetipo.

Asi que la unica implementacion que reproduce la tabla entera es una **lista
 explicita**, con el motivo de cada entrada y de cada ausencia. Una regex
 sobre el nombre daria un conjunto distinto del que el dictamen declara, y la
 diferencia serian dos cartas que el dictamen dice que son miembros.
"""

from __future__ import annotations

#: Numeros de carta que pertenecen a cada arquetipo. Clave: la raiz lexica.
#:
#: Se indexa por NUMERO y no por nombre a proposito: el nombre cambia (Valefor
#: se renombra), el numero no. Y se verificó carta a carta que estas 21 son las
#: unicas cuyo nombre contiene la raiz.
ARQUETIPOS: dict[str, frozenset[int]] = {
    "azi": frozenset({151, 152, 175}),
    "titan": frozenset({
        146, 163, 164, 167,
        4045, 4077, 4114, 4174, 4144, 4204,
        4118, 4178, 4124, 4184, 4147, 4207, 4284, 4223,
    }),
    "ignis": frozenset({4076, 4113, 4173}),
    "bandido": frozenset({127, 139, 170, 176, 1094}),
    "sello": frozenset({42, 61, 62, 106, 107, 114, 140, 169}),
    # ECL-012 Q3: «Angel» no es una Raza (hay nueve) ni cuenta el texto epico
    # (DAR 01:26-28); es el Aliado cuyo nombre contiene la palabra «Angel».
    "angel": frozenset({2, 6, 30, 50, 123, 249, 299}),
    # F4 D.DANO 1B-2 (#267): «cuatro Aliados Jinete» son las cuatro cartas cuyo
    # nombre es «Jinete de ...» (266, 267, 268 y 269). Lista explicita, como el
    # resto: el texto no define el grupo por otra via.
    "jinete": frozenset({266, 267, 268, 269}),
}

#: Raiz -> alias aceptados en el texto de las cartas. Se normaliza sin tildes y
#: en minusculas, asi que "Titan" y "Titán" son la misma clave.
ALIAS: dict[str, str] = {
    "titan": "titan",
    "titán": "titan",
    "ignis": "ignis",
    "azi": "azi",
    "bandido": "bandido",
    "sello": "sello",
    "sellos": "sello",
    "angel": "angel",
    "angeles": "angel",
}

#: Los cuatro casos que hubo que decidir a mano, con el motivo. Se guardan para
#: que la exclusion no parezca un olvido cuando alguien lea la lista.
EXCLUIDAS: dict[str, dict[int, str]] = {
    "azi": {
        123: "Angel Raziel: 'azi' es interior al lema hebreo (R-azi-el), "
             "no comparte raiz lexica.",
    },
    "angel": {
        171: "Alas de Angel: es un Arma, y las clausulas que dicen «Angel» "
             "hablan de Aliados.",
        112: "Diadema Angelical: Oro; «Angelical» no es la palabra «Angel».",
        286: "Angelus: Oro; no contiene la palabra «Angel» completa.",
    },
    "titan": {
        275: "Aniquilar Titanes: plural flexionado, y hostile al arquetipo. "
             "Su texto no menciona Titanes en absoluto.",
        4051: "Aniquilar Titanes (reimpresión): mismo criterio que #275.",
    },
}


def normalizar(raiz: str) -> str:
    """Reduce una raiz escrita en una carta a la clave de ``ARQUETIPOS``."""
    import unicodedata

    plana = "".join(c for c in unicodedata.normalize("NFD", raiz or "")
                    if unicodedata.category(c) != "Mn")
    return ALIAS.get(plana.strip().lower(), plana.strip().lower())


def es_arquetipo(numero: int | str, raiz: str) -> bool:
    """Si la carta de ese numero pertenece al arquetipo de esa raiz."""
    try:
        clave = normalizar(raiz)
        grupo = ARQUETIPOS.get(clave)
        if grupo is None:
            return False
        return int(str(numero).lstrip("0") or 0) in grupo
    except (TypeError, ValueError):
        return False


def miembros(raiz: str) -> list[int]:
    return sorted(ARQUETIPOS.get(normalizar(raiz), frozenset()))


def arquetipos_de(numero: int | str) -> list[str]:
    """Todos los arquetipos a los que pertenece una carta."""
    try:
        n = int(str(numero).lstrip("0") or 0)
    except (TypeError, ValueError):
        return []
    return sorted(k for k, v in ARQUETIPOS.items() if n in v)


def resumen() -> str:
    lineas = ["ARQUETIPOS (concordancia de nombre, no son razas):"]
    for raiz, grupo in sorted(ARQUETIPOS.items()):
        lineas.append(f"  {raiz:<10} {len(grupo)} cartas: "
                      f"{', '.join('#' + str(n).zfill(3) for n in sorted(grupo))}")
        for num, motivo in EXCLUIDAS.get(raiz, {}).items():
            lineas.append(f"             excluye #{num}: {motivo}")
    return "\n".join(lineas)
