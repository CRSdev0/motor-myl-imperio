"""Analiza la complejidad de las 384 fichas de Onyria y las divide en lotes.

No implementa nada: mide el texto para ordenar la implementacion de simple a
compuesta, agrupa las 103 variantes con su diseno original (281 disenos unicos),
detecta reimpresiones exactas ya implementadas en Vigilantes, Dracula o
Libertadores, y marca las mecanicas especiales que requieren revision previa.

Genera de forma determinista (sin fechas):
  * ``Documentacion/jugabilidad/ONYRIA_COMPLEJIDAD.json``
  * ``Documentacion/jugabilidad/ONYRIA_COMPLEJIDAD.md``

    python tools/analizar_onyria.py
    python tools/analizar_onyria.py --check-actualizado
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sqlite3
import sys
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUTA_DB = os.path.join(RAIZ, "myl_onyria.sqlite")
RUTAS_PREVIAS = (
    ("vigilantes", os.path.join(RAIZ, "myl_vigilantes.sqlite")),
    ("dracula", os.path.join(RAIZ, "myl_dracula.sqlite")),
    ("libertadores", os.path.join(RAIZ, "myl_libertadores.sqlite")),
)
DIR_SALIDA = os.path.join(RAIZ, "Documentacion", "jugabilidad")
RUTA_JSON = os.path.join(DIR_SALIDA, "ONYRIA_COMPLEJIDAD.json")
RUTA_MD = os.path.join(DIR_SALIDA, "ONYRIA_COMPLEJIDAD.md")

#: Niveles: (nivel, score_min, score_max, etiqueta, criterio).
NIVELES = (
    (1, 0, 14, "Base", "1-2 clausulas, primitivas directas"),
    (2, 15, 18, "Simple", "2 clausulas, eleccion o disparador simple"),
    (3, 19, 22, "Media", "2-3 clausulas, varias condiciones, zonas o reduccion de coste"),
    (4, 23, 27, "Compleja", "3-4 clausulas, combate/control/escalado o mecanica especial"),
    (5, 28, 999, "Compuesta", "multi-modo, copia/reemplazo o interaccion compuesta"),
)

KEYWORDS = (
    "Furia", "Exhumar", "Indestructible", "Imbloqueable", "Indesterrable",
    "Única", "Oro Inicial", "No puede atacar",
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
    ("conceder_keyword", r"gan(?:a|an|e|en)\s+(?:Furia|Imbloqueable|Indestructible|Indesterrable)|son\s+(?:Furia|Imbloqueable|Indestructible|Indesterrable)|sea\s+(?:Imbloqueable|Indestructible)"),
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

#: Mecanicas delicadas / de riesgo en Onyria: (nombre, patron, fuerza_nivel_4).
MECANICAS_ESPECIALES = (
    ("elegir_raza_etb", r"con una raza a tu elecci[oó]n|elige una raza", True),
    ("cuando_mostrado", r"cuando sea mostrad|al ser mostrad", True),
    ("cambiar_portador", r"cambi(?:a|ar|e) de portador", True),
    ("solo_ataca_turno_entra", r"s[oó]lo puede atacar el turno que entra|solo puede atacar el turno que entra", True),
    ("debe_atacar_solo", r"no puedes atacar con otros aliados|debe atacar todos tus turnos", True),
    ("intercambio_control", r"intercambi(?:a|ar) el control", True),
    ("gana_habilidad", r"gana(?:n)? la habilidad|cambia su habilidad", True),
    ("repite_habilidad", r"\brepit(?:e|ir|an)\b", True),
    ("copia_habilidad", r"copia(?:r)? la habilidad|es una copia de", True),
    ("vigilia_oponente", r"vigilia oponente", False),
    ("dano_al_destierro", r"da[nñ]o al destierro", False),
    ("en_vez_de", r"en vez de|en lugar de", False),
    ("no_puede_bloquear", r"no puede(?:n)? bloquear", False),
    ("doble_dano", r"doble de da[nñ]o", False),
)
MECANICAS_ESPECIALES_RE = tuple(
    (n, re.compile(p, re.IGNORECASE), eleva)
    for n, p, eleva in MECANICAS_ESPECIALES
)

#: Frases para comparar precedentes contra Vigilantes + Dracula + Libertadores.
FRASES_MECANICAS = (
    "cambiar de portador",
    "cuando sea mostrado",
    "con una raza a tu elección",
    "no puede bloquear",
    "no pueden bloquear",
    "no puedes atacar con otros aliados",
    "solo puede atacar el turno que entra",
    "sólo puede atacar el turno que entra",
    "doble de daño",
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
    "no puede ser barajado",
    "no puede perder su habilidad",
    "vigilia oponente",
    "si es anulado",
    "nombra una carta",
    "reduce su coste",
    "coste adicional",
    "sin pagar su coste",
    "gana la habilidad",
    "en vez de",
    "no puede atacar",
    "al azar",
)


def _norm(texto: str) -> str:
    return " ".join((texto or "").split())


def _norm_busqueda(texto: str | None) -> str:
    base = unicodedata.normalize("NFKD", texto or "")
    plano = "".join(c for c in base if not unicodedata.combining(c)).lower()
    return " ".join("".join(c if c.isalnum() else " " for c in plano).split())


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
            r"en vez de|en lugar de|no puede ser|no pueden ser|previene|"
            r"prevenir|prev[eé]n|cancela|anula|ignora|no puede perder", low)),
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
    especiales = []
    eleva_n4 = False
    for n, rx, eleva in MECANICAS_ESPECIALES_RE:
        if rx.search(low):
            especiales.append(n)
            if eleva:
                eleva_n4 = True
    flags = _flags(low)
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
        + 4 * sum(1 for _n, rx, el in MECANICAS_ESPECIALES_RE
                  if el and rx.search(low))
        + 2 * max(0, len(verbos) - 1)
    )
    nivel, etiqueta, criterio = _nivel(score)
    if eleva_n4 and nivel < 4:
        nivel = 4
        etiqueta = "Compleja"
        criterio = NIVELES[3][4]
    return {
        "clausulas": frases,
        "keywords": keywords,
        "disparadores": disparadores,
        "condiciones": condiciones,
        "zonas": zonas,
        "tipos_mencionados": tipos,
        "verbos": verbos,
        "especiales": especiales,
        "eleva_n4": eleva_n4,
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
            "rareza, habilidad, codigo_coleccion, numero_archivo FROM cartas "
            "ORDER BY CAST(numero AS INTEGER)")]
    finally:
        con.close()
    return filas


def _cargar_previas() -> tuple[dict[str, list[dict]], dict[str, list[dict]], str]:
    por_texto: dict[str, list[dict]] = {}
    por_nombre: dict[str, list[dict]] = {}
    corpus_partes: list[str] = []
    for edicion, ruta in RUTAS_PREVIAS:
        if not os.path.exists(ruta):
            continue
        con = sqlite3.connect(f"file:{ruta}?mode=ro", uri=True)
        try:
            for num, nom, tip, hab in con.execute(
                "SELECT numero, nombre, tipo, habilidad FROM cartas "
                "ORDER BY CAST(numero AS INTEGER)"
            ):
                txt = hab or ""
                corpus_partes.append(txt)
                info = {
                    "edicion": edicion,
                    "numero": str(num),
                    "nombre": nom,
                    "tipo": tip,
                }
                por_texto.setdefault(_norm_busqueda(txt), []).append(info)
                por_nombre.setdefault(_norm_busqueda(nom), []).append(info)
        finally:
            con.close()
    return por_texto, por_nombre, "\n".join(corpus_partes).lower()


def _agrupar_variantes(cartas: list[dict]) -> None:
    """Agrupa variantes internas (Foil, SP, Legendaria, Secreta, etc.)."""
    parent = {c["numero"]: c["numero"] for c in cartas}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: str, b: str) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            if int(ra) < int(rb):
                parent[rb] = ra
            else:
                parent[ra] = rb

    por_texto: dict[str, list[str]] = {}
    por_codigo: dict[str, list[str]] = {}
    por_nombre_tipo: dict[tuple[str, str], list[dict]] = {}
    for c in cartas:
        por_texto.setdefault(_norm_busqueda(c["habilidad"]), []).append(c["numero"])
        cod = (c["codigo_coleccion"] or "").strip()
        if cod and cod != "NACIONAL IMPERIO":
            por_codigo.setdefault(cod, []).append(c["numero"])
        por_nombre_tipo.setdefault(
            (_norm_busqueda(c["nombre"]), c["tipo"]), []).append(c)

    for nums in por_texto.values():
        for n in nums[1:]:
            union(nums[0], n)
    for nums in por_codigo.values():
        for n in nums[1:]:
            union(nums[0], n)
    for miembros in por_nombre_tipo.values():
        if len(miembros) > 1:
            base = miembros[0]
            base_norm = _norm_busqueda(base["habilidad"])
            for m in miembros[1:]:
                ratio = difflib.SequenceMatcher(
                    None, base_norm, _norm_busqueda(m["habilidad"])
                ).ratio()
                if ratio >= 0.90:
                    union(base["numero"], m["numero"])

    grupos: dict[str, list[dict]] = {}
    for c in cartas:
        grupos.setdefault(find(c["numero"]), []).append(c)

    for idx, (_root, miembros) in enumerate(
        sorted(grupos.items(), key=lambda kv: int(kv[0])), 1
    ):
        miembros.sort(key=lambda c: int(c["numero"]))
        rep = miembros[0]
        rep["es_representante"] = True
        for m in miembros[1:]:
            m["es_representante"] = False
        for c in miembros:
            c["grupo"] = idx
            c["representante"] = rep["numero"]
            c["variantes"] = [
                m["numero"] for m in miembros if m["numero"] != c["numero"]
            ]


def _precedentes(corpus_previo: str, reps: list[dict]) -> list[dict]:
    salida = []
    for frase in FRASES_MECANICAS:
        en_prev = corpus_previo.count(frase.lower())
        en_ony = [c for c in reps if frase.lower() in c["habilidad"].lower()]
        salida.append({
            "frase": frase,
            "en_ediciones_previas": en_prev,
            "en_onyria": len(en_ony),
            "cartas": [f"{c['numero']} {c['nombre']}" for c in en_ony],
        })
    return salida


def _armar_lotes(reps: list[dict]) -> list[dict]:
    """Divide los disenos unicos en lotes por fase y dificultad."""
    fases = [
        ("F0", "Reimpresiones exactas de ediciones previas", 8,
         lambda c: bool(c["reimpresion_externa"])),
        ("F1", "Nivel 1-2 (Base y Simple)", 8,
         lambda c: not c["reimpresion_externa"] and c["nivel"] in (1, 2)),
        ("F2", "Nivel 3 (Media)", 8,
         lambda c: not c["reimpresion_externa"] and c["nivel"] == 3),
        ("F3", "Nivel 4 (Compleja / mecanica especial)", 6,
         lambda c: not c["reimpresion_externa"] and c["nivel"] == 4),
        ("F4", "Nivel 5 (Compuesta)", 4,
         lambda c: not c["reimpresion_externa"] and c["nivel"] == 5),
    ]
    lotes: list[dict] = []
    for fase_id, fase_desc, tam, pred in fases:
        bloque = [c for c in reps if pred(c)]
        bloque.sort(key=lambda c: (c["nivel"], c["score"], int(c["numero"])))
        for i in range(0, len(bloque), tam):
            sub = bloque[i:i + tam]
            lotes.append({
                "lote": len(lotes) + 1,
                "fase": fase_id,
                "fase_desc": fase_desc,
                "nivel": max(c["nivel"] for c in sub),
                "dificultad": sub[-1]["nivel_etiqueta"],
                "cartas": [
                    {
                        "numero": c["numero"],
                        "nombre": c["nombre"],
                        "tipo": c["tipo"],
                        "score": c["score"],
                        "nivel": c["nivel"],
                        "variantes": c["variantes"],
                        "reimpresion_externa": c["reimpresion_externa"],
                        "especiales": c["especiales"],
                    }
                    for c in sub
                ],
            })
    return lotes


def construir() -> dict:
    cartas = _leer_cartas()
    por_texto, por_nombre, corpus_previo = _cargar_previas()
    for c in cartas:
        c.update(_features(c["habilidad"]))
        nt = _norm_busqueda(c["habilidad"])
        nn = _norm_busqueda(c["nombre"])
        c["reimpresion_externa"] = (por_texto.get(nt) or [None])[0]
        c["mismo_nombre_externo"] = (
            None if c["reimpresion_externa"]
            else (por_nombre.get(nn) or [None])[0]
        )

    _agrupar_variantes(cartas)
    reps = [c for c in cartas if c.get("es_representante")]
    lotes = _armar_lotes(reps)

    resumen = {
        "fichas": len(cartas),
        "disenos_unicos": len(reps),
        "variantes_agrupadas": len(cartas) - len(reps),
        "reimpresiones_externas_disenos": sum(
            1 for c in reps if c["reimpresion_externa"]),
        "reimpresiones_externas_fichas": sum(
            1 for c in cartas if c["reimpresion_externa"]),
        "niveles_fichas": {
            f"N{n}": sum(1 for c in cartas if c["nivel"] == n)
            for n in (1, 2, 3, 4, 5)
        },
        "niveles_disenos": {
            f"N{n}": sum(1 for c in reps if c["nivel"] == n)
            for n in (1, 2, 3, 4, 5)
        },
        "score_min": min(c["score"] for c in cartas),
        "score_max": max(c["score"] for c in cartas),
        "lotes": len(lotes),
    }
    return {
        "version": 1,
        "edicion_id": 169,
        "edicion_slug": "onyria",
        "resumen": resumen,
        "niveles": [
            {
                "nivel": n,
                "etiqueta": e,
                "criterio": c,
                "fichas": resumen["niveles_fichas"][f"N{n}"],
                "disenos_unicos": resumen["niveles_disenos"][f"N{n}"],
            }
            for n, _min, _max, e, c in NIVELES
        ],
        "precedentes": _precedentes(corpus_previo, reps),
        "lotes": lotes,
        "cartas": cartas,
    }


def _md(doc: dict) -> str:
    r = doc["resumen"]
    lineas = [
        "# Complejidad y plan de lotes de la edicion Onyria",
        "",
        "Generado por `tools/analizar_onyria.py`. No editar a mano.",
        "",
        f"- Fichas totales: **{r['fichas']}** | disenos unicos: "
        f"**{r['disenos_unicos']}** | variantes agrupadas: "
        f"**{r['variantes_agrupadas']}**.",
        f"- Reimpresiones exactas de ediciones previas (Vigilantes/Dracula/"
        f"Libertadores): **{r['reimpresiones_externas_disenos']}** disenos "
        f"(**{r['reimpresiones_externas_fichas']}** fichas).",
        f"- Puntuacion heuristica: **{r['score_min']}..{r['score_max']}** | "
        f"lotes planificados: **{r['lotes']}**.",
        "",
        "## Distribucion por dificultad",
        "",
        "| Nivel | Etiqueta | Criterio | Disenos unicos | Fichas |",
        "|---|---|---|---:|---:|",
    ]
    for n in doc["niveles"]:
        lineas.append(
            f"| N{n['nivel']} | {n['etiqueta']} | {n['criterio']} | "
            f"{n['disenos_unicos']} | {n['fichas']} |")

    lineas += [
        "",
        "## Resumen de fases",
        "",
        "Cada lote agrupa disenos unicos por dificultad (8 en F0-F2, 6 en F3 "
        "complejas y 4 en F4 compuestas); las variantes (Foil, SP, Legendaria, "
        "Secreta, Promo) se implementan junto a su representante.",
        "",
        "| Fase | Descripcion | Lotes | Disenos unicos |",
        "|---|---|---:|---:|",
    ]
    for fase_id in ("F0", "F1", "F2", "F3", "F4"):
        de_fase = [l for l in doc["lotes"] if l["fase"] == fase_id]
        if not de_fase:
            continue
        desc = de_fase[0]["fase_desc"]
        n_dis = sum(len(l["cartas"]) for l in de_fase)
        lineas.append(f"| {fase_id} | {desc} | {len(de_fase)} | {n_dis} |")

    lineas += [
        "",
        "## Plan de lotes por dificultad",
        "",
        "| Lote | Fase | Nivel | Cartas (disenos unicos + variantes) |",
        "|---:|---|---|---|",
    ]
    for lote in doc["lotes"]:
        partes = []
        for c in lote["cartas"]:
            tag = f"{c['numero']} {c['nombre']}"
            extra = []
            if c["variantes"]:
                extra.append(f"+{len(c['variantes'])} var")
            if c["reimpresion_externa"]:
                ref = c["reimpresion_externa"]
                extra.append(f"ref {ref['edicion']} #{ref['numero']}")
            if c["especiales"]:
                extra.append(",".join(c["especiales"]))
            if extra:
                tag += f" ({'; '.join(extra)})"
            partes.append(tag)
        lineas.append(
            f"| {lote['lote']:02d} | {lote['fase']} | "
            f"N{lote['nivel']} {lote['dificultad']} | {'; '.join(partes)} |"
        )

    lineas += [
        "",
        "## Mecanicas comparadas contra ediciones previas",
        "",
        "Heuristico sobre los 281 disenos unicos frente al corpus combinado de "
        "Vigilantes + Dracula + Libertadores. Marca en **0** las frases sin "
        "precedente textual directo.",
        "",
        "| Frase | Previas | Onyria | Cartas |",
        "|---|---:|---:|---|",
    ]
    for p in doc["precedentes"]:
        if p["en_onyria"] == 0:
            continue
        marca = ("**0**" if p["en_ediciones_previas"] == 0
                 else str(p["en_ediciones_previas"]))
        cartas_txt = ", ".join(p["cartas"][:6])
        if len(p["cartas"]) > 6:
            cartas_txt += ", ..."
        lineas.append(
            f"| {p['frase']} | {marca} | {p['en_onyria']} | {cartas_txt} |")

    especiales = [c for c in doc["cartas"]
                  if c.get("es_representante") and c["especiales"]]
    if especiales:
        lineas += [
            "",
            "## Disenos con mecanicas especiales a revisar",
            "",
            "| # | Carta | Tipo | Nivel | Score | Mecanicas |",
            "|---:|---|---|---|---:|---|",
        ]
        for c in sorted(especiales,
                        key=lambda x: (x["nivel"], x["score"],
                                       int(x["numero"]))):
            lineas.append(
                f"| {c['numero']} | {c['nombre']} | {c['tipo']} | "
                f"N{c['nivel']} | {c['score']} | "
                f"{', '.join(c['especiales'])} |")

    lineas += [
        "",
        "## Tabla completa (384 fichas)",
        "",
        "| # | Carta | Tipo | Rep. | N | Score | Claus. | Keywords | "
        "Disparadores | Verbos | Especiales |",
        "|---:|---|---|---:|---:|---:|---:|---|---|---|---|",
    ]
    for c in sorted(doc["cartas"],
                    key=lambda x: (x["nivel"], x["score"], int(x["numero"]))):
        lineas.append(
            f"| {c['numero']} | {c['nombre']} | {c['tipo']} | "
            f"{c['representante']} | {c['nivel']} | {c['score']} | "
            f"{len(c['clausulas'])} | {', '.join(c['keywords'])} | "
            f"{', '.join(c['disparadores'])} | {', '.join(c['verbos'])} | "
            f"{', '.join(c['especiales'])} |")
    return "\n".join(lineas).rstrip() + "\n"


def _textos(doc: dict) -> tuple[str, str]:
    texto_json = json.dumps(doc, ensure_ascii=False, indent=1,
                            sort_keys=True) + "\n"
    return texto_json, _md(doc)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Analiza la complejidad de Onyria y arma los lotes")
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
            print("Ejecuta: python tools/analizar_onyria.py")
            return 1
        print("Analisis al dia.")
        return 0

    os.makedirs(DIR_SALIDA, exist_ok=True)
    with open(RUTA_JSON, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(texto_json)
    with open(RUTA_MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(texto_md)
    r = doc["resumen"]
    print(f"Fichas {r['fichas']} | disenos unicos {r['disenos_unicos']} | "
          f"variantes {r['variantes_agrupadas']} | lotes {r['lotes']}")
    print("Niveles (disenos):", r["niveles_disenos"])
    print("Niveles (fichas):", r["niveles_fichas"])
    print("Reimpresiones externas (disenos/fichas):",
          r["reimpresiones_externas_disenos"], "/",
          r["reimpresiones_externas_fichas"])
    print(f"Escrito: {os.path.relpath(RUTA_JSON, RAIZ)}")
    print(f"Escrito: {os.path.relpath(RUTA_MD, RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
