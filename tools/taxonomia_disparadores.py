"""Extraccion empirica de la taxonomia de disparadores.

En vez de inventar una lista de disparadores y ver que cartas caen, se hace al
reves: se parte el texto de las 302 cartas en oraciones, se aísla la clausula
INICIAL de cada una (que es donde vive el disparador: "Cuando entra en juego,
gana 2 de Oro" -> el disparador es "Cuando entra en juego") y se agrupan las
clausulas iniciales normalizadas.

Las clausulas repetidas son disparadores reales. Las que aparecen una sola vez
hay que mirarlas: o son un disparador raro, o no son un disparador y el verbo
se奇怪o por otra cosa. La lista de residuo es la parte importante: si un texto
no produce ninguna clausula reconocible, NO se descarta, se reporta.
"""

from __future__ import annotations

import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.engine import CardDb

DB = CardDb.load()

# Ruido tipografico de la API: los textos traen \n y espacios raros.
def limpiar(t: str) -> str:
    t = re.sub(r"\\n|\s*\n\s*", " ", t or "")
    t = re.sub(r"\s+", " ", t)
    return t.strip()


def oraciones(texto: str) -> list[str]:
    """Parte por '. ' y por '; '. MyL usa ambos como separadores de oracion."""
    t = limpiar(texto)
    partes = re.split(r"(?<=[.;])\s+", t)
    return [p.strip() for p in partes if p.strip()]


# Palabras que, si aparecen al principio, NO forman parte del disparador.
# Sirve para separar "Cuando entra en juego, ..." (disparador) de
# "... el portador gana Furia" (efecto, no disparador).
CONECTORES = {
    "el", "la", "los", "las", "este", "esta", "estos", "estas", "ese", "esa",
    "un", "una", "unos", "unas", "tu", "tus", "su", "sus", "cada", "cualquier",
    "cualquiera", "se", "si", "y", "o", "pero", "sin", "con", "al", "a", "de",
    "del", "por", "para", "tras", "luego", "durante", "cuando", "mientras",
    "puedes", "puede", "gana", "roba", "roban", "busca", "mueve", "destruye", "destruido", "devuelve", "anula", "exhuma", "descarta",
}


def clausula_inicial(orc: str) -> str:
    """La parte antes de la primera coma, si esa parte es corta.

    "Cuando entra en juego, roba 1" -> "Cuando entra en juego"
    "Si controlas 2 o mas Aliados, gana 1 de Fuerza" -> "Si controlas 2 o mas Aliados"
    "En tu Vigilia, una vez por turno, ..." -> "En tu Vigilia"
    """
    if "," not in orc:
        return orc
    cabeza = orc.split(",", 1)[0].strip()
    # Una clausula inicial "de disparador" es relativamente corta. Si es larga,
    # la coma no separa el disparador: es una aposicion.
    return cabeza if len(cabeza) <= 60 else orc


def main() -> int:
    todas = DB.all()

    cab = Counter()
    donde = defaultdict(set)
    sin_cabecera = []

    for d in todas:
        h = limpiar(d.habilidad)
        if not h:
            sin_cabecera.append((d, "sin texto"))
            continue
        orcs = oraciones(h)
        for i, o in enumerate(orcs):
            c = clausula_inicial(o)
            if i == 0 or c.lower().startswith(
                ("cuando", "en tu", "en la", "al", "durante", "si ", "una vez",
                 "cada", "antes de", "despues de", "al final", "al comienzo", "tras")
            ):
                cab[c] += 1
                donde[c].add(d.id)
        # una carta sin ningun disparador candidato
        if not any(
            clausula_inicial(o).lower().startswith(
                ("cuando", "en tu", "en la", "al", "durante", "si ", "una vez",
                 "cada", "antes de", "despues de", "al final", "al comienzo", "tras")
            )
            for o in orcs
        ):
            sin_cabecera.append((d, h[:120]))

    print("=" * 78)
    print(f"CLAUSULAS INICIALES (disparadores candidatos): {len(cab)} distintas")
    print("=" * 78)
    for c, n in cab.most_common():
        if n >= 2:
            print(f"  {n:4} cartas  {c!r}")

    print("\n" + "=" * 78)
    print("CLAUSULAS RARAS (1 sola carta):_revise_a mano")
    print("=" * 78)
    for c, n in cab.most_common():
        if n == 1:
            print(f"        1 carta   {c!r}")

    print("\n" + "=" * 78)
    print(f"RESIDUO: {len(sin_cabecera)} cartas SIN clausula de disparador reconocible")
    print("=" * 78)
    for d, txt in sin_cabecera:
        print(f"\n  #{d.numero} {d.nombre}  [{d.tipo.value}] coste={d.coste_oro}")
        print(f"    {txt!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
