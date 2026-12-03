"""Analiza la complejidad de las 256 fichas de Libertadores.

No implementa nada: mide el texto para ordenar la implementacion de simple a
compuesta y detectar las mecanicas que no tienen precedente en Dracula.

Genera:
  * ``Documentacion/jugabilidad/LIBERTADORES_COMPLEJIDAD.json``
  * ``Documentacion/jugabilidad/LIBERTADORES_COMPLEJIDAD.md``

La puntuacion es una heuristica explicita: clausulas, keywords, disparadores,
condiciones, zonas, tipos, verbos distintos y banderas de interaccion. No
pretende ser una verdad absoluta; sirve para ordenar y para discutir el plan.

    python tools/analizar_libertadores.py
    python tools/analizar_libertadores.py --check-actualizado
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA_DB = os.path.join(RAIZ, "myl_libertadores.sqlite")
RUTA_DRACULA = os.path.join(RAIZ, "datos", "programas_dracula", "dracula.json")
DIR_SALIDA = os.path.join(RAIZ, "Documentacion", "jugabilidad")
RUTA_JSON = os.path.join(DIR_SALIDA, "LIBERTADORES_COMPLEJIDAD.json")
RUTA_MD = os.path.join(DIR_SALIDA, "LIBERTADORES_COMPLEJIDAD.md")

#: Niveles: (nivel, score_min, score_max, etiqueta, criterio).
#: Los cortes se eligieron sobre la distribucion real de las 256 fichas
#: (22 / 46 / 73 / 73 / 42 cartas), no sobre una escala teorica.
NIVELES = (
    (1, 0, 14, "Base", "1-2 clausulas, primitivas directas"),
    (2, 15, 18, "Simple", "2 clausulas, eleccion o disparador simple"),
    (3, 19, 22, "Media", "2-3 clausulas, varias condiciones o zonas"),
    (4, 23, 27, "Compleja", "3-4 clausulas, combate/control/escalado"),
    (5, 28, 999, "Compuesta", "multi-modo o mecanica sin precedente"),
)

KEYWORDS = (
    "Furia", "Exhumar", "Indestructible", "Imbloqueable", "Indesterrable",
    "Única", "Oro Inicial",
)

#: (nombre, patron). Un mismo verbo cuenta una sola vez por carta.
VERBOS = (
    ("robar", r"\brob(?:a|ar|as|e|en)\b"),
    ("buscar", r"\bbusc(?:a|ar|as|o|an)\b"),
    ("desterrar", r"\bdesterr(?:a|ar|as|o|an|ado|ada|ados|adas)\b|\bDestierro\b"),
    ("barajar", r"\bbaraja(?:r|s|do|da|dos|das)?\b|\bBaraj"),
    ("botar", r"\bbot(?:a|ar|as|e|en|ado|ada)\b"),
    ("mostrar", r"\bmuestr(?:a|an|e|en)\b|\bmostrar\b"),
    ("modificar_fuerza", r"[+-]\s*\d+\s+de Fuerza|gan(?:a|an|e|en)\s+\d+\s+de Fuerza|pierd(?:e|en)\s+\d+\s+de Fuerza|duplica su Fuerza|Fuerza total"),
    ("conceder_keyword", r"gan(?:a|an|e|en)\s+(?:Furia|Imbloqueable|Indestructible|Indesterrable)|son\s+(?:Furia|Imbloqueable|Indestructible|Indesterrable)"),
    ("destruir", r"\bdestru(?:ye|ir|yan|ido|ida|idos|idas)\b"),
    ("jugar", r"\bjug(?:ar|a|as|ue|ues|ado|ada)\b"),
    ("poner_en_juego", r"\bpon(?:er|e|en|go|ga)\b.*\ben juego\b|\bentra en juego\b"),
    ("perder_habilidad", r"pierd(?:e|en)\s+su\s+habilidad|sin\s+habilidad|perder\s+su\s+habilidad"),
    ("anular", r"\banul(?:a|ar|ado|ada|ados|adas)\b"),
    ("convertir", r"\bconviert(?:e|en|erte|ertan)\b|\bconvertir\b"),
    ("mirar", r"\bmir(?:a|ar|as|e|en)\b"),
    ("nombrar", r"\bnombr(?:a|ar|as|e|en)\b"),
    ("subir", r"\bsub(?:e|ir|an|ió)\b"),
    ("descartar", r"\bdescart(?:a|ar|as|e|en|ado|ada)\b"),
    ("generar_oro", r"\bgener(?:a|ar|an|e|en)\b.*\bOro\b"),
    ("control", r"\bcontrol(?:a|ar|as|e|en|ado|ada)\b|\bgana el control\b"),
    ("prevenir", r"\bprev(?:iene|enir|én|enga|engan)\b"),
    ("cancelar", r"\bcancel(?:a|ar|an|e|en)\b"),
    ("copiar", r"\bcopi(?:a|ar|as|e|en)\b"),
    ("intercambiar", r"\bintercambi(?:a|ar|an)\b"),
    ("repetir", r"\brepit(?:e|an|ir|a)\b"),
)
VERBOS_RE = tuple((n, re.compile(p, re.IGNORECASE)) for n, p in VERBOS)

#: (nombre, patron). Un disparador cuenta una sola vez por carta.
DISPARADORES = (
    ("etb", r"cuando entra en juego|al entrar en juego|cuando esta carta entre"),
    ("ataque", r"cuando ataca|al atacar|cuando ataque|al declarar ataque"),
    ("bloqueo", r"cuando bloquea|al bloquear|cuando bloquee"),
    ("salida", r"cuando sale del juego|al salir del juego|cuando sea destruid|cuando sea desterrad|cuando sea barajad"),
    ("vigilia", r"en tu vigilia|en la vigilia"),
    ("fase_final", r"en tu fase final|en la fase final|al final del turno"),
    ("comienzo", r"al comienzo de"),
    ("cada_vez", r"cada vez que|siempre que"),
    ("activada", r"una vez por turno|una vez en tu turno|hasta dos veces por turno|hasta tres veces por turno"),
    ("respuesta", r"en respuesta a"),
    ("resolucion", r"cuando se resuelva"),
    ("mientras", r"mientras "),
    ("condicional", r"^si |, si |\. si "),
)
DISPARADORES_RE = tuple(
    (n, re.compile(p, re.IGNORECASE)) for n, p in DISPARADORES
)

#: (nombre, patron). Una condicion/eleccion cuenta una sola vez por carta.
CONDICIONES = (
    ("si", r"\bsi\b"),
    ("a_menos_que", r"a menos que"),
    ("por_cada", r"por cada"),
    ("hasta", r"hasta "),
    ("elige", r"\belige\b|\belegir\b"),
    ("puedes", r"\bpuedes\b|\bpuede\b"),
    ("paga", r"\bpaga\b|\bpagar\b"),
    ("sacrifica", r"\bsacrifica\b"),
    ("si_es_anulado", r"si es anulado"),
    ("si_es_barajado", r"si es barajado"),
    ("si_es_desterrado", r"si es desterrado"),
)
CONDICIONES_RE = tuple(
    (n, re.compile(p, re.IGNORECASE)) for n, p in CONDICIONES
)

ZONAS = (
    ("mano", r"\bmano\b"),
    ("castillo", r"\bcastillo\b"),
    ("cementerio", r"\bcementerio\b"),
    ("destierro", r"\bdestierro\b"),
    ("reserva", r"\breserva\b"),
    ("linea_defensa", r"l[ií]nea de defensa"),
    ("linea_ataque", r"l[ií]nea de ataque"),
    ("linea_apoyo", r"l[ií]nea de apoyo"),
    ("en_juego", r"\ben juego\b"),
)
ZONAS_RE = tuple((n, re.compile(p, re.IGNORECASE)) for n, p in ZONAS)

TIPOS = (
    ("aliado", r"\baliado"),
    ("arma", r"\barma"),
    ("talisman", r"\btalism[aá]n"),
    ("totem", r"\bt[oó]tem"),
    ("oro", r"\boro"),
)
TIPOS_RE = tuple((n, re.compile(p, re.IGNORECASE)) for n, p in TIPOS)

#: Mecanicas que el analisis marca para revision aunque la primitiva pueda
#: existir: no hay precedente textual en Dracula o el texto cambia de modelo.
MECANICAS_NUEVAS = (
    ("dinosaurio", r"dinosaurio"),
    ("redirigir_objetivos", r"cambia los objetivos|cambiar los objetivos"),
    ("si_es_barajado", r"si es barajado"),
    ("barajado_desde_mano", r"cuando sea barajado desde tu mano|"
                            r"cuando un aliado sea barajado de tu mano"),
    ("vigilia_oponente", r"puede ser puesto en juego en la vigilia oponente|"
                         r"en la vigilia oponente"),
    ("cambio_portador_disparo", r"cuando un arma cambie de portador"),
    ("intercambio_control", r"intercambia el control"),
    ("dano_al_destierro", r"da[nñ]o al destierro|hace da[nñ]o al destierro"),
)
MECANICAS_NUEVAS_RE = tuple(
    (n, re.compile(p, re.IGNORECASE)) for n, p in MECANICAS_NUEVAS
)

#: Frases que se buscan en Dracula para saber si hay precedente textual.
FRASES_MECANICAS = (
    "dinosaurio",
    "cambia los objetivos",
    "daño al destierro",
    "oro sin habilidad",
    "guerra de talismanes",
    "al comienzo del bloqueo",
    "al comienzo de cualquier fase",
    "en respuesta a",
    "copia",
    "repite",
    "repetir",
    "intercambia el control",
    "turno adicional",
    "fase adicional",
    "no puede ser barajado",
    "no puede perder su habilidad",
    "puede ser puesto en juego en la vigilia oponente",
    "si es anulado",
    "si es barajado",
    "si es desterrado",
    "cuando sea barajado desde tu mano",
    "cuando un arma cambie de portador",
    "pincheira",
    "historia alternativa",
    "al azar",
    "nombra una carta",
    "reduce su coste",
    "coste adicional",
    "no puede ser jugado sin pagar su coste",
)


def _norm(texto: str) -> str:
    return " ".join((texto or "").split())


def _sin_acentos(texto: str) -> str:
    base = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in base if not unicodedata.combining(c))


def _clausulas(texto: str) -> list[str]:
    return [x for x in re.split(r"(?<=[.;:])\s+", texto) if x.strip()]


def _flags(texto: str) -> dict[str, bool]:
    low = texto.lower()
    return {
        "eleccion": bool(re.search(
            r"\belige\b|\bpuedes\b|hasta |modo|^- |\n- ", low)),
        "escala": bool(re.search(
            r"por cada|tantos como|tantas como|igual a", low)),
        "reemplazo": bool(re.search(
            r"en vez de|no puede ser|no pueden ser|previene|prevenir|"
            r"prev[eé]n|cancela|anula|ignora|no puede perder", low)),
        "combate": bool(re.search(
            r"ataca|bloquea|combate|da[nñ]o|fuerza", low)),
        "control": bool(re.search(r"control|oponente|rival", low)),
        "coste_accion": bool(re.search(
            r"\bpaga\b|\bpagar\b|como coste|a cambio", low)),
        "multiobjetivo": bool(re.search(
            r"hasta dos|hasta tres|cualquier cantidad|todos los|cada |ambos",
            low)),
        "copia": bool(re.search(r"copia|repite|repetir", low)),
        "extra": bool(re.search(
            r"turno adicional|fase adicional|turno extra", low)),
        "dinosaurio": bool(re.search(r"dinosaurio", low)),
        "guerra": bool(re.search(r"guerra de talismanes", low)),
        "respuesta": bool(re.search(r"en respuesta|respuesta", low)),
        "nombrar": bool(re.search(r"nombra", low)),
        "azar": bool(re.search(r"al azar", low)),
    }


def _nivel(score: int) -> tuple[int, str, str]:
    for nivel, minimo, maximo, etiqueta, criterio in NIVELES:
        if minimo <= score <= maximo:
            return nivel, etiqueta, criterio
    return NIVELES[-1][0], NIVELES[-1][3], NIVELES[-1][4]


def _features(texto: str) -> dict:
    t = _norm(texto)
    low = t.lower()
    frases = _clausulas(t)
    keywords = [k for k in KEYWORDS
                if re.search(r"\b" + re.escape(k) + r"\b", t,
                             re.IGNORECASE)]
    disparadores = [n for n, rx in DISPARADORES_RE if rx.search(low)]
    condiciones = [n for n, rx in CONDICIONES_RE if rx.search(low)]
    zonas = [n for n, rx in ZONAS_RE if rx.search(low)]
    tipos = [n for n, rx in TIPOS_RE if rx.search(low)]
    verbos = [n for n, rx in VERBOS_RE if rx.search(low)]
    nuevas = [n for n, rx in MECANICAS_NUEVAS_RE if rx.search(low)]
    flags = _flags(low)
    # Pesos: lo comun (ETB, "oponente", mencionar Fuerza) pesa poco; lo que
    # multiplica el trabajo (multi-modo, reemplazo, copia, escalado) pesa mas.
    # ``combate`` se conserva como bandera informativa, pero no suma: casi
    # todas las cartas de Aliado mencionan Fuerza o ataque.
    score = (
        2 * (len(frases) - 1)
        + len(keywords)
        + 2 * len(disparadores)
        + len(condiciones)
        + 2 * max(0, len(zonas) - 1)
        + max(0, len(tipos) - 1)
        + 2 * flags["eleccion"]
        + 3 * flags["escala"]
        + 4 * flags["reemplazo"]
        + 1 * flags["control"]
        + 1 * flags["coste_accion"]
        + 3 * flags["multiobjetivo"]
        + 5 * flags["copia"]
        + 5 * flags["extra"]
        + 3 * flags["dinosaurio"]
        + 1 * flags["guerra"]
        + 3 * flags["respuesta"]
        + 2 * flags["nombrar"]
        + 2 * flags["azar"]
        + 4 * len(nuevas)
        + 2 * max(0, len(verbos) - 1)
    )
    nivel, etiqueta, criterio = _nivel(score)
    if nuevas:
        # Una mecanica sin precedente no debe caer en los primeros lotes,
        # aunque el texto sea corto.
        nivel = max(nivel, 4)
        etiqueta = "Compleja" if nivel == 4 else "Compuesta"
    return {
        "clausulas": frases,
        "keywords": keywords,
        "disparadores": disparadores,
        "condiciones": condiciones,
        "zonas": zonas,
        "tipos_mencionados": tipos,
        "verbos": verbos,
        "nuevas": nuevas,
        "flags": flags,
        "score": score,
        "nivel": nivel,
        "nivel_etiqueta": etiqueta,
        "nivel_criterio": criterio,
    }


def _leer_cartas() -> list[dict]:
    con = sqlite3.connect(f"file:{RUTA_DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        filas = [dict(r) for r in con.execute(
            "SELECT numero, nombre, tipo, raza, coste_oro, fuerza, "
            "habilidad, codigo_coleccion FROM cartas "
            "ORDER BY CAST(numero AS INTEGER)")]
    finally:
        con.close()
    return filas


def _precedentes(textos_dracula: list[str], cartas: list[dict]) -> list[dict]:
    corpus = "\n".join(textos_dracula).lower()
    salida = []
    for frase in FRASES_MECANICAS:
        en_drac = corpus.count(frase.lower())
        en_lib = [
            c for c in cartas if frase.lower() in c["habilidad"].lower()
        ]
        salida.append({
            "frase": frase,
            "en_dracula": en_drac,
            "en_libertadores": len(en_lib),
            "cartas": [f"{c['numero']} {c['nombre']}" for c in en_lib],
        })
    return salida


def construir() -> dict:
    cartas = _leer_cartas()
    with open(RUTA_DRACULA, encoding="utf-8") as fh:
        drac = json.load(fh).get("cartas") or {}
    textos_drac = [c.get("texto") or "" for c in drac.values()]
    for c in cartas:
        c.update(_features(c["habilidad"]))

    # Agrupa textos identicos: una implementacion cubre todas las variantes.
    grupos: dict[str, list[dict]] = {}
    for c in cartas:
        grupos.setdefault(_norm(c["habilidad"]), []).append(c)
    for i, (texto, miembros) in enumerate(grupos.items(), 1):
        for c in miembros:
            c["grupo"] = i
            c["variantes"] = [
                m["numero"] for m in miembros if m["numero"] != c["numero"]
            ]
        representante = miembros[0]
        representante["es_representante"] = True
        for m in miembros[1:]:
            m["es_representante"] = False

    # Plan: 8 disenos unicos por lote, ordenados por nivel y score.
    reps = [c for c in cartas if c.get("es_representante")]
    reps.sort(key=lambda c: (c["nivel"], c["score"], int(c["numero"])))
    lotes = []
    for i in range(0, len(reps), 8):
        lote = reps[i:i + 8]
        lotes.append({
            "lote": len(lotes) + 1,
            "nivel": max(c["nivel"] for c in lote),
            "cartas": [
                {
                    "numero": c["numero"],
                    "nombre": c["nombre"],
                    "tipo": c["tipo"],
                    "score": c["score"],
                    "nivel": c["nivel"],
                    "variantes": c["variantes"],
                }
                for c in lote
            ],
        })

    resumen = {
        "fichas": len(cartas),
        "textos_unicos": len(grupos),
        "reimpresiones": sum(1 for v in grupos.values() if len(v) > 1),
        "niveles": {
            f"N{n}": sum(1 for c in cartas if c["nivel"] == n)
            for n in (1, 2, 3, 4, 5)
        },
        "score_min": min(c["score"] for c in cartas),
        "score_max": max(c["score"] for c in cartas),
        "lotes": len(lotes),
    }
    return {
        "version": 1,
        "edicion_id": 168,
        "edicion_slug": "libertadores",
        "resumen": resumen,
        "niveles": [
            {"nivel": n, "etiqueta": e, "criterio": c,
             "cartas": resumen["niveles"][f"N{n}"]}
            for n, _min, _max, e, c in NIVELES
        ],
        "precedentes": _precedentes(textos_drac, cartas),
        "lotes": lotes,
        "cartas": cartas,
    }


def _md(doc: dict) -> str:
    r = doc["resumen"]
    lineas = [
        "# Complejidad de la edicion Libertadores",
        "",
        "Generado por `tools/analizar_libertadores.py`. No editar a mano.",
        "",
        f"- Fichas: **{r['fichas']}** | textos unicos: **{r['textos_unicos']}** "
        f"| reimpresiones: **{r['reimpresiones']}**.",
        f"- Puntuacion: **{r['score_min']}..{r['score_max']}** | lotes de 8 "
        f"disenos: **{r['lotes']}**.",
        "",
        "## Niveles",
        "",
        "| Nivel | Etiqueta | Criterio | Cartas |",
        "|---|---|---|---:|",
    ]
    for n in doc["niveles"]:
        lineas.append(
            f"| N{n['nivel']} | {n['etiqueta']} | {n['criterio']} | "
            f"{n['cartas']} |")
    lineas += ["", "## Plan de lotes", "",
               "Cada lote son 8 **disenos unicos**; las reimpresiones van "
               "en el lote de su original.", "",
               "| Lote | Nivel | Cartas |", "|---:|---|---|"]
    for lote in doc["lotes"]:
        cartas = "; ".join(
            f"{c['numero']} {c['nombre']}"
            + (f" (+{len(c['variantes'])} var.)" if c["variantes"] else "")
            for c in lote["cartas"])
        lineas.append(f"| {lote['lote']:02d} | N{lote['nivel']} | {cartas} |")

    lineas += ["", "## Mecanicas sin precedente textual en Dracula", "",
               "Heuristico: frase ausente en los textos de las 240 cartas de "
               "Dracula. No prueba que la primitiva no exista; marca lo que "
               "hay que revisar antes de implementar.", "",
               "| Frase | Dracula | Libertadores | Cartas |",
               "|---|---:|---:|---|"]
    for p in doc["precedentes"]:
        if p["en_libertadores"] == 0:
            continue
        marca = "**0**" if p["en_dracula"] == 0 else str(p["en_dracula"])
        cartas = ", ".join(p["cartas"][:6])
        if len(p["cartas"]) > 6:
            cartas += ", ..."
        lineas.append(
            f"| {p['frase']} | {marca} | {p['en_libertadores']} | {cartas} |")

    nuevas = [c for c in doc["cartas"] if c["nuevas"]]
    if nuevas:
        lineas += ["", "## Cartas con mecanica a revisar", "",
                   "| # | Carta | Mecanica | Nivel |",
                   "|---:|---|---|---:|"]
        for c in sorted(nuevas,
                        key=lambda x: (x["nivel"], x["score"],
                                       int(x["numero"]))):
            lineas.append(
                f"| {c['numero']} | {c['nombre']} | "
                f"{', '.join(c['nuevas'])} | {c['nivel']} |")

    lineas += ["", "## Tabla completa", "",
               "| # | Carta | Tipo | N | Score | Claus. | Keywords | "
               "Disparadores | Verbos | Flags | Nuevas |",
               "|---:|---|---|---:|---:|---:|---|---|---|---|---|"]
    for c in sorted(doc["cartas"],
                    key=lambda x: (x["nivel"], x["score"], int(x["numero"]))):
        flags = ", ".join(k for k, v in c["flags"].items() if v)
        lineas.append(
            f"| {c['numero']} | {c['nombre']} | {c['tipo']} | {c['nivel']} | "
            f"{c['score']} | {len(c['clausulas'])} | "
            f"{', '.join(c['keywords'])} | "
            f"{', '.join(c['disparadores'])} | "
            f"{', '.join(c['verbos'])} | {flags} | "
            f"{', '.join(c['nuevas'])} |")
    return "\n".join(lineas).rstrip() + "\n"


def _textos(doc: dict) -> tuple[str, str]:
    texto_json = json.dumps(doc, ensure_ascii=False, indent=1,
                            sort_keys=True) + "\n"
    return texto_json, _md(doc)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Analiza la complejidad de Libertadores")
    ap.add_argument("--check-actualizado", action="store_true",
                    help="valida que los ficheros generados esten al dia")
    args = ap.parse_args(argv)
    doc = construir()
    texto_json, texto_md = _textos(doc)
    if args.check_actualizado:
        desactualizado = []
        for ruta, esperado in ((RUTA_JSON, texto_json), (RUTA_MD, texto_md)):
            try:
                with open(ruta, encoding="utf-8") as fh:
                    actual = fh.read()
            except OSError:
                actual = None
            if actual != esperado:
                desactualizado.append(os.path.relpath(ruta, RAIZ))
        if desactualizado:
            print("ANALISIS DESACTUALIZADO:", ", ".join(desactualizado))
            print("Ejecuta: python tools/analizar_libertadores.py")
            return 1
        print("Analisis al dia.")
        return 0

    os.makedirs(DIR_SALIDA, exist_ok=True)
    with open(RUTA_JSON, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(texto_json)
    with open(RUTA_MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(texto_md)
    r = doc["resumen"]
    print(f"Fichas {r['fichas']} | textos unicos {r['textos_unicos']} | "
          f"lotes {r['lotes']}")
    print("Niveles:", r["niveles"])
    print(f"Escrito: {os.path.relpath(RUTA_JSON, RAIZ)}")
    print(f"Escrito: {os.path.relpath(RUTA_MD, RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
