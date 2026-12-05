"""Capa 1: construccion heuristica de mazos ("lazy deckbuilder").

Con solo 302 cartas el espacio de mazos esta saturado (10 identidades de Aliado
por raza como techo), asi que optimizacion por winrate tiene poco que aprender.
Este generador produce listas *legales* y *razonables* con diversificacion, que
es lo que hace falta para ejercitar el motor y para jugar contra el bot.

Interfaz de la capa: ``(CardDb, seed) -> Deck``. No sabe nada de bots ni de
partidas, asi que se puede testear y reemplazar por un decksearcher sin tocar
nada mas.
"""

from __future__ import annotations

from collections import defaultdict

from ..engine.cards import CardDb, CardDef, CardType, Deck
from ..engine.rng import Rng

#: Estructura objetivo de un mazo de 50 cartas (guia del DAR Seccion 4.1).
#: El DAR sugiere 12-14 Oros, 16-20 Aliados, 12-16 Talismanes y 5-8 Armas o
#: Totem. Antes este mapa ponia ARMA: 0, asi que los mazos generados nunca
#: tenian un solo Arma y la regla "si un Aliado sale, sus Armas tambien" no se
#: podia ni siquiera ejercitar.
DISTRIBUCION_OBJETIVO: dict[CardType, int] = {
    CardType.ORO: 14,
    CardType.ALIADO: 17,
    CardType.TALISMAN: 14,
    CardType.TOTEM: 3,
    CardType.ARMA: 2,
}


def _puntuar(d: CardDef) -> float:
    """Heuristica simple y explicable. No pretende ser optima."""
    s = 0.0
    if d.tipo is CardType.ALIADO:
        s += 1.0
        if d.fuerza:
            s += d.fuerza * 0.10
        if d.coste_oro is not None:
            # bonus por eficiencia coste/fuerza, con pico en coste 2
            s += max(0.0, 1.5 - abs(d.coste_oro - 2) * 0.35)
    elif d.tipo is CardType.TALISMAN:
        s += 1.0
    elif d.tipo is CardType.TOTEM:
        s += 1.4  # los Totem suelen ser engines de soporte
    elif d.tipo is CardType.ARMA:
        s += 1.2
    elif d.tipo is CardType.ORO:
        s += 1.0
        # bonus a los Oros con habilidad (buscadores, generadores)
        s += min(1.0, len(d.habilidad) / 120.0)
    return s


#: Cartas EXCLUIDAS del pool hasta que exista el sistema de modificadores de
#: coste. Preferimos una lista negra explicita a jugar esas cartas con un
#: sobrecoste silencioso: el sobrecoste "ensuciaria" las metricas de playtest
#: sin que nadie lo notara (un mazo con 11 cartas que cuestan 1 mas de lo
#: debido no es un mazo, es un bug con presupuesto).
#:
#: Se detectan por el texto "Reduce su coste", NO hardcodeadas una por una: asi
#: la lista se mantiene sola si se re-scrapea la edicion.
#: Cantidad actual: 11 cartas de la edicion AyD Vigilantes.
import re as _re

_RE_REDUCE_COSTE = _re.compile(r"Reduce su coste", _re.IGNORECASE)


def cartas_pendientes(db: CardDb) -> list[int]:
    """Ids de cartas con 'Reduce su coste': jugables pero con coste incorrecto."""
    return [d.id for d in db.all() if _RE_REDUCE_COSTE.search(d.habilidad or "")]


def construir_mazo(
    db: CardDb,
    seed: int = 0,
    *,
    raza: str | None = None,
    racial: bool = False,
    distribucion: dict[CardType, int] | None = None,
    ruido: float = 0.35,
    excluir_pendientes: bool = False,
    nombre: str = "heuristico",
) -> Deck:
    """Construye un mazo legal de 50 cartas.

    ``raza`` es un ``raza_slug`` (p. ej. ``"caballero"``). Si ``racial`` es
    True, todos los Aliados son de esa raza (o Sin Raza, hasta 4, como exige
    el DAR 4.1) y se rechazan los Aliados multiraza.

    ``excluir_pendientes`` deja fuera las cartas con "Reduce su coste" (ver
    ``cartas_pendientes``). Por defecto es False: desde F4 D.COSTE el motor
    calcula su coste efectivo y su presencia en los mazos es correcta. Solo se
    activa para reproducir escenarios historicos que exigian el pool antiguo.
    """
    rng = Rng(seed)
    dist = dict(distribucion or DISTRIBUCION_OBJETIVO)
    pool: dict[str, list[CardDef]] = defaultdict(list)
    for d in db.all():
        pool[d.tipo.value].append(d)

    if excluir_pendientes:
        pend = set(cartas_pendientes(db))
        pool = {
            k: [d for d in v if d.id not in pend] for k, v in pool.items()
        }

    alias: list[int] = []
    #: Contador de copias POR NOMBRE a nivel de mazo completo. Vive fuera de
    #: ``tomar`` a proposito: el tope de 3 copias (o 1 si la carta es Unica) es del mazo,
    #: no de cada llamada. Sin esto una carta Unica podia repetirse entre
    #: llamadas y ``Deck.validar`` lo reportaba como mazo ilegal.
    usados: dict[str, int] = defaultdict(int)
    ya_oro_inicial = False

    def tomar(tipo: CardType, n: int, candidatos: list[CardDef]) -> int:
        """Agrega hasta ``n`` cartas de ``candidatos``, respetando el tope global
        de copias por nombre (3, o 1 si la carta es Unica).

        Devuelve cuantas agrego. OJO: el tope se mide contra lo agregado en
        ESTA llamada, no contra el tamano total del mazo.
        """
        nonlocal ya_oro_inicial
        if n <= 0:
            return 0
        agregadas = 0
        # las de mejor puntaje primero, con jitter determinista.
        # Ojo: rng.random() dentro de la clave de sorted() haria que el orden
        # dependa del algoritmo de ordenamiento; por eso precalculamos el ruido.
        con_ruido = [(_puntuar(d) + rng.random() * ruido * 2 - ruido, d) for d in candidatos]
        order = [d for _, d in sorted(con_ruido, key=lambda t: -t[0])]
        for d in order:
            if agregadas >= n:
                break
            if d.es_unica:
                tope = 1
            elif d.sin_limite_copias:
                tope = Deck.TAMANO
            else:
                tope = Deck.MAX_COPIAS
            if usados[d.nombre] >= tope:
                continue
            usados[d.nombre] += 1
            alias.append(d.id)
            agregadas += 1
            if d.es_oro_inicial:
                ya_oro_inicial = True
        return agregadas


    # --- Aliados ---
    n_aliados = dist.get(CardType.ALIADO, 18)
    if racial and raza:
        cands = [
            d
            for d in pool[CardType.ALIADO.value]
            if d.raza_slug == raza and "/" not in d.raza
        ]
        # hasta 4 Aliados Sin Raza permitidos en Imperio Racial (DAR 4.1)
        cands += [
            d
            for d in pool[CardType.ALIADO.value]
            if d.raza_slug == "noraza"
        ][: Deck.MAX_ALIADOS_SIN_RAZA_RACIAL]
        base = cands
    else:
        base = list(pool[CardType.ALIADO.value])

    # prioriza Aliados de la raza pedida, luego completa con el resto
    tomar(CardType.ALIADO, n_aliados, base)

    # --- Totem + Arma (cuentan para el minimo de 17 no-Oro) ---
    tomar(CardType.TOTEM, dist.get(CardType.TOTEM, 0), pool[CardType.TOTEM.value])
    tomar(CardType.ARMA, dist.get(CardType.ARMA, 0), pool[CardType.ARMA.value])

    # rellena hasta el minimo de no-Oro si hace falta
    faltan = Deck.MIN_NO_ORO_IMPERIO - sum(
        1 for i in alias if db.get(i).tipo is not CardType.ORO
    )
    if faltan > 0:
        todos = pool[CardType.TOTEM.value] + pool[CardType.ARMA.value]
        tomar(CardType.TOTEM, faltan, todos)

    no_oro = sum(1 for i in alias if db.get(i).tipo is not CardType.ORO)
    assert no_oro >= Deck.MIN_NO_ORO_IMPERIO, f"solo {no_oro} no-Oro"

    # --- Talismanes y Oros completan hasta 50 ---
    faltan = Deck.TAMANO - len(alias)
    tomar(
        CardType.TALISMAN,
        min(faltan, dist.get(CardType.TALISMAN, 14)),
        pool[CardType.TALISMAN.value],
    )
    faltan = Deck.TAMANO - len(alias)
    tomar(CardType.ORO, faltan, pool[CardType.ORO.value])

    # Relleno final. Si el pool se agota se aceptan menos de 50 cartas y
    # Deck.validar() lo reporta, en vez de girar infinito.
    intentos = 0
    while len(alias) < Deck.TAMANO and intentos < 500:
        if tomar(CardType.TALISMAN, 1, pool[CardType.TALISMAN.value]) == 0:
            break
        intentos += 1

    # DAR 4.2: todo mazo necesita un Oro Inicial. Si el relleno no agarro
    # ninguno (poco probable, pero posible con distribuciones raras), se
    # fuerza la inclusion reemplazando la ultima carta.
    if not ya_oro_inicial:
        candidatos_oi = [d for d in pool[CardType.ORO.value] if d.es_oro_inicial]
        if candidatos_oi:
            d = candidatos_oi[0]
            if len(alias) >= Deck.TAMANO:
                alias[-1] = d.id
            else:
                alias.append(d.id)
            usados[d.nombre] += 1
            ya_oro_inicial = True
        else:
            raise ValueError(
                "El pool no tiene ninguna carta de Oro Inicial: no se puede "
                "construir un mazo legal (DAR 4.2)."
            )

    if len(alias) > Deck.TAMANO:
        alias = alias[: Deck.TAMANO]

    rng.shuffle(alias)
    return Deck(alias, db, nombre=nombre)


def errores_deck(deck: Deck) -> list[str]:
    """Errores de legalidad del mazo. Vacio = legal."""
    return deck.validar(racial=False)
