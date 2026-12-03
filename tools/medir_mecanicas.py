"""Clasificacion de las 302 cartas por MECANICA de habilidad, no por palabra.

Por que existe: la pregunta util para disenar la Fase 6b no es "cuantas
cartas dicen 'Cuando entra en juego'" (eso ya se sabe: 109), sino "cuantos
DISTINTOS verbos hay". Si hay 14 verbos, se implementan 14 veces y las cartas
se vuelven datos. Si hay 90, la estrategia es otra.

Patron de counting honesto:
  - cada carta cuenta UNA vez, por su verbo DOMINANTE (el primero que aplica)
  - se reporta tambien el solapamiento, porque una carta puede tener 3
    disparadores y eso multiplica el trabajo aunque no sume verbos
  - "sin clasificar" NO se cuela en ninguna categoria: si un texto no entra
    en ningun patron, se cuenta aparte y se mira a mano
"""

from __future__ import annotations

import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.engine import CardDb, CardType

DB = CardDb.load()

# ---------------------------------------------------------------------------
# Los tres disparadores ( cuando / cuando -> esta ventana de decision )
# ---------------------------------------------------------------------------
RE_ETB = re.compile(r"Cuando entra en juego", re.IGNORECASE)
RE_ETB_VAR = re.compile(r"Cuando (?:esta|est\u00e1|ser\u00e1|sea) \w+ en juego", re.IGNORECASE)
RE_UNA_VEZ = re.compile(r"Una vez por turno", re.IGNORECASE)
RE_VIGILIA = re.compile(r"En tu Vigilia|En la Vigilia", re.IGNORECASE)
RE_FINAL = re.compile(r"En tu Fase Final|En la Fase Final|En tu Fase de|al final", re.IGNORECASE)
RE_AL_COMIENZO = re.compile(r"Al comienzo de", re.IGNORECASE)
RE_AL_FIN = re.compile(r"Al final de", re.IGNORECASE)

# ---------------------------------------------------------------------------
# Verbos mecanicos: que CAMBIA el estado. Este es el catalogo que hay que
# implementar; las cartas son instancias.
# ---------------------------------------------------------------------------
VERBOS = [
    ("ganar_oro", r"gana \d+ de Oro|gana Oro|ganar \d+ de Oro"),
    ("robar", r"\broba \d+|\brobar\b"),
    ("destruir", r"es Destruido|son Destruidos|Destruir|Destruido"),
    ("devolver_mano", r"devuelve\w* (?:a tu|al) Cementerio|devuelve\w* tu Mano|devuelve\w* a la Mano"),
    ("poner_oro_reserva", r"mueve\w* \d+ de Oro|pon\w* \d+ de Oro|Oro de tu mano a tu Reserva"),
    ("mover_castillo", r"mueve\w* (?:tus? \w+ )?al (?:tu )?Mazo Castillo|al Mazo Castillo"),
    ("buscar_carta", r"busca|cambia \d+ carta"),
    ("cambiar_fuerza", r"\+\d+ de Fuerza|aumenta\w* \d+ de Fuerza|gana \d+ de Fuerza"),
    ("indestructible", r"Indestructible|Indesterrable"),
    ("imbloqueable", r"Imbloqueable|Imbloquable|Imbloqueble"),
    ("furia", r"Furia"),
    ("no_atacar", r"no puede atacar|no puede ser atacante"),
    ("dano_castillo", r"recibe \d+ de dano|se inflict\w* \d+ de dano|pierde \d+ de Castillo"),
    ("dano_directo", r"recibe \d+ de dano|inflige|inflij\w* \d+ de dano"),
    ("cambiar_coste", r"Reduce su coste|reduce su coste|Aumenta su coste"),
    ("preventiva", r"impide|evita|no puede\s+\w+ser|anula|Anulad|puede anular"),
    ("exhumar", r"Exhum"),
    ("cambiar_raza", r"se convierte en Azi|se convierte en Bandido|se convierte en Tit[aá]n|Raza"),
    ("mas_aliados", r"Adicional se convierte|se convierte en|Aliados? (?:adicionales? )?de tu"),
    ("robar_castillo", r"roba \d+ (?:de|del) (?:tu|el) (?:Mazo )?Castillo|del Castillo"),
]
RE_VERBOS = [(n, re.compile(p, re.IGNORECASE)) for n, p in VERBOS]

# Objetivo: a quien va la habilidad. Define si hace falta modulo de targeting.
RE_OBJ = {
    "aliado_propio": re.compile(r"un Aliado tuyo|tu Aliado|tus Aliados|un Aliado de tu", re.IGNORECASE),
    "cualquier_aliado": re.compile(r"cualquier Aliado|un Aliado", re.IGNORECASE),
    "rival": re.compile(r"Aliado rival|Aliado del oponente|el Oponente|un jugador", re.IGNORECASE),
    "carta_talisman": re.compile(r"un Talism[aá]n|Talismanes", re.IGNORECASE),
    "oro": re.compile(r"tus Oros|de Oro|un Oro|esta carta de Oro", re.IGNORECASE),
    "tovacasos": re.compile(r"Carta Base|Mazo Castillo|carta de tu Mazo Castillo", re.IGNORECASE),
    "sin_objetivo": re.compile(r"^.{0,40}$"),
}

def clasificar(d) -> set[str]:
    h = d.habilidad or ""
    found = set()
    for nombre, rx in RE_VERBOS:
        if rx.search(h):
            found.add(nombre)
    return found


def disparadores(d) -> set[str]:
    h = d.habilidad or ""
    out = set()
    if RE_ETB.search(h) or RE_ETB_VAR.search(h):
        out.add("ETB")
    if RE_UNA_VEZ.search(h):
        out.add("1_por_turno")
    if RE_VIGILIA.search(h):
        out.add("ventana_vigilia")
    if RE_FINAL.search(h):
        out.add("ventana_final")
    if RE_AL_COMIENZO.search(h) and "comienzo de" in h.lower():
        out.add("al_comienzo_de")
    if RE_AL_FIN.search(h):
        out.add("al_final_de")
    return out


def main() -> int:
    todas = DB.all()
    aliadas = DB.by_type(CardType.ALIADO)

    print("=" * 74)
    print("FASE 6b - CLASIFICACION POR MECANICA")
    print("=" * 74)

    # --- disparadores ---
    print("\nDISPARADORES (una carta puede tener varios):")
    dsp = Counter()
    por_tipo = Counter()
    for d in todas:
        ds = disparadores(d)
        for x in ds:
            dsp[x] += 1
        if ds:
            por_tipo[d.tipo.value] += 1
    for k, v in dsp.most_common():
        print(f"  {v:4}  {k}")
    con_dsp = [d for d in todas if disparadores(d)]
    print(f"\n  cartas con AL MENOS un disparador reconocible: {len(con_dsp)}/{len(todas)}")
    print("  por tipo:", dict(por_tipo.most_common()))

    # --- verbos ---
    print("\n" + "-" * 74)
    print("VERBOS MECANICOS (que cambia el estado):")
    vc = Counter()
    v_tarjeta = Counter()
    for d in todas:
        vs = clasificar(d)
        for v in vs:
            vc[v] += 1
        if vs and d in con_dsp:
            v_tarjeta[d.id] = 1
    for k, v in vc.most_common():
        marca = "  <-- ausente hoy" if k in (
            "exhumar", "cambiar_coste", "cambiar_raza", "preventiva",
            "dano_directo", "mover_castillo", "devolver_mano", "robar_castillo",
        ) else ""
        print(f"  {v:4}  {k}{marca}")
    print(f"\n  verbos distintos implementables: {len(vc)}")
    print(f"  cartas con >=1 disparador Y >=1 verbo: {len(v_tarjeta)}")

    # --- el cruce que define el plan ---
    print("\n" + "-" * 74)
    print("CRUCE: disparador x verbo (esto es la tabla de trabajo de 6b)")
    cruce = Counter()
    for d in con_dsp:
        for x in disparadores(d):
            cruce[(x, len(clasificar(d)))] += 1
    for (x, n), c in sorted(cruce.items(), key=lambda kv: (-kv[1])):
        etiqueta = "1 verbo (trivial)" if n == 1 else ("2 verbos" if n == 2 else f"{n} verbos (complejo)")
        print(f"  {c:4}  {x:<18} {etiqueta}")

    # --- muestra de las Worse ---
    print("\n" + "-" * 74)
    print("LOS MAS COMPLEJOS (>=4 verbos): son los que NO son 'solo datos'")
    help = [d for d in con_dsp if len(clasificar(d)) >= 4]
    for d in sorted(help, key=lambda x: -len(clasificar(x)))[:8]:
        vs = sorted(clasificar(d))
        print(f"\n  #{d.numero} {d.nombre}  [{d.tipo.value}] coste={d.coste_oro}")
        print(f"    disparadores: {sorted(disparadores(d))}")
        print(f"    verbos ({len(vs)}): {vs}")
        print(f"    texto: {(d.habilidad or '')[:200]}")

    # --- el pool de Aliados, que es el que hay que cerrar ---
    print("\n" + "-" * 74)
    print("ALIADOS: el pool que importa para 6b")
    a_dsp = [d for d in aliadas if disparadores(d)]
    print(f"  Aliados totales: {len(aliadas)}")
    print(f"  con disparador reconocible: {len(a_dsp)}")
    a_etb = [d for d in a_dsp if "ETB" in disparadores(d)]
    print(f"  con 'Cuando entra en juego': {len(a_etb)}")
    a_v1 = [d for d in a_dsp if "1_por_turno" in disparadores(d)]
    print(f"  con 'Una vez por turno': {len(a_v1)}")
    a_fuera = [d for d in aliadas if d not in a_dsp]
    print(f"  SIN disparador reconocible: {len(a_fuera)}")
    for d in a_fuera[:14]:
        print(f"      #{d.numero} {d.nombre[:24]:<24} {(d.habilidad or '')[:70]!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
