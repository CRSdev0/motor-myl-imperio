"""Validacion cruzada de datos/habilidades_6b.json.

El clasificador dice "100% clasificado", lo cual no significa "bien clasificado".
Esto comprueba que las categorias sean COHERENTES CON EL RESTO DEL MOTOR.

Cada asercion debe ser una regla que el motor pueda cumplir. Si una asercion
dice "un Oro nunca puede tener 'Cuando entra en juego'", y resulta que 4 Oros
de la edicion lo tienen, la asercion estaba equivocada, no las cartas. Esa
distincion importa: si el validador obliga a reescribir la realidad para que
pase, deja de validar y empieza a mentir.

Cada fallo es un dato que el motor va a leer y cumplir mal.
"""

from __future__ import annotations

import json
import os
import sys
from collections import Counter, defaultdict

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import cartas_pendientes
from myl.engine import CardDb, CardType

FALLOS: list[str] = []
N = 0


def chk(desc: str, cond: bool, extra: str = "") -> None:
    global N
    N += 1
    if not cond:
        FALLOS.append(f"{desc}  [{extra}]")
        print(f"  [FALLA] {desc}  {extra}")


def main() -> int:
    ruta = os.path.join(RAIZ, "datos", "habilidades_6b.json")
    with open(ruta, encoding="utf-8") as fh:
        data = json.load(fh)
    recs = data["cartas"]
    DB = CardDb.load()
    # Nombres que en la BD solo existen como promo: no pertenecen al pool real.
    _por = defaultdict(list)
    for d in DB.all():
        _por[d.nombre].append(d)
    PROMOS = {n for n, v in _por.items()
              if all(x.rareza in ("Promo", "Promocional") for x in v)}

    print("=" * 74)
    print("VALIDACION CRUZADA de habilidades_6b.json")
    print("=" * 74)

    esperado = data["total_cartas"]
    chk(f"el JSON declara y contiene las mismas {esperado} cartas", len(recs) == esperado, str(len(recs)))
    chk("el pool son cartas reales (sin promos ni reimpresiones)",
        all(not r["nombre"] in PROMOS for r in recs) if PROMOS else True, "")
    chk("ninguna queda como PENDIENTE", not [r for r in recs if r["categoria"] == "PENDIENTE"], "")
    chk("los ids son unicos", len({r["id"] for r in recs}) == len(recs), "")
    chk("los nombres son unicos (una ficha por carta de diseno)",
        len({r["nombre"] for r in recs}) == len(recs),
        str([n for n, c in Counter(r["nombre"] for r in recs).items() if c > 1][:5]))

    # 1. Talismanes: no entran al juego, luego no pueden tener ETB de permanente
    tal = [r for r in recs if r["tipo"] == CardType.TALISMAN.value]
    chk("todos los Talismanes estan como 'talisman'",
        all(r["categoria"] == "talisman" for r in tal), f"{len(tal)} talismanes")
    chk("ningun Talisman quedo como etb/activada/ventana_fase de 6b",
        not [r for r in tal if r["categoria"] in ("etb", "activada", "ventana_fase")],
        str([r["nombre"] for r in tal if r["categoria"] in ("etb", "activada", "ventana_fase")][:5]))

    # 2. Oros: S pueden tener 'Cuando entra en juego'. El DAR dice que no se
    #    JUEGAN, pero si que se PONEN en juego, y al ponerlas se dispara. Lo
    #    que no pueden es ser jugadas como carta con coste: eso lo garantiza
    #    el motor (Game._jugar_carta rechaza los Oros), no la clasificacion.
    oros = [r for r in recs if r["tipo"] == CardType.ORO.value]
    oros_etb = [r for r in oros if r["categoria"] == "etb"]
    print(f"\n  Oros con 'Cuando entra en juego' (dispara al ponerlos en juego): "
          f"{len(oros_etb)} -> {', '.join(sorted(r['nombre'] for r in oros_etb))}")
    chk("todo Oros con 'oro_auto_pagable' tiene el verbo auto_retirar",
        all("auto_retirar" in r["verbos"] for r in recs if r["categoria"] == "oro_auto_pagable"), "")

    # 3. jugables
    jugables = [r for r in recs if r["tipo"] in ("Aliado", "Tótem", "Arma")]
    chk("ningun Aliado/Totem/Arma quedo como 'talisman'",
        not [r for r in jugables if r["categoria"] == "talisman"], "")
    cats_6b = ("etb", "activada", "ventana_fase", "reaccion",
               "estatica_con_efecto", "keywords_o_estatica", "menu_efectos")
    chk("todo jugable tiene una categoria de 6b",
        all(r["categoria"] in cats_6b for r in jugables),
        str(sorted({r["categoria"] for r in jugables})))

    # 4. coherencia disparador <-> categoria
    act = [r for r in recs if r["categoria"] == "activada"]
    chk("toda carta 'activada' tiene un disparador de tipo 'activada'",
        all(any(d["t"] == "activada" for d in r["disparadores"]) for r in act),
        str([r["nombre"] for r in act if not any(d["t"] == "activada" for d in r["disparadores"])][:5]))
    ven = [r for r in recs if r["categoria"] == "ventana_fase"]
    chk("toda carta 'ventana_fase' tiene un disparador de tipo 'ventana'",
        all(any(d["t"] == "ventana" for d in r["disparadores"]) for r in ven), "")
    eta = [r for r in recs if r["categoria"] == "etb"]
    chk("toda carta 'etb' tiene el disparador etb",
        all(any(d["n"] == "etb" for d in r["disparadores"]) for r in eta), "")

    # 5. toda carta de 6b con disparador tiene al menos un verbo
    sin_verbo = [r for r in recs
                 if r["categoria"] in ("etb", "activada", "ventana_fase") and not r["verbos"]]
    chk("ninguna carta de 6b se queda sin verbos", not sin_verbo,
        str([(r["nombre"], r["texto"][:90]) for r in sin_verbo][:4]))

    # 6. los 15 de 'Reduce su coste'
    pend = set(cartas_pendientes(DB))
    marcados = {r["id"] for r in recs if r["coste_mod"]}
    chk("las cartas con 'Reduce su coste' estan marcadas coste_mod",
        pend.issubset(marcados), str([DB.get(i).nombre for i in sorted(pend - marcados)]))
    chk("no hay coste_mod de sobra", marcados.issubset(pend),
        str([DB.get(i).nombre for i in sorted(marcados - pend)][:6]))

    # 7. datos cruzan con la DB
    chk("los costes del JSON coinciden con la DB",
        all(r["coste_oro"] == (DB.get(r["id"]).coste_oro) for r in recs),
        str([r["nombre"] for r in recs if r["coste_oro"] != (DB.get(r["id"]).coste_oro)][:5]))

    # 8. el reparto real de 6b
    cont = [r for r in recs if r["continuo"]]
    print(f"\n  keywords_o_estatica ({len([r for r in recs if r['categoria']=='keywords_o_estatica'])}): "
          + ", ".join(r["nombre"] for r in recs if r["categoria"] == "keywords_o_estatica"))
    print("  sin_habilidad      (1): "
          + ", ".join(r["nombre"] for r in recs if r["categoria"] == "sin_habilidad"))
    print(f"  menu_efectos       ({len([r for r in recs if r['categoria']=='menu_efectos'])}): "
          + ", ".join(r["nombre"] for r in recs if r["categoria"] == "menu_efectos"))
    print(f"\n  con efecto CONTINUO (necesitan la capa de recalculo): {len(cont)}")
    print(f"    {', '.join(r['nombre'] for r in cont[:18])}{'...' if len(cont) > 18 else ''}")

    print("\n  QUE HAY QUE CONSTRUIR, en orden de trabajo:")
    de_6b = [r for r in recs if r["categoria"] in ("etb", "activada", "ventana_fase", "reaccion")]
    print(f"    cartas de 6b con disparador: {len(de_6b)}")
    for cat in ("etb", "activada", "ventana_fase", "reaccion"):
        sub = [r for r in de_6b if r["categoria"] == cat]
        vs = {v for r in sub for v in r["verbos"]}
        cont_n = sum(1 for r in sub if r["continuo"])
        print(f"      {cat:<14} {len(sub):>4}   verbos: {len(vs):>2}   continuas: {cont_n:>3}")
    solo_cont = [r for r in cont if r["categoria"] in ("estatica_con_efecto", "keywords_o_estatica")]
    print(f"    solo continuas (sin trigger): {len(solo_cont)}")

    print(f"\n{'=' * 74}")
    print(f"{N} aserciones, {len(FALLOS)} fallos")
    if FALLOS:
        for f in FALLOS:
            print("  - " + f)
        return 1
    print("OK: el JSON es coherente con el motor")
    return 0


if __name__ == "__main__":
    sys.exit(main())
