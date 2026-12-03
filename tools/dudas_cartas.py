"""Dudas concretas sobre las cartas,(localizadas y con evidencia).

Este script NO intenta resolver las dudas: las lista, con la evidencia que las
sustenta. La razon es que una duda de reglas que se resuelve "a ojo" termina
convertida en una regla silenciosamente incorrecta en el motor, y eso es
exactamente lo queectedo en la auditoria de la fase 7a: un bug de dano al
atacante que dos testsgaben por correcto.

Cada duda dice: que la produce, cuantas cartas afecta, y por que NO se puede
resolver leyendo solo el texto de la carta.
"""

from __future__ import annotations

import os
import re
import sys
from collections import Counter, defaultdict

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from myl.engine import CardDb, CardType, Zone  # noqa: E402

DB = CardDb.load()


def norm(t):
    return re.sub(r"\s+", " ", (t or "").replace("\n", " ")).strip()


def main() -> int:
    todas = DB.all()

    # ------------------------------------------------------------------
    print("=" * 78)
    print("D1  NOMBRES DUPLICADOS en la base")
    print("=" * 78)
    por_nombre = defaultdict(list)
    for d in todas:
        por_nombre[d.nombre].append(d)
    dups = {n: v for n, v in por_nombre.items() if len(v) > 1}
    print(f"  {len(dups)} nombres con mas de una ficha, {sum(len(v) for v in dups.values())} cartas afectadas")
    for n, v in sorted(dups.items())[:12]:
        filas = " | ".join(
            f"#{d.numero} id={d.id} {d.tipo.value[:4]} c={d.coste_oro} f={d.fuerza} "
            f"raza={d.raza_slug or '-'} unica={'Única' in (d.habilidad or '')}"
            for d in v
        )
        txts = {norm(d.habilidad)[:60] for d in v}
        mismo = "MISMO texto" if len(txts) == 1 else "TEXTOS DISTINTOS"
        print(f"\n  {n!r}  ({len(v)} fichas, {mismo})")
        print(f"    {filas}")

    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("D2  ¿EXISTE LA ZONA DESTIERRO en el motor?")
    print("=" * 78)
    zonas = [z.name for z in Zone]
    print(f"  zonas implementadas: {zonas}")
    tiene_destierro = any("DESTIERRO" in z for z in zonas)
    print(f"  Destierro implementado: {tiene_destierro}")
    n_destierro = [d for d in todas if re.search(r"Destierro", d.habilidad or "", re.I)]
    print(f"  cartas que MENCIONAN Destierro: {len(n_destierro)}")
    if not tiene_destierro and n_destierro:
        print("  -> IMPOSIBLE implementarlas: el texto exige una zona que el motor no tiene.")
        print("     Es la duda mas grande de la lista y hay que resolverla antes de 6b.")

    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("D3  TEXTOS SOSPECHOSOS (truncados, vacios, o con ruido)")
    print("=" * 78)
    sospechosos = []
    for d in todas:
        h = norm(d.habilidad)
        if not h:
            continue
        if re.search(r"\bTODO\b|\.\.\.$|Ã|Â|\ufffd", h):
            sospechosos.append((d, "ruido de codificacion", h))
        elif len(h) > 0 and h[-1] not in ".!?0123456789" and not h.endswith(")"):
            # un texto de habilidad no deberia terminar a mitad de frase
            if not re.search(r"(Oro|Furia|Indestructible|Imbloqueable|Única|Antes|Después)$", h, re.I):
                sospechosos.append((d, "posiblemente truncado", h))
    print(f"  {len(sospechosos)} cartas")
    for d, motivo, h in sospechosos[:10]:
        print(f"    #{d.numero} {d.nombre}: {motivo}")
        print(f"      ...{h[-110:]!r}")

    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("D4  PALABRAS CLAVE en el texto que el parser NO reconoce")
    print("=" * 78)
    from myl.engine.keywords import parsear_keywords

    # palabras que aparecen como frase suelta y podrian ser reglas
    CANDIDATAS = [
        "Única", "Oro Inicial", "Ataque compulsory", "Cannot block", "No puede ser bloqueado",
        "Bandido", "Titán", "Azi", "Exhumar", "Indesterrable", "Doble", "Deck",
        "por el turno", "hasta tu próximo turno", "resto del turno",
    ]
    from myl.engine.keywords import KW_FURIA, KW_IMBLOQUEABLE, KW_INDESTRUCTIBLE

    print("  palabras clave MECANICAS que el parser NO cubre todavia:")
    for w in CANDIDATAS:
        n = sum(1 for d in todas if w.lower() in norm(d.habilidad).lower())
        if n:
            print(f"    {n:4} cartas mencionan {w!r}")

    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("D5  COSTES que no son un entero limpio")
    print("=" * 78)
    raros = [d for d in todas if d.coste_oro is not None and d.coste_oro < 0]
    print(f"  costes negativos: {len(raros)}")
    sin_coste_no_oro = [d for d in todas if d.coste_oro is None and d.tipo is not CardType.ORO]
    print(f"  no-Oro sin coste impreso: {len(sin_coste_no_oro)}")
    for d in sin_coste_no_oro[:10]:
        print(f"    #{d.numero} {d.nombre} [{d.tipo.value}]")
    oro_con_coste = [d for d in todas if d.tipo is CardType.ORO and d.coste_oro is not None]
    print(f"  Oros con coste impreso (deben ser jugables=false): {len(oro_con_coste)}")
    oro_cero = [d for d in oro_con_coste if d.coste_oro == 0]
    print(f"    de los cuales con coste 0: {len(oro_cero)}")

    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("D6  TEXTOS que dependen de una REGLA, no de una carta")
    print("=" * 78)
    REGLAS = {
        "orden de resolucion (objetivo se declara al activar o al resolver?)":
            r"al resolver|al ser resuelta|cuando se resuelva|al目标和|elige un objetivo",
        "anulacion de una carta jugada": r"Anulad|anulad",
        "cambios de control": r"gana el control|control de todas las cartas|no pueden ganar el control",
        "revelar mano": r"muestran? .*mano|revela",
        "azar /etop": r"al azar|azar",
        "limite de una vez por turno por carta o por turno":
            r"una vez por turno|Una vez en tu turno|por segunda vez en el turno",
    }
    for titulo, pat in REGLAS.items():
        n = sum(1 for d in todas if re.search(pat, d.habilidad or "", re.I))
        print(f"  {n:4} cartas dependen de: {titulo}")

    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("D7  CARTAS CUYA HABILIDAD ES UN 'MENU' (elegir entre efectos)")
    print("=" * 78)
    menues = [d for d in todas if re.search(r"Elige (?:un|dos|entre) (?:efecto|efectos|tipo)", d.habilidad or "", re.I) or re.search(r"\n\s*-\s", (d.habilidad or ""))]
    print(f"  {len(menues)} cartas")
    for d in menues[:14]:
        print(f"    #{d.numero} {d.nombre} [{d.tipo.value}]  -> {norm(d.habilidad)[:110]!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
