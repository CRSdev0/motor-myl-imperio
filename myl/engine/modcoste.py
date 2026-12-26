"""D.COSTE: modificadores de coste declarativos (oleada 1).

Dos familias, ambas LEIDAS DEL CATALOGO (``game.habilidades[def_id]``) y
evaluadas al instante de la consulta, sin estado que se desincronice (como las
auras de ``continuas.py``):

``coste_propio`` (lista, en la entrada de la carta)
    Modifica el coste de JUGAR esta carta, en el Paso B1 (DAR 6): «Reduce su
    coste en un Oro [por cada X] [, hasta un minimo de M]», «Si no controlas
    Aliados, reduce su coste en un Oro». Cada elemento::

        {"clave": "...", "texto": "...",
         "efecto": "reducir" | "aumentar",          # por defecto reducir
         "n": 1,                                    # entero >= 0
         "por_cada": {"contar": "<contador>", ...},  # opcional: n * contador
         "condicion": {"tipo": "<condicion>", ...},  # opcional
         "minimo": 1}                               # suelo (solo reducir)

``modificadores_coste`` (lista, en la entrada de la carta FUENTE)
    Continuas mientras la fuente esta en juego bajo el control de alguien.
    ``aplica: "en_juego"`` cambia el coste de las cartas EN JUEGO que cumplen
    el ``objetivo`` («Tus cartas en juego aumentan su coste en un Oro»,
    Asmodeus #013); ``aplica: "jugar"`` impone un coste adicional (B2) al
    jugador que juega una carta que cumple el ``objetivo`` («jugar Talismanes
    cuesta un Oro adicional»)::

        {"clave": "...", "texto": "...", "aplica": "en_juego" | "jugar",
         "efecto": "aumentar" | "reducir", "n": 1,
         "jugada": "sin_pagar_coste",   # opcional (aplica='jugar'): solo cuenta
                                        # si la jugada no paga el coste impreso
         "zonas": ["reserva_oro"],      # opcional: zona(s) de la fuente
         "objetivo": {"quien": "propias" | "oponentes" | "todas",
                      "tipo": ["aliado", ...], "filtro": "<nombre>",
                      "excluir_fuente": false},
         "condicion": {...}}

    ``quien`` se mide desde el CONTROLADOR de la fuente: «propias» son las
    cartas (o el jugador) de ese controlador; «oponentes» las de su rival.
    ``reducir`` con ``aplica: "jugar"`` no existe (una reduccion de la jugada
    es ``coste_propio`` o ``Miguel``: ``CardInst.coste_mod``).

Reglas que fija el motor (DAR 8.8 y el dictamen ya adoptado en ``coste_efectivo``):

* El coste adicional (B2) no es parte del coste de la carta: ninguna reduccion
  lo toca, y el suelo («hasta un minimo de M») solo acota la reduccion.
* ``prohibe_reducir_costes`` (Mar de Azufre #174, Tablas #116) anula TODA
  reduccion declarada aqui, igual que las impresas; los aumentos no se tocan.
* Un Oro sin coste impreso (``coste_oro is None``) no tiene coste que
  modificar (E.COSTE0).

Este modulo no decide interpretaciones nuevas: lo que no sabe evaluar (un
contador o una condicion desconocidos) hace que el modificador NO se aplique y
queda registrado como ``modificador_coste_no_soportado``; nunca se asume.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any, Callable

from .cards import CardInst, CardType, Zone

if TYPE_CHECKING:  # pragma: no cover
    from .game import Game

ZONAS_JUEGO = (
    Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
    Zone.RESERVA_ORO, Zone.ORO_PAGADO,
)

_TIPOS = {
    "aliado": CardType.ALIADO, "totem": CardType.TOTEM,
    "arma": CardType.ARMA, "oro": CardType.ORO,
    "talisman": CardType.TALISMAN,
}


@dataclass(frozen=True)
class AjusteCoste:
    """Resultado de evaluar los modificadores sobre UNA carta."""

    aumento: int = 0
    reduccion: int = 0
    #: Suelo de las reducciones aplicadas (el MENOR de los concurrentes), o None.
    suelo: int | None = None

    @property
    def neto(self) -> int:
        return self.aumento - self.reduccion


SIN_AJUSTE = AjusteCoste()


# ---------------------------------------------------------------------------
# Contadores y condiciones
# ---------------------------------------------------------------------------

def _controladas(game: "Game", jugador: int) -> list[CardInst]:
    p = game.state.jugadores[jugador]
    return [c for z in ZONAS_JUEGO for c in p.zona(z)
            if c.controller == jugador]


def _tipo_de(game: "Game", carta: CardInst) -> CardType:
    # El Oro artificial de pruebas (def_id negativo) no esta en la base.
    if carta.def_id == game.state.ORO_PRUEBA_DEF_ID:
        return CardType.ORO
    return game.state.tipo_efectivo(carta)


def _contar_tipo(game: "Game", jugador: int, tipo: str,
                 excluir: CardInst | None = None) -> int:
    objetivo = _TIPOS[tipo]
    return sum(
        1 for c in _controladas(game, jugador)
        if c is not excluir and _tipo_de(game, c) is objetivo
    )


def _cont_aliados(game, jugador, carta, params) -> int:
    return _contar_tipo(game, jugador, "aliado", carta)


def _cont_mano_otras(game, jugador, carta, params) -> int:
    return sum(1 for c in game.state.jugadores[jugador].mano if c is not carta)


def _cont_filtro(game, jugador, carta, params) -> int:
    from . import filtros as F

    filtro = F.filtro_por_nombre(str(params.get("filtro", "")))
    return sum(1 for c in _controladas(game, jugador)
               if c is not carta and c.def_id != game.state.ORO_PRUEBA_DEF_ID
               and filtro(game.def_filtrable(c), F.Contexto(
                   game=game, instancia=c)))


def _cont_oros_mas_que_rival(game, jugador, carta, params) -> int:
    rival = game.state.rival(jugador)
    return max(0, _contar_tipo(game, jugador, "oro")
               - _contar_tipo(game, rival, "oro"))


def _cont_aliados_en_juego(game, jugador, carta, params) -> int:
    """Aliados EN JUEGO de AMBOS jugadores (texto sin calificador).

    ``params["filtro"]`` (F4 edicion 168, #2088 Carnotaurus) acota el conteo
    a los Aliados de ambos que pasen un filtro registrado (p. ej. Dinosaurio).
    """
    from . import filtros as F
    from .cards import CardType

    filtro = None
    if params.get("filtro"):
        filtro = F.filtro_por_nombre(str(params["filtro"]))
    total = 0
    for j in game.state.jugadores:
        for z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO):
            for c in j.zona(z):
                if (c.def_id >= 0
                        and game.state.tipo_efectivo(c) is CardType.ALIADO):
                    if filtro is not None and not filtro(
                            game.def_filtrable(c),
                            F.Contexto(game=game, instancia=c)):
                        continue
                    total += 1
    return total


def _cont_tipos_distintos_en_zona(game, jugador, carta, params) -> int:
    """Tipos EFECTIVOS distintos entre las cartas de una zona propia.

    F4 edicion 168 (#2148 Maria Cornelia): «un Oro por cada tipo de carta en
    tu Destierro». Se soporta la zona Declarada; por defecto Destierro.
    """
    zonas = params.get("zonas") or ("destierro",)
    if isinstance(zonas, str):
        zonas = (zonas,)
    tipos = set()
    for nombre in zonas:
        clave = str(nombre).strip()
        miembro = clave.upper().replace(" ", "_")
        zona = Zone[miembro] if miembro in Zone.__members__ else Zone.DESTIERRO
        for c in game.state.jugadores[jugador].zona(zona):
            if c.def_id >= 0:
                tipos.add(game.state.tipo_efectivo(c))
    return len(tipos)


def _cont_oros_y_aliados_en_cementerio(game, jugador, carta, params) -> int:
    """Oros que controlas mas Aliados en tu Cementerio.

    F4 edicion 168 (#2051 Nguruvilu): «un Oro por cada Oro que controles y
    Aliado en tu Cementerio». Los Oros se cuentan en las dos zonas en juego
    que los contienen (Reserva y Oro Pagado).
    """
    from .cards import CardType

    p = game.state.jugadores[jugador]
    oros = len(p.reserva_oro) + len(p.oro_pagado)
    aliados = sum(
        1 for c in p.cementerio
        if c.def_id >= 0
        and game.state.tipo_efectivo(c) is CardType.ALIADO
    )
    return oros + aliados


#: contador -> funcion(game, jugador, carta_referencia, params) -> int.
def _cont_fuerza_total_aliados(game, jugador, carta, params) -> int:
    """Fuerza EFECTIVA total de los Aliados que controla el jugador."""
    from .cards import CardType

    total = 0
    for z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO):
        for c in game.state.jugadores[jugador].zona(z):
            if (c is not carta and c.def_id >= 0
                    and game.state.tipo_efectivo(c) is CardType.ALIADO):
                total += game.fuerza_efectiva(c)
    return total


def _cont_cartas_en_mano(game, jugador, carta, params) -> int:
    """Cartas en la Mano propia, INCLUIDA la carta que se esta jugando."""
    return len(game.state.jugadores[jugador].mano)


def _cont_cartas_en_mano_rival(game, jugador, carta, params) -> int:
    return len(game.state.jugadores[game.state.rival(jugador)].mano)


def _cont_cartas_jugadas_rival_turno(game, jugador, carta, params) -> int:
    """Cartas jugadas por el oponente en el turno actual."""
    return game.state.contar_historial(
        game.state.rival(jugador), "este", "jugada")


def _cont_coste_total_controladas(game, jugador, carta, params) -> int:
    """Suma el coste efectivo en juego de todas las cartas que controla ``jugador``
    (Oros sin coste aportan 0)."""
    st = game.state
    j = st.jugadores[jugador]
    total = 0
    for z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
              Zone.RESERVA_ORO, Zone.ORO_PAGADO):
        for c in j.zona(z):
            if c.def_id < 0:
                continue
            val = coste_en_juego(game, c)
            if val is not None:
                total += val
    return total


CONTADORES_COSTE: dict[str, Callable[..., int]] = {
    "coste_total_controladas": _cont_coste_total_controladas,
    "cartas_jugadas_rival_turno": _cont_cartas_jugadas_rival_turno,
    "fuerza_total_aliados": _cont_fuerza_total_aliados,
    "cartas_en_mano": _cont_cartas_en_mano,
    "cartas_en_mano_rival": _cont_cartas_en_mano_rival,
    "aliados_controlados": _cont_aliados,
    "mano_otras": _cont_mano_otras,
    "controladas_filtro": _cont_filtro,
    "oros_mas_que_rival": _cont_oros_mas_que_rival,
    "aliados_en_juego": _cont_aliados_en_juego,
    "tipos_distintos_en_zona": _cont_tipos_distintos_en_zona,
    "oros_y_aliados_en_cementerio": _cont_oros_y_aliados_en_cementerio,
    "oros_controlados": lambda g, j, c, p: _contar_tipo(g, j, "oro"),
    "aliados_controlados_rival":
        lambda g, j, c, p: _contar_tipo(g, g.state.rival(j), "aliado"),
}


def _cond_en_ventana(game, jugador, carta, c) -> bool:
    """La ventana de fase abierta es la declarada (p. ej. `bloqueo`)."""
    return game.state.ventana_fase == str(c.get("ventana", ""))


def _sujeto_cond(game, jugador, c) -> int:
    """Quien cuenta en una condicion de coste: ``propio`` o ``rival``."""
    if str(c.get("de_quien", "propio")) == "rival":
        return game.state.rival(jugador)
    return jugador


def _cond_como_maximo(game, jugador, carta, c) -> bool:
    return _contar_tipo(game, _sujeto_cond(game, jugador, c), c["de"],
                        carta) <= int(c["n"])


def _cond_al_menos(game, jugador, carta, c) -> bool:
    return _contar_tipo(game, _sujeto_cond(game, jugador, c), c["de"],
                        carta) >= int(c["n"])


def _cond_no_controlas(game, jugador, carta, c) -> bool:
    return _contar_tipo(game, _sujeto_cond(game, jugador, c), c["de"],
                        carta) == 0


#: condicion -> funcion(game, jugador, carta_referencia, declaracion) -> bool.
CONDICIONES_COSTE: dict[str, Callable[..., bool]] = {
    "controlas_como_maximo": _cond_como_maximo,
    "controlas_al_menos": _cond_al_menos,
    "no_controlas": _cond_no_controlas,
    "en_ventana": _cond_en_ventana,
}

#: Campos que entiende cada condicion PROPIA de coste. Si una declaracion trae
#: alguno mas (``raza``, ``filtro``, ``zonas``...), se delega en el evaluador
#: declarativo compartido para no ignorarlo en silencio.
_CAMPOS_COND_COSTE: dict[str, set[str]] = {
    "controlas_como_maximo": {"tipo", "t", "de", "n", "de_quien"},
    "controlas_al_menos": {"tipo", "t", "de", "n", "de_quien"},
    "no_controlas": {"tipo", "t", "de", "n", "de_quien"},
    "en_ventana": {"tipo", "t", "ventana"},
}


def _no_soportado(game: "Game", jugador: int, carta: CardInst, clave: str,
                  motivo: str, registrar: bool) -> None:
    if registrar:
        game.state.log.add(
            "modificador_coste_no_soportado", jugador, carta=carta.uid,
            clave=clave, motivo=motivo,
        )


def _cumple(game, jugador, carta, condicion, clave, registrar,
            jugador_ref: int | None = None) -> bool:
    if not condicion:
        return True
    if isinstance(condicion, (list, tuple)):
        # Varias condiciones combinadas con Y (#130: rival con 4+ Aliados Y
        # ventana de Bloqueo abierta).
        return all(_cumple(game, jugador, carta, c, clave, registrar,
                           jugador_ref=jugador_ref)
                   for c in condicion)
    if condicion.get("tipo") == "historial":
        # F4 D.HIST: condicion declarativa compartida (condiciones.py); con
        # ``jugador: que_juega`` se evalua para quien paga el coste.
        from . import condiciones as COND

        if not COND.es_tipo_soportado(condicion):
            return False
        sujeto = (jugador_ref if jugador_ref is not None
                  and condicion.get("jugador") == "que_juega" else jugador)
        return COND.evaluar(game, sujeto, condicion, fuente=carta)
    tipo = str(condicion.get("tipo"))
    fn = CONDICIONES_COSTE.get(tipo)
    campos_extra = set(condicion) - _CAMPOS_COND_COSTE.get(tipo, set())
    if (fn is not None and not campos_extra
            and condicion.get("de", "aliado") in _TIPOS):
        return bool(fn(game, jugador, carta, condicion))
    # F4 D.COSTE (#003 Rafael): las condiciones que no son de CONTEO reutilizan
    # el evaluador declarativo compartido (``condiciones.py``). Asi una
    # condicion de coste puede mirar la ZONA de la propia carta
    # (``fuente_en_zona``: "si puedes jugarlo de tu Destierro...") o filtrar
    # por raza (``controlas_al_menos`` + ``raza``), sin duplicar gramatica. Las
    # condiciones propias de coste tienen prioridad cuando no aportan campos
    # que solo entiende el evaluador compartido; con campos extra se delega
    # para no ignorarlos en silencio.
    from . import condiciones as COND

    if COND.es_tipo_soportado(condicion):
        return bool(COND.evaluar(game, jugador, condicion, fuente=carta))
    _no_soportado(game, jugador, carta, clave,
                  f"condicion {tipo!r}", registrar)
    return False


def _cantidad(game, jugador, carta, decl, clave, registrar) -> int | None:
    """``n`` o ``n * contador``; None si el contador no se sabe evaluar."""
    n = decl.get("n", 1)
    if type(n) is not int or n < 0:
        _no_soportado(game, jugador, carta, clave, "n no valido", registrar)
        return None
    por_cada = decl.get("por_cada")
    if not por_cada:
        return n
    fn = CONTADORES_COSTE.get(str(por_cada.get("contar")))
    if fn is None:
        _no_soportado(game, jugador, carta, clave,
                      f"contador {por_cada.get('contar')!r}", registrar)
        return None
    if por_cada.get("filtro"):
        from . import filtros as F

        try:
            F.filtro_por_nombre(str(por_cada["filtro"]))
        except KeyError:
            _no_soportado(game, jugador, carta, clave,
                          "filtro del contador desconocido", registrar)
            return None
    total = n * int(fn(game, jugador, carta, por_cada))
    maximo = decl.get("maximo")
    if type(maximo) is int and maximo >= 0:
        total = min(total, maximo)
    return total


# ---------------------------------------------------------------------------
# coste_propio: coste de JUGAR esta carta (B1 y B2 adicional propio)
# ---------------------------------------------------------------------------

def ajuste_propio(game: "Game", inst: CardInst, jugador: int, *,
                  registrar: bool = False,
                  incluir_opcional: bool = True) -> AjusteCoste:
    """Aumentos/reducciones que la propia carta declara sobre su coste de jugar (B1)."""
    decls = (game.habilidades.get(inst.def_id) or {}).get("coste_propio")
    if not decls:
        return SIN_AJUSTE
    from .continuas import silenciada

    if silenciada(game, inst):
        return SIN_AJUSTE           # F3: «Reduce su coste» es parte de su caja
    aumento = reduccion = 0
    suelos: list[int] = []
    for decl in decls:
        if decl.get("efecto") == "adicional":
            continue
        if not incluir_opcional and decl.get("hasta") is True:
            continue
        clave = str(decl.get("clave", "coste_propio"))
        if not _cumple(game, jugador, inst, decl.get("condicion"), clave,
                       registrar):
            continue
        cantidad = _cantidad(game, jugador, inst, decl, clave, registrar)
        if not cantidad:
            continue
        if decl.get("efecto", "reducir") == "aumentar":
            aumento += cantidad
        else:
            reduccion += cantidad
            minimo = decl.get("minimo")
            if minimo is not None:
                suelos.append(int(minimo))
    return AjusteCoste(aumento, reduccion, min(suelos) if suelos else None)


def reduccion_opcional_propia(
    game: "Game", inst: CardInst, jugador: int,
) -> tuple[int, int]:
    """``(max_reduccion, minimo)`` de declaraciones ``coste_propio`` con ``hasta: True``."""
    decls = (game.habilidades.get(inst.def_id) or {}).get("coste_propio")
    if not decls:
        return 0, 0
    from .continuas import silenciada

    if silenciada(game, inst):
        return 0, 0
    total = 0
    suelos: list[int] = []
    for decl in decls:
        if decl.get("efecto", "reducir") != "reducir" or decl.get("hasta") is not True:
            continue
        clave = str(decl.get("clave", "coste_propio"))
        if not _cumple(game, jugador, inst, decl.get("condicion"), clave, False):
            continue
        cantidad = _cantidad(game, jugador, inst, decl, clave, False)
        if not cantidad:
            continue
        total += cantidad
        minimo = decl.get("minimo")
        if minimo is not None:
            suelos.append(int(minimo))
    return total, (min(suelos) if suelos else 0)


def coste_adicional_propio(game: "Game", inst: CardInst, jugador: int, *,
                           registrar: bool = False) -> int:
    """Recargo B2 propio declarado en ``coste_propio`` con ``efecto: 'adicional'``
    (#2223 Ta Kona: «te cuesta un Oro adicional por cada Aliado que controles
    hasta un máximo de 3»)."""
    decls = (game.habilidades.get(inst.def_id) or {}).get("coste_propio")
    if not decls:
        return 0
    from .continuas import silenciada

    if silenciada(game, inst):
        return 0
    total = 0
    for decl in decls:
        if decl.get("efecto") != "adicional":
            continue
        clave = str(decl.get("clave", "coste_propio_adicional"))
        if not _cumple(game, jugador, inst, decl.get("condicion"), clave,
                       registrar):
            continue
        cantidad = _cantidad(game, jugador, inst, decl, clave, registrar)
        if cantidad:
            total += cantidad
    return total


# ---------------------------------------------------------------------------
# modificadores_coste: continuas de una fuente en juego
# ---------------------------------------------------------------------------

def _fuentes(game: "Game"):
    """(fuente, declaracion) de cada modificador activo ahora mismo."""
    for j in game.state.jugadores:
        for z in ZONAS_JUEGO:
            for fuente in j.zona(z):
                if fuente.controller is None or fuente.jugador_de_juego != j.indice:
                    continue
                decls = list(
                    (game.habilidades.get(fuente.def_id) or {}).get(
                        "modificadores_coste") or ()
                )
                if fuente.efectos_temporales:
                    # D.COSTE (#084 Nimrod): una habilidad concedida por una
                    # conversion puede modificar costes mientras el efecto viva.
                    from .continuas import declaraciones_concedidas

                    decls.extend(declaraciones_concedidas(
                        fuente, "modificadores_coste"))
                if decls:
                    from .continuas import silenciada

                    if silenciada(game, fuente):
                        continue        # F3: sin habilidad, sin continuas de coste
                for decl in decls:
                    yield fuente, decl


def _carta_cumple_objetivo(game, fuente, decl, carta: CardInst,
                           jugador_ref: int) -> bool:
    """¿``carta`` (cuyo jugador relevante es ``jugador_ref``) es objetivo?"""
    obj = decl.get("objetivo") or {}
    quien = obj.get("quien", "propias")
    dueno = fuente.jugador_de_juego
    if quien == "propias" and jugador_ref != dueno:
        return False
    if quien == "oponentes" and jugador_ref == dueno:
        return False
    if obj.get("excluir_fuente") and carta is fuente:
        return False
    tipos = obj.get("tipo")
    if tipos:
        if isinstance(tipos, str):
            tipos = [tipos]
        if _tipo_de(game, carta) not in {_TIPOS[t] for t in tipos}:
            return False
    nombre_filtro = obj.get("filtro")
    if nombre_filtro:
        from . import filtros as F

        try:
            filtro = F.filtro_por_nombre(str(nombre_filtro))
        except KeyError:
            return False
        if not filtro(game.state.definicion_efectiva(carta), F.Contexto(
                game=game, instancia=carta)):
            return False
    return True


def _ajuste_continuas(game: "Game", carta: CardInst, jugador_ref: int,
                      aplica: str, registrar: bool, *,
                      sin_pagar_coste: bool = False,
                      aportes_sin_pagar: "list | None" = None) -> AjusteCoste:
    aumento = reduccion = 0
    suelo = None
    for fuente, decl in _fuentes(game):
        if decl.get("aplica", "en_juego") != aplica:
            continue
        # F3 etapa 5 (#208 Camino del Inca): «jugar cartas sin pagar su coste
        # cuesta un Oro adicional» solo recarga la jugada que no paga su coste
        # impreso; y «mientras este en tu Reserva» acota la zona de la fuente.
        if decl.get("jugada") == "sin_pagar_coste" and not sin_pagar_coste:
            continue
        zonas = decl.get("zonas")
        if zonas and fuente.zona.name.casefold() not in {
                str(z).casefold() for z in zonas}:
            continue
        clave = str(decl.get("clave", "modificador_coste"))
        # Balaur: el Oro adicional afecta a la persona que declara, no
        # altera el coste de la carta. La protección de Muma impide el de
        # una fuente rival, tanto al jugar como al usar habilidades.
        if (clave in {"coste:balaur_jugar_coste_0",
                      "coste:balaur_habilidades_fuera_o_coste_0"}
                and jugador_ref in (0,1)
                and fuente.jugador_de_juego==game.state.rival(jugador_ref)
                and game.jugador_protegido(jugador_ref)):
            continue
        if not _carta_cumple_objetivo(game, fuente, decl, carta, jugador_ref):
            continue
        dueno = fuente.jugador_de_juego
        if not _cumple(game, dueno, fuente, decl.get("condicion"), clave,
                       registrar, jugador_ref=jugador_ref):
            continue
        cantidad = _cantidad(game, dueno, fuente, decl, clave, registrar)
        if not cantidad:
            continue
        if decl.get("efecto", "aumentar") == "aumentar":
            aumento += cantidad
            if (aportes_sin_pagar is not None
                    and decl.get("jugada") == "sin_pagar_coste"):
                aportes_sin_pagar.append(fuente.uid)
        else:
            # F5 Dracula (#1057 Zmeoaica): «Tus Aliados de coste 3 o mas
            # reducen su coste en un Oro al jugarlos». La reduccion es B1 y
            # convive con las reducciones propias; el suelo se toma por el
            # menor de los concurrentes, como en `coste_efectivo`.
            reduccion += cantidad
            minimo = decl.get("minimo")
            if type(minimo) is int:
                suelo = minimo if suelo is None else min(suelo, minimo)
    return AjusteCoste(aumento, reduccion, suelo)


def recargos_sin_pagar(game: "Game", inst: CardInst, jugador: int) -> list:
    """UIDs de las fuentes cuyo recargo «sin pagar su coste» (#208) se suma a
    jugar ``inst`` ahora. PURA. Dos o mas se acumulan (ECL-021, CP-070)."""
    aportes: list = []
    _ajuste_continuas(game, inst, jugador, "jugar", False,
                      sin_pagar_coste=True, aportes_sin_pagar=aportes)
    return aportes


def coste_adicional_continuo(game: "Game", inst: CardInst, jugador: int, *,
                             registrar: bool = False,
                             sin_pagar_coste: bool = False,
                             aplica: str = "jugar") -> int:
    """Recargo B2 que las continuas imponen a ``jugador`` sobre ``inst``.

    ``aplica``: ``jugar`` (defecto; coste de la carta), ``habilidades`` (coste
    de activar una habilidad de esa carta; #1003/#1022 Balaur) o ``en_juego``.
    ``sin_pagar_coste``: la jugada no paga su coste impreso; solo entonces
    cuentan los modificadores con ``"jugada": "sin_pagar_coste"`` (#208).
    """
    return _ajuste_continuas(
        game, inst, jugador, aplica, registrar,
        sin_pagar_coste=sin_pagar_coste,
    ).aumento


def reduccion_jugar_continua(game: "Game", inst: CardInst, jugador: int, *,
                             registrar: bool = False) -> tuple[int, int | None]:
    """Reduccion B1 que las continuas ``aplica='jugar'`` aplican a la jugada.

    Devuelve ``(reduccion, suelo)``. El suelo es el MENOR declarado con
    ``minimo`` entre las fuentes que reducen; ``None`` si ninguna lo fija.
    """
    ajuste = _ajuste_continuas(game, inst, jugador, "jugar", registrar)
    return ajuste.reduccion, ajuste.suelo


def coste_en_juego(game: "Game", inst: CardInst, *,
                   registrar: bool = False) -> int | None:
    """Coste vigente: característica de la carta y modificadores continuos.

    Una conversión puede fijar explícitamente un coste. La definición
    efectiva ya lo representa mientras la copia esté en juego; fuera se
    conserva el impreso, sin auras. Las cartas que son Oro no tienen coste.
    """
    d = (game.state.definicion_efectiva(inst) if inst.zona.en_juego
         else game.db.get(inst.def_id))
    if d.tipo is CardType.ORO:
        return None            # E.COSTE0: un Oro no tiene coste
    base = d.coste_oro
    if base is None or not inst.zona.en_juego or inst.controller is None:
        return base
    ajuste = _ajuste_continuas(
        game, inst, inst.jugador_de_juego, "en_juego", registrar,
    )
    reduccion = ajuste.reduccion
    if reduccion and game.prohibe_reducir_costes(inst.jugador_de_juego)[0]:
        reduccion = 0
    from .cards import coste_temporal

    return max(0, base + ajuste.aumento - reduccion + coste_temporal(inst))


def pasa_filtro_coste(game: "Game", filtro, inst: CardInst, contexto) -> bool:
    """Aplica ``filtro`` a ``inst`` con el coste de referencia (E.COSTE0).

    Es ``filtro(def_filtrable(inst), contexto)``. Si hay una resolucion efectiva
    en curso (``game._coste0_registro`` es una lista, ver ``efectos.aplicar``) y
    el criterio cambio el resultado respecto del coste impreso de la base, lo
    anota para que la resolucion emita CP-044. Las consultas no tienen registro
    y por tanto no escriben nada.
    """
    if inst.def_id < 0:
        # El Oro de prueba (def_id -1) no está en CardDb: no tiene definición
        # que aplicar, así que no supera ningún filtro declarativo.
        return False
    d_ref = def_filtrable(game, inst)
    from . import filtros as F
    ctx = (contexto.para_carta(game, inst)
           if isinstance(contexto, F.Contexto) else contexto)
    resultado = bool(filtro(d_ref, ctx))
    registro = getattr(game, "_coste0_registro", None)
    if registro is not None:
        d_imp = game.db.get(inst.def_id)
        if d_ref is not d_imp and d_ref.coste_oro != d_imp.coste_oro:
            if bool(filtro(d_imp, ctx)) != resultado:
                registro.append((inst.uid, resultado))
    return resultado


def def_filtrable(game: "Game", inst: CardInst):
    """``CardDef`` para aplicar filtros a ``inst``: coste efectivo si esta en juego.

    Los filtros de coste («de coste 2 o menos») ven el coste de una carta en
    juego con sus modificadores continuos (E.COSTE0: «en juego, el impreso mas
    los modificadores continuos»). Fuera de juego, o sin modificadores, es la
    definicion impresa.
    """
    d = game.state.definicion_efectiva(inst)
    if d.tipo is CardType.ORO:
        # E.COSTE0 (ECL-012 Q8, CP-044): un Oro no tiene coste; los Oros que la
        # base lista con coste «0» tampoco coinciden con «coste 0 / 2 o menos».
        return d if d.coste_oro is None else replace(d, coste_oro=None)
    if d.coste_oro is None or not inst.zona.en_juego:
        return d
    efectivo = coste_en_juego(game, inst)
    if efectivo is None or efectivo == d.coste_oro:
        return d
    return replace(d, coste_oro=efectivo)
