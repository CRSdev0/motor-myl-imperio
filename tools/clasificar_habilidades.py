"""Clasificador de habilidades para la Fase 6b.

Contrato: este script NO produce un archivo parcial. Si queda una carta sin
clasificar, la escribe en PENDIENTES y sale con codigo 1. Un generador de
datos que deja huecos es peor que no tener generador, porque el hueco se
disfraza de decision.

Salida: datos/habilidades_6b.json, una entrada por carta, que es la entrada
de la Fase 6b. El motor no debe leer texto: lee estos registros.

Campos por carta:
  categoria   : que clase de carta es (define la MAQUINA que necesita)
  disparadores: lista de disparadores normalizados
  verbos      : lista de verbos atomicos
  efectos     : lista de efectos declarados por el jugador al jugarla
  menu        : True si el texto ofrece una ELECCION entre efectos
  coste_mod   : True si modifica su propio coste
  nota        : por que quedo en PENDIENTES (vacio = clasificada)
"""

from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from myl.engine import CardDb, CardType

DB = CardDb.load()
SALIDA = os.path.join(RAIZ, "datos", "habilidades_6b.json")

#: Rarezas que son reimpresiones/promocionales, NO contenido de diseño. La base
#: de datos las trae todas mezcladas: 302 filas de las que 93 son promos, y 15
#: nombres tienen version Real y Promo a la vez. Para simular y balancear solo
#: importa la carta real: una promo de Miguel no es un Aliado distinto, es el
#: mismo Miguel con otra caja. Contarlas como dos infla el pool (128 Aliados
#: reales son 90) y deforma cualquier metrica de playtest.
#:
#: Se descarta por rareza, no por id: las dos fichas de un mismo nombre tienen
#: textos identicos salvo la tilde de "Solo"/"Solo", asi que la eleccion es de
#: cual de las dos conservamos, y se queda la no-promo.
RAREZAS_REIMPRESION = frozenset({"Promo", "Promocional"})

#: Hay 70 nombres que SOLO existen como promo (Serafin, Belial, Miguel Grau...).
#: No son reimpresiones: son disenos unicos que el producto no trae en el set
#: principal. Excluirlos cuesta 30 cartas con "Cuando entra en juego" y 14 de
#: las 33 con Exhumar, asi que la decision tiene peso y no conviene tomarla
#: por omision. False = solo el set principal (200 nombres), como se decidio.
#: Cambiar a True es un caracter y regenera el JSON.
INCLUIR_PROMOS_EXCLUSIVOS = False


def cartas_reales() -> list:
    """Las cartas de diseño de la edicion: una por nombre, sin duplicados.

    Dos cortes distintos y con consecuencias distintas:
      1. una ficha por NOMBRE (elimina reimpresiones: la promo de Miguel y su
         version Real son el mismo Miguel)
      2. opcionalmente, descartar los nombres que solo existen como promo
    """
    por_nombre: dict[str, list] = {}
    for d in DB.all():
        por_nombre.setdefault(d.nombre, []).append(d)
    out = []
    for _nombre, fichas in por_nombre.items():
        reales = [d for d in fichas if d.rareza not in RAREZAS_REIMPRESION]
        if reales:
            out.append(reales[0])
        elif INCLUIR_PROMOS_EXCLUSIVOS:
            out.append(fichas[0])
    return sorted(out, key=lambda d: d.numero)


def norm(t: str) -> str:
    t = re.sub(r"\\n|\s*\n\s*", " ", t or "")
    t = re.sub(r"[^0-9a-zA-Z\u00C0-\u017F\u2019' ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


# ===========================================================================
# 1. KEYWORDS / STATICS  -- no son disparadores, son estado permanente
# ===========================================================================
KEYWORDS = re.compile(
    r"\b(Furia|Indestructible|Indesterrable|Imbloqueable|Imbloquable|Imbloqueble|"
    r"\u00danica|Only|No puede atacar| band's|Bandido|Tit\u00e1n)\b",
    re.IGNORECASE,
)
UNICIDAD = re.compile(r"\u00danica|S[o\u00f3]lo puedes controlar una copia|No puedes controlar m\u00e1s copias", re.IGNORECASE)

# ===========================================================================
# 2. DISPARADORES
# ===========================================================================
DISP = [
    # (nombre, regex, tipo)
    ("etb",               re.compile(r"Cuando (?:entra|entrar\u00e1|esta|est\u00e1|sea|son) .{0,30}en juego", re.IGNORECASE), "reaccion"),
    ("jugar_talisman",    re.compile(r"Cuando juegues este Talism\u00e1n", re.IGNORECASE), "reaccion"),
    ("ataque",            re.compile(r"Cuando (?:ataca|el portador ataca)"
                                       # "Cuando entra en juego o ataque" (El Bandido
                                       # Egipcio #127) es UN MISMO disparador con dos
                                       # momentos, no solo un ETB. Sin este patron la
                                       # carta parecia no atacar nunca.
                                       r"|entra en juego o ataque", re.IGNORECASE), "reaccion"),
    ("bloqueo",           re.compile(r"Cuando .{0,20}bloquee|Cuando sea bloqueado", re.IGNORECASE), "reaccion"),
    ("hace_dano",         re.compile(r"Cuando haga da\u00f1o", re.IGNORECASE), "reaccion"),
    ("es_destruido",      re.compile(r"Cuando (?:es|sea) (?:Destruido|Desterrado|Descartado|Barajado)", re.IGNORECASE), "reaccion"),
    ("sale_del_juego",    re.compile(r"Cuando (?:entra o sale|sale) del juego", re.IGNORECASE), "reaccion"),
    ("se_resuelva",       re.compile(r"Cuando se resuelva", re.IGNORECASE), "reaccion"),
    ("paga_oponente",     re.compile(r"Cuando tu oponente pague", re.IGNORECASE), "reaccion"),
    ("en_respuesta_a",    re.compile(r"En respuesta a que", re.IGNORECASE), "reaccion"),
    ("anticipacion",      re.compile(r"Antes de que", re.IGNORECASE), "reaccion"),
    # activadas
    ("1_por_turno",       re.compile(r"Una vez (?:por|en tu|en cada) turno", re.IGNORECASE), "activada"),
    ("1_por_turno",       re.compile(r"Una vez por cada turno|Una vez en cada turno", re.IGNORECASE), "activada"),
    ("ventana_vigilia",   re.compile(r"En (?:tu |la |cada )?Vigilia", re.IGNORECASE), "ventana"),
    ("ventana_final",     re.compile(r"En (?:tu |la |cada |la pr\u00f3xima |tu pr\u00f3xima )?Fase Final", re.IGNORECASE), "ventana"),
    ("al_comienzo_de",    re.compile(r"Al comienzo de", re.IGNORECASE), "ventana"),
    ("al_final_de",       re.compile(r"Al final de|En la Fase Final oponente", re.IGNORECASE), "ventana"),
    ("al_comienzo_turno", re.compile(r"Al comienzo de tu (?:pr\u00f3ximo |siguiente )?turno", re.IGNORECASE), "ventana"),
    # otros
    ("pago_especifico",   re.compile(r"S[o\u00f3]lo puede jugarse pagando|Genera un Oro|Generar un Oro", re.IGNORECASE), "al_jugar"),
    ("es_jugable_toda_fase", re.compile(r"Puedes jugarl[oa] al comienzo de cualquier Fase", re.IGNORECASE), "al_jugar"),
    ("descartar_para_jugar", re.compile(r"Bota \w+ cartas para jugarl|pagar un Oro para jugarl|pagar su coste", re.IGNORECASE), "al_jugar"),
    # condicionales (no son disparadores: son restricciones de activada)
    ("condicional",       re.compile(r"^Si |, si |Si controlas|Si posees|Si no ", re.IGNORECASE), "condicion"),
]

# ===========================================================================
# 3. VERBOS
# ===========================================================================
VERBOS = [
    ("generar_oro",    r"[Gg]enera un Oro|Generar un Oro|genera \d+ Oros?"),
    ("ganar_oro",      r"gana \d+ de Oro|ganar \d+ de Oro|gana Oro"),
    ("poner_oro_reserva", r"pondr?e?s? \d+ de Oro|poner un Oro de tu mano|Oro de tu mano a tu Reserva|mueve\w* \d+ de Oro"),
    # "Robar" (robo PROPIO) y "Botar" (el jugador AFECTADO recibe dano en su
    # Castillo) son verbos OPUESTOS y jamas se fusionan. Estaban juntos en un
    # mismo patron, lo que metia 26 cartas de "Bota" en la bolsa de "robar" y
    # hacia que el motor las implementara como si se robaran a si mismas.
    # El DAR Glosario "Botar": "Los efectos de cartas que hacen referencia a
    # 'Botar' implican hacer dano al Castillo del jugador afectado."
    ("robar",          r"\broba\w*\b|\brobar\b"),
    ("botar",          r"\bbot\w*\b|\bbotar\w*\b"),
    # "Botar" como COSTE de una habilidad es el mismo verbo con otra funcion
    # (el que paga el coste se hace dano a si mismo). Se marca aparte para que
    # el motor sepa que hay que cobrar del Castillo del que paga.
    ("botar_como_coste", r"(?:[Pp]uedes\s+)?Bot\w+\s+(?:una|dos|tres|cuatro|cinco|seis|\w+)\s+cartas?\s+para"),
    ("buscar",         r"busca|busc?ar|cambia \d+ cartas?"),
    ("mover_castillo", r"al (?:tu |su )?Mazo Castillo|a tu Castillo|en tu Castillo"),
    # "Barajar" es la abreviatura de "Barajar al Mazo Castillo" y aparece
    # suelto en muchas cartas ("puedes Barajar una carta oponente de coste
    # 3 o menos"). Sin esta entrada, la mitad de los efectos de esas cartas
    # no tienen verbo asociado.
    ("barajar",          r"\bBaraj\w+|\bbaraj\w+"),
    # Poner un Oro directamente en Oro Pagado: no es lo mismo que pagarlo
    # como coste, aqui la carta se coloca ahi sin más.
    ("poner_oro_pagado", r"(?:en|al) (?:tu |su )?Oro Pagado"),
    ("agrupar",          r"[Aa]grupar|Agrupaci"),
    ("fuerza_a_cero",    r"tenga Fuerza 0|Fuerza 0"),
    ("dano_reducido",    r"Reduce el da[nñ]o recibido|no recibes da[nñ]o|el da[nñ]o de combate es|recibe?n? menos da[nñ]o"),
    ("no_portar_arma",   r"ni portar Armas|no (?:puede|pueden) portar"),
    ("forzar_descarte",  r"tu oponente Descarta"),
    ("convertir_en",     r"convertir\w* (?:este|esta|un|una)|se convierte en|se considera (?:Bandido|Azi|Tit)"),
    ("dano_si_castillo", r"si hizo da[nñ]o al Castillo"),
    ("permanente",       r"permanentemente"),
    ("nombrar",          r"nombra\w* (?:una|un|el nombre)|Nombrar"),
    ("mirar_castillo",   r"muestra cartas del tope|mira\w* \w+ cartas? del tope|del tope de tu Castillo|mirar seis cartas|mirar cuatro cartas|mirar tres cartas"),
    ("ganar_control",    r"gana el control|ganar el control|control de todas las cartas"),
    ("bloquear_habilidades", r"no se pueden (?:utilizar|jugar) habilidades|no se pueden jugar cartas|cuesta?n? un Oro adicional"),
    ("mover_destierro", r"Destierr?a?|al Destierro|Desde tu Destierro"),
    ("destruir",       r"[Dd]estruy\w+|Destruid[oa]s?"),
    # "Desterrar" (al Zona de Destierro) NO es "Destruir" (al Cementerio): son
    # keywords y efectos distintos, con protecciones distintas
    # (Indestructible vs Indesterrable). Detectarlos con el mismo patron
    # fundia las dos mecánicas y hacia que una carta que solo说 "Desterrar"
    # pareciera "Destruir". Ademas "desterrar" no estaba en la tabla: la
    # activada de Tetramorfo (#212, "Desterrar una carta de tu Cementerio")
    # quedaba invisible aunque su disparador sí se detectara.
    # OJO la ortografia: el verbo es "desterrar" (de+terrar, SIN "i"), y el
    # sustantivo es "destierro" (CON "i"). Un patron escrito "destierr" solo
    # detectaba el sustantivo, y pasaba por bueno porque "mover a un destierro"
    # contiene "destierr" por casualidad: el verbo se le escapaba a el.
    ("desterrar",      r"[Dd]esterr\w+|Desterrad[oa]s?"),
    ("devolver_mano",  r"devuelve\w* (?:a tu|al) Cementerio|a la Mano|a tu Mano"),
    # "gana" / "ganan" / "ganar": la terminacion varia segun el sujeto, asi
    # que se ancla en "gana" +(word boundary), no en "gana " exacto. Con
    # "gana \d+ de Fuerza" se perdian todas las cartas con "ganan N de
    # Fuerza", que son la mayoria de las que conceden Fuerza a otros Aliados.
    ("cambiar_fuerza", r"\+\d+ de Fuerza|gana\w*\s+\d+ de Fuerza|reduce\w*\s+\d+ de Fuerza|pierde\w*\s+\d+ de Fuerza"),
    ("cambiar_coste",  r"[Rr]educe su coste|Aumenta su coste"),
    ("otorgar_furia",  r"ganan? Furia|concede Furia"),
    # "ganan 1 de Fuerza e Indestructible" (Libro de Enoc #045) otorga la
    # keyword igual que "ganan Indestructible", pero la palabra no queda pegada
    # al "ganan". Sin el hueco intermedio, la carta se detectaba como ETB a
    # secas y su habilidad continua quedaba sin marcar.
    ("otorgar_indestr", r"ganan? (?:\d+ de Fuerza (?:e|y) )?Indestructible"),
    ("otorgar_imbloq", r"ganan? Imbloqueable|Imbloqueable"),
    ("anular",         r"Anulad\w*|anula\b|anular"),
    ("preventiva",     r"impide|evita|prevenir|previene|prevenga|no puede (?:ser (?:afectad|objetivo|Anulad|jugad)|salir del juego|dejar el juego|entrar|reducir costes)"),
    ("exhumar",        r"Exhum\w*"),
    ("cambiar_raza",   r"se convierte en|se considera (?:Bandido|Azi|Tit\u00e1n)"),
    ("perder_habilidad", r"pierde su habilidad|sin habilidad|anula\w* habilidad|Una carta pierde su habilidad"),
    ("mas_aliados",    r"Adicional se convierte|se convierte en un Aliado|Aliados? (?:adicionales?|de la misma Raza) de tu"),
    ("no_atacar",      r"[Nn]o puede atacar"),
    ("multiplicar_coste", r"cuesta un Oro adicional|cuenta como dos Oros|le cuesta un Oro adicional"),
    ("elegir_efecto",  r"Elige un efecto|Elige efectos|Elige un tipo de carta"),
    ("revelar_mano",   r"muestran? (?:su |ambos jugadores )?mano|revela"),
    # El propio Oro paga su propia habilidad: se Destierra, se Destruye o se
    # Baraja para usar su texto. NO es lo mismo que pagar un Oro de la
    # Reserva: aqui la carta es el coste, asi que no hay coste numerico y la
    # carta desaparece. Es la mecanica que hace que "coste impreso 0" en un
    # Oro signifique "activable" y no "jugable" (DAR glosario: los Oros no se
    # juegan, se ponen en juego).
    #
    # El texto español usa las dos formas: "Desterrar este Oro" y
    # "Barajarlo" (pronombre enclitico en una sola palabra). Una regex que
    # solo acepte la primera deja fuera cartas, asi que se aceptan ambas.
    ("auto_retirar",     (
        r"(?:Desterrar|Destruir|Barajar|Descartar)\s+(?:este|esta)\s+(?:Oro|Aliado|Tótem|carta|Talismán)"
        r"|(?:Desterrar|Destruir|Barajar|Descartar)l[oa]\b"
        r"|pagar este Oro|pagar esta carta"
    )),
    # --- verbos CONTINUOS: no son un efecto que se dispara, son una capa que
    # se RECALCULA. Necesitan un subsistema distinto y por eso se marcan aparte.
    ("fuerza_dinamica",  r"[Gg]ana Fuerza igual a|Fuerza igual a los|gana \d+ de Fuerza por cada"),
    ("crear_carta",      r"convi[eé]rt\w*\s+.*?en un (?:Oro|Aliado|Tótem)|se convierte en un Oro|crea una carta"),
    ("imponer_regla",    r"debe atacar cada turno|no hacen da[nñ]o|pierde \d+ de Fuerza"),
]

# Todos los verbos se compilan con re.I. Los textos de cartas empiezan las
# oraciones en mayuscula ("Roba tres cartas", "Destruye una carta"), asi que
# sin IGNORECASE se pierde la mitad de las cartas por una letra. Se aplica aqui
# y no en cada patron, para que no se pueda olvidar uno al anadir un verbo.
VERBOS = [(n, re.compile(p, re.IGNORECASE)) for n, p in VERBOS]

#: Verbos cuyo efecto NO se dispara una vez: se mantiene mientras la carta esta
#: en juego. Requieren la capa de efectos continuos, no un trigger.
VERBOS_CONTINUOS = {"fuerza_dinamica", "imponer_regla", "otorgar_furia",
                    "otorgar_indestr", "otorgar_imbloq", "no_atucar"}

#: Habilidades continuas que NO se detectan por un verbo, sino por la FORMULA del
#: texto. Son las que mas se escapaban: la tabla de verbos encuentra "gana X de
#: Fuerza" y "cambiar_fuerza", pero eso no dice si el efecto se dispara una vez
#: o se mantiene mientras la carta esta en juego. Y esa distincion no es
#: cosmetica: un trigger se resuelve al llegar su momento y un continuo hay que
#: RECALCULAR cada vez que el estado cambia. Confundirlos produce errores que
#: aparecen turnos despues, cuando el estado ya cambio tres veces.
#:
#: El caso claro es Libro de Enoc (#045): "Si esta en tu Reserva, ..." y "Si
#: esta en tu Oro pagado, ..." son dos continuas que dependen de la ZONA, y el
#: texto no comparte verbo con ninguna otra carta. Lo mismo con Trono del Dragon
#: (#026), cuya clausula "Si controlas tres o mas Aliados de la misma Raza" no
#: tiene ningun verbo reconocible.
CONTINUOS = [
    re.compile(r"[Gg]ana \d+ de Fuerza por cada", re.IGNORECASE),
    re.compile(r"tus Aliados ganancia \d+ de Fuerza", re.IGNORECASE),
    re.compile(r"tus Aliados ganan \d+ de Fuerza", re.IGNORECASE),
    re.compile(r"Si est[áa] en tu (?:Reserva|Oro pagado)", re.IGNORECASE),
    re.compile(r"no pueden ser afectados por habilidades de cartas fuera del juego",
               re.IGNORECASE),
]



def clasificar(d) -> dict:
    h = norm(d.habilidad)
    rec: dict = {
        "id": d.id,
        "numero": d.numero,
        "nombre": d.nombre,
        "tipo": d.tipo.value,
        "coste_oro": d.coste_oro,
        "raza": d.raza_slug,
        "categoria": None,
        "disparadores": [],
        "verbos": [],
        "continuo": False,
        "menu": False,
        "coste_mod": False,
        "texto": h,
        "nota": "",
    }

    # --- menu de efectos: mecanica propia, se detecta antes que nada ---
    if re.search(r"Elige (?:un|dos|entre) (?:efecto|efectos|tipo)", h, re.IGNORECASE) or " - " in h:
        rec["menu"] = True

    # --- disparadores (nombres unicos) ---
    nombres: list[str] = []
    tipos: dict[str, str] = {}
    for nombre, rx, tipo in DISP:
        if rx.search(h) and nombre not in nombres:
            nombres.append(nombre)
            tipos[nombre] = tipo
    rec["disparadores"] = [{"n": n, "t": tipos[n]} for n in nombres]

    # --- verbos ---
    rec["verbos"] = sorted({n for n, rx in VERBOS if rx.search(h)})
    if rec["coste_oro"] is not None and re.search(r"[Rr]educe su coste|Aumenta su coste", h):
        # OJO: NO incluir "reduciendo su coste" aqui. Son MECANISMOS DISTINTOS y
        # confundirlos rompe el deckbuilder:
        #   "Reduce su coste en un Oro"       -> esta carta cuesta menos. Es un
        #                                         modificador de coste, y por eso va
        #                                         a la lista negra de reductores.
        #   "juega una carta ... reduciendo su
        #    coste en un Oro"                 -> una HABILIDAD ACTIVADA que abarata
        #                                         OTRA carta. No es un modificador.
        # Se intento anadir la forma en participio y el contador subio de 14 a 35,
        # metiendo en la lista negra a Miguel, Zadquiel y Mammon, que no son
        # reductores. #164 Titan Abismal paso de 15 a 14 porque su texto REAL dice
        # "juega una carta Titan ... reduciendo su coste", que es lo segundo.
        rec["coste_mod"] = True
        if "cambiar_coste" not in rec["verbos"]:
            rec["verbos"].append("cambiar_coste")


    # --- categoria ---
    tiene_trigger = any(d_["t"] in ("reaccion", "activada", "ventana") for d_ in rec["disparadores"])
    solo_kw = bool(KEYWORDS.search(h)) and not tiene_trigger and not rec["menu"] \
        and not any(v in rec["verbos"] for v in (
            "generar_oro", "ganar_oro", "robar", "buscar", "destruir",
            "cambiar_fuerza", "anular", "devolver_mano", "mover_castillo",
            "otorgar_furia", "otorgar_indestr", "otorgar_imbloq", "exhumar",
        ))

    if d.tipo is CardType.TALISMAN:
        rec["categoria"] = "talisman"          # Fase 7b
    elif not h:
        rec["categoria"] = "sin_habilidad"
    elif d.tipo is CardType.ORO and "auto_retirar" in rec["verbos"] and not tiene_trigger:
        # Oro que se usa a si mismo como coste de su habilidad
        rec["categoria"] = "oro_auto_pagable"
    elif rec["menu"]:
        rec["categoria"] = "menu_efectos"
    elif tiene_trigger and any(d_["t"] == "reaccion" and d_["n"] == "etb" for d_ in rec["disparadores"]):
        rec["categoria"] = "etb"
    elif tiene_trigger and any(d_["t"] == "activada" for d_ in rec["disparadores"]):
        rec["categoria"] = "activada"
    elif tiene_trigger and any(d_["t"] == "ventana" for d_ in rec["disparadores"]):
        rec["categoria"] = "ventana_fase"
    elif tiene_trigger and any(d_["t"] == "reaccion" for d_ in rec["disparadores"]):
        rec["categoria"] = "reaccion"
    elif solo_kw:
        rec["categoria"] = "keywords_o_estatica"
    elif rec["verbos"] and not tiene_trigger:
        rec["categoria"] = "estatica_con_efecto"
    else:
        rec["categoria"] = "PENDIENTE"
        rec["nota"] = "sin disparador ni verbo reconocible"

    # Marca de efecto continuo: el texto mantiene un estado mientras la carta
    # esta en juego, en vez de disparar un efecto una vez. Esto NO es un
    # detalle menor: un trigger se resuelve al llegar el momento, un continuo
    # hay que RECALCULAR cada vez que el estado cambia, y mezclarlos produce
    # errores que aparecen turnos despues. El motor necesita saberlo antes de
    # escribir una linea de logica de efectos.
    rec["continuo"] = (any(v in VERBOS_CONTINUOS for v in rec["verbos"])
                       or any(rx.search(h) for rx in CONTINUOS))
    return rec


def main() -> int:
    cartas = cartas_reales()
    recs = [clasificar(d) for d in cartas]
    cats = Counter(r["categoria"] for r in recs)
    pend = [r for r in recs if r["categoria"] == "PENDIENTE"]

    print("=" * 76)
    print("CLASIFICACION DE HABILIDADES - Fase 6b")
    print(f"({len(cartas)} cartas reales; se excluyen promos y reimpresiones)")
    print("=" * 76)
    total = len(recs)
    for c, n in cats.most_common():
        pct = 100.0 * n / total
        print(f"  {n:4}  {pct:5.1f}%  {c}")
    print(f"\n  TOTAL {total}")

    # desglose de disparadores
    dt = Counter()
    for r in recs:
        for d_ in r["disparadores"]:
            dt[(d_["n"], d_["t"])] += 1
    print("\nDISPARADORES (una carta puede tener varios):")
    for (n, t), c in sorted(dt.items(), key=lambda kv: -kv[1]):
        print(f"  {c:4}  {n:<22} [{t}]")

    # verbos
    vc = Counter()
    for r in recs:
        for v in r["verbos"]:
            vc[v] += 1
    print(f"\nVERBOS: {len(vc)} distintos")
    for v, c in vc.most_common():
        print(f"  {c:4}  {v}")

    if pend:
        print("\n" + "=" * 76)
        print(f"PENDIENTES: {len(pend)} cartas SIN clasificar")
        print("=" * 76)
        for r in pend:
            print(f"\n  #{r['numero']} {r['nombre']}  [{r['tipo']}] coste={r['coste_oro']}")
            print(f"    texto: {r['texto'][:260]!r}")
        os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
        with open(SALIDA, "w", encoding="utf-8") as fh:
            json.dump({"generado_por": "clasificar_habilidades.py", "cartas": recs},
                      fh, ensure_ascii=False, indent=1)
        print(f"\n(escrito {SALIDA} con las PENDIENTES marcadas, para no perderlas)")
        return 1

    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as fh:
        json.dump(
            {
                "generado_por": "tools/clasificar_habilidades.py",
                "edicion": "AyD Vigilantes",
                "nota_alcance": (
                    "Solo cartas reales: una por nombre, sin promos ni "
                    "reimpresiones. La BD tiene 302 filas de las que 93 son "
                    "promos; el pool de diseno son 209."
                ),
                "total_cartas": total,
                "categorias": dict(cats),
                "verbos_distintos": sorted(vc),
                "cartas": recs,
            },
            fh, ensure_ascii=False, indent=1,
        )
    print(f"\nOK: 100% clasificado. escrito {SALIDA}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
