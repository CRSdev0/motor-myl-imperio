"""Costes que no son Oro: la carta ES el coste.

Por que esto necesita su propio modulo
--------------------------------------
Hasta ahora el motor cobraba un numero: N Oros de la Reserva a Oro Pagado
(DAR 2.3). Pero 36 cartas de la edicion tienen un coste que NO es un numero
de Oros: barajan una carta, descartan una, Destierran un Oro, se Botean, o
muestran cartas. Es un coste ACCION, y tiene dos propiedades que el numerico
no tiene:

1. **Es estricto al 100%.** El DAR 7.1: "Los costes y condiciones deben poder
   cumplirse en su totalidad para utilizar una habilidad, mientras que los
   efectos podrian cumplirse parcialmente". Si no puedes descartar una carta
   porque no tienes ninguna, la habilidad NO es legal. No se descarta ni se
   cobra a medias.

2. **Puede dejar una REFERENCIA.** Grimorio baraja una carta de tu mano "para
   buscar en el Castillo oponente una carta **del mismo tipo**": la carta
   barajada es la referencia del filtro. Ese tipo se registra al pagar (DAR 7.6
   obliga a demostrar la legalidad, asi que la carta se revela antes de
   mezclarse en el Castillo) y lo hereda el filtro de la busqueda.

Lo que NO hace este modulo
-------------------------
No decide si la carta es legal en su conjunto: eso es de la carta, no del
coste. Aqui solo se define QUE es un coste no-Oro, si se puede pagar entero, y
que referencia deja. Que un Coste sea valido para una carta concreta se decide
en el programa de esa carta.
"""

from __future__ import annotations

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, Callable

from .cards import CardDef, CardInst, CardType, Zone, puede_interactuar

if TYPE_CHECKING:  # pragma: no cover
    from .game import Game


class CosteNoPagable(Exception):
    """El coste no se puede pagar entero, asi que la jugada es ilegal.

    Se distingue de GameError porque GameError es "la jugada era ilegal" y
    este error es mas concreto: el jugador no tiene los recursos. El mensaje
    dice cual de los dos.
    """


#: Zonas que define el DAR para el verbo Destruir.
ZONAS_COSTE_DESTRUIR = (
    Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
    Zone.RESERVA_ORO, Zone.ORO_PAGADO,
)

# Para pagar Subir se consideran las cinco zonas en juego del controlador que
# paga. El Cementerio solo entra cuando `Coste.zona` lo declara explícitamente;
# la definición literal de Subir en el Glosario incluye ese origen.
ZONAS_COSTE_SUBIR = (
    Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
    Zone.RESERVA_ORO, Zone.ORO_PAGADO,
)
#: F4 edicion 168 (#2094 Basilisco): ?un Aliado de tu mano en el tope de tu
#: Castillo? tambien es un origen legal del coste poner_en_castillo.
ZONAS_COSTE_PONER_EN_CASTILLO = ZONAS_COSTE_SUBIR + (Zone.MANO,)

#: Acciones que pueden funcionar como coste y su alcance por defecto. Destruir
#: usa las cinco zonas en juego, no una zona elegida por defecto.
ACCIONES_COSTE: dict[str, Zone | tuple[Zone, ...]] = {
    "descartar": Zone.MANO,
    "barajar": Zone.MANO,
    "pagar": Zone.RESERVA_ORO,
    "desterrar": Zone.MANO,
    "destruir": ZONAS_COSTE_DESTRUIR,
    "botar": Zone.CASTILLO,
    "subir": ZONAS_COSTE_SUBIR,
    "poner_en_castillo": ZONAS_COSTE_PONER_EN_CASTILLO,
    "mostrar": Zone.MANO,
}

#: Acciones de coste que una habilidad (activada o disparada) puede declarar
#: además de Subir y Poner en Castillo (D.COSTEDECL / D.AUTOCOSTE, oleada 1).
ACCIONES_COSTE_DECLARABLES = (
    "descartar", "barajar", "desterrar", "botar", "destruir", "pagar",
    "mostrar", "convertir_oro_sin_habilidad",
)


@dataclass(frozen=True)
class OtraCarta:
    """Segunda parte de un coste COMPUESTO «esta y otra carta» (D.COMPUESTA).

    #088 Matusalén imprime «Puedes Desterrar **esta y otra carta de tu mano**»:
    el coste consume la propia fuente (``Coste.fuente_propia``) y, además,
    ``n`` cartas más de ``zona`` que cumplan ``filtro``. Se modela como un
    dato aparte y no como ``n = 2`` porque la fuente NO se elige (es la fuente,
    donde esté) y su zona puede ser distinta de la de las otras cartas; el
    vector ``Coste.seleccion`` sigue llevando solo las UID de estas últimas.
    """

    #: Cuantas cartas más consume, además de la fuente.
    n: int = 1
    #: De dónde salen esas cartas (la Mano en #088).
    zona: Zone = Zone.MANO
    #: Nombre de filtro registrado, o ``None`` (cualquier carta).
    filtro: Any = None


@dataclass
class Coste:
    """Un coste, que puede ser Oro, una accion, o las dos cosas.

    ``deja_referencia`` marca los costes cuya carta se usa como referencia para
    el filtro del efecto: Grimorio (#220) y Yelmo Jepresh (#215) la necesitan,
    y son la razon de que esto sea un modulo y no una funcion suelta.
    """

    #: Cuantos Oros de la Reserva (DAR 2.3).
    oro: int = 0
    #: Accion de coste: "descartar", "barajar", "desterrar", "botar"...
    accion: str | None = None
    #: Cuantas cartas usa la accion.
    n: int = 1
    #: De que zona toma las cartas. Vacio = el de la accion por defecto.
    zona: Zone | str | tuple[Zone | str, ...] | None = None
    #: Posición obligatoria del coste `poner_en_castillo`.
    posicion: str | None = None
    #: Alcance sobre controladores para `poner_en_castillo`; por defecto propio.
    alcance: str = "propio"
    #: D.CONTROL (#010/#055): de quién es el Castillo para
    #: `desterrar_castillo` («un Castillo»): ``propio``, ``rival`` o
    #: ``cualquiera``.
    de: str = "cualquiera"
    #: Declaración explícita de que el texto de esta habilidad autoriza pagar
    #: Subir desde Cementerio. No amplía por sí sola el alcance por defecto.
    autoriza_cementerio: bool = False
    #: Filtro sobre las cartas que la accion puede usar (p.ej. "un Oro").
    filtro: Any = None
    #: Si la carta usada se conserva como referencia para el filtro del efecto.
    deja_referencia: bool = False
    #: UID(s) elegidos por el jugador cuando la acción del coste permite varias
    #: cartas. Si se omite y la elección es ambigua, pagar_accion la rechaza.
    seleccion: tuple[int, ...] | list[int] | int | None = None
    #: Asignación de créditos virtuales (ID local del lote, cantidad), distinta
    #: de `seleccion`, que contiene exclusivamente UID de cartas.
    seleccion_oro_virtual: tuple[tuple[int, int], ...] | list | None = None
    #: Texto del coste, para el log. No se interpreta: es lo que se registro.
    texto: str = ""
    #: D.AUTOCOSTE: el recurso del coste es la PROPIA fuente de la habilidad
    #: («Puedes Desterrarlo para…», «Puedes Destruirlo», «Puedes Barajarlo»,
    #: «Puedes pagarlo»). Exige ``n == 1``, sin filtro ni zona: la unica
    #: candidata es la fuente, donde este ahora (la zona de la fuente decide
    #: que acciones son legales). Requiere pasar ``fuente=`` al consultar/pagar.
    fuente_propia: bool = False
    #: F3 etapa 8C-3 (#245 Custodios, «Barajar un Arma que controles o de tu
    #: mano»): solo con ``accion == "barajar"``. Además de la Mano, son
    #: candidatas las cartas EN JUEGO que controla el pagador (las cinco zonas
    #: en juego), con el mismo filtro. Mismo normalizador de ``seleccion``.
    o_en_juego: bool = False
    #: #298: «Barajar un Arma que CONTROLES» excluye la Mano. Solo con
    #: ``accion == "barajar"``; implica tomar candidatas únicamente de las
    #: cinco zonas en juego del pagador.
    solo_en_juego: bool = False
    #: D.COSTEDECL (#141 Armadura Celestial): «Destruir el portador». Solo con
    #: ``accion == "destruir"`` y ``n == 1``. El recurso no es la fuente: es el
    #: Aliado que la porta (la Arma debe estar en juego y anexada a él). Exige
    #: pasar ``fuente=`` a la consulta y al pago; la carta arrastrada sale por
    #: la ruta común de ``GameState.mover``.
    portador: bool = False
    #: D.COMPUESTA (#088): «esta Y OTRA carta de tu mano». Exige
    #: ``fuente_propia`` y añade las cartas de ``otra`` al mismo pago. La
    #: fuente no viaja en ``seleccion``: no se elige, es la fuente.
    otra: "OtraCarta | None" = None
    #: F4 batch G (#191/#210 Malleus/Compendium): «Destierra OTRA carta de tu
    #: Cementerio». Excluye de las candidatas la propia carta fuente, que sigue
    #: en la zona del coste (el Cementerio) y NO se consume como recurso. Es
    #: distinto de ``fuente_propia`` (esa sí la consume).
    excluye_fuente: bool = False
    #: #4151/#4152: mostrar N cartas de un mismo tipo o coste de la mano.
    mismo_tipo_o_coste: bool = False
    #: D.COSTEDECL (#220 Grimorio): «Puedes pagar este Oro y Barajar una carta
    #: de tu mano». Además de la acción declarada (solo Barajar), la propia
    #: fuente se paga como Oro: se mueve de la Reserva al Oro Pagado. No se
    #: combina con ``fuente_propia`` (esa consume la fuente con la acción).
    pagar_fuente: bool = False
    #: D.AUTOCOSTE + D.CANT (#056 Marca de la Bestia): «Desterrarlo ... y pagar
    #: el coste de una carta». La ranura indica el objetivo del Paso A cuyo
    #: coste IMPRESO se suma al Oro del coste antes de pagar; el objetivo no se
    #: consume por el coste (el efecto lo Destierra después). Exige
    #: ``fuente_propia`` y una condición ``puede_pagar_coste_de`` para que la
    #: oferta sea legal (la consulta no conoce aún los objetivos).
    pagar_coste_de: str | None = None
    #: Coste COMPUESTO de varias acciones independientes (p. ej. «Botar tres
    #: cartas y Desterrar una»). Cada componente se valida antes de pagar
    #: ninguno. ``seleccion_en`` identifica el indice que recibe la seleccion
    #: dinamica de ``Action.uids``.
    acciones: tuple["Coste", ...] = ()
    seleccion_en: int | None = None

    @property
    def es_numerico(self) -> bool:
        return self.accion is None


#: El resultado de pagar un coste: que se movio y que referencia dejo.
@dataclass
class CostePagado:
    #: uids de las cartas que la accion consume.
    cartas: list[int] = field(default_factory=list)
    #: CardDef de la carta de referencia, si el coste deja referencia.
    referencia: CardDef | None = None
    #: F4 edicion 168 (#2045 Carcancho): Fuerza de referencia capturada al pagar
    #: el coste (impresa si Descartar, efectiva previa a salir si Destruir).
    fuerza_referencia: int | None = None
    #: Cuantos Oros se gastaron.
    oro: int = 0
    #: Texto con el que se registro, para el log y el mensaje de error.
    descripcion: str = ""
    #: Resultado propio de Subir. El pago puede estar completo aunque sus
    #: habilidades de salida queden pendientes, aborten o fallen después.
    resolucion_subir: Any | None = None
    #: Resultado aislado de la operación posicional usada como coste.
    resolucion_poner_en_castillo: Any | None = None
    #: Estado del paquete: pagado, pagado_pendiente, pagado_abortado,
    #: pagado_fallido o pagado_derrota. Un rechazo previo sigue siendo
    #: `CosteNoPagable` y no produce este resultado.
    estado: str = "pagado"


@dataclass(frozen=True)
class _PlanPagoOro:
    """Paquete de Oro virtual y recursos físicos concretos de un pago."""

    plan_virtual: Any = field(repr=False, compare=False)
    oros_fisicos: tuple[CardInst, ...] = field(repr=False, compare=False)

    @property
    def asignaciones(self):
        return self.plan_virtual.asignaciones

    @property
    def disponible(self):
        return self.plan_virtual.disponible

    @property
    def requiere_eleccion(self):
        return self.plan_virtual.requiere_eleccion

    @property
    def motivo(self):
        return self.plan_virtual.motivo

    @property
    def oro_fisico_uids(self) -> tuple[int, ...]:
        return tuple(c.uid for c in self.oros_fisicos)

    @property
    def oro_fisico_copias(self) -> tuple[int | None, ...]:
        return tuple(c.identidad_copia for c in self.oros_fisicos)


@dataclass(frozen=True)
class _PlanPagoSubir:
    """Preparación de Subir previa al compromiso de una activación.

    Conserva las mismas instancias y ubicaciones que se validaron, además del
    Oro físico que consumirá el paquete, para que el pago posterior no vuelva
    a elegir cartas ni a ejecutar filtros después de marcar el uso de una
    habilidad. En la etapa previa a una elección de créditos puede señalar que
    el paquete de cartas está validado pero falta fijar la asignación virtual;
    ese plan parcial nunca es pagable y se reconstruye al confirmar la opción.
    """

    estado: Any = field(repr=False, compare=False)
    jugador: int
    coste: Coste = field(repr=False, compare=False)
    firma: tuple[Any, ...]
    cartas: tuple[CardInst, ...] = field(repr=False, compare=False)
    ubicaciones: tuple[tuple[CardInst, Zone, int, int | None], ...] = field(
        repr=False, compare=False,
    )
    filtro_oro: str
    coste_impreso: int | None
    razas_carta: tuple[str, ...]
    oro_virtual: int
    oro_virtual_asignaciones: tuple[tuple[int, int], ...]
    oro_fisico_uids: tuple[int, ...]
    oro_fisico_copias: tuple[int | None, ...]
    accion_oro: str = "jugar_carta"
    requiere_eleccion_oro: bool = False


@dataclass(frozen=True)
class _PlanPagoPonerEnCastillo:
    """Selección concreta y paquete de Oro para pagar un Poner posicional.

    El plan conserva las mismas instancias y ubicaciones que se validaron.
    La ruta común de `Game` conserva además identidades de copia y dependencias
    de Armas durante las elecciones de orden.
    """

    estado: Any = field(repr=False, compare=False)
    jugador: int
    coste: Coste = field(repr=False, compare=False)
    firma: tuple[Any, ...]
    cartas: tuple[CardInst, ...] = field(repr=False, compare=False)
    cartas_copias: tuple[int, ...] | None
    ubicaciones: tuple[tuple[CardInst, Zone, int, int | None], ...] = field(
        repr=False, compare=False,
    )
    zonas: tuple[Zone, ...]
    alcance: str
    posicion: str
    oro_virtual: int
    oro_virtual_asignaciones: tuple[tuple[int, int], ...]
    oro_fisico_uids: tuple[int, ...]
    oro_fisico_copias: tuple[int | None, ...]
    accion_oro: str = "jugar_carta"
    requiere_eleccion_oro: bool = False
    requiere_seleccion_cartas: bool = False


@dataclass(frozen=True)
class _ContextoCopiaPoner:
    """Referencia exacta a un recurso ya aceptado antes de una elección."""

    carta: CardInst = field(repr=False, compare=False)
    identidad: int
    zona: Zone
    tenedor: int
    controlador: int | None


def capturar_identidades_plan_poner_en_castillo(
    game: Game, jugador: int, fuente: CardInst,
    plan: _PlanPagoPonerEnCastillo,
) -> tuple[_PlanPagoPonerEnCastillo, tuple[_ContextoCopiaPoner, ...]]:
    """Fija tokens perezosos después de validar el paquete completo.

    La preparación previa es pura. Esta operación se llama solo después de
    aceptar la solicitud, justo antes de suspenderla o pagarla. Primero
    revalida todas las referencias concretas sin materializar ninguna copia;
    luego inicializa los tokens y devuelve un plan nuevo ligado a ellos.
    """
    st = game.state
    if plan.estado is not st or plan.jugador != jugador:
        raise CosteNoPagable(
            "no se puede capturar identidad para un plan ajeno al pago"
        )

    referencias: dict[int, CardInst] = {}

    def comprobar_presencia(carta: CardInst, *, esperada=None) -> tuple[int, Zone]:
        ubicaciones = [
            (p.indice, zona, candidata)
            for p in st.jugadores for zona in Zone
            for candidata in p.zona(zona) if candidata.uid == carta.uid
        ]
        if (len(ubicaciones) != 1 or ubicaciones[0][2] is not carta
                or carta.zona is not ubicaciones[0][1]):
            raise CosteNoPagable(
                f"la carta {carta.uid} no está presente en una zona coherente"
            )
        tenedor, zona, _ = ubicaciones[0]
        if esperada is not None and (tenedor, zona, carta.controller) != esperada:
            raise CosteNoPagable(
                f"la carta {carta.uid} cambió antes de fijar el plan"
            )
        anterior = referencias.get(carta.uid)
        if anterior is not None and anterior is not carta:
            raise CosteNoPagable(
                f"la UID {carta.uid} identifica instancias distintas en el plan"
            )
        referencias[carta.uid] = carta
        return tenedor, zona

    # La fuente ya superó la validación de activación. Esta comprobación pura
    # impide materializarla si su referencia física dejó de ser coherente.
    comprobar_presencia(fuente)

    if len(plan.ubicaciones) != len(plan.cartas):
        raise CosteNoPagable(
            "las ubicaciones de las cartas del plan no coinciden"
        )
    for carta, zona, tenedor, controlador in plan.ubicaciones:
        comprobar_presencia(
            carta, esperada=(tenedor, zona, controlador),
        )
        if not puede_interactuar(carta):
            raise CosteNoPagable(
                f"la carta {carta.uid} dejó de ser interactuable"
            )

    oros = _seleccionar_oro_fisico_para_pago(
        game, jugador, len(plan.oro_fisico_uids),
        uids_esperadas=plan.oro_fisico_uids,
    )
    for oro in oros:
        comprobar_presencia(
            oro, esperada=(jugador, Zone.RESERVA_ORO, jugador),
        )

    # Ya se completaron las validaciones que pueden rechazar el paquete. Ahora
    # sí se materializan tokens, incluidos los de cartas que tienen identidad
    # perezosa. No se altera la regla de renovación en cambios de zona.
    for carta in referencias.values():
        st.identidad_copia(carta)

    cartas_copias = tuple(st.identidad_copia(carta) for carta in plan.cartas)
    oro_copias = tuple(st.identidad_copia(oro) for oro in oros)
    contexto = tuple(
        _ContextoCopiaPoner(
            carta=carta, identidad=st.identidad_copia(carta),
            zona=carta.zona,
            tenedor=st._tenedor_de(carta)[0].indice,
            controlador=carta.controller,
        )
        for carta in referencias.values()
    )
    return replace(
        plan, cartas_copias=cartas_copias,
        oro_fisico_copias=oro_copias,
    ), contexto


def validar_contexto_copias_poner(
    game: Game, contexto: tuple[_ContextoCopiaPoner, ...],
) -> None:
    """Rechaza una continuación si cambió una referencia capturada."""
    if not isinstance(contexto, tuple):
        raise CosteNoPagable("el contexto de copias de Poner está mal formado")
    vistos: set[int] = set()
    for captura in contexto:
        if not isinstance(captura, _ContextoCopiaPoner):
            raise CosteNoPagable("el contexto de copias de Poner está mal formado")
        carta = captura.carta
        if (type(captura.identidad) is not int or captura.identidad < 1
                or type(captura.tenedor) is not int
                or carta.uid in vistos):
            raise CosteNoPagable("el contexto de copias de Poner está mal formado")
        vistos.add(carta.uid)
        ubicacion = game.state._tenedor_de(carta)
        if (ubicacion is None or ubicacion[0].indice != captura.tenedor
                or ubicacion[1] is not captura.zona
                or carta.zona is not captura.zona
                or carta.controller != captura.controlador
                or carta.identidad_copia != captura.identidad):
            raise CosteNoPagable(
                f"la carta {carta.uid} cambió de copia durante la elección"
            )


def _validar_cantidad(coste: Coste) -> None:
    if type(coste.n) is not int:
        raise TypeError(f"la cantidad del coste debe ser un entero, no {coste.n!r}")
    if coste.n < 0:
        raise ValueError(f"la cantidad del coste no puede ser negativa: {coste.n}")


#: UID del Oro que paga por sí mismo otra parte del coste en curso.
_ORO_RESERVADO: ContextVar[int | None] = ContextVar(
    "oro_reservado_por_su_coste", default=None)


@contextmanager
def reservar_oro_fuente(coste: Coste, fuente: CardInst | None):
    """«Puedes pagarlo…» más un Oro adicional exige dos Oros distintos.

    Mientras dura, la propia fuente no cuenta para el importe numérico si una
    parte del coste compuesto ya consiste en pagarla.
    """
    se_paga = fuente is not None and any(
        sub.accion == "pagar" and sub.fuente_propia for sub in coste.acciones)
    token = _ORO_RESERVADO.set(
        fuente.uid if se_paga else _ORO_RESERVADO.get())
    try:
        yield
    finally:
        _ORO_RESERVADO.reset(token)


def _oros_fisicos_elegibles(game: Game, jugador: int) -> tuple[CardInst, ...]:
    """Devuelve la Reserva física realmente utilizable por el pagador, sin mutar."""
    if type(jugador) is not int or not 0 <= jugador < len(game.state.jugadores):
        raise CosteNoPagable(f"jugador inválido para pagar Oro: {jugador!r}")
    st = game.state
    pagador = st.jugadores[jugador]

    def es_oro_fisico_elegible(carta: CardInst) -> bool:
        # La zona y la colección física deben concordar, y el Oro debe seguir
        # bajo el control del pagador. Detectar UID repetidas evita contar una
        # copia física inconsistente como dos recursos.
        ubicaciones = [
            (j.indice, zona, candidata)
            for j in st.jugadores for zona in Zone
            for candidata in j.zona(zona)
            if candidata.uid == carta.uid
        ]
        if (len(ubicaciones) != 1 or ubicaciones[0][2] is not carta
                or ubicaciones[0][0] != jugador
                or ubicaciones[0][1] is not Zone.RESERVA_ORO
                or carta.zona is not Zone.RESERVA_ORO
                or carta.controller != jugador
                or carta.uid == _ORO_RESERVADO.get()
                or not puede_interactuar(carta)):
            return False
        if carta.def_id == -1:
            # Oro artificial neutro de GameState.oro_de_prueba(), reservado
            # para pruebas deterministas de saldo.
            return True
        try:
            return game.state.tipo_efectivo(carta) is CardType.ORO
        except (KeyError, ValueError):
            return False

    return tuple(
        carta for carta in pagador.reserva_oro
        if es_oro_fisico_elegible(carta)
    )


def unidades_oro_fisicas(
    game: Game, jugador: int, *,
    filtro_oro: str = "", coste_impreso: int | None = None,
    accion_oro: str = "jugar_carta",
) -> int:
    """Unidades de Oro que aporta la Reserva elegible de ``jugador``. PURA.

    F4 D.COSTE (#025/#065 Trono del Cielo): un Oro puede contar como dos al
    pagar. El conteo de cartas (``len(reserva_oro)``) ya no basta para decidir
    si un coste es pagable; la unidad la declara cada carta en
    ``continuas.unidades_oro`` y sin declaración vale 1.
    """
    from . import continuas as C

    return sum(
        C.unidades_oro(
            game, carta, filtro_oro=filtro_oro,
            coste_impreso=coste_impreso, accion_oro=accion_oro,
        )
        for carta in _oros_fisicos_elegibles(game, jugador)
    )


def _seleccionar_oro_fisico_para_pago(
    game: Game, jugador: int, cantidad: int, *,
    uids_esperadas: tuple[int, ...] | list[int] | None = None,
    copias_esperadas: tuple[int | None, ...] | list[int | None] | None = None,
) -> tuple[CardInst, ...]:
    """Prepara Oro físico interactuable en Reserva sin mutar el estado.

    En un pago nuevo se toman, en orden físico, los primeros Oros elegibles.
    Una continuación puede pasar UID y tokens de copia para exigir exactamente
    los recursos que preparó antes de esperar; si alguno dejó de ser legal no
    se sustituye por otro Oro disponible.
    """
    if type(cantidad) is not int or cantidad < 0:
        raise CosteNoPagable(
            f"la cantidad de Oro físico debe ser un entero no negativo: {cantidad!r}"
        )
    if type(jugador) is not int or not 0 <= jugador < len(game.state.jugadores):
        raise CosteNoPagable(f"jugador inválido para pagar Oro: {jugador!r}")
    if uids_esperadas is not None:
        if (not isinstance(uids_esperadas, (tuple, list))
                or any(type(uid) is not int for uid in uids_esperadas)
                or len(uids_esperadas) != cantidad
                or len(set(uids_esperadas)) != len(uids_esperadas)):
            raise CosteNoPagable(
                "las UID de Oro físico deben ser enteras estrictas, distintas "
                "y coincidir con el importe físico"
            )
    if copias_esperadas is not None and (
            not isinstance(copias_esperadas, (tuple, list))
            or len(copias_esperadas) != cantidad):
        raise CosteNoPagable("el plan de identidades de Oro físico no coincide")
    if cantidad == 0:
        if uids_esperadas not in (None, (), []):
            raise CosteNoPagable("el plan de Oro 0 contiene UID físicas")
        if copias_esperadas not in (None, (), []):
            raise CosteNoPagable("el plan de Oro 0 contiene identidades")
        return ()

    elegibles = _oros_fisicos_elegibles(game, jugador)
    if uids_esperadas is None:
        elegidas = tuple(elegibles[:cantidad])
    else:
        por_uid = {carta.uid: carta for carta in elegibles}
        elegidas = tuple(por_uid.get(uid) for uid in uids_esperadas)
        if any(carta is None for carta in elegidas):
            raise CosteNoPagable(
                "un Oro físico preparado dejó de estar presente, controlado "
                "o ser interactuable"
            )
        elegidas = tuple(elegidas)  # acota el tipo tras validar None

    if len(elegidas) != cantidad:
        raise CosteNoPagable(
            f"el coste requiere {cantidad} Oro físico y P{jugador} tiene "
            f"{len(elegibles)} interactuable(s) en la Reserva"
        )
    if copias_esperadas is not None and tuple(
            carta.identidad_copia for carta in elegidas) != tuple(
                copias_esperadas):
        raise CosteNoPagable(
            "cambió la copia del Oro físico preparado para el pago"
        )
    return elegidas


def _seleccionar_oro_fisico_por_unidades(
    game: Game, jugador: int, unidades: int, *,
    uids_esperadas: tuple[int, ...] | list[int] | None = None,
    copias_esperadas: tuple[int | None, ...] | list[int | None] | None = None,
    filtro_oro: str = "", coste_impreso: int | None = None,
    accion_oro: str = "jugar_carta",
) -> tuple[CardInst, ...]:
    """Prepara el Oro físico suficiente para cubrir ``unidades``. PURA.

    Diferencia con ``_seleccionar_oro_fisico_para_pago``: allí ``cantidad``
    cuenta cartas y aquí cuenta UNIDADES de Oro (#025/#065: un Oro puede valer
    dos). En un pago nuevo se toman las cartas en orden físico hasta cubrir las
    unidades; con ``uids_esperadas`` se conserva exactamente lo ya preparado y
    solo se comprueba que su valor siga alcanzando. Nunca se sustituye una UID
    por otra durante una continuación.
    """
    from . import continuas as C

    if type(unidades) is not int or unidades < 0:
        raise CosteNoPagable(
            f"las unidades de Oro deben ser un entero no negativo: {unidades!r}"
        )
    if unidades == 0:
        if uids_esperadas not in (None, (), []):
            raise CosteNoPagable("el plan de Oro 0 contiene UID físicas")
        if copias_esperadas not in (None, (), []):
            raise CosteNoPagable("el plan de Oro 0 contiene identidades")
        return ()
    if uids_esperadas is not None:
        elegidas = _seleccionar_oro_fisico_para_pago(
            game, jugador, len(uids_esperadas),
            uids_esperadas=uids_esperadas,
            copias_esperadas=copias_esperadas,
        )
        total = sum(
            C.unidades_oro(
                game, carta, filtro_oro=filtro_oro,
                coste_impreso=coste_impreso, accion_oro=accion_oro,
            )
            for carta in elegidas
        )
        if total < unidades:
            raise CosteNoPagable(
                f"el pago requiere {unidades} unidad(es) de Oro y el Oro "
                f"preparado solo aporta {total}"
            )
        return elegidas

    elegibles = _oros_fisicos_elegibles(game, jugador)
    # Preferir UNA sola carta que cubra el importe evita desperdiciar la
    # unidad extra de un Oro que vale dos (#025/#065): con [Oro normal,
    # Trono] y coste 2 se usa Trono solo, no los dos. Sin Oros dobles el
    # resultado es el historico (la primera carta cubre coste 1 y, para
    # costes mayores, se acumulan las primeras).
    for carta in elegibles:
        if C.unidades_oro(
                game, carta, filtro_oro=filtro_oro,
                coste_impreso=coste_impreso, accion_oro=accion_oro,
        ) >= unidades:
            return (carta,)

    elegidas: list[CardInst] = []
    total = 0
    for carta in elegibles:
        elegidas.append(carta)
        total += C.unidades_oro(
            game, carta, filtro_oro=filtro_oro,
            coste_impreso=coste_impreso, accion_oro=accion_oro,
        )
        if total >= unidades:
            break
    if total < unidades:
        raise CosteNoPagable(
            f"el coste requiere {unidades} unidad(es) de Oro y P{jugador} "
            f"tiene {total} interactuable(s) en la Reserva"
        )
    return tuple(elegidas)


def _preparar_plan_oro(
    game: Game, jugador: int, coste: Coste, *, filtro_oro: str = "",
    coste_impreso: int | None = None, razas_carta=None,
    permitir_eleccion: bool = False,
    seleccion_oro_virtual=None,
    oro_fisico_uids: tuple[int, ...] | None = None,
    oro_fisico_copias: tuple[int | None, ...] | None = None,
    accion_oro: str = "jugar_carta",
    carta_jugada: CardInst | None = None,
):
    """Valida el componente Oro completo antes de cobrar o preparar cartas."""
    from .oro_virtual import normalizar_asignacion_oro_virtual

    if type(coste.oro) is not int or coste.oro < 0:
        raise CosteNoPagable("el importe de Oro debe ser un entero no negativo")

    pagador = game.state.jugadores[jugador]
    seleccion = coste.seleccion_oro_virtual
    if seleccion_oro_virtual is not None:
        if seleccion is not None:
            try:
                campo = normalizar_asignacion_oro_virtual(seleccion)
                argumento = normalizar_asignacion_oro_virtual(
                    seleccion_oro_virtual,
                )
            except (TypeError, ValueError) as exc:
                raise CosteNoPagable(str(exc)) from exc
            if campo != argumento:
                raise CosteNoPagable(
                    "Coste.seleccion_oro_virtual y la selección del pago difieren"
                )
        seleccion = seleccion_oro_virtual
    plan = pagador.planificar_consumo_oro_virtual(
        coste.oro, filtro_oro, coste_impreso=coste_impreso,
        razas_carta=razas_carta,
        seleccion=seleccion, accion=accion_oro,
        carta_jugada=game._clave_oro_jugada(carta_jugada),
    )
    if plan.motivo and not (
            permitir_eleccion and plan.requiere_eleccion
            and coste.seleccion_oro_virtual is None):
        raise CosteNoPagable(plan.motivo)
    oro_virtual = (
        min(plan.disponible, coste.oro)
        if plan.requiere_eleccion
        else sum(cantidad for _identificador, cantidad in plan.asignaciones)
    )
    oros_fisicos = _seleccionar_oro_fisico_por_unidades(
        game, jugador, coste.oro - oro_virtual,
        uids_esperadas=oro_fisico_uids,
        copias_esperadas=oro_fisico_copias,
        filtro_oro=filtro_oro, coste_impreso=coste_impreso,
        accion_oro=accion_oro,
    )
    return _PlanPagoOro(plan, oros_fisicos)


def coste_activacion_declarado(
    declaracion: Any, *, seleccion: tuple[int, ...] | None = None,
    seleccion_oro_virtual: tuple[tuple[int, int], ...] | None = None,
) -> Coste:
    """Convierte un coste de activación declarado a la API común `Coste`.

    Se preserva la forma histórica ``{"tipo":"oro", "n": N}``. Subir y
    poner_en_castillo son acciones de coste explícitas. Poner exige posición;
    usa por defecto las cinco zonas en juego y alcance propio. `zona`, `alcance`
    y `filtro` pueden acotar esa selección; no se abren orígenes fuera del juego.
    Para Subir, Cementerio conserva su contrato separado. Las UID elegidas
    viajan en `Action.uids`/`Coste.seleccion`, nunca en datos estáticos.
    """
    if not isinstance(declaracion, dict):
        raise CosteNoPagable("declaración de coste no válida")
    tipo = declaracion.get("tipo")
    if tipo == "compuesto":
        permitidas = {"tipo", "acciones", "seleccion_en", "texto"}
        desconocidas = set(declaracion) - permitidas
        if desconocidas:
            raise CosteNoPagable(
                "claves desconocidas en coste compuesto: "
                f"{sorted(desconocidas)}")
        acciones_raw = declaracion.get("acciones")
        if (not isinstance(acciones_raw, (list, tuple))
                or len(acciones_raw) < 2):
            raise CosteNoPagable(
                "un coste compuesto requiere al menos dos acciones")
        indice_sel = declaracion.get("seleccion_en")
        if indice_sel is not None and (
                type(indice_sel) is not int
                or not 0 <= indice_sel < len(acciones_raw)):
            raise CosteNoPagable(
                "seleccion_en del coste compuesto debe ser un indice valido")
        if seleccion is not None and indice_sel is None:
            raise CosteNoPagable(
                "la seleccion del coste compuesto exige declarar seleccion_en")
        componentes = []
        for indice, sub in enumerate(acciones_raw):
            componentes.append(coste_activacion_declarado(
                sub,
                seleccion=(seleccion if indice == indice_sel else None),
                seleccion_oro_virtual=(
                    seleccion_oro_virtual
                    if indice == indice_sel else None),
            ))
        return Coste(
            acciones=tuple(componentes), seleccion_en=indice_sel,
            seleccion=seleccion,
            texto=str(declaracion.get("texto", "coste compuesto")),
        )
    if tipo == "oro":
        desconocidas = set(declaracion) - {"tipo", "n"}
        if desconocidas:
            raise CosteNoPagable(
                f"claves desconocidas en coste de Oro: {sorted(desconocidas)}"
            )
        n = declaracion.get("n", 1)
        if type(n) is not int or n < 0:
            raise CosteNoPagable("cantidad no válida en coste de Oro")
        if seleccion:
            raise CosteNoPagable("la habilidad no admite selección de cartas")
        return Coste(oro=n, n=0,
                     seleccion_oro_virtual=seleccion_oro_virtual)

    if tipo != "accion":
        raise CosteNoPagable(f"coste no implementado: {tipo!r}")
    accion = declaracion.get("accion")
    if accion == "desterrar_castillo":
        return _coste_desterrar_castillo_declarado(
            declaracion, seleccion=seleccion,
            seleccion_oro_virtual=seleccion_oro_virtual,
        )
    if accion in ACCIONES_COSTE_DECLARABLES:
        return _coste_accion_declarado(
            declaracion, seleccion=seleccion,
            seleccion_oro_virtual=seleccion_oro_virtual,
        )
    if accion not in ("subir", "poner_en_castillo"):
        raise CosteNoPagable(f"acción de coste no implementada: {accion!r}")
    permitidas = {
        "tipo", "accion", "n", "zona", "filtro", "oro",
        "autoriza_cementerio", "fuente",
    }
    if accion == "poner_en_castillo":
        permitidas = {"tipo", "accion", "n", "zona", "filtro", "oro",
                      "posicion", "alcance", "fuente", "otra"}
    desconocidas = set(declaracion) - permitidas
    if desconocidas:
        raise CosteNoPagable(
            f"claves desconocidas en coste de acción: {sorted(desconocidas)}"
        )
    n = declaracion.get("n", 1)
    oro = declaracion.get("oro", 0)
    if type(n) is not int or n < 0:
        raise CosteNoPagable(f"cantidad no válida en coste de {accion}")
    if type(oro) is not int or oro < 0:
        raise CosteNoPagable(f"cantidad de Oro no válida en coste de {accion}")

    if accion == "poner_en_castillo":
        posicion = declaracion.get("posicion")
        if type(posicion) is not str or posicion not in ("tope", "fondo"):
            raise CosteNoPagable(
                "poner_en_castillo como coste requiere posicion exacta 'tope' o 'fondo'"
            )
        zona = declaracion.get("zona")
        if zona is not None:
            if isinstance(zona, (list, tuple, set, frozenset)) and not zona:
                raise CosteNoPagable(
                    "el origen explícito de poner_en_castillo no puede estar vacío"
                )
            try:
                from .efectos import _normalizar_origenes_subir

                zonas = _normalizar_origenes_subir(zona, permitir_mano=True)
            except (TypeError, ValueError) as exc:
                raise CosteNoPagable(
                    f"origen no válido para coste de poner_en_castillo: {exc}"
                ) from exc
            if not zonas or any(
                    z not in ZONAS_COSTE_PONER_EN_CASTILLO for z in zonas):
                raise CosteNoPagable(
                    "poner_en_castillo como coste solo admite las zonas en juego y la Mano"
                )
            zona = tuple(zonas)
        alcance = declaracion.get("alcance", "propio")
        try:
            from .efectos import _normalizar_alcance_subir

            alcance = _normalizar_alcance_subir(alcance)
        except (TypeError, ValueError) as exc:
            raise CosteNoPagable(
                f"alcance no válido para coste de poner_en_castillo: {exc}"
            ) from exc
        fuente_pc = declaracion.get("fuente", False)
        if type(fuente_pc) is not bool:
            raise CosteNoPagable("fuente debe ser un booleano estricto")
        otra_pc = _otra_declarada(
            declaracion.get("otra"), accion=accion, fuente=fuente_pc,
            deja_ref=False,
        )
        coste_pc = Coste(
            oro=oro, accion=accion,
            n=1 if fuente_pc and "n" not in declaracion else n,
            zona=zona, posicion=posicion,
            alcance=alcance, filtro=declaracion.get("filtro"),
            seleccion=seleccion,
            seleccion_oro_virtual=seleccion_oro_virtual,
            fuente_propia=fuente_pc, otra=otra_pc,
        )
        if fuente_pc:
            _validar_forma_fuente_propia(coste_pc)
        return coste_pc

    zona = declaracion.get("zona")
    autoriza_cementerio = declaracion.get("autoriza_cementerio", False)
    if type(autoriza_cementerio) is not bool:
        raise CosteNoPagable(
            "autoriza_cementerio debe ser un booleano estricto"
        )
    if zona is not None:
        if isinstance(zona, Zone):
            zona_normalizada = zona
        elif isinstance(zona, str):
            import unicodedata

            def clave_zona(texto: str) -> str:
                plano = "".join(
                    c for c in unicodedata.normalize("NFKD", texto.strip().lower())
                    if not unicodedata.combining(c)
                )
                return " ".join(plano.replace("_", " ").split())

            clave = clave_zona(zona)
            zona_normalizada = next(
                (z for z in (*ZONAS_COSTE_SUBIR, Zone.CEMENTERIO)
                 if clave_zona(z.value) == clave),
                None,
            )
            if zona_normalizada is None:
                raise CosteNoPagable(
                    f"zona no admitida para coste de Subir: {zona!r}"
                )
        else:
            raise CosteNoPagable("la zona del coste de Subir debe ser texto")
        zona = zona_normalizada

    if zona is Zone.CEMENTERIO and not autoriza_cementerio:
        raise CosteNoPagable(
            "el Cementerio como origen de Subir requiere autorización textual explícita"
        )
    if autoriza_cementerio and zona is not Zone.CEMENTERIO:
        raise CosteNoPagable(
            "autoriza_cementerio solo se admite con origen Cementerio explícito"
        )

    fuente_propia = declaracion.get("fuente", False)
    if type(fuente_propia) is not bool:
        raise CosteNoPagable("fuente del coste de Subir debe ser booleano estricto")
    if fuente_propia:
        if zona is not None or declaracion.get("filtro") is not None:
            raise CosteNoPagable(
                "un coste de Subir sobre la propia fuente no admite zona ni filtro"
            )
        return Coste(
            oro=oro, accion="subir", n=1, fuente_propia=True,
            seleccion=seleccion,
            seleccion_oro_virtual=seleccion_oro_virtual,
        )

    return Coste(
        oro=oro, accion="subir", n=n, zona=zona,
        autoriza_cementerio=autoriza_cementerio,
        filtro=declaracion.get("filtro"), seleccion=seleccion,
        seleccion_oro_virtual=seleccion_oro_virtual,
    )



def _normalizar_zona_coste(zona: Any) -> Zone | tuple[Zone, ...]:
    """Zona declarada en datos (texto, ``Zone`` o secuencia) normalizada."""
    if isinstance(zona, (list, tuple)):
        salida: list[Zone] = []
        for item in zona:
            if isinstance(item, str) and item.strip().lower() in ("en_juego", "en juego"):
                for z_ej in ZONAS_COSTE_SUBIR:
                    if z_ej not in salida:
                        salida.append(z_ej)
            else:
                z_item = _normalizar_zona_coste(item)
                if isinstance(z_item, tuple):
                    for z_ej in z_item:
                        if z_ej not in salida:
                            salida.append(z_ej)
                elif z_item not in salida:
                    salida.append(z_item)
        return tuple(salida)
    if isinstance(zona, Zone):
        return zona
    if not isinstance(zona, str):
        raise CosteNoPagable("la zona del coste debe ser texto")
    import unicodedata

    def clave_zona(texto: str) -> str:
        plano = "".join(
            c for c in unicodedata.normalize("NFKD", texto.strip().lower())
            if not unicodedata.combining(c)
        )
        return " ".join(plano.replace("_", " ").split())

    clave = clave_zona(zona)
    for z in Zone:
        if clave_zona(z.value) == clave or clave_zona(z.name) == clave:
            return z
    raise CosteNoPagable(f"zona no admitida para un coste: {zona!r}")


def _otra_declarada(valor: Any, *, accion: str, fuente: bool,
                    deja_ref: bool) -> "OtraCarta | None":
    """Valida la clave ``otra`` de un coste compuesto (D.COMPUESTA, #088).

    Forma: ``{"n": 1, "zona": "mano", "filtro": "<nombre>"}``. Solo existe
    junto a ``fuente: true`` (es la parte «esta Y otra»), exige al menos una
    carta más y la zona debe ser legal para la MISMA acción del coste. No deja
    referencia: el filtro del efecto no puede depender de dos cartas a la vez.
    """
    if valor is None:
        return None
    if not isinstance(valor, dict):
        raise CosteNoPagable("`otra` de un coste compuesto debe ser un objeto")
    if not fuente:
        raise CosteNoPagable(
            "`otra` solo acompaña a un coste sobre la propia fuente («esta y otra»)"
        )
    if deja_ref:
        raise CosteNoPagable(
            "un coste compuesto no deja referencia: consume dos cartas"
        )
    desconocidas = set(valor) - {"n", "zona", "filtro"}
    if desconocidas:
        raise CosteNoPagable(
            f"claves desconocidas en `otra`: {sorted(desconocidas)}")
    n = valor.get("n", 1)
    if type(n) is not int or n < 1:
        raise CosteNoPagable("`n` de `otra` debe ser un entero >= 1")
    zona = valor.get("zona", Zone.MANO)
    if not isinstance(zona, Zone):
        zona = _normalizar_zona_coste(zona)
    filtro = valor.get("filtro")
    if filtro is not None and not isinstance(filtro, str):
        raise CosteNoPagable("el filtro de `otra` es el nombre de un filtro")
    otra = OtraCarta(n=n, zona=zona, filtro=filtro)
    if accion == "pagar":
        raise CosteNoPagable("«pagar» no admite un coste compuesto")
    if accion == "barajar" and zona is not Zone.MANO:
        raise CosteNoPagable(
            "la parte «otra» de Barajar solo puede salir de la Mano")
    if accion == "desterrar" and zona is Zone.DESTIERRO:
        raise CosteNoPagable(
            "no se puede Desterrar la parte «otra» desde el Destierro")
    derivado = Coste(accion=accion, n=n, zona=zona, filtro=filtro)
    if _zonas_para(derivado) != (zona,):
        raise CosteNoPagable(
            f"zona {zona.value!r} no permitida para la parte «otra» del coste "
            f"{accion!r}"
        )
    if filtro is not None:
        _filtro_coste(derivado)      # falla si el nombre no está registrado
    return otra


def _coste_accion_declarado(
    declaracion: dict, *, seleccion=None, seleccion_oro_virtual=None,
) -> Coste:
    """Coste declarado Descartar/Barajar/Desterrar/Botar/Destruir/«pagar».

    Claves: ``tipo``, ``accion``, ``n`` (1), ``oro`` (0), ``zona``, ``filtro``
    (nombre de filtro registrado), ``fuente`` (bool: consume la propia
    fuente, D.AUTOCOSTE), ``deja_referencia`` (bool) y ``texto``. Las UID de
    las cartas elegidas viajan en ``Action.uids``/``Coste.seleccion``, nunca
    en datos estáticos. La validez de zona/filtro para cada acción es la de la
    API común (`_zonas_para`).
    """
    accion = declaracion["accion"]
    if accion == "convertir_oro_sin_habilidad" and (
            declaracion.get("fuente") is not True
            or set(declaracion) - {"tipo","accion","fuente","texto","n","oro"}):
        raise CosteNoPagable("Convertir como coste exige la propia fuente Oro")
    permitidas = {"tipo", "accion", "n", "oro", "zona", "filtro", "fuente",
                  "deja_referencia", "texto", "o_en_juego", "solo_en_juego",
                  "portador", "otra", "excluye_fuente", "pagar_fuente",
                  "pagar_coste_de", "mismo_tipo_o_coste"}
    desconocidas = set(declaracion) - permitidas
    if desconocidas:
        raise CosteNoPagable(
            f"claves desconocidas en coste de acción: {sorted(desconocidas)}"
        )
    n = declaracion.get("n", 1)
    oro = declaracion.get("oro", 0)
    if type(n) is not int or n < 0:
        raise CosteNoPagable(f"cantidad no válida en coste de {accion}")
    if type(oro) is not int or oro < 0:
        raise CosteNoPagable(f"cantidad de Oro no válida en coste de {accion}")
    fuente = declaracion.get("fuente", False)
    deja_ref = declaracion.get("deja_referencia", False)
    if type(fuente) is not bool or type(deja_ref) is not bool:
        raise CosteNoPagable("fuente y deja_referencia deben ser booleanos estrictos")
    filtro = declaracion.get("filtro")
    if filtro is not None and not isinstance(filtro, str):
        raise CosteNoPagable("el filtro de un coste declarado es el nombre de un filtro")
    texto = declaracion.get("texto", "")
    if type(texto) is not str:
        raise CosteNoPagable("el texto del coste debe ser texto")
    zona = declaracion.get("zona")
    if zona is not None:
        if (accion in ("mostrar", "destruir")
                and isinstance(zona, (list, tuple, set, frozenset))):
            zonas = tuple(_normalizar_zona_coste(z) for z in zona)
            if accion == "mostrar":
                if not zonas or any(
                        z not in (Zone.MANO, Zone.CEMENTERIO) for z in zonas):
                    raise CosteNoPagable(
                        "Mostrar como coste solo admite Mano y/o Cementerio")
            elif not zonas or any(
                    z not in ZONAS_COSTE_DESTRUIR for z in zonas):
                raise CosteNoPagable(
                    "Destruir como coste solo admite cartas en juego")
            zona = zonas
        else:
            zona = _normalizar_zona_coste(zona)
    # F4 edicion 168 (#2185 Escudo Nacional): «pagar tres Escudo Nacional»
    # es un coste de N Oros fisicos con filtro; sin `fuente` propia.
    if accion == "pagar" and n < 1:
        raise CosteNoPagable("«pagar» exige n >= 1")
    if accion == "pagar" and not fuente and n < 2 and filtro is None:
        raise CosteNoPagable(
            "«pagar» sin fuente exige n >= 2 o un filtro")
    if deja_ref and accion not in ("descartar", "barajar", "destruir", "mostrar"):
        raise CosteNoPagable("solo Descartar/Barajar/Destruir/Mostrar pueden dejar referencia")
    if deja_ref and accion == "mostrar" and n != 1:
        raise CosteNoPagable("Mostrar como coste de referencia exige exactamente una carta")
    o_en_juego = declaracion.get("o_en_juego", False)
    if type(o_en_juego) is not bool:
        raise CosteNoPagable("o_en_juego debe ser un booleano estricto")
    if o_en_juego and (accion not in ("barajar", "desterrar")
                       or fuente or zona is not None):
        raise CosteNoPagable(
            "o_en_juego solo existe en Barajar/Desterrar de tu mano o en "
            "juego (sin fuente propia ni zona)")
    solo_en_juego = declaracion.get("solo_en_juego", False)
    if type(solo_en_juego) is not bool:
        raise CosteNoPagable("solo_en_juego debe ser un booleano estricto")
    if solo_en_juego and (accion not in ("barajar", "desterrar")
                          or fuente or zona is not None):
        raise CosteNoPagable(
            "solo_en_juego solo existe en Barajar o Desterrar cartas que "
            "controles (sin fuente propia ni zona)")
    portador = declaracion.get("portador", False)
    if type(portador) is not bool:
        raise CosteNoPagable("portador debe ser un booleano estricto")
    if portador and (accion != "destruir" or fuente or zona is not None
                     or filtro is not None or deja_ref or o_en_juego
                     or solo_en_juego or n != 1):
        raise CosteNoPagable(
            "portador solo existe en Destruir 1 el portador de la fuente "
            "(sin fuente propia, zona, filtro ni referencia)"
        )
    if accion == "botar" and (filtro is not None or deja_ref):
        raise CosteNoPagable("Botar como coste no admite filtro ni referencia")
    otra = _otra_declarada(declaracion.get("otra"), accion=accion, fuente=fuente,
                           deja_ref=deja_ref)
    excluye_fuente = declaracion.get("excluye_fuente", False)
    if type(excluye_fuente) is not bool:
        raise CosteNoPagable("excluye_fuente debe ser un booleano estricto")
    if excluye_fuente and accion not in ("desterrar", "destruir"):
        raise CosteNoPagable(
            "excluye_fuente solo existe en el coste de Desterrar "
            "(«Desterrar OTRA carta»)")
    if excluye_fuente and fuente:
        raise CosteNoPagable(
            "excluye_fuente no acompaña a `fuente`: esa variante ya consume la "
            "propia carta")
    pagar_fuente = declaracion.get("pagar_fuente", False)
    if type(pagar_fuente) is not bool:
        raise CosteNoPagable("pagar_fuente debe ser un booleano estricto")
    if pagar_fuente:
        if fuente:
            raise CosteNoPagable(
                "pagar_fuente no se combina con `fuente`: la fuente se paga, "
                "no se consume con la acción")
        if accion != "barajar":
            raise CosteNoPagable(
                "pagar_fuente solo se admite al Barajar una carta")
        if otra is not None:
            raise CosteNoPagable(
                "pagar_fuente no se combina con un coste compuesto `otra`")
    pagar_coste_de = declaracion.get("pagar_coste_de")
    if pagar_coste_de is not None:
        if (not isinstance(pagar_coste_de, str)
                or not pagar_coste_de.strip()):
            raise CosteNoPagable(
                "pagar_coste_de debe ser el nombre de una ranura del Paso A")
        if not fuente:
            raise CosteNoPagable(
                "pagar_coste_de solo acompaña a un coste sobre la propia fuente")
        if pagar_coste_de in ("fuente", "portador"):
            raise CosteNoPagable(
                "pagar_coste_de no puede referirse a la propia fuente")
    coste = Coste(
        oro=oro, accion=accion, n=1 if fuente and "n" not in declaracion else n,
        zona=zona, filtro=filtro, deja_referencia=deja_ref,
        seleccion=seleccion, seleccion_oro_virtual=seleccion_oro_virtual,
        texto=texto, fuente_propia=fuente, o_en_juego=o_en_juego,
        solo_en_juego=solo_en_juego, portador=portador, otra=otra,
        excluye_fuente=excluye_fuente, pagar_fuente=pagar_fuente,
        mismo_tipo_o_coste=bool(declaracion.get("mismo_tipo_o_coste", False)),
        pagar_coste_de=(pagar_coste_de.strip()
                        if isinstance(pagar_coste_de, str) else None),
    )
    if fuente:
        _validar_forma_fuente_propia(coste)
    elif _zonas_para(coste) is None:
        raise CosteNoPagable(
            f"zona {zona!r} no permitida para el coste {accion!r}"
        )
    if filtro is not None:
        _filtro_coste(coste)  # falla si el nombre no está registrado
    return coste


def _coste_desterrar_castillo_declarado(
    declaracion: dict, *, seleccion=None, seleccion_oro_virtual=None,
) -> Coste:
    """Coste «Destierra N cartas del fondo de un Castillo» (#010/#055).

    Claves: ``tipo``, ``accion``, ``n`` (3), ``oro``, ``de``
    (``propio``/``rival``/``cualquiera``; por defecto ``cualquiera`` porque el
    texto dice «un Castillo») y ``posicion`` (solo ``fondo``). Las cartas son
    las N del fondo del Castillo; no se elige un subconjunto. Si más de un
    Castillo tiene suficientes cartas, el pago exige ``seleccion`` explícita
    con los UIDs exactos del fondo (invariante de costes).
    """
    permitidas = {"tipo", "accion", "n", "oro", "de", "posicion", "texto"}
    desconocidas = set(declaracion) - permitidas
    if desconocidas:
        raise CosteNoPagable(
            f"claves desconocidas en coste desterrar_castillo: "
            f"{sorted(desconocidas)}")
    n = declaracion.get("n", 3)
    if type(n) is not int or n < 1:
        raise CosteNoPagable(
            "cantidad no válida en coste desterrar_castillo (entero >= 1)")
    oro = declaracion.get("oro", 0)
    if type(oro) is not int or oro < 0:
        raise CosteNoPagable("cantidad de Oro no válida en desterrar_castillo")
    de = declaracion.get("de", "cualquiera")
    if de not in ("propio", "rival", "cualquiera"):
        raise CosteNoPagable(f"`de` no válido en desterrar_castillo: {de!r}")
    posicion = declaracion.get("posicion", "fondo")
    if posicion != "fondo":
        raise CosteNoPagable(
            "desterrar_castillo solo admite posicion='fondo'")
    texto = declaracion.get("texto", "")
    if type(texto) is not str:
        raise CosteNoPagable("el texto del coste debe ser texto")
    return Coste(
        oro=oro, accion="desterrar_castillo", n=n, de=de,
        posicion=posicion, seleccion=seleccion,
        seleccion_oro_virtual=seleccion_oro_virtual, texto=texto,
    )


def _grupos_desterrar_castillo(
    game: Game, jugador: int, coste: Coste,
) -> list[tuple[int, list[CardInst]]]:
    """Castillos válidos y sus N cartas del fondo, sin mutar. PURA."""
    st = game.state
    if coste.de == "propio":
        duenos = [jugador]
    elif coste.de == "rival":
        duenos = [st.rival(jugador)]
    else:
        duenos = [jugador, st.rival(jugador)]
    grupos: list[tuple[int, list[CardInst]]] = []
    for j in duenos:
        restante = game.restante_botar_desterrar_castillo(j)
        if restante is not None and coste.n > restante:
            continue
        cartas = list(st.jugadores[j].castillo)
        if len(cartas) < coste.n:
            continue
        fondo = cartas[-coste.n:]
        if all(puede_interactuar(c) for c in fondo):
            grupos.append((j, fondo))
    return grupos


def _seleccionar_desterrar_castillo(
    game: Game, jugador: int, coste: Coste,
) -> list[CardInst]:
    """Valida y devuelve las N cartas del fondo de UN Castillo. PURA.

    Sin ``seleccion`` exige un único Castillo válido. Con ``seleccion``, los
    UIDs deben ser exactamente las N del fondo de uno de los Castillos válidos
    (no vale un subconjunto ni mezclar Castillos).
    """
    grupos = _grupos_desterrar_castillo(game, jugador, coste)
    if not grupos:
        raise CosteNoPagable(
            f"no hay ningún Castillo con {coste.n} cartas en el fondo")
    sel = _normalizar_seleccion_estricta(coste)
    if sel in (None, ()):
        if len(grupos) > 1:
            raise CosteNoPagable(
                "hay más de un Castillo válido; elige explícitamente las "
                f"{coste.n} cartas del fondo")
        return list(grupos[0][1])
    uids = tuple(sel)
    if len(uids) != coste.n or len(set(uids)) != len(uids):
        raise CosteNoPagable(
            f"el coste exige exactamente {coste.n} cartas distintas")
    for _dueno, fondo in grupos:
        if set(uids) == {c.uid for c in fondo}:
            return list(fondo)
    raise CosteNoPagable(
        "la selección no es el fondo de un Castillo válido")


def _zonas_para(coste: Coste) -> tuple[Zone, ...] | None:
    """Devuelve el alcance legal del coste o None si la zona no es válida."""
    if coste.accion == "barajar" and isinstance(coste.zona, (list, tuple, set, frozenset)):
        permitidas_b = (Zone.MANO, Zone.CEMENTERIO, Zone.DESTIERRO, *ZONAS_COSTE_SUBIR)
        zonas_b = [z for z in coste.zona if isinstance(z, Zone) and z in permitidas_b]
        return tuple(dict.fromkeys(zonas_b)) if zonas_b else None
    por_defecto = ACCIONES_COSTE.get(coste.accion or "")
    if coste.zona is None:
        if por_defecto is None:
            return None
        return por_defecto if isinstance(por_defecto, tuple) else (por_defecto,)
    if coste.accion == "poner_en_castillo":
        if isinstance(coste.zona, (list, tuple, set, frozenset)) and not coste.zona:
            return None
        try:
            from .efectos import _normalizar_origenes_subir

            zonas = _normalizar_origenes_subir(coste.zona, permitir_mano=True)
        except (TypeError, ValueError):
            return None
        return zonas if zonas and all(
            z in ZONAS_COSTE_PONER_EN_CASTILLO for z in zonas) else None
    if coste.accion == "mostrar":
        # Mostrar como coste puede señalar la Mano y/o el Cementerio: ambos
        # son orígenes públicos o revelables y la acción no mueve la carta.
        # Se admiten listas de zonas para textos «de tu mano o Cementerio».
        if isinstance(coste.zona, (list, tuple, set, frozenset)):
            zonas = []
            for valor in coste.zona:
                try:
                    z = valor if isinstance(valor, Zone) else Zone(str(valor))
                except ValueError:
                    return None
                if z not in (Zone.MANO, Zone.CEMENTERIO):
                    return None
                if z not in zonas:
                    zonas.append(z)
            return tuple(zonas) if zonas else None
        try:
            z = coste.zona if isinstance(coste.zona, Zone) else Zone(
                str(coste.zona))
        except ValueError:
            return None
        return (z,) if z in (Zone.MANO, Zone.CEMENTERIO) else None
    if coste.accion == "barajar" and isinstance(coste.zona, (list, tuple, set, frozenset)):
        zonas_b = []
        permitidas_b = (Zone.MANO, Zone.CEMENTERIO, Zone.DESTIERRO, *ZONAS_COSTE_SUBIR)
        for valor in coste.zona:
            try:
                z = valor if isinstance(valor, Zone) else Zone(str(valor))
            except ValueError:
                return None
            if z in permitidas_b and z not in zonas_b:
                zonas_b.append(z)
        return tuple(zonas_b) if zonas_b else None
    if coste.accion == "destruir":
        if isinstance(coste.zona, (list, tuple, set, frozenset)):
            zonas = []
            for valor in coste.zona:
                try:
                    z = valor if isinstance(valor, Zone) else Zone(str(valor))
                except ValueError:
                    return None
                if z not in ZONAS_COSTE_DESTRUIR:
                    return None
                if z not in zonas:
                    zonas.append(z)
            return tuple(zonas) if zonas else None
        zona = coste.zona
        if not isinstance(zona, Zone):
            try:
                zona = Zone(str(zona))
            except ValueError:
                return None
        return (zona,) if zona in ZONAS_COSTE_DESTRUIR else None
    zona = coste.zona
    if not isinstance(zona, Zone):
        try:
            zona = Zone(str(zona))
        except ValueError:
            return None
    if coste.accion == "subir":
        permitidas = (*ZONAS_COSTE_SUBIR, Zone.CEMENTERIO)
        if type(coste.autoriza_cementerio) is not bool:
            return None
        if (zona is Zone.CEMENTERIO) is not coste.autoriza_cementerio:
            return None
        return (zona,) if zona in permitidas else None
    if coste.accion == "descartar":
        # Descartar como coste opera exclusivamente sobre la Mano.
        return (zona,) if zona is Zone.MANO else None
    return (zona,)



# ---------------------------------------------------------------------------
# D.AUTOCOSTE: el recurso del coste es la propia fuente de la habilidad
# ---------------------------------------------------------------------------

ACCIONES_FUENTE_PROPIA = ("descartar", "barajar", "desterrar", "destruir",
                          "pagar", "subir", "poner_en_castillo", "mostrar",
                          "convertir_oro_sin_habilidad")


def _validar_forma_fuente_propia(coste: Coste) -> None:
    """Forma de un coste de autoconsumo; no depende del estado de la partida."""
    if coste.accion not in ACCIONES_FUENTE_PROPIA:
        raise CosteNoPagable(
            f"la acción {coste.accion!r} no admite consumir la propia fuente"
        )
    if coste.n != 1:
        raise CosteNoPagable("un coste sobre la propia fuente consume exactamente 1 carta")
    if coste.filtro is not None or coste.zona is not None:
        raise CosteNoPagable(
            "un coste sobre la propia fuente no admite filtro ni zona: la "
            "candidata es la fuente donde esté"
        )
    if coste.deja_referencia:
        raise CosteNoPagable("un coste sobre la propia fuente no deja referencia")
    if coste.otra is not None:
        # D.COMPUESTA (#088): «esta Y otra carta». La fuente mantiene su forma
        # (una carta, sin filtro ni zona) y `otra` aporta su propia zona/filtro.
        otra = coste.otra
        if not isinstance(otra, OtraCarta):
            raise CosteNoPagable("el coste compuesto necesita una `OtraCarta`")
        if type(otra.n) is not int or otra.n < 1:
            raise CosteNoPagable("`n` de `otra` debe ser un entero >= 1")
        derivado = Coste(accion=coste.accion, n=otra.n, zona=otra.zona,
                         filtro=otra.filtro)
        if _zonas_para(derivado) != (otra.zona,):
            raise CosteNoPagable(
                f"zona {otra.zona.value!r} no permitida para la parte «otra» "
                f"del coste {coste.accion!r}"
            )
        if otra.filtro is not None:
            _filtro_coste(derivado)


def _coste_pago_fuente(coste: Coste) -> Coste:
    """Coste derivado «pagar la propia fuente como Oro» (#220).

    Solo existe con ``pagar_fuente``: la fuente es un Oro de la Reserva que se
    mueve al Oro Pagado, sin consumir la selección de la acción principal.
    """
    return replace(
        coste, accion="pagar", n=1, zona=None, filtro=None,
        deja_referencia=False, fuente_propia=True, otra=None,
        o_en_juego=False, solo_en_juego=False, portador=False,
        pagar_fuente=False, pagar_coste_de=None, excluye_fuente=False,
        seleccion=None, seleccion_oro_virtual=None,
    )


def _seleccionar_pago_fuente(game: Game, jugador: int, coste: Coste,
                             fuente: CardInst | None) -> CardInst:
    """Valida, sin mutar, que la fuente puede pagarse como Oro (#220). PURA."""
    if not coste.pagar_fuente:
        raise CosteNoPagable("el coste no declara pagar_fuente")
    usadas = _seleccionar_fuente(game, jugador, _coste_pago_fuente(coste),
                                 fuente)
    return usadas[0]


def _seleccionar_fuente(game: Game, jugador: int, coste: Coste,
                        fuente: CardInst | None) -> list[CardInst]:
    """Valida, sin mutar, que la fuente puede pagar su propio coste.

    La zona de la fuente decide qué acciones son legales: Destruir solo desde
    las cinco zonas en juego; Desterrar desde cualquier zona salvo el
    Destierro; Barajar desde cualquier zona salvo el Castillo; Descartar solo
    desde la Mano; «pagar» solo un Oro físico de la Reserva. Una carta siendo
    jugada no es interactuable (AGENTS.md §2.4). Las protecciones
    (Indestructible, Indesterrable, «no puede salir del juego», inmunidades)
    se consultan con los mismos predicados de los verbos, pero un COSTE no es
    un efecto oponente: la inmunidad a efectos no impide pagarlo.
    """
    _validar_forma_fuente_propia(coste)
    if fuente is None:
        raise CosteNoPagable(
            "el coste consume la propia fuente pero no se indicó la fuente"
        )
    st = game.state
    uids = _normalizar_seleccion_estricta(coste)
    if coste.otra is None:
        if uids not in (None, ()) and uids != (fuente.uid,):
            raise CosteNoPagable(
                "la selección de un coste sobre la propia fuente solo puede ser la fuente"
            )
    elif uids is not None and fuente.uid in uids:
        # D.COMPUESTA: `seleccion` lleva SOLO las cartas de `otra`; la fuente
        # no se elige. Se valida la lista completa en `_seleccionar_otra`.
        raise CosteNoPagable(
            "la selección de «otra carta» no incluye la fuente: ya es coste"
        )
    ubicacion = st._tenedor_de(fuente)
    if ubicacion is None or ubicacion[1] is not fuente.zona:
        raise CosteNoPagable("la fuente no está físicamente en su zona")
    zona = fuente.zona
    if zona.en_juego:
        if fuente.controller != jugador:
            raise CosteNoPagable("la fuente no está bajo el control del pagador")
    elif fuente.owner != jugador:
        raise CosteNoPagable("la fuente fuera del juego no pertenece al pagador")
    if not puede_interactuar(fuente):
        raise CosteNoPagable("la fuente está siendo jugada y no es interactuable")
    accion = coste.accion
    # «Esta y otra carta de tu mano» gasta dos del cupo de Mano, no una.
    de_mano = 1 + (coste.otra.n if coste.otra is not None
                   and coste.otra.zona is Zone.MANO else 0)
    if accion == "destruir":
        if zona not in ZONAS_COSTE_DESTRUIR:
            raise CosteNoPagable("solo se destruye una carta en juego")
        if not game.puede_destruir(fuente):
            raise CosteNoPagable("la fuente no puede ser destruida")
    elif accion == "desterrar":
        if zona is Zone.DESTIERRO:
            raise CosteNoPagable("la fuente ya está en el Destierro")
        if not game.puede_desterrar(fuente, controlador=jugador):
            raise CosteNoPagable("la fuente no puede ser desterrada")
        if zona is Zone.MANO:
            rest = _restante_mano_2076(game, jugador)
            if rest is not None and rest < de_mano:
                raise CosteNoPagable(
                    "Duelo Mágico: no puedes Desterrar más de una carta de tu "
                    "Mano por turno"
                )
    elif accion == "barajar":
        if zona is Zone.CASTILLO:
            raise CosteNoPagable("la fuente ya está en el Castillo")
        if zona.en_juego and not st.puede_salir_del_juego(fuente):
            raise CosteNoPagable("la fuente no puede salir del juego")
    elif accion == "descartar":
        if zona is not Zone.MANO:
            raise CosteNoPagable("solo se descarta una carta de la Mano")
        rest = _restante_mano_2076(game, jugador)
        if rest is not None and rest < de_mano:
            raise CosteNoPagable(
                "Duelo Mágico: no puedes Descartar más de una carta de tu "
                "Mano por turno"
            )
    elif accion == "convertir_oro_sin_habilidad":
        from .efectos import _params_conversion, _puede_convertirse
        if (zona not in (Zone.RESERVA_ORO, Zone.ORO_PAGADO)
                or st.tipo_efectivo(fuente) is not CardType.ORO
                or coste.otra is not None):
            raise CosteNoPagable("solo se convierte como coste el propio Oro en juego")
        regla = _params_conversion({"a":"oro","sin_habilidad":True})
        # Una inmunidad a efectos oponentes no exime del coste propio;
        # el predicado sigue rechazando una conversión prohibida o sin cambio.
        if not _puede_convertirse(game, fuente, None, regla):
            raise CosteNoPagable("este Oro no puede convertirse sin habilidad")
    elif accion == "mostrar":
        if zona is not Zone.MANO:
            raise CosteNoPagable("solo se muestra la fuente desde la Mano")
    elif accion == "pagar":
        if zona is not Zone.RESERVA_ORO:
            raise CosteNoPagable("solo se paga un Oro de la Reserva")
        if st.tipo_efectivo(fuente) is not CardType.ORO:
            raise CosteNoPagable("solo se paga un Oro")
    elif accion == "subir":
        # F4 (#223 Hem Hem Real): «Puedes subir este Oro a tu mano» como coste
        # de su propia habilidad. La zona de origen es la de la fuente; Subir
        # exige que la carta pueda salir de donde está (misma consulta que el
        # verbo, sin fuente: es un coste, no un efecto).
        if zona not in ZONAS_COSTE_SUBIR:
            raise CosteNoPagable("solo se sube una carta en juego")
        puede, _motivo, _quien = game._estado_subir(
            fuente, fuente=None, revisar_prohibicion_mano=False,
        )
        if not puede:
            raise CosteNoPagable("la fuente no puede subir a la mano")
    elif accion == "poner_en_castillo":
        if zona not in ZONAS_COSTE_PONER_EN_CASTILLO:
            raise CosteNoPagable(
                "solo se pone en el Castillo una carta en juego o en la Mano"
            )
        puede, _motivo, _quien = game._validar_objetivo_poner_en_castillo(
            fuente, None,
        )
        if not puede:
            raise CosteNoPagable("la fuente no puede ponerse en el Castillo")
    return [fuente]


# ---------------------------------------------------------------------------
# D.COMPUESTA: «esta Y otra carta» (la fuente más N cartas de otra zona)
# ---------------------------------------------------------------------------

def _coste_otra(coste: Coste) -> Coste:
    """Coste DERIVADO de la parte «otra carta», sin la fuente. PURA.

    Reutiliza tal cual los selectores de la acción (Descartar, Desterrar,
    Barajar, Destruir): la zona y el filtro de ``otra`` son los de ese coste
    normal y sus candidatas ya respetan interacción y protecciones. El
    ``seleccion`` del derivado es el mismo vector, que en el compuesto lleva
    solo estas cartas (nunca la fuente).
    """
    otra = coste.otra
    if otra is None:
        raise CosteNoPagable("el coste no tiene una parte «otra carta»")
    return replace(coste, n=otra.n, zona=otra.zona, filtro=otra.filtro,
                   fuente_propia=False, otra=None, o_en_juego=False,
                   solo_en_juego=False, deja_referencia=False, portador=False)


def _candidatas_otra(game: Game, jugador: int, coste: Coste,
                     fuente: CardInst | None = None) -> list[CardInst]:
    """Cartas que pueden pagar la parte «otra» del coste compuesto. PURA.

    Excluye la propia fuente: si la fuente está en la misma zona que las otras
    cartas (la Mano en #088), no puede pagarse dos veces.
    """
    derivado = _coste_otra(coste)
    accion = derivado.accion
    if accion == "descartar":
        candidatas = _candidatas_descartar(game, jugador, derivado)
    elif accion == "desterrar":
        candidatas = _candidatas_desterrar(game, jugador, derivado, fuente)
    elif accion == "barajar":
        candidatas = _candidatas_barajar(game, jugador, derivado)
    elif accion == "destruir":
        candidatas = _candidatas_destruir(game, jugador, derivado)
    elif accion == "poner_en_castillo":
        zonas_pc, alcance_pc, _ = _configurar_poner_coste(derivado)
        candidatas = _candidatas_poner_en_castillo_coste(
            game, jugador, derivado, zonas_pc, alcance_pc, "", None, (), (),
        )
    else:
        raise CosteNoPagable(
            f"acción {accion!r} sin selector para un coste compuesto")
    if fuente is not None:
        candidatas = [c for c in candidatas if c.uid != fuente.uid]
    return candidatas


def _seleccionar_otra(
    coste: Coste, candidatas: list[CardInst], *,
    consulta_existencia: bool = False,
) -> list[CardInst] | None:
    """Valida la selección de «otra carta» con el normalizador compartido.

    En consulta, ``None`` significa «hay al menos una combinación legal, pero
    el jugador todavía debe elegirla». Como en el resto de costes, el pago
    síncrono rechaza una selección omitida si hay más de una alternativa: no
    se elige por azar (AGENTS.md §2.3).
    """
    otra = coste.otra
    if otra is None:
        raise CosteNoPagable("el coste no tiene una parte «otra carta»")
    if len(candidatas) < otra.n:
        raise CosteNoPagable(
            f"el coste compuesto exige {otra.n} carta(s) más en "
            f"{otra.zona.value} y solo hay {len(candidatas)}"
        )
    por_uid = {c.uid: c for c in candidatas}
    uids = _normalizar_seleccion_estricta(coste)
    if uids is None:
        if len(candidatas) > otra.n:
            if consulta_existencia:
                return None
            raise CosteNoPagable(
                "el coste compuesto requiere selección del jugador entre los "
                f"UID {[c.uid for c in candidatas]}"
            )
        uids = tuple(c.uid for c in candidatas)
    if len(uids) != otra.n or len(set(uids)) != len(uids):
        raise CosteNoPagable(
            f"el coste compuesto requiere {otra.n} UID distintos; "
            f"selección recibida {uids}"
        )
    if any(uid not in por_uid for uid in uids):
        raise CosteNoPagable(
            f"la selección {uids} incluye cartas que no pueden pagar "
            f"{coste.accion!r}"
        )
    return [por_uid[uid] for uid in uids]


def _validar_oro_coste_subir(coste: Coste) -> None:
    if type(coste.oro) is not int:
        raise CosteNoPagable(
            f"el Oro del coste de Subir debe ser un entero estricto, no {coste.oro!r}"
        )
    if coste.oro < 0:
        raise CosteNoPagable(
            f"el Oro del coste de Subir no puede ser negativo: {coste.oro}"
        )


def _candidatas_subir_coste(
    game: Game, jugador: int, coste: Coste, *, filtro_oro: str = "",
    coste_impreso: int | None = None, razas_carta=None,
    oro_fisico_uids: tuple[int, ...],
) -> list[CardInst]:
    """Recursos físicamente coherentes que pueden pagar Subir.

    En mesa se exige que el controlador pagador coincida con la colección que
    contiene la carta. En Cementerio se exige la colección física propia del
    pagador y se requiere que el origen haya sido declarado en `Coste.zona`.
    La comprobación de movimiento usa Subir con fuente nula: la naturaleza es
    un coste, no el efecto posterior ni su carta fuente. Por eso se aplican las
    protecciones de interacción/salida, pero no los vetos expresamente limitados
    a movimientos por efectos.
    """
    if coste.accion != "subir":
        raise CosteNoPagable("el filtro de candidatas requiere accion 'subir'")
    zonas = _zonas_para(coste)
    if not zonas:
        raise CosteNoPagable(
            f"zona {coste.zona!r} no permitida para el coste 'subir'"
        )

    from .efectos import _evaluar_filtro_subir, _normalizar_filtro_subir

    try:
        filtro = _normalizar_filtro_subir(game, coste.filtro)
    except (TypeError, ValueError) as exc:
        raise CosteNoPagable(f"filtro inválido para el coste de Subir: {exc}") from exc

    st = game.state
    uids_oro_consumidos = set(oro_fisico_uids)
    salida: list[CardInst] = []
    vistos: set[int] = set()
    for zona in zonas:
        for contenedor in st.jugadores:
            if zona is Zone.CEMENTERIO and contenedor.indice != jugador:
                continue
            for inst in list(contenedor.zona(zona)):
                if (inst.uid in vistos or inst.uid in uids_oro_consumidos
                        or inst.zona is not zona):
                    continue
                ubicaciones = [
                    (p.indice, z)
                    for p in st.jugadores for z in Zone
                    if inst in p.zona(z)
                ]
                if ubicaciones != [(contenedor.indice, zona)]:
                    continue
                if zona in ZONAS_COSTE_SUBIR:
                    if (inst.controller != jugador
                            or contenedor.indice != inst.controller):
                        continue
                elif zona is Zone.CEMENTERIO:
                    if (contenedor.indice != jugador or inst.owner != jugador):
                        continue
                else:
                    continue
                if not puede_interactuar(inst):
                    continue
                puede, _motivo, _quien = game._estado_subir(
                    inst, fuente=None, revisar_prohibicion_mano=False,
                )
                if not puede:
                    continue
                # Los Oros artificiales no tienen definición para filtros
                # de carta (como el filtro «Arma» de Padre de la Patria).
                if inst.def_id < 0 and filtro is not None:
                    continue
                if not _evaluar_filtro_subir(game, inst, filtro):
                    continue
                vistos.add(inst.uid)
                salida.append(inst)
    return salida


def _seleccionar_subir(
    coste: Coste, candidatas: list[CardInst], *,
    consulta_existencia: bool = False,
) -> list[CardInst] | None:
    """Valida la selección y descarta como recursos dobles los arrastres."""
    if coste.n == 0:
        uids = _normalizar_seleccion_estricta(coste)
        if uids not in (None, ()):
            raise CosteNoPagable("un coste de Subir 0 no admite selección")
        return []
    if len(candidatas) < coste.n:
        raise CosteNoPagable(
            f"el coste exige subir {coste.n} carta(s) elegibles y solo hay "
            f"{len(candidatas)}"
        )

    conflictos = _grafo_conflictos_arrastre(candidatas)
    maximo = _maximo_conjunto_compatible(conflictos)
    if maximo is None or maximo < coste.n:
        disponibles = 0 if maximo is None else maximo
        raise CosteNoPagable(
            f"el coste exige subir {coste.n} carta(s) independientes y solo "
            f"existen {disponibles} selección(es) compatible(s)"
        )

    uids = _normalizar_seleccion_estricta(coste)
    if uids is None:
        if len(candidatas) > coste.n:
            uids = (
                _seleccion_unica_compatible(conflictos, coste.n)
                if maximo == coste.n else None
            )
            if uids is None:
                if consulta_existencia:
                    return None
                raise CosteNoPagable(
                    f"el coste requiere selección del jugador entre los UID "
                    f"{[c.uid for c in candidatas]}"
                )
        else:
            uids = tuple(c.uid for c in candidatas)
    if len(uids) != coste.n or len(set(uids)) != len(uids):
        raise CosteNoPagable(
            f"el coste requiere {coste.n} UID distintos; selección recibida {uids}"
        )
    por_uid = {c.uid: c for c in candidatas}
    if any(uid not in por_uid for uid in uids):
        raise CosteNoPagable(
            f"la selección {uids} incluye cartas que no pueden pagar Subir"
        )
    elegidas = [por_uid[uid] for uid in uids]
    elegidas_uids = set(uids)
    if any(conflictos[uid].intersection(elegidas_uids) for uid in elegidas_uids):
        raise CosteNoPagable(
            "un portador y el Arma que arrastra no pueden pagar dos Subir"
        )
    return elegidas


def _firma_pago_subir(
    coste: Coste, *, coste_impreso: int | None = None,
    razas_carta: tuple[str, ...] = (),
) -> tuple[Any, ...]:
    """Campos que no pueden cambiar entre la preparación y el pago."""
    from .oro_virtual import (
        normalizar_asignacion_oro_virtual, normalizar_razas_contexto,
    )

    seleccion_oro = (
        None if coste.seleccion_oro_virtual is None
        else normalizar_asignacion_oro_virtual(coste.seleccion_oro_virtual)
    )
    return (
        coste.oro, coste.accion, coste.n, coste.zona,
        coste.autoriza_cementerio, id(coste.filtro),
        _normalizar_seleccion_estricta(coste), seleccion_oro,
        coste_impreso, normalizar_razas_contexto(razas_carta),
    )


def _preparar_pago_subir(
    game: Game, jugador: int, coste: Coste, *, filtro_oro: str = "",
    coste_impreso: int | None = None,
    razas_carta: tuple[str, ...] | None = None,
    permitir_eleccion_oro: bool = False,
    plan_oro_preparado: _PlanPagoOro | None = None,
    accion_oro: str = "jugar_carta",
) -> _PlanPagoSubir:
    """Valida el paquete concreto sin mutar estado, log, elecciones ni RNG.

    A diferencia de puede_pagar_accion(), no basta con que exista alguna
    combinación: la llamada es para una activación síncrona y requiere la
    selección exacta que después pagará pagar_accion().
    """
    _validar_cantidad(coste)
    _validar_oro_coste_subir(coste)
    if coste.accion != "subir":
        raise CosteNoPagable("el plan de pago solo admite la accion 'subir'")
    from .oro_virtual import normalizar_razas_contexto

    razas_carta = normalizar_razas_contexto(razas_carta)
    plan_oro = plan_oro_preparado or _preparar_plan_oro(
        game, jugador, coste, filtro_oro=filtro_oro,
        coste_impreso=coste_impreso, razas_carta=razas_carta,
        permitir_eleccion=permitir_eleccion_oro,
        accion_oro=accion_oro,
    )
    # La preparación de Oro anterior es pura y no solicita decisiones. Ahora
    # se valida la selección concreta de cartas usando las UID físicas exactas
    # que el mismo plan cobrará, para impedir contar una carta dos veces.
    candidatas = _candidatas_subir_coste(
        game, jugador, coste, filtro_oro=filtro_oro,
        coste_impreso=coste_impreso, razas_carta=razas_carta,
        oro_fisico_uids=plan_oro.oro_fisico_uids,
    )
    cartas = _seleccionar_subir(coste, candidatas)
    if cartas is None:
        # Una preparación es para pago, por lo que una selección ambigua nunca
        # puede sobrevivir como un plan pendiente sin UIDs concretas.
        raise CosteNoPagable(
            f"el coste requiere selección del jugador para subir {coste.n} carta(s)"
        )

    st = game.state
    oro_virtual = (
        min(plan_oro.disponible, coste.oro)
        if plan_oro.requiere_eleccion
        else sum(cantidad for _id, cantidad in plan_oro.asignaciones)
    )
    oro_fisico = plan_oro.oro_fisico_uids
    oro_fisico_copias = plan_oro.oro_fisico_copias

    ubicaciones = []
    for carta in cartas:
        ubicacion = st._tenedor_de(carta)
        if ubicacion is None:
            raise CosteNoPagable(
                f"la carta {carta.uid} dejó su zona durante la validación"
            )
        tenedor, zona = ubicacion
        if zona is not carta.zona:
            raise CosteNoPagable(
                f"la carta {carta.uid} tiene una zona física incoherente"
            )
        ubicaciones.append((carta, zona, tenedor.indice, carta.controller))

    return _PlanPagoSubir(
        estado=st, jugador=jugador, coste=coste,
        firma=_firma_pago_subir(
            coste, coste_impreso=coste_impreso,
            razas_carta=tuple(razas_carta or ()),
        ),
        cartas=tuple(cartas),
        ubicaciones=tuple(ubicaciones), filtro_oro=filtro_oro,
        coste_impreso=coste_impreso,
        razas_carta=razas_carta,
        oro_virtual=oro_virtual,
        oro_virtual_asignaciones=plan_oro.asignaciones,
        oro_fisico_uids=oro_fisico,
        oro_fisico_copias=oro_fisico_copias,
        accion_oro=accion_oro,
        requiere_eleccion_oro=plan_oro.requiere_eleccion,
    )


def _validar_plan_pago_subir(
    game: Game, jugador: int, coste: Coste, filtro_oro: str,
    coste_impreso: int | None, plan: _PlanPagoSubir,
    razas_carta: tuple[str, ...] | None = None,
    accion_oro: str = "jugar_carta",
) -> list[CardInst]:
    """Comprueba que el plan interno siga describiendo el mismo pago."""
    from .oro_virtual import normalizar_razas_contexto

    try:
        razas_carta = normalizar_razas_contexto(razas_carta)
    except ValueError as exc:
        raise CosteNoPagable(str(exc)) from exc
    st = game.state
    if (plan.estado is not st or plan.jugador != jugador
            or plan.coste is not coste or plan.filtro_oro != filtro_oro
            or plan.coste_impreso != coste_impreso
            or plan.razas_carta != razas_carta
            or plan.accion_oro != accion_oro
            or plan.firma != _firma_pago_subir(
                coste, coste_impreso=coste_impreso,
                razas_carta=razas_carta,
            )):
        raise CosteNoPagable("el plan validado de Subir ya no coincide con el coste")
    if plan.requiere_eleccion_oro:
        raise CosteNoPagable(
            "falta elegir la asignación de créditos virtuales para Subir"
        )

    pagador = st.jugadores[jugador]
    plan_virtual_actual = pagador.planificar_consumo_oro_virtual(
        coste.oro, filtro_oro, coste_impreso=coste_impreso,
        razas_carta=plan.razas_carta,
        seleccion=plan.oro_virtual_asignaciones, accion=accion_oro,
    )
    if (plan_virtual_actual.motivo or plan_virtual_actual.requiere_eleccion
            or plan_virtual_actual.asignaciones != plan.oro_virtual_asignaciones
            or sum(cantidad for _id, cantidad in plan_virtual_actual.asignaciones)
            != plan.oro_virtual):
        raise CosteNoPagable(
            "cambió la asignación de Oro virtual después de validar Subir"
        )

    try:
        plan_oro_actual = _preparar_plan_oro(
            game, jugador, coste, filtro_oro=filtro_oro,
            coste_impreso=coste_impreso, razas_carta=plan.razas_carta,
            seleccion_oro_virtual=plan.oro_virtual_asignaciones,
            oro_fisico_uids=plan.oro_fisico_uids,
            oro_fisico_copias=plan.oro_fisico_copias,
            accion_oro=accion_oro,
        )
    except CosteNoPagable as exc:
        raise CosteNoPagable(
            f"el paquete de Oro físico dejó de coincidir con el plan validado "
            f"de Subir: {exc}"
        ) from exc
    if (plan_oro_actual.motivo or plan_oro_actual.requiere_eleccion
            or plan_oro_actual.asignaciones != plan.oro_virtual_asignaciones
            or sum(cantidad for _id, cantidad in plan_oro_actual.asignaciones)
            != plan.oro_virtual):
        raise CosteNoPagable(
            "cambió la asignación de Oro virtual después de validar Subir"
        )
    candidatas = _candidatas_subir_coste(
        game, jugador, coste, filtro_oro=filtro_oro,
        coste_impreso=coste_impreso, razas_carta=plan.razas_carta,
        oro_fisico_uids=plan_oro_actual.oro_fisico_uids,
    )
    elegidas = _seleccionar_subir(coste, candidatas)
    if (elegidas is None or tuple(c.uid for c in elegidas)
            != tuple(c.uid for c in plan.cartas)):
        raise CosteNoPagable(
            "la selección de Subir dejó de ser la misma después de validar"
        )

    from .cards import puede_interactuar

    for carta, zona, contenedor, controlador in plan.ubicaciones:
        ubicacion = st._tenedor_de(carta)
        if (ubicacion is None or ubicacion[0].indice != contenedor
                or ubicacion[1] is not zona or carta.zona is not zona
                or carta.controller != controlador
                or not puede_interactuar(carta)):
            raise CosteNoPagable(
                f"la carta {carta.uid} cambió después de validar el coste de Subir"
            )
    return list(plan.cartas)


def _configurar_poner_coste(
    coste: Coste,
) -> tuple[tuple[Zone, ...], str, str]:
    """Valida zona, alcance y posición del coste sin consultar cartas."""
    if coste.accion != "poner_en_castillo":
        raise CosteNoPagable(
            "la configuración posicional requiere accion 'poner_en_castillo'"
        )
    if type(coste.posicion) is not str or coste.posicion not in ("tope", "fondo"):
        raise CosteNoPagable(
            "poner_en_castillo como coste requiere posicion exacta 'tope' o 'fondo'"
        )
    zonas = _zonas_para(coste)
    if not zonas:
        raise CosteNoPagable(
            f"origen {coste.zona!r} no permitido para coste de poner_en_castillo"
        )
    if (isinstance(coste.zona, (list, tuple, set, frozenset))
            and not coste.zona):
        raise CosteNoPagable(
            "el origen explícito de poner_en_castillo no puede estar vacío"
        )
    if any(z not in ZONAS_COSTE_PONER_EN_CASTILLO for z in zonas):
        raise CosteNoPagable(
            "el coste de poner_en_castillo solo admite las zonas en juego y la Mano"
        )
    try:
        from .efectos import _normalizar_alcance_subir

        alcance = _normalizar_alcance_subir(coste.alcance)
    except (TypeError, ValueError) as exc:
        raise CosteNoPagable(
            f"alcance no válido para coste de poner_en_castillo: {exc}"
        ) from exc
    return tuple(zonas), alcance, coste.posicion


def _firma_pago_poner_en_castillo(
    coste: Coste, zonas: tuple[Zone, ...], alcance: str,
) -> tuple[Any, ...]:
    from .oro_virtual import normalizar_asignacion_oro_virtual

    asignacion = (
        None if coste.seleccion_oro_virtual is None
        else normalizar_asignacion_oro_virtual(coste.seleccion_oro_virtual)
    )
    return (
        coste.oro, coste.accion, coste.n, zonas, alcance, coste.posicion,
        id(coste.filtro), _normalizar_seleccion_estricta(coste), asignacion,
        coste.fuente_propia, coste.otra,
    )


def _candidatas_poner_en_castillo_coste(
    game: Game, jugador: int, coste: Coste, zonas: tuple[Zone, ...],
    alcance: str, filtro_oro: str, coste_impreso: int | None,
    razas_carta: tuple[str, ...], oro_fisico_uids: tuple[int, ...],
) -> list[CardInst]:
    """Cartas controladas y físicamente movibles hacia su Castillo de dueño."""
    from .efectos import (
        _evaluar_filtro_subir, _normalizar_filtro_subir,
    )
    from .state import ErrorDeInvariante

    try:
        filtro = _normalizar_filtro_subir(game, coste.filtro)
    except (TypeError, ValueError) as exc:
        raise CosteNoPagable(
            f"filtro inválido para coste de poner_en_castillo: {exc}"
        ) from exc

    oro_excluido = set(oro_fisico_uids)
    candidatas: list[CardInst] = []
    vistos: set[int] = set()
    for zona in zonas:
        for tenedor in game.state.jugadores:
            for inst in list(tenedor.zona(zona)):
                if inst.uid in vistos:
                    raise CosteNoPagable(
                        f"UID duplicada al consultar coste de poner_en_castillo: {inst.uid}"
                    )
                vistos.add(inst.uid)
                if inst.uid in oro_excluido or inst.zona is not zona:
                    continue
                ubicaciones = [
                    (p.indice, z, c)
                    for p in game.state.jugadores for z in Zone
                    for c in p.zona(z) if c.uid == inst.uid
                ]
                if (len(ubicaciones) != 1
                        or ubicaciones[0] != (tenedor.indice, zona, inst)):
                    raise ErrorDeInvariante(
                        "presencia física incoherente al consultar coste de "
                        f"poner_en_castillo UID {inst.uid}"
                    )
                if zona is Zone.MANO:
                    # F4 edicion 168 (#2094 Basilisco): «un Aliado de tu
                    # mano en el tope de tu Castillo».
                    if inst.owner != jugador:
                        continue
                    relativo = jugador
                else:
                    if (not zona.en_juego or inst.controller is None
                            or tenedor.indice != inst.controller):
                        continue
                    relativo = inst.controller
                if alcance == "propio" and relativo != jugador:
                    continue
                if alcance == "rival" and relativo == jugador:
                    continue
                if not puede_interactuar(inst):
                    continue
                puede, _motivo, _quien = game._validar_objetivo_poner_en_castillo(
                    inst, None,
                )
                if not puede:
                    continue

                # El coste se paga por objetivos directos. Aun así, un
                # portador no es un recurso movible si el movimiento que
                # arrastraría alguna de sus Armas no puede completarse.
                armas_validas = True
                for uid_arma in inst.armas:
                    arma = next((
                        c for p in game.state.jugadores for z in Zone
                        for c in p.zona(z) if c.uid == uid_arma
                    ), None)
                    if arma is None:
                        raise ErrorDeInvariante(
                            f"Arma arrastrada {uid_arma} sin presencia física"
                        )
                    puede_arma, _motivo_arma, _quien_arma = (
                        game._validar_objetivo_poner_en_castillo(arma, None)
                    )
                    if not puede_arma:
                        armas_validas = False
                        break
                if not armas_validas:
                    continue
                if not _evaluar_filtro_subir(game, inst, filtro):
                    continue
                candidatas.append(inst)
    return candidatas


def _seleccionar_poner_en_castillo(
    coste: Coste, candidatas: list[CardInst], *,
    consulta_existencia: bool = False,
) -> list[CardInst] | None:
    """Valida UID exactas y reutiliza la compatibilidad de arrastre común."""
    uids = _normalizar_seleccion_estricta(coste)
    if coste.n == 0:
        if uids not in (None, ()):
            raise CosteNoPagable(
                "un coste de poner_en_castillo 0 no admite selección"
            )
        return []
    conflictos = _grafo_conflictos_arrastre(candidatas)
    maximo = _maximo_conjunto_compatible(conflictos)
    if maximo is None or maximo < coste.n:
        disponibles = 0 if maximo is None else maximo
        raise CosteNoPagable(
            f"el coste exige poner {coste.n} carta(s) independientes y solo "
            f"existen {disponibles} selección(es) compatible(s)"
        )

    if uids is None:
        uids = _seleccion_unica_compatible(conflictos, coste.n)
        if uids is None:
            if consulta_existencia:
                return None
            raise CosteNoPagable(
                f"el coste requiere selección explícita de {coste.n} UID para "
                "poner_en_castillo"
            )
    if len(uids) != coste.n or len(set(uids)) != len(uids):
        raise CosteNoPagable(
            f"el coste requiere {coste.n} UID distintos; selección recibida {uids}"
        )
    por_uid = {c.uid: c for c in candidatas}
    if any(uid not in por_uid for uid in uids):
        raise CosteNoPagable(
            f"la selección {uids} incluye cartas que no pueden pagar "
            "poner_en_castillo"
        )
    elegidas = [por_uid[uid] for uid in uids]
    uids_elegidas = set(uids)
    if any(conflictos[uid].intersection(uids_elegidas)
           for uid in uids_elegidas):
        raise CosteNoPagable(
            "un portador y el Arma que arrastra no pueden pagar dos cartas del coste"
        )
    return elegidas


def _preparar_pago_poner_en_castillo(
    game: Game, jugador: int, coste: Coste, *, filtro_oro: str = "",
    coste_impreso: int | None = None, razas_carta=None,
    seleccion_oro_virtual=None,
    consulta_existencia: bool = False,
    permitir_eleccion_oro: bool = False,
    plan_oro_preparado: _PlanPagoOro | None = None,
    accion_oro: str = "jugar_carta",
    fuente: CardInst | None = None,
) -> _PlanPagoPonerEnCastillo:
    """Valida la acción posicional y el Oro como un paquete completo y puro."""
    _validar_cantidad(coste)
    if type(coste.oro) is not int or coste.oro < 0:
        raise CosteNoPagable("Oro no válido para el coste de poner_en_castillo")
    zonas, alcance, posicion = _configurar_poner_coste(coste)
    from .oro_virtual import normalizar_razas_contexto

    try:
        razas = normalizar_razas_contexto(razas_carta)
    except (TypeError, ValueError) as exc:
        raise CosteNoPagable(str(exc)) from exc
    plan_oro = plan_oro_preparado or _preparar_plan_oro(
        game, jugador, coste, filtro_oro=filtro_oro,
        coste_impreso=coste_impreso, razas_carta=razas,
        permitir_eleccion=permitir_eleccion_oro or consulta_existencia,
        seleccion_oro_virtual=seleccion_oro_virtual,
        accion_oro=accion_oro,
    )
    oro_virtual = (
        min(plan_oro.disponible, coste.oro)
        if plan_oro.requiere_eleccion
        else sum(cantidad for _id, cantidad in plan_oro.asignaciones)
    )
    oro_fisico_uids = plan_oro.oro_fisico_uids
    oro_fisico_copias = plan_oro.oro_fisico_copias

    if coste.fuente_propia:
        usadas_fuente = _seleccionar_fuente(game, jugador, coste, fuente)
        if coste.otra is not None:
            candidatas_o = _candidatas_otra(game, jugador, coste, fuente)
            elegidas_o = _seleccionar_otra(
                coste, candidatas_o, consulta_existencia=consulta_existencia,
            )
            elegidas = ([] if elegidas_o is None
                        else usadas_fuente + list(elegidas_o))
        else:
            elegidas = list(usadas_fuente)
    elif coste.n == 0:
        uids = _normalizar_seleccion_estricta(coste)
        if uids not in (None, ()):
            raise CosteNoPagable(
                "un coste de poner_en_castillo 0 no admite selección"
            )
        elegidas = []
    else:
        candidatas = _candidatas_poner_en_castillo_coste(
            game, jugador, coste, zonas, alcance, filtro_oro,
            coste_impreso, razas, oro_fisico_uids,
        )
        elegidas = _seleccionar_poner_en_castillo(
            coste, candidatas, consulta_existencia=consulta_existencia,
        ) or []

    ubicaciones = []
    for carta in elegidas:
        ubicacion = game.state._tenedor_de(carta)
        if ubicacion is None or ubicacion[1] is not carta.zona:
            raise CosteNoPagable(
                f"la carta {carta.uid} cambió durante la validación del coste"
            )
        ubicaciones.append((carta, carta.zona, ubicacion[0].indice,
                            carta.controller))

    requiere_seleccion = coste.n > 0 and coste.seleccion is None and not elegidas
    if requiere_seleccion and not consulta_existencia:
        raise CosteNoPagable(
            f"el coste requiere selección explícita de {coste.n} UID"
        )
    return _PlanPagoPonerEnCastillo(
        estado=game.state, jugador=jugador, coste=coste,
        firma=_firma_pago_poner_en_castillo(coste, zonas, alcance),
        cartas=tuple(elegidas),
        cartas_copias=None,
        ubicaciones=tuple(ubicaciones),
        zonas=zonas, alcance=alcance, posicion=posicion,
        oro_virtual=oro_virtual,
        oro_virtual_asignaciones=plan_oro.asignaciones,
        oro_fisico_uids=oro_fisico_uids,
        oro_fisico_copias=oro_fisico_copias,
        accion_oro=accion_oro,
        requiere_eleccion_oro=plan_oro.requiere_eleccion,
        requiere_seleccion_cartas=requiere_seleccion,
    )


def _validar_plan_pago_poner_en_castillo(
    game: Game, jugador: int, coste: Coste, filtro_oro: str,
    coste_impreso: int | None, plan: _PlanPagoPonerEnCastillo,
    razas_carta=None,
    accion_oro: str = "jugar_carta",
    fuente: CardInst | None = None,
) -> list[CardInst]:
    """Revalida selección, ubicaciones, filtros y Oro sin sustituir recursos."""
    from .oro_virtual import normalizar_razas_contexto

    zonas, alcance, _posicion = _configurar_poner_coste(coste)
    try:
        razas = normalizar_razas_contexto(razas_carta)
    except (TypeError, ValueError) as exc:
        raise CosteNoPagable(str(exc)) from exc
    if (plan.estado is not game.state or plan.jugador != jugador
            or plan.coste is not coste or plan.zonas != zonas
            or plan.alcance != alcance
            or plan.posicion != coste.posicion
            or plan.accion_oro != accion_oro
            or plan.firma != _firma_pago_poner_en_castillo(
                coste, zonas, alcance,
            )):
        raise CosteNoPagable(
            "el plan validado de poner_en_castillo ya no coincide con el coste"
        )
    if plan.requiere_eleccion_oro or plan.requiere_seleccion_cartas:
        raise CosteNoPagable(
            "el plan de poner_en_castillo todavía requiere una selección"
        )

    plan_oro = _preparar_plan_oro(
        game, jugador, coste, filtro_oro=filtro_oro,
        coste_impreso=coste_impreso, razas_carta=razas,
        seleccion_oro_virtual=plan.oro_virtual_asignaciones,
        oro_fisico_uids=plan.oro_fisico_uids,
        oro_fisico_copias=plan.oro_fisico_copias,
        accion_oro=accion_oro,
    )
    if (plan_oro.motivo or plan_oro.requiere_eleccion
            or plan_oro.asignaciones != plan.oro_virtual_asignaciones
            or sum(cantidad for _id, cantidad in plan_oro.asignaciones)
            != plan.oro_virtual):
        raise CosteNoPagable(
            "cambió la asignación de Oro virtual después de validar "
            "poner_en_castillo"
        )
    if coste.fuente_propia:
        usadas_fuente = _seleccionar_fuente(game, jugador, coste, fuente)
        if coste.otra is not None:
            candidatas_o = _candidatas_otra(game, jugador, coste, fuente)
            elegidas = usadas_fuente + list(
                _seleccionar_otra(coste, candidatas_o) or [])
        else:
            elegidas = list(usadas_fuente)
    else:
        candidatas = _candidatas_poner_en_castillo_coste(
            game, jugador, coste, zonas, alcance, filtro_oro,
            coste_impreso, razas, plan_oro.oro_fisico_uids,
        ) if coste.n else []
        elegidas = _seleccionar_poner_en_castillo(coste, candidatas) or []
    if tuple(c.uid for c in elegidas) != tuple(c.uid for c in plan.cartas):
        raise CosteNoPagable(
            "la selección de poner_en_castillo dejó de ser la misma"
        )
    if (plan.cartas_copias is not None
            and (len(plan.cartas_copias) != len(plan.cartas)
                 or tuple(c.identidad_copia for c in elegidas)
                 != plan.cartas_copias)):
        raise CosteNoPagable(
            "una carta del coste cambió de copia después de validar Poner"
        )
    for carta, zona, tenedor, controlador in plan.ubicaciones:
        ubicacion = game.state._tenedor_de(carta)
        if (ubicacion is None or ubicacion[0].indice != tenedor
                or ubicacion[1] is not zona or carta.zona is not zona
                or carta.controller != controlador
                or not puede_interactuar(carta)):
            raise CosteNoPagable(
                f"la carta {carta.uid} cambió después de validar el coste"
            )
    return list(plan.cartas)


def _filtro_coste(coste: Coste):
    if coste.filtro is None:
        return None
    if isinstance(coste.filtro, str):
        from . import filtros as _F

        try:
            return _F.filtro_por_nombre(coste.filtro)
        except KeyError as exc:
            raise CosteNoPagable(
                f"filtro de coste desconocido: {coste.filtro!r}"
            ) from exc
    return coste.filtro


def _candidatas_destruir(game: Game, jugador: int, coste: Coste,
                        fuente: CardInst | None = None) -> list[CardInst]:
    from . import filtros as _F

    zonas = _zonas_para(coste)
    if zonas is None:
        return []
    filtro = _filtro_coste(coste)
    contexto = _F.Contexto()
    candidatas: list[CardInst] = []
    vistos: set[int] = set()
    p = game.state.jugadores[jugador]
    uid_fuente = (fuente.uid if fuente is not None
                  and coste.excluye_fuente else None)
    for zona in zonas:
        for carta in p.zona(zona):
            if carta.uid in vistos or carta.uid == uid_fuente:
                continue
            if filtro is not None and not game.pasa_filtro_coste(
                filtro, carta, contexto,
            ):
                continue
            if not puede_interactuar(carta):
                continue
            # Destruir como coste requiere que el movimiento pueda completarse;
            # Indestructible impresa y otorgada se consulta en el mismo helper
            # que usa el verbo, sin alterar el log durante la consulta.
            if game.puede_destruir(carta):
                candidatas.append(carta)
                vistos.add(carta.uid)
    return candidatas


def _candidatas_portador(
    game: Game, jugador: int, coste: Coste, fuente: CardInst | None,
) -> list[CardInst]:
    """El Aliado que porta la fuente, si puede pagar «Destruir el portador».

    D.COSTEDECL (#141): el recurso es el portador de la Arma fuente, no una
    carta elegida entre las que controla el pagador. Se exige que la fuente
    esté en juego, que el portador esté bajo el control de quien paga y que
    pueda ser destruido (Indestructible lo impide). PURA.
    """
    if (coste.accion != "destruir" or coste.n != 1
            or not coste.portador):
        raise CosteNoPagable(
            "«Destruir el portador» exige Destruir 1 con portador=True")
    if not isinstance(fuente, CardInst) or not fuente.zona.en_juego:
        raise CosteNoPagable(
            "«Destruir el portador» exige la fuente (el Arma) en juego")
    portadores: list[CardInst] = []
    vistos: set[int] = set()
    for j in game.state.jugadores:
        for zona in ZONAS_COSTE_DESTRUIR:
            for carta in j.zona(zona):
                if fuente.uid not in carta.armas or carta.uid in vistos:
                    continue
                vistos.add(carta.uid)
                portadores.append(carta)
    if not portadores:
        raise CosteNoPagable(
            "«Destruir el portador»: la fuente no está anexada a ningún Aliado")
    if len(portadores) != 1:
        raise CosteNoPagable(
            "«Destruir el portador»: la fuente tiene más de un portador")
    portador = portadores[0]
    if portador.controller != jugador:
        raise CosteNoPagable(
            "«Destruir el portador»: el portador no lo controla quien paga")
    if not puede_interactuar(portador):
        raise CosteNoPagable(
            "«Destruir el portador»: el portador no es interactuable")
    if not game.puede_destruir(portador):
        raise CosteNoPagable(
            "«Destruir el portador»: el portador no puede ser destruido")
    return [portador]


def _seleccionar_portador(
    game: Game, jugador: int, coste: Coste, fuente: CardInst | None,
) -> list[CardInst]:
    candidatas = _candidatas_portador(game, jugador, coste, fuente)
    uids = _normalizar_seleccion_estricta(coste)
    if uids is not None and uids != (candidatas[0].uid,):
        raise CosteNoPagable(
            "«Destruir el portador» exige el UID exacto del único portador")
    return candidatas


def _grafo_conflictos_destruir(
    candidatas: list[CardInst],
) -> dict[int, set[int]]:
    """Conflictos de una selección: portador + Arma que sería arrastrada.

    El grafo contiene solo recursos elegibles. Se construye desde `armas`, la
    relación que usa el traslado real, así que también cubre Armas cuyo dueño
    difiere del portador si ambos están bajo el control del pagador.
    """
    return _grafo_conflictos_arrastre(candidatas)


def _grafo_conflictos_arrastre(
    candidatas: list[CardInst],
) -> dict[int, set[int]]:
    """Conflictos de pago: portador y Arma que saldría arrastrada con él."""
    por_uid = {c.uid: c for c in candidatas}
    conflictos = {uid: set() for uid in por_uid}
    for portador in por_uid.values():
        for uid_arma in set(portador.armas):
            if uid_arma not in por_uid:
                continue
            conflictos[portador.uid].add(uid_arma)
            conflictos[uid_arma].add(portador.uid)
    return conflictos


def _maximo_destrucciones_compatibles(
    candidatas: list[CardInst],
) -> int | None:
    """Máximo de UID seleccionables sin contar un arrastre como otro pago.

    En la relación portador–Armas los conflictos forman un grafo bipartito.
    Por el teorema de König, el máximo conjunto sin conflictos equivale al
    número de vértices menos el tamaño de un emparejamiento máximo. Kuhn da ese
    emparejamiento en tiempo polinómico y evita enumerar subconjuntos.

    Retorna None si el estado presenta una topología de arrastre no bipartita,
    que no corresponde a la estructura legal de portadores y Armas.
    """
    return _maximo_conjunto_compatible(_grafo_conflictos_destruir(candidatas))


def _maximo_destierros_compatibles(
    candidatas: list[CardInst],
) -> int | None:
    """Cantidad máxima de pagos de Desterrar sin contar un Arma arrastrada."""
    return _maximo_conjunto_compatible(_grafo_conflictos_arrastre(candidatas))


def _maximo_conjunto_compatible(conflictos: dict[int, set[int]]) -> int | None:
    """Máximo subconjunto que no contiene pares unidos por arrastre.

    La topología portador–Armas es bipartita; un emparejamiento máximo evita
    enumerar combinaciones y se comparte entre Destruir y Desterrar.
    """
    conjunto = _conjunto_maximo_compatible(conflictos)
    return None if conjunto is None else len(conjunto)


def _conjunto_maximo_compatible(
    conflictos: dict[int, set[int]],
) -> set[int] | None:
    """Devuelve un conjunto independiente máximo del grafo bipartito."""
    # Una instancia que se enumera a sí misma como Arma no puede seleccionarse:
    # el validador de selecciones explícitas también la rechaza.
    prohibidas = {uid for uid, vecinos in conflictos.items() if uid in vecinos}
    vertices = set(conflictos) - prohibidas
    if not vertices:
        return set()

    color: dict[int, int] = {}
    for raiz in vertices:
        if raiz in color:
            continue
        color[raiz] = 0
        pendientes = [raiz]
        while pendientes:
            uid = pendientes.pop()
            for vecino in conflictos[uid] & vertices:
                if vecino not in color:
                    color[vecino] = 1 - color[uid]
                    pendientes.append(vecino)
                elif color[vecino] == color[uid]:
                    return None

    izquierdos = [uid for uid in vertices if color[uid] == 0]
    derechos = vertices - set(izquierdos)
    pareja_derecha: dict[int, int] = {}

    def aumentar(uid_izquierdo: int, vistos_derecha: set[int]) -> bool:
        for uid_derecho in conflictos[uid_izquierdo] & vertices:
            if color[uid_derecho] != 1 or uid_derecho in vistos_derecha:
                continue
            vistos_derecha.add(uid_derecho)
            anterior = pareja_derecha.get(uid_derecho)
            if anterior is None or aumentar(anterior, vistos_derecha):
                pareja_derecha[uid_derecho] = uid_izquierdo
                return True
        return False

    emparejamiento = sum(
        aumentar(uid, set()) for uid in izquierdos
    )
    # Con el matching máximo, un recorrido alternante desde los vértices
    # izquierdos libres obtiene la cobertura mínima de König; su complemento
    # es un conjunto independiente máximo sin enumerar combinaciones.
    emparejados_izquierda = set(pareja_derecha.values())
    alcanzables_izquierda = set(izquierdos) - emparejados_izquierda
    alcanzables_derecha: set[int] = set()
    pendientes_izquierda = list(alcanzables_izquierda)
    while pendientes_izquierda:
        izquierdo = pendientes_izquierda.pop()
        for derecho in conflictos[izquierdo] & derechos:
            if pareja_derecha.get(derecho) == izquierdo:
                continue
            if derecho in alcanzables_derecha:
                continue
            alcanzables_derecha.add(derecho)
            emparejado = pareja_derecha.get(derecho)
            if emparejado is not None and emparejado not in alcanzables_izquierda:
                alcanzables_izquierda.add(emparejado)
                pendientes_izquierda.append(emparejado)

    cobertura_minima = (
        (set(izquierdos) - alcanzables_izquierda)
        | (derechos & alcanzables_derecha)
    )
    independiente = vertices - cobertura_minima
    assert len(independiente) == len(vertices) - emparejamiento
    return independiente


def _seleccion_unica_compatible(
    conflictos: dict[int, set[int]], cantidad: int,
) -> tuple[int, ...] | None:
    """Encuentra si hay exactamente una selección compatible de esa cantidad."""
    maximo = _conjunto_maximo_compatible(conflictos)
    if maximo is None or len(maximo) != cantidad:
        # Si el máximo excede la cantidad, sus subconjuntos ya dan varias
        # selecciones posibles. Si no alcanza, no existe ninguna completa.
        return None

    for uid in maximo:
        restantes = {
            otro: vecinos - {uid}
            for otro, vecinos in conflictos.items()
            if otro != uid
        }
        alternativo = _conjunto_maximo_compatible(restantes)
        if alternativo is not None and len(alternativo) >= cantidad:
            return None
    return tuple(sorted(maximo))


def _normalizar_seleccion(coste: Coste) -> tuple[int, ...] | None:
    seleccion = coste.seleccion
    if seleccion is None:
        return None
    if isinstance(seleccion, int):
        return (seleccion,)
    try:
        return tuple(int(uid) for uid in seleccion)
    except (TypeError, ValueError) as exc:
        raise CosteNoPagable("la selección del coste debe contener UID") from exc


def _seleccionar_con_arrastre(
    coste: Coste, candidatas: list[CardInst], accion: str,
) -> list[CardInst]:
    if coste.n == 0:
        if coste.seleccion not in (None, (), [], 0):
            raise CosteNoPagable(f"un coste de {accion} 0 no admite selección")
        return []
    if len(candidatas) < coste.n:
        raise CosteNoPagable(
            f"el coste exige {accion} {coste.n} carta(s) elegibles y solo hay "
            f"{len(candidatas)}"
        )
    por_uid = {c.uid: c for c in candidatas}
    uids = _normalizar_seleccion(coste)
    if uids is None:
        if len(candidatas) > coste.n:
            disponibles = [c.uid for c in candidatas]
            raise CosteNoPagable(
                f"el coste requiere selección del jugador entre los UID {disponibles}"
            )
        uids = tuple(c.uid for c in candidatas)
    if len(uids) != coste.n or len(set(uids)) != len(uids):
        raise CosteNoPagable(
            f"el coste requiere {coste.n} UID distintos; selección recibida {uids}"
        )
    if any(uid not in por_uid for uid in uids):
        raise CosteNoPagable(
            f"la selección {uids} incluye cartas que no pueden pagar {accion}"
        )
    elegidas = [por_uid[uid] for uid in uids]
    elegidas_uids = set(uids)
    conflictos = _grafo_conflictos_arrastre(candidatas)
    if any(conflictos[uid].intersection(elegidas_uids) for uid in elegidas_uids):
        raise CosteNoPagable(
            f"una Arma arrastrada por el portador no paga una segunda {accion}"
        )
    return elegidas


def _seleccionar_destruccion(coste: Coste,
                             candidatas: list[CardInst]) -> list[CardInst]:
    return _seleccionar_con_arrastre(coste, candidatas, "destrucción")


def _seleccionar_destierro(coste: Coste,
                           candidatas: list[CardInst]) -> list[CardInst]:
    return _seleccionar_con_arrastre(coste, candidatas, "Desterrar")


def _restante_mano_2076(game: Game, jugador: int) -> int | None:
    """Cupo restante de Descartar/Desterrar desde Mano bajo tope 2076."""
    limite = game._limite_mano_2076(jugador)
    if limite is None:
        return None
    return max(0, limite - game.state.jugadores[jugador].cartas_mano_2076_este_turno)


def _candidatas_desterrar(game: Game, jugador: int,
                          coste: Coste,
                          fuente: CardInst | None = None) -> list[CardInst]:
    """Recursos que el pagador controla y puede desterrar ahora.

    Desde Castillo solo se toman las primeras N cartas. No se filtra ni se
    ofrece una selección de identidades ocultas: la regla fija el tope.
    ``excluye_fuente`` retira la propia carta fuente (#191/#210: «Desterrar
    OTRA carta de tu Cementerio»).
    """
    from . import filtros as _F

    en_juego_multi = (getattr(coste, "o_en_juego", False)
                      or getattr(coste, "solo_en_juego", False))
    if getattr(coste, "solo_en_juego", False):
        zonas = ZONAS_COSTE_DESTRUIR
    elif getattr(coste, "o_en_juego", False):
        # F4 edicion 168 (#2108 Agueda): ?Desterrar una carta de tu mano o
        # que controles?. La Mano y las cinco zonas en juego del pagador.
        zonas = (Zone.MANO,) + ZONAS_COSTE_DESTRUIR
    else:
        zonas = _zonas_para(coste)
        if not zonas or len(zonas) != 1:
            return []
    zona = zonas[0]
    if coste.n == 0:
        return []
    uid_fuente = (fuente.uid if fuente is not None
                  and coste.excluye_fuente else None)
    if en_juego_multi:
        candidatas = []
        for z in zonas:
            for c in game.state.jugadores[jugador].zona(z):
                if not puede_interactuar(c) or c.uid == uid_fuente:
                    continue
                if z.en_juego and c.controller != jugador:
                    continue
                if not z.en_juego and c.owner != jugador:
                    continue
                candidatas.append(c)
    elif zona is Zone.CASTILLO:
        if coste.filtro is not None:
            raise CosteNoPagable(
                "no se puede filtrar un coste de Desterrar desde Castillo: "
                "habría que mirar cartas ocultas"
            )
        disponibles = [c for c in game.state.jugadores[jugador].castillo
                       if puede_interactuar(c)
                       and c.uid != uid_fuente]
        candidatas = disponibles[:coste.n]
    elif getattr(coste, "o_en_juego", False):
        pass
    else:
        candidatas = [c for c in game.state.jugadores[jugador].zona(zona)
                      if puede_interactuar(c)
                      and c.uid != uid_fuente]

    filtro = _filtro_coste(coste)
    if filtro is not None:
        contexto = _F.Contexto()
        candidatas = [c for c in candidatas
                      if game.pasa_filtro_coste(filtro, c, contexto)]
    rest = _restante_mano_2076(game, jugador)
    if rest is not None and rest <= 0:
        candidatas = [c for c in candidatas if c.zona is not Zone.MANO]
    elif rest is not None and not en_juego_multi and zona is Zone.MANO and coste.n > rest:
        return []
    return [c for c in candidatas
            if game.puede_desterrar(c, controlador=jugador)]


def _candidatas_mostrar(game: Game, jugador: int,
                        coste: Coste) -> list[CardInst]:
    """Cartas que el pagador puede MOSTRAR como coste. PURA.

    Mostrar no mueve la carta: es una acción informativa. Además de la Mano
    (comportamiento histórico) se admite el Cementerio propio cuando el texto
    lo declara, porque sus cartas ya son públicas.
    """
    from . import filtros as _F

    zonas = _zonas_para(coste)
    if not zonas:
        raise CosteNoPagable(
            f"zona {coste.zona!r} no permitida para el coste 'mostrar'"
        )
    try:
        filtro = _filtro_coste(coste)
    except CosteNoPagable:
        raise
    if filtro is not None and not callable(filtro):
        raise CosteNoPagable("el filtro del coste de Mostrar no es ejecutable")
    p = game.state.jugadores[jugador]
    candidatas: list[CardInst] = []
    if Zone.MANO in zonas:
        candidatas.extend(
            c for c in p.mano
            if puede_interactuar(c)
            and (filtro is None or filtro(
                game.state.definicion_efectiva(c),
                _F.Contexto(game=game, instancia=c),
            ))
        )
    if Zone.CEMENTERIO in zonas:
        candidatas.extend(
            c for c in p.cementerio
            if puede_interactuar(c)
            and (filtro is None or filtro(
                game.state.definicion_efectiva(c),
                _F.Contexto(game=game, instancia=c),
            ))
        )
    return candidatas


def _candidatas_descartar(game: Game, jugador: int,
                           coste: Coste) -> list[CardInst]:
    """Cartas que el pagador puede descartar legalmente desde su Mano."""
    from . import filtros as _F

    if coste.accion == "mostrar":
        return _candidatas_mostrar(game, jugador, coste)
    zonas = _zonas_para(coste)
    if zonas != (Zone.MANO,):
        raise CosteNoPagable(
            f"zona {coste.zona!r} no permitida para el coste 'descartar'"
        )
    if coste.accion == "descartar":
        rest = _restante_mano_2076(game, jugador)
        if rest is not None and coste.n > rest:
            raise CosteNoPagable(
                "Duelo Mágico: no puedes Descartar más de una carta de tu "
                "Mano por turno"
            )
    try:
        filtro = _filtro_coste(coste)
    except CosteNoPagable:
        raise
    if filtro is not None and not callable(filtro):
        raise CosteNoPagable("el filtro del coste de Descartar no es ejecutable")
    # El recurso es la Mano física del pagador. Una carta ajena que llegó allí
    # por un movimiento expresamente autorizado también puede pagar; el
    # movimiento común la enviará al Cementerio de su dueño original.
    # Cartas que están siendo jugadas están protegidas (puede_interactuar=False).
    return [c for c in game.state.jugadores[jugador].mano
            if puede_interactuar(c)
            and (filtro is None or filtro(
                game.state.definicion_efectiva(c),
                _F.Contexto(game=game, instancia=c),
            ))]


def _normalizar_seleccion_estricta(coste: Coste) -> tuple[int, ...] | None:
    """Lee UID estrictos; no convierte texto ni booleanos en identidades."""
    seleccion = coste.seleccion
    if seleccion is None:
        return None
    if type(seleccion) is int:
        uids = (seleccion,)
    else:
        if isinstance(seleccion, (str, bytes)):
            raise CosteNoPagable("la selección del coste debe contener UID enteros")
        try:
            uids = tuple(seleccion)
        except TypeError as exc:
            raise CosteNoPagable(
                "la selección del coste debe contener UID enteros"
            ) from exc
    if any(type(uid) is not int for uid in uids):
        raise CosteNoPagable("la selección del coste debe contener UID enteros")
    return uids


def _normalizar_seleccion_descartar(coste: Coste) -> tuple[int, ...] | None:
    return _normalizar_seleccion_estricta(coste)


def _cumple_mismo_tipo_o_coste(game: Game, grupo: list[CardInst]) -> bool:
    if not grupo:
        return True
    tipos = {game.state.tipo_efectivo(c) for c in grupo}
    if len(tipos) == 1:
        return True
    costes_oro = {game.db.get(c.def_id).coste_oro for c in grupo}
    return len(costes_oro) == 1 and None not in costes_oro


def _hay_grupo_mismo_tipo_o_coste(game: Game, candidatas: list[CardInst], n: int) -> bool:
    from collections import Counter
    if n <= 1:
        return len(candidatas) >= n
    tipos = Counter(game.state.tipo_efectivo(c) for c in candidatas)
    if any(cnt >= n for cnt in tipos.values()):
        return True
    costes_oro = Counter(
        game.db.get(c.def_id).coste_oro
        for c in candidatas
        if game.db.get(c.def_id).coste_oro is not None
    )
    return any(cnt >= n for cnt in costes_oro.values())


def _seleccionar_descartar(
    coste: Coste, candidatas: list[CardInst], *,
    consulta_existencia: bool = False,
    game: Game | None = None,
) -> list[CardInst] | None:
    """Valida una selección explícita o comprueba que existe una legal.

    En consulta, ``None`` indica que existe al menos una combinación pero el
    jugador todavía debe elegirla al pagar. El pagador síncrono sigue
    rechazando una selección omitida cuando hay alternativas.
    """
    if coste.n == 0:
        uids = _normalizar_seleccion_descartar(coste)
        if uids not in (None, ()):
            raise CosteNoPagable("un coste de Descartar 0 no admite selección")
        return []
    if len(candidatas) < coste.n:
        raise CosteNoPagable(
            f"el coste exige descartar {coste.n} carta(s) elegibles y solo hay "
            f"{len(candidatas)}"
        )

    if (getattr(coste, "mismo_tipo_o_coste", False) and game is not None
            and not _hay_grupo_mismo_tipo_o_coste(game, candidatas, coste.n)):
        raise CosteNoPagable(
            f"el coste exige mostrar {coste.n} carta(s) del mismo tipo o coste"
        )
    por_uid = {c.uid: c for c in candidatas}
    uids = _normalizar_seleccion_descartar(coste)
    if uids is None:
        if len(candidatas) > coste.n:
            if consulta_existencia:
                return None
            raise CosteNoPagable(
                f"el coste requiere selección del jugador entre los UID "
                f"{[c.uid for c in candidatas]}"
            )
        uids = tuple(c.uid for c in candidatas)
    if len(uids) != coste.n or len(set(uids)) != len(uids):
        raise CosteNoPagable(
            f"el coste requiere {coste.n} UID distintos; selección recibida {uids}"
        )
    if any(uid not in por_uid for uid in uids):
        raise CosteNoPagable(
            f"la selección {uids} incluye cartas que no pueden pagar descartar"
        )
    elegidas = [por_uid[uid] for uid in uids]
    if (getattr(coste, "mismo_tipo_o_coste", False) and game is not None
            and not _cumple_mismo_tipo_o_coste(game, elegidas)):
        raise CosteNoPagable(
            "las cartas mostradas deben compartir un mismo tipo o coste"
        )
    return elegidas


def _candidatas_pagar(game: Game, jugador: int,
                      coste: Coste) -> list[CardInst]:
    """Oros fisicos de la Reserva que pueden pagar un coste ``pagar``.

    F4 edicion 168 (#2185 Escudo Nacional): «pagar tres Escudo Nacional».
    PURA.
    """
    from . import filtros as _F

    zonas = _zonas_para(coste)
    if zonas != (Zone.RESERVA_ORO,):
        raise CosteNoPagable(
            f"zona {coste.zona!r} no permitida para el coste 'pagar'")
    filtro = _filtro_coste(coste)
    p = game.state.jugadores[jugador]
    from .cards import puede_interactuar

    salida = [c for c in p.zona(Zone.RESERVA_ORO)
              if puede_interactuar(c)]
    if filtro is not None:
        ctx_base = {"game": game}
        salida = [
            c for c in salida
            if filtro(game.state.definicion_efectiva(c), _F.Contexto(
                game=game, instancia=c))
        ]
    return salida


def _candidatas_barajar(game: Game, jugador: int,
                        coste: Coste) -> list[CardInst]:
    """Cartas que el pagador puede barajar legalmente desde su Mano y, con
    ``o_en_juego`` (#245), las cartas en juego que controla. PURA."""
    from . import filtros as _F

    zonas = _zonas_para(coste)
    if zonas not in ((Zone.MANO,), (Zone.RESERVA_ORO,)):
        raise CosteNoPagable(
            f"zona {coste.zona!r} no permitida para el coste 'barajar'"
        )
    if type(coste.o_en_juego) is not bool:
        raise CosteNoPagable("o_en_juego debe ser un booleano estricto")
    try:
        filtro = _filtro_coste(coste)
    except CosteNoPagable:
        raise
    if filtro is not None and not callable(filtro):
        raise CosteNoPagable("el filtro del coste de Barajar no es ejecutable")
    p = game.state.jugadores[jugador]
    origen = [] if coste.solo_en_juego else list(p.zona(zonas[0]))
    if coste.o_en_juego or coste.solo_en_juego:
        for z in ZONAS_COSTE_SUBIR:
            origen.extend(
                c for c in p.zona(z)
                if game.state.puede_salir_del_juego(c)
                # el Oro de prueba (def_id < 0) no tiene definición que filtrar
                and (filtro is None or c.def_id >= 0))
    from . import continuas as C
    return [c for c in origen
            if puede_interactuar(c)
            # LIB #2002/#2168: a Caballero with an Arma cannot pay Barajar.
            # The dedicated cost filter is shared only by these two prints.
            # Keep legal Armas, bare Caballeros and all unrelated cost routes.
            and (coste.filtro != "arma_o_aliado_caballero"
                 or not C.prohibido_por_verbo(game,c,"ser_barajado",controlador=jugador))
            and (filtro is None or filtro(
                game.state.definicion_efectiva(c),
                _F.Contexto(game=game, instancia=c),
            ))]


def _normalizar_seleccion_barajar(coste: Coste) -> tuple[int, ...] | None:
    return _normalizar_seleccion_descartar(coste)


def _seleccionar_barajar(
    coste: Coste, candidatas: list[CardInst], *,
    consulta_existencia: bool = False,
) -> list[CardInst] | None:
    """Valida una selección explícita o comprueba que existe una legal para Barajar."""
    if coste.n == 0:
        uids = _normalizar_seleccion_barajar(coste)
        if uids not in (None, ()):
            raise CosteNoPagable("un coste de Barajar 0 no admite selección")
        return []
    if len(candidatas) < coste.n:
        raise CosteNoPagable(
            f"el coste exige barajar {coste.n} carta(s) elegibles y solo hay "
            f"{len(candidatas)}"
        )

    por_uid = {c.uid: c for c in candidatas}
    uids = _normalizar_seleccion_barajar(coste)
    if uids is None:
        if len(candidatas) > coste.n:
            if consulta_existencia:
                return None
            raise CosteNoPagable(
                f"el coste requiere selección del jugador entre los UID "
                f"{[c.uid for c in candidatas]}"
            )
        uids = tuple(c.uid for c in candidatas)
    if len(uids) != coste.n or len(set(uids)) != len(uids):
        raise CosteNoPagable(
            f"el coste requiere {coste.n} UID distintos; selección recibida {uids}"
        )
    if any(uid not in por_uid for uid in uids):
        raise CosteNoPagable(
            f"la selección {uids} incluye cartas que no pueden pagar barajar"
        )
    return [por_uid[uid] for uid in uids]


def _candidatas_botar(game: Game, jugador: int,
                      coste: Coste) -> list[CardInst]:
    """Cartas del tope del Castillo legalmente elegibles para el coste de Botar.

    Según el criterio del especialista (DAR 6 y 8), las cartas que están
    siendo jugadas (`jugandose=True`) no son interactuables y no pueden
    consumirse como coste, pero no bloquean el mazo: se omiten y el coste
    toma las siguientes cartas legales disponibles del Castillo, requiriendo
    que existan al menos N cartas disponibles en total.
    """
    zonas = _zonas_para(coste)
    if zonas != (Zone.CASTILLO,):
        raise CosteNoPagable(
            f"zona {coste.zona!r} no permitida para el coste 'botar'"
        )
    if coste.filtro is not None:
        raise CosteNoPagable(
            "no se puede botar con filtro: habria que mirar el Castillo, y "
            "el Castillo es informacion privada (02_zonas.md:12)"
        )
    if coste.deja_referencia:
        raise CosteNoPagable(
            "no se puede botar dejando referencia: no se elige la carta"
        )
    if coste.n == 0:
        return []
    disponibles = [c for c in game.state.jugadores[jugador].castillo
                   if puede_interactuar(c)]
    return disponibles[:coste.n]


def _costo_castillo_omite_carta_en_resolucion(
    game: Game, jugador: int, coste: Coste,
    usadas: list[CardInst],
) -> bool:
    """Indica si el paquete pagado saltó una carta jugándose en el Castillo.

    D27 permite omitir las cartas no interactuables del tope al pagar Botar o
    Desterrar desde Castillo. Este predicado se consulta solo después de que la
    selección completa haya sido validada y antes de moverla; no se llama desde
    las consultas puras de pagabilidad.
    """
    if (coste.accion not in ("botar", "desterrar") or coste.n <= 0
            or len(usadas) != coste.n
            or _zonas_para(coste) != (Zone.CASTILLO,)):
        return False

    castillo = list(game.state.jugadores[jugador].castillo)
    posiciones = {id(carta): indice for indice, carta in enumerate(castillo)}
    if any(id(carta) not in posiciones for carta in usadas):
        return False
    ultima_usada = max(posiciones[id(carta)] for carta in usadas)
    return any(
        carta.jugandose is True and indice < ultima_usada
        for indice, carta in enumerate(castillo)
    )


def _normalizar_seleccion_botar(coste: Coste) -> tuple[int, ...] | None:
    return _normalizar_seleccion_estricta(coste)


def _seleccionar_botar(
    coste: Coste, candidatas: list[CardInst],
) -> list[CardInst]:
    """Valida la selección de Botar garantizando el tope legal disponible en orden del Castillo.

    Botar toma siempre las primeras N cartas legalmente disponibles del
    Castillo (omitiendo cartas protegidas por estar siendo jugadas).
    `Coste.seleccion` no permite elegir otras cartas ni reordenar el pago:
    - Si `coste.n == 0`: solo se admite selección ausente o vacía (`None`, `()`, `[]`).
      Una selección no vacía debe ser rechazada.
    - Si `coste.seleccion is None`: se toman automáticamente las N cartas disponibles.
    - Si `coste.seleccion` se especifica: debe contener exactamente N UID enteros estrictos
      (sin booleanos, flotantes o cadenas), sin duplicados, y su conjunto debe coincidir
      exactamente con los UID de las N cartas del tope legal disponible.
    En todos los casos, la lista devuelta preserva estrictamente el orden físico del Castillo.
    """
    if coste.n == 0:
        uids = _normalizar_seleccion_botar(coste)
        if uids not in (None, ()):
            raise CosteNoPagable("un coste de Botar 0 no admite selección")
        return []

    if len(candidatas) < coste.n:
        raise CosteNoPagable(
            f"el coste exige botar {coste.n} carta(s) del tope y solo "
            f"hay {len(candidatas)} elegible(s)"
        )

    tope_esperado = candidatas[:coste.n]
    uids_esperados = [c.uid for c in tope_esperado]

    uids = _normalizar_seleccion_botar(coste)
    if uids is None:
        return list(tope_esperado)

    if len(uids) != coste.n:
        raise CosteNoPagable(
            f"el coste requiere {coste.n} UID; selección recibida {uids}"
        )

    if len(set(uids)) != len(uids):
        raise CosteNoPagable(
            f"la selección {uids} contiene UID duplicados"
        )

    if set(uids) != set(uids_esperados):
        raise CosteNoPagable(
            f"la selección {uids} no coincide con el tope legal disponible para botar {uids_esperados}"
        )

    # El movimiento real conserva el orden del Castillo, no el orden de la selección enviada.
    return list(tope_esperado)



def candidatas_de_coste(game: Game, jugador: int, coste: Coste,
                        fuente: CardInst | None = None) -> list[CardInst]:
    """Cartas entre las que el jugador elige para pagar una acción de coste.

    Consulta pura para Descartar/Barajar/Desterrar/Destruir (y la fuente de un
    autocoste). Botar no se elige (tope del Castillo); Subir y Poner en
    Castillo tienen sus propios selectores.

    D.COMPUESTA (#088): con ``fuente_propia`` y ``otra``, las candidatas son
    las de la parte «otra carta»; la fuente no se elige nunca.
    """
    if coste.fuente_propia:
        if coste.otra is not None:
            _seleccionar_fuente(game, jugador, coste, fuente)  # valida la fuente
            return _candidatas_otra(game, jugador, coste, fuente)
        return list(_seleccionar_fuente(game, jugador, coste, fuente))
    if coste.pagar_fuente:
        # #220: la fuente se paga como Oro; la acción elige sus propias cartas.
        _seleccionar_pago_fuente(game, jugador, coste, fuente)
    if coste.portador:
        return _candidatas_portador(game, jugador, coste, fuente)
    acc = coste.accion
    if acc in ("descartar", "mostrar", "barajar"):
        if acc == "barajar":
            candidatas = _candidatas_barajar(game, jugador, coste)
        else:
            candidatas = _candidatas_descartar(game, jugador, coste)
        # `excluye_fuente` generalizado: el coste adicional de jugar una carta
        # no puede pagarse con la propia carta que se está jugando (p. ej.
        # «Baraja una carta de tu Mano»).
        if coste.excluye_fuente and fuente is not None:
            candidatas = [c for c in candidatas if c.uid != fuente.uid]
        return candidatas
    if acc == "destruir":
        return _candidatas_destruir(game, jugador, coste, fuente)
    if acc == "desterrar":
        return _candidatas_desterrar(game, jugador, coste, fuente)
    if acc == "botar":
        return _candidatas_botar(game, jugador, coste)
    if acc == "pagar":
        return _candidatas_pagar(game, jugador, coste)
    raise CosteNoPagable(f"acción de coste sin selector común: {acc!r}")


def _oro_total_compuesto(coste: Coste) -> int:
    """Oro combinado declarado en la raíz y en subcomponentes de un compuesto."""
    return coste.oro + sum(sub.oro for sub in coste.acciones)


def _es_tope_castillo_compuesto(coste: Coste) -> bool:
    """¿Consume este subcoste cartas secuenciales del tope del Castillo propio?"""
    return (
        coste.n > 0
        and not coste.fuente_propia
        and not coste.portador
        and (
            coste.accion == "botar"
            or (coste.accion == "desterrar"
                and _zonas_para(coste) == (Zone.CASTILLO,))
        )
    )


def _validar_tope_castillo_compuesto(
    game: Game, jugador: int, acciones: tuple[Coste, ...],
    fuente: CardInst | None = None,
) -> None:
    """Verifica suficiencia combinada si ≥2 partes consumen del tope del Castillo."""
    partes_tope = [sub for sub in acciones if _es_tope_castillo_compuesto(sub)]
    if len(partes_tope) < 2:
        return
    total_n = sum(sub.n for sub in partes_tope)
    consumidas_tope: list[CardInst] = []
    # Se validan sobre una vista única de las cartas elegibles del tope para que
    # la segunda parte no reutilice las mismas N cartas que la primera.
    elegibles = [
        c for c in game.state.jugadores[jugador].castillo
        if puede_interactuar(c)
    ]
    indice = 0
    for sub in partes_tope:
        uid_fuente = (fuente.uid if fuente is not None
                      and sub.excluye_fuente else None)
        tomadas = 0
        while indice < len(elegibles) and tomadas < sub.n:
            c = elegibles[indice]
            indice += 1
            if c.uid == uid_fuente:
                continue
            if sub.accion == "botar" and not game.puede_botar(c):
                raise CosteNoPagable(
                    "el coste compuesto de Botar choca con una carta que no puede "
                    "salir del Castillo"
                )
            if sub.accion == "desterrar" and not game.puede_desterrar(
                    c, controlador=jugador):
                continue
            consumidas_tope.append(c)
            tomadas += 1
        if tomadas < sub.n:
            raise CosteNoPagable(
                f"el coste compuesto exige {total_n} cartas elegibles en el "
                "tope del Castillo y no hay suficientes"
            )


def validar_pago_accion(game: Game, jugador: int, coste: Coste, *,
                        fuente: CardInst | None = None) -> list[CardInst]:
    """Valida, sin mutar ni revelar nada, la selección CONCRETA de un coste.

    Es la fase «validar antes de cobrar» (AGENTS.md §2.2) de los costes
    Descartar/Barajar/Desterrar/Botar/Destruir/autocoste: devuelve las cartas
    que ``pagar_accion`` consumirá o lanza ``CosteNoPagable`` (selección
    ausente con alternativas, UID inválidas, protegidas o insuficientes).
    """
    if coste.acciones:
        usadas: list[CardInst] = []
        consumidas: set[int] = set()
        _validar_tope_castillo_compuesto(
            game, jugador, coste.acciones, fuente=fuente)
        tope_compuesto = (
            sum(1 for sub in coste.acciones
                if _es_tope_castillo_compuesto(sub)) >= 2
        )
        for indice, sub in enumerate(coste.acciones):
            sub_sel = coste.seleccion if indice == coste.seleccion_en else None
            sub_con_sel = replace(sub, seleccion=sub_sel)
            parte_usadas = validar_pago_accion(
                game, jugador, sub_con_sel, fuente=fuente,
            )
            if (sub_con_sel.accion not in (None, "mostrar")
                    and not (tope_compuesto
                             and _es_tope_castillo_compuesto(sub_con_sel))):
                uids_parte = {c.uid for c in parte_usadas}
                # Kirin: las dos instrucciones de su coste son sobre el
                # mismo Oro. Pagar es un traslado dentro del juego, no gastar
                # dos cartas; la conversión es válida en ambas zonas.
                pagar_y_convertir_fuente = (
                    len(coste.acciones) == 2 and indice == 1
                    and sub_con_sel.accion == "convertir_oro_sin_habilidad"
                    and sub_con_sel.fuente_propia and sub_con_sel.n == 1
                    and coste.acciones[0].accion == "pagar"
                    and coste.acciones[0].fuente_propia and coste.acciones[0].n == 1
                    and fuente is not None
                    and uids_parte == consumidas == {fuente.uid}
                )
                if consumidas & uids_parte and not pagar_y_convertir_fuente:
                    raise CosteNoPagable(
                        "el coste compuesto requiere cartas distintas entre "
                        "sus partes"
                    )
                consumidas |= uids_parte
            usadas.extend(parte_usadas)
        return usadas
    if coste.accion is None:
        return []
    if coste.pagar_fuente:
        # La fuente se paga como Oro; se valida antes de la acción para que un
        # rechazo no deje la acción cobrada.
        _seleccionar_pago_fuente(game, jugador, coste, fuente)
    if coste.portador:
        return _seleccionar_portador(game, jugador, coste, fuente)
    if coste.fuente_propia:
        usadas = _seleccionar_fuente(game, jugador, coste, fuente)
        if coste.otra is None:
            return usadas
        # D.COMPUESTA (#088): la fuente MÁS las cartas de «otra». Se valida la
        # fuente primero para que un rechazo de la segunda parte no deje un
        # pago a medias.
        candidatas = _candidatas_otra(game, jugador, coste, fuente)
        elegidas = _seleccionar_otra(coste, candidatas)
        return usadas + list(elegidas or [])
    acc = coste.accion
    if acc in ("subir", "poner_en_castillo"):
        raise CosteNoPagable(f"{acc!r} se valida con su plan propio")
    if acc == "desterrar_castillo":
        return _seleccionar_desterrar_castillo(game, jugador, coste)
    if _zonas_para(coste) is None:
        raise CosteNoPagable(
            f"zona {coste.zona!r} no permitida para el coste {acc!r}"
        )
    candidatas = candidatas_de_coste(game, jugador, coste, fuente)
    if acc in ("descartar", "mostrar"):
        return _seleccionar_descartar(coste, candidatas, game=game) or []
    if acc == "barajar":
        return _seleccionar_barajar(coste, candidatas) or []
    if acc == "pagar":
        return _seleccionar_barajar(coste, candidatas) or []
    if acc == "botar":
        return _seleccionar_botar(coste, candidatas)
    if acc == "destruir":
        return _seleccionar_destruccion(coste, candidatas)
    elegidas_dest = _seleccionar_destierro(coste, candidatas)
    rest = _restante_mano_2076(game, jugador)
    if (rest is not None
            and sum(1 for c in elegidas_dest if c.zona is Zone.MANO) > rest):
        raise CosteNoPagable(
            "Duelo Mágico: no puedes Desterrar más de una carta de tu "
            "Mano por turno"
        )
    return elegidas_dest


def puede_pagar_accion(
    game: Game, jugador: int, coste: Coste, *, filtro_oro: str = "",
    coste_impreso: int | None = None, razas_carta=None,
    fuente: CardInst | None = None,
    accion_oro: str = "jugar_carta",
    carta_jugada: CardInst | None = None,
) -> tuple[bool, str]:
    """¿Se puede pagar este coste ENTERO? (DAR 7.1)

    Devuelve ``(puede, motivo)``. Comprueba las DOS partes por separado y en
    orden: primero el Oro, luego la accion. Si falta cualquiera de las dos, la
    jugada es ilegal: no se cobra la que se puede y se cancela la otra, porque
    un pago parcial dejaria la carta mas barata de lo que es.
    """
    _validar_cantidad(coste)
    if coste.acciones:
        # Las partes se validan todas antes de pagar ninguna. La seleccion
        # dinamica de la accion viaja al indice declarado por `seleccion_en`.
        oro_total = _oro_total_compuesto(coste)
        if oro_total:
            with reservar_oro_fuente(coste, fuente):
                ok, motivo = puede_pagar_accion(
                    game, jugador, Coste(oro=oro_total),
                    filtro_oro=filtro_oro, coste_impreso=coste_impreso,
                    razas_carta=razas_carta, fuente=fuente,
                    accion_oro=accion_oro,
                    carta_jugada=carta_jugada,
                )
            if not ok:
                return False, motivo
        try:
            _validar_tope_castillo_compuesto(
                game, jugador, coste.acciones, fuente=fuente)
        except CosteNoPagable as exc:
            return False, str(exc)
        for indice, sub in enumerate(coste.acciones):
            sub_sel = coste.seleccion if indice == coste.seleccion_en else None
            sub = replace(sub, seleccion=sub_sel)
            ok, motivo = puede_pagar_accion(
                game, jugador, sub, filtro_oro=filtro_oro,
                coste_impreso=coste_impreso, razas_carta=razas_carta,
                fuente=fuente, accion_oro=accion_oro,
                carta_jugada=carta_jugada,
            )
            if not ok:
                return False, f"parte {indice + 1}: {motivo}"
        return True, ""
    from .oro_virtual import normalizar_razas_contexto

    try:
        razas_carta = normalizar_razas_contexto(razas_carta)
        st = game.state
        p = st.jugadores[jugador]
        if coste.pagar_fuente:
            # #220: la propia fuente debe ser un Oro pagable de la Reserva.
            _seleccionar_pago_fuente(game, jugador, coste, fuente)
        plan_oro = _preparar_plan_oro(
            game, jugador, coste, filtro_oro=filtro_oro,
            coste_impreso=coste_impreso, razas_carta=razas_carta,
            permitir_eleccion=True, accion_oro=accion_oro,
            carta_jugada=carta_jugada,
        )
    except (CosteNoPagable, TypeError, ValueError) as exc:
        return False, str(exc)
    if coste.fuente_propia:
        # D.AUTOCOSTE: consulta pura sobre la propia fuente.
        try:
            _seleccionar_fuente(game, jugador, coste, fuente)
        except CosteNoPagable as exc:
            return False, str(exc)
        if coste.otra is not None:
            # D.COMPUESTA (#088): «esta Y otra carta». La suficiencia de la
            # segunda parte también decide la legalidad (DAR 7.1).
            try:
                candidatas = _candidatas_otra(game, jugador, coste, fuente)
                elegidas = _seleccionar_otra(
                    coste, candidatas, consulta_existencia=True)
            except CosteNoPagable as exc:
                return False, str(exc)
            if elegidas is None:
                return True, (
                    f"el coste es pagable; el jugador debe elegir {coste.otra.n} "
                    "UID para la parte «otra carta»"
                )
        if plan_oro.requiere_eleccion:
            return True, plan_oro.motivo
        return True, ""
    if coste.portador:
        # D.COSTEDECL (#141): «Destruir el portador» de la fuente.
        try:
            _seleccionar_portador(game, jugador, coste, fuente)
        except CosteNoPagable as exc:
            return False, str(exc)
        if plan_oro.requiere_eleccion:
            return True, plan_oro.motivo
        return True, ""
    if coste.accion == "subir":
        try:
            _validar_oro_coste_subir(coste)
            candidatas = _candidatas_subir_coste(
                game, jugador, coste, filtro_oro=filtro_oro,
                coste_impreso=coste_impreso, razas_carta=razas_carta,
                oro_fisico_uids=plan_oro.oro_fisico_uids,
            )
            elegidas = _seleccionar_subir(
                coste, candidatas, consulta_existencia=True,
            )
        except CosteNoPagable as exc:
            return False, str(exc)
        if elegidas is None:
            return True, (
                f"el coste es pagable; el jugador debe elegir {coste.n} UID "
                "para Subir"
            )
        if plan_oro.requiere_eleccion:
            return True, plan_oro.motivo
        return True, ""
    if coste.accion == "desterrar_castillo":
        grupos = _grupos_desterrar_castillo(game, jugador, coste)
        if not grupos:
            return False, (
                f"no hay ningún Castillo con {coste.n} cartas en el fondo")
        if coste.seleccion is None:
            if len(grupos) > 1:
                return True, (
                    "el coste es pagable; el jugador debe elegir las "
                    f"{coste.n} cartas del fondo de un Castillo")
            if plan_oro.requiere_eleccion:
                return True, plan_oro.motivo
            return True, ""
        try:
            _seleccionar_desterrar_castillo(game, jugador, coste)
        except CosteNoPagable as exc:
            return False, str(exc)
        if plan_oro.requiere_eleccion:
            return True, plan_oro.motivo
        return True, ""
    if coste.accion == "poner_en_castillo":
        try:
            plan_poner = _preparar_pago_poner_en_castillo(
                game, jugador, coste, filtro_oro=filtro_oro,
                coste_impreso=coste_impreso, razas_carta=razas_carta,
                consulta_existencia=True,
                plan_oro_preparado=plan_oro,
                accion_oro=accion_oro,
            )
        except CosteNoPagable as exc:
            return False, str(exc)
        if plan_poner.requiere_seleccion_cartas:
            return True, (
                f"el coste es pagable; el jugador debe elegir {coste.n} UID "
                "para poner_en_castillo"
            )
        if plan_poner.requiere_eleccion_oro:
            return True, "el coste es pagable; requiere elegir créditos virtuales"
        return True, ""
    if coste.accion is not None:
        if coste.accion not in ACCIONES_COSTE:
            return False, f"accion de coste desconocida: {coste.accion!r}"
        zonas = _zonas_para(coste)
        if zonas is None:
            return False, (
                f"zona {coste.zona!r} no permitida para el coste "
                f"{coste.accion!r}"
            )
        if coste.accion in ("destruir", "desterrar"):
            try:
                candidatas = (
                    _candidatas_destruir(game, jugador, coste, fuente)
                    if coste.accion == "destruir"
                    else _candidatas_desterrar(game, jugador, coste, fuente)
                )
            except CosteNoPagable as exc:
                return False, str(exc)
            if len(candidatas) < coste.n:
                if coste.filtro is not None:
                    return False, (
                        f"el coste exige {coste.accion} {coste.n} carta(s) que "
                        f"cumplan el filtro y P{jugador} tiene {len(candidatas)}"
                    )
                return False, (
                    f"el coste exige {coste.accion} {coste.n} carta(s) elegibles y P{jugador} "
                    f"tiene {len(candidatas)}"
                )
            if coste.seleccion is None and coste.n > 0:
                maximo = (
                    _maximo_destrucciones_compatibles(candidatas)
                    if coste.accion == "destruir"
                    else _maximo_destierros_compatibles(candidatas)
                )
                if maximo is None:
                    return False, "las relaciones de arrastre no forman un conjunto legal"
                if maximo < coste.n:
                    return False, (
                        f"el coste exige {coste.accion} {coste.n} carta(s) distintas y "
                        f"solo existen {maximo} selección(es) compatible(s)"
                    )
                if len(candidatas) > coste.n:
                    return True, (
                        f"el coste es pagable; el jugador debe elegir {coste.n} UID"
                    )
            try:
                elegidas_d = (
                    _seleccionar_destruccion(coste, candidatas)
                    if coste.accion == "destruir"
                    else _seleccionar_destierro(coste, candidatas))
            except CosteNoPagable as exc:
                return False, str(exc)
            if coste.accion == "desterrar":
                extra_oro_d = sum(
                    game._peaje_oro_ser_desterrado(jugador, c)
                    for c in elegidas_d
                )
                if extra_oro_d > 0 and not game.estado_pago_oro(
                        jugador, coste.oro + extra_oro_d, filtro_oro,
                        coste_impreso=coste_impreso,
                        razas_carta=razas_carta,
                        accion_oro=accion_oro)[0]:
                    return False, (
                        f"desterrar las cartas elegidas cuesta {extra_oro_d} "
                        "Oro adicional que no se puede pagar"
                    )
            return True, ""

        if coste.accion == "pagar":
            try:
                candidatas = _candidatas_pagar(game, jugador, coste)
                elegidas = _seleccionar_barajar(
                    coste, candidatas, consulta_existencia=True)
            except CosteNoPagable as exc:
                return False, str(exc)
            if elegidas is None:
                return True, (
                    f"el coste es pagable; el jugador debe elegir {coste.n} UID"
                )
            return True, ""

        if coste.accion in ("descartar", "mostrar"):
            try:
                candidatas = _candidatas_descartar(game, jugador, coste)
                if coste.excluye_fuente and fuente is not None:
                    candidatas = [c for c in candidatas
                                  if c.uid != fuente.uid]
                elegidas = _seleccionar_descartar(
                    coste, candidatas, consulta_existencia=True, game=game,
                )
            except CosteNoPagable as exc:
                return False, str(exc)
            if elegidas is None:
                return True, (
                    f"el coste es pagable; el jugador debe elegir {coste.n} UID"
                )
            return True, ""

        if coste.accion == "barajar":
            try:
                candidatas = _candidatas_barajar(game, jugador, coste)
                if coste.excluye_fuente and fuente is not None:
                    candidatas = [c for c in candidatas
                                  if c.uid != fuente.uid]
                elegidas = _seleccionar_barajar(
                    coste, candidatas, consulta_existencia=True,
                )
            except CosteNoPagable as exc:
                return False, str(exc)
            if elegidas is None:
                return True, (
                    f"el coste es pagable; el jugador debe elegir {coste.n} UID"
                )
            return True, ""

        if coste.accion == "botar":
            restante = game.restante_botar_desterrar_castillo(jugador)
            if restante is not None and coste.n > restante:
                return False, (
                    "el tope de Botar/Desterrar de este Castillo solo permite "
                    f"{restante} carta(s) este turno")
            try:
                candidatas = _candidatas_botar(game, jugador, coste)
                _seleccionar_botar(coste, candidatas)
            except CosteNoPagable as exc:
                return False, str(exc)
            return True, ""

        zona = zonas[0]
        cartas_zona = [c for c in p.zona(zona) if puede_interactuar(c)]
        disponibles = len(cartas_zona)
        if disponibles < coste.n:
            return False, (
                f"El coste exige {coste.accion} {coste.n} carta(s) de "
                f"{zona.value} y P{jugador} tiene {disponibles}"
            )
        # El filtro TAMBIEN decide la legalidad, no solo el pago. Si aqui no se
        # mirase, el motor declararia legal una jugada que luego fallaria al
        # pagar: el jugador veria "puedes jugar esto" y el motor se negaria
        # justo despues de decidir. Es peor que un bug de recursos, porque
        # rompe la promesa de que acciones_legales() es exhaustiva y correcta.
        if coste.filtro is not None:
            from . import filtros as _F

            try:
                filtro = _filtro_coste(coste)
            except CosteNoPagable as exc:
                return False, str(exc)
            n_ok = sum(
                1 for c in cartas_zona
                if filtro(st.definicion_efectiva(c), _F.Contexto(
                    game=game, instancia=c))
            )
            if n_ok < coste.n:
                return False, (
                    f"El coste exige {coste.n} carta(s) que cumplan el filtro "
                    f"y P{jugador} tiene {n_ok} en {zona.value}"
                )
    if plan_oro.requiere_eleccion:
        return True, plan_oro.motivo
    return True, ""


def pagar_accion(game: Game, jugador: int, coste: Coste, *,
                 fuente: CardInst | None = None,
                 filtro_oro: str = "",
                 coste_impreso: int | None = None,
                 razas_carta=None,
                 accion_oro: str = "jugar_carta",
                 seleccion_oro_virtual=None,
                 carta_jugada: CardInst | None = None,
                 _plan_subir: _PlanPagoSubir | None = None,
                 _antes_de_resolver_subir: Callable[[], None] | None = None,
                 _plan_poner: _PlanPagoPonerEnCastillo | None = None,
                 _validar_activacion_poner: Callable[
                     [], tuple[bool, str],
                 ] | None = None,
                 _al_comprometer_poner: Callable[[], None] | None = None,
                 _oro_fisico_uids: tuple | None = None,
                 _oro_fisico_copias: tuple | None = None,
                 ) -> CostePagado:
    """Paga el coste COMPLETO y devuelve que se consumio.

    Cobra el Oro por el metodo normal (que gasta primero el virtual, DAR
    Glosario "Generar") y luego ejecuta la accion de coste.

    La accion "barajar" NO es "poner en el Castillo": barajar es mezclar al
    azar. Es lo que distingue a Grimorio de otros efectos. Aqui se usa el
    generico de la edicion para no inventar una carta que no se imprimo; la
    eleccion de cual es un TODO declarado, no una succion silenciosa.
    """
    _validar_cantidad(coste)
    if coste.acciones:
        # Pago compuesto: valida pagabilidad Y selecciones explícitas de todas
        # las partes antes de cobrar Oro o mover cartas (AGENTS.md §2.2).
        ok, motivo = puede_pagar_accion(
            game, jugador, coste, filtro_oro=filtro_oro,
            coste_impreso=coste_impreso, razas_carta=razas_carta,
            fuente=fuente, accion_oro=accion_oro,
            carta_jugada=carta_jugada,
        )
        if not ok:
            raise CosteNoPagable(motivo)
        validar_pago_accion(game, jugador, coste, fuente=fuente)
        pagado = CostePagado(descripcion=coste.texto or "coste compuesto")
        if coste.oro:
            with reservar_oro_fuente(coste, fuente):
                parte_oro = pagar_accion(
                    game, jugador, Coste(oro=coste.oro),
                    fuente=fuente, filtro_oro=filtro_oro,
                    coste_impreso=coste_impreso, razas_carta=razas_carta,
                    accion_oro=accion_oro,
                    seleccion_oro_virtual=seleccion_oro_virtual,
                    carta_jugada=carta_jugada,
                )
            pagado.cartas.extend(parte_oro.cartas)
            pagado.oro += parte_oro.oro
        for indice, sub in enumerate(coste.acciones):
            if game.state.terminada:
                pagado.estado = "pagado_derrota"
                break
            sub_sel = coste.seleccion if indice == coste.seleccion_en else None
            parte = pagar_accion(
                game, jugador, replace(sub, seleccion=sub_sel),
                fuente=fuente, filtro_oro=filtro_oro,
                coste_impreso=coste_impreso, razas_carta=razas_carta,
                accion_oro=accion_oro,
                seleccion_oro_virtual=(
                    seleccion_oro_virtual
                    if indice == coste.seleccion_en else None),
                carta_jugada=carta_jugada,
            )
            pagado.cartas.extend(parte.cartas)
            pagado.oro += parte.oro
            if parte.referencia is not None:
                pagado.referencia = parte.referencia
            if parte.fuerza_referencia is not None:
                pagado.fuerza_referencia = parte.fuerza_referencia
            if game.state.terminada:
                pagado.estado = "pagado_derrota"
                break
        if game.state.terminada:
            pagado.estado = "pagado_derrota"
        return pagado
    from .oro_virtual import normalizar_razas_contexto

    try:
        razas_carta = normalizar_razas_contexto(razas_carta)
    except ValueError as exc:
        raise CosteNoPagable(str(exc)) from exc
    st = game.state
    p = st.jugadores[jugador]
    res = CostePagado(oro=coste.oro, descripcion=coste.texto or coste.accion or "coste")
    if coste.accion == "subir":
        _validar_oro_coste_subir(coste)
    elif _plan_subir is not None:
        raise ValueError("un plan de Subir solo se admite con accion='subir'")
    if coste.accion != "poner_en_castillo" and _plan_poner is not None:
        raise ValueError(
            "un plan de poner_en_castillo solo se admite con esa acción"
        )
    if coste.accion == "poner_en_castillo":
        _configurar_poner_coste(coste)

    # Valida todo ANTES de pagar Oro o mover cartas. Si el coste no se puede
    # completar, la jugada no debe dejar un pago parcial (DAR 7.1).
    try:
        plan_oro = _preparar_plan_oro(
            game, jugador, coste, filtro_oro=filtro_oro,
            coste_impreso=coste_impreso,
            razas_carta=razas_carta,
            seleccion_oro_virtual=seleccion_oro_virtual,
            oro_fisico_uids=(
                _plan_subir.oro_fisico_uids if _plan_subir is not None
                else _plan_poner.oro_fisico_uids if _plan_poner is not None
                else _oro_fisico_uids
            ),
            oro_fisico_copias=(
                _plan_subir.oro_fisico_copias if _plan_subir is not None
                else _plan_poner.oro_fisico_copias if _plan_poner is not None
                else _oro_fisico_copias
            ),
            accion_oro=accion_oro,
            carta_jugada=carta_jugada,
        )
    except CosteNoPagable as exc:
        if _plan_subir is not None or _plan_poner is not None:
            raise CosteNoPagable(
                f"los recursos físicos ya no coinciden con el plan validado: {exc}"
            ) from exc
        raise
    if (_plan_subir is not None
            and plan_oro.asignaciones != _plan_subir.oro_virtual_asignaciones):
        raise CosteNoPagable(
            "la selección de Oro virtual difiere del plan validado de Subir"
        )
    if (_plan_poner is not None
            and plan_oro.asignaciones
            != _plan_poner.oro_virtual_asignaciones):
        raise CosteNoPagable(
            "la selección de Oro virtual difiere del plan validado de "
            "poner_en_castillo"
        )

    zona: Zone | None = None
    coleccion = None
    elegibles: list[CardInst] = []
    usadas: list[CardInst] = []
    if coste.fuente_propia and coste.accion != "poner_en_castillo":
        if _plan_subir is not None or _plan_poner is not None:
            raise ValueError("un coste sobre la propia fuente no usa planes de Subir/Poner")
        usadas = _seleccionar_fuente(game, jugador, coste, fuente)
        if coste.otra is not None:
            # D.COMPUESTA (#088): se cobra la fuente Y las cartas de «otra» en
            # el mismo movimiento. Validadas ambas antes de tocar el estado.
            candidatas = _candidatas_otra(game, jugador, coste, fuente)
            elegidas = _seleccionar_otra(coste, candidatas)
            usadas = usadas + list(elegidas or [])
    elif coste.portador:
        if _plan_subir is not None or _plan_poner is not None:
            raise ValueError("«Destruir el portador» no usa planes de Subir/Poner")
        usadas = _seleccionar_portador(game, jugador, coste, fuente)
    elif coste.accion == "subir":
        if _plan_subir is None:
            elegibles = _candidatas_subir_coste(
                game, jugador, coste, filtro_oro=filtro_oro,
                coste_impreso=coste_impreso, razas_carta=razas_carta,
                oro_fisico_uids=plan_oro.oro_fisico_uids,
            )
            usadas = _seleccionar_subir(coste, elegibles) or []
        else:
            usadas = _validar_plan_pago_subir(
                game, jugador, coste, filtro_oro, coste_impreso,
                _plan_subir, razas_carta=razas_carta,
                accion_oro=accion_oro,
            )
    elif coste.accion == "poner_en_castillo":
        if _plan_poner is None:
            plan_poner = _preparar_pago_poner_en_castillo(
                game, jugador, coste, filtro_oro=filtro_oro,
                coste_impreso=coste_impreso, razas_carta=razas_carta,
                seleccion_oro_virtual=seleccion_oro_virtual,
                plan_oro_preparado=plan_oro,
                accion_oro=accion_oro,
                fuente=fuente,
            )
        else:
            plan_poner = _plan_poner
            usadas = _validar_plan_pago_poner_en_castillo(
                game, jugador, coste, filtro_oro, coste_impreso,
                plan_poner, razas_carta=razas_carta,
                accion_oro=accion_oro,
                fuente=fuente,
            )
        if _plan_poner is None:
            usadas = list(plan_poner.cartas)
    elif coste.accion == "desterrar_castillo":
        usadas = _seleccionar_desterrar_castillo(game, jugador, coste)
    elif coste.accion in ("descartar", "mostrar"):
        zonas_coste = _zonas_para(coste)
        if coste.accion == "mostrar":
            if (not zonas_coste or any(
                    z not in (Zone.MANO, Zone.CEMENTERIO)
                    for z in zonas_coste)):
                raise CosteNoPagable(
                    f"zona {coste.zona!r} no permitida para el coste "
                    f"{coste.accion!r}"
                )
        elif zonas_coste != (Zone.MANO,):
            raise CosteNoPagable(
                f"zona {coste.zona!r} no permitida para el coste {coste.accion!r}"
            )
        elegibles = _candidatas_descartar(game, jugador, coste)
        if coste.excluye_fuente and fuente is not None:
            elegibles = [c for c in elegibles if c.uid != fuente.uid]
        usadas = _seleccionar_descartar(coste, elegibles, game=game) or []
    elif coste.accion == "barajar":
        zonas_coste = _zonas_para(coste)
        if zonas_coste not in ((Zone.MANO,), (Zone.RESERVA_ORO,)):
            raise CosteNoPagable(
                f"zona {coste.zona!r} no permitida para el coste 'barajar'"
            )
        zona = zonas_coste[0]
        elegibles = _candidatas_barajar(game, jugador, coste)
        if coste.excluye_fuente and fuente is not None:
            elegibles = [c for c in elegibles if c.uid != fuente.uid]
        if coste.n > len(elegibles):
            # Demuestra escasez al fallar en la zona del coste.
            # La carta que se está jugando ya es pública y no es recurso.
            disponibles = [c for c in p.zona(zona) if puede_interactuar(c)]
            prueba = (disponibles if coste.filtro is None
                      else [c for c in elegibles if c.zona is zona])
            for carta in prueba:
                st.revelar_publicamente(
                    carta, motivo="demostrar_coste_insuficiente",
                    jugador=jugador,
                )
            st.log.add(
                "coste_insuficiente_verificado", jugador,
                zona=zona.value, requeridas=coste.n,
                disponibles=len(disponibles), elegibles=len(elegibles),
                mostradas=[c.uid for c in prueba],
                filtro=(coste.filtro if isinstance(coste.filtro, str)
                        else ("sin_filtro" if coste.filtro is None
                              else "predicado")),
            )
        usadas = _seleccionar_barajar(coste, elegibles) or []
    elif coste.accion == "botar":
        zonas_coste = _zonas_para(coste)
        if zonas_coste != (Zone.CASTILLO,):
            raise CosteNoPagable(
                f"zona {coste.zona!r} no permitida para el coste 'botar'"
            )
        zona = Zone.CASTILLO
        elegibles = _candidatas_botar(game, jugador, coste)
        usadas = _seleccionar_botar(coste, elegibles)
    elif coste.accion in ("destruir", "desterrar"):
        zonas_coste = _zonas_para(coste)
        if zonas_coste is None:
            raise CosteNoPagable(
                f"zona {coste.zona!r} no permitida para el coste {coste.accion!r}"
            )
        elegibles = (
            _candidatas_destruir(game, jugador, coste, fuente)
            if coste.accion == "destruir"
            else _candidatas_desterrar(game, jugador, coste, fuente)
        ) if coste.n else []
        if (coste.accion == "desterrar" and coste.n > len(elegibles)
                and len(zonas_coste) == 1 and zonas_coste[0] is Zone.MANO):
            # Al fallar un coste filtrado desde Mano, demuestra la escasez
            # mostrando solo las cartas que cumplen el filtro, como en los
            # demás costes de Mano. La consulta de pagabilidad sigue siendo
            # pura; esta revelación ocurre solo al intentar pagar y fallar.
            # La carta que se está jugando ya es pública y no es recurso.
            mano = [c for c in p.mano if puede_interactuar(c)]
            prueba = mano if coste.filtro is None else list(elegibles)
            for carta in prueba:
                st.revelar_publicamente(
                    carta, motivo="demostrar_coste_insuficiente",
                    jugador=jugador,
                )
            st.log.add(
                "coste_insuficiente_verificado", jugador,
                zona=Zone.MANO.value, requeridas=coste.n,
                disponibles=len(mano), elegibles=len(elegibles),
                mostradas=[c.uid for c in prueba],
                filtro=(coste.filtro if isinstance(coste.filtro, str)
                        else ("sin_filtro" if coste.filtro is None
                              else "predicado")),
            )
        usadas = (
            _seleccionar_destruccion(coste, elegibles)
            if coste.accion == "destruir"
            else _seleccionar_destierro(coste, elegibles)
        )
    elif coste.accion == "pagar":
        elegibles = _candidatas_pagar(game, jugador, coste)
        usadas = _seleccionar_barajar(coste, elegibles) or []
    elif coste.accion is not None:
        if coste.accion not in ACCIONES_COSTE:
            raise CosteNoPagable(f"accion de coste desconocida: {coste.accion!r}")
        zonas = _zonas_para(coste)
        if not zonas:
            raise CosteNoPagable(
                f"zona {coste.zona!r} no permitida para el coste {coste.accion!r}"
            )
        zona = zonas[0]
        coleccion = [c for c in p.zona(zona) if puede_interactuar(c)]
        elegibles = list(coleccion)
        filtro = _filtro_coste(coste)
        if filtro is not None:
            from . import filtros as _F

            elegibles = [c for c in elegibles
                         if filtro(st.definicion_efectiva(c), _F.Contexto(
                             game=game, instancia=c))]

        # Una mano privada que no tiene suficientes cartas (o no tiene
        # suficientes que pasen el filtro) debe poder demostrarlo. Se revela
        # SOLO esa mano, y solo cuando esta llamada va a declarar el coste
        # imposible; la consulta pura de legalidad no altera informacion.
        disponibles = len(coleccion)
        cantidad_valida = len(elegibles)
        if disponibles < coste.n or cantidad_valida < coste.n:
            if zona is Zone.MANO:
                prueba = list(coleccion) if filtro is None else elegibles
                for c in prueba:
                    st.revelar_publicamente(
                        c, motivo="demostrar_coste_insuficiente", jugador=jugador
                    )
                st.log.add(
                    "coste_insuficiente_verificado", jugador,
                    zona=zona.value, requeridas=coste.n,
                    disponibles=disponibles, elegibles=cantidad_valida,
                    mostradas=[c.uid for c in prueba],
                    filtro=(coste.filtro if isinstance(coste.filtro, str)
                            else ("sin_filtro" if coste.filtro is None
                                  else "predicado")),
                )
            if disponibles < coste.n:
                raise CosteNoPagable(
                    f"el coste exige {coste.n} carta(s) y solo hay {disponibles}"
                )
            raise CosteNoPagable(
                f"el coste exige {coste.n} carta(s) que cumplan el filtro y solo "
                f"hay {cantidad_valida}"
            )

    aviso_cp009 = _costo_castillo_omite_carta_en_resolucion(
        game, jugador, coste, usadas,
    )

    def registrar_aviso_cp009() -> None:
        if aviso_cp009:
            # CP-009 / D27: el pagador conoce el contexto de su propio
            # Castillo. El motivo nunca se proyecta al rival ni al público.
            st.log.registrar_criterio_provisional_aplicado(
                "CP-009", "2026-10-05",
                "COSTE-CASTILLO-OMITE-PROTEGIDA",
                destinatarios=(jugador,),
                jugador_aplicacion=jugador,
            )

    oro_extra_desterrar = (
        sum(game._peaje_oro_ser_desterrado(jugador, c) for c in usadas)
        if coste.accion == "desterrar" and usadas else 0
    )
    if oro_extra_desterrar > 0:
        if not game.estado_pago_oro(
                jugador, coste.oro + oro_extra_desterrar, filtro_oro,
                coste_impreso=coste_impreso, razas_carta=razas_carta,
                accion_oro=accion_oro)[0]:
            raise CosteNoPagable(
                f"desterrar las cartas elegidas requiere {oro_extra_desterrar} "
                "Oro adicional que no se puede pagar"
            )

    oro_diferido_poner = coste.accion == "poner_en_castillo"
    if coste.oro > 0 and not oro_diferido_poner:
        if not game._pagar_coste(
                jugador, coste.oro, -1,
                motivo=coste.texto or "coste", filtro_oro=filtro_oro,
                coste_impreso=coste_impreso,
                razas_carta=razas_carta,
                accion_oro=accion_oro,
                seleccion_oro_virtual=plan_oro.asignaciones,
                _plan_oro_virtual=plan_oro.plan_virtual,
                _oro_fisico_uids=plan_oro.oro_fisico_uids,
                _oro_fisico_copias=plan_oro.oro_fisico_copias, carta_jugada=carta_jugada):
            raise CosteNoPagable(f"no se pudo pagar {coste.oro} de Oro")
    if oro_extra_desterrar > 0:
        if not game._pagar_coste(
                jugador, oro_extra_desterrar, -1,
                motivo="peaje_desterrar_cementerio",
                accion_oro=accion_oro, carta_jugada=carta_jugada):
            raise CosteNoPagable(
                f"no se pudo pagar {oro_extra_desterrar} de Oro adicional por desterrar"
            )

    if coste.accion is None:
        return res

    fuente_pago: CardInst | None = None
    if coste.pagar_fuente:
        # #220 Grimorio: pagar este Oro ademas de Barajar. Si la fuente ya
        # esta en el Oro Pagado, el pago ya se hizo en una reanudacion previa:
        # no se cobra dos veces (semilla 710010).
        if fuente is not None and fuente.zona is Zone.ORO_PAGADO:
            fuente_pago = fuente
        else:
            fuente_pago = _seleccionar_pago_fuente(game, jugador, coste, fuente)
            st.log.add(
                "coste_accion", jugador, accion="pagar", n=1,
                cartas=[fuente_pago.uid], oro=0,
                texto=coste.texto or None, referencia=None,
            )
            st.mover(fuente_pago, Zone.ORO_PAGADO, razon="coste_pagar_fuente")

    if coste.accion == "poner_en_castillo":
        res.cartas = [c.uid for c in usadas]
        if coste.n == 0:
            if _validar_activacion_poner is not None:
                puede_activar, motivo_activacion = (
                    _validar_activacion_poner()
                )
                if not puede_activar:
                    raise CosteNoPagable(motivo_activacion)
            if _al_comprometer_poner is not None:
                _al_comprometer_poner()
            if coste.oro > 0 and not game._pagar_coste(
                    jugador, coste.oro, -1,
                    motivo=coste.texto or "coste poner_en_castillo",
                    filtro_oro=filtro_oro,
                    coste_impreso=coste_impreso,
                    razas_carta=razas_carta,
                    accion_oro=accion_oro,
                    seleccion_oro_virtual=plan_oro.asignaciones,
                    _plan_oro_virtual=plan_oro.plan_virtual,
                    _oro_fisico_uids=plan_poner.oro_fisico_uids,
                    _oro_fisico_copias=plan_poner.oro_fisico_copias, carta_jugada=carta_jugada):
                raise CosteNoPagable(
                    f"no se pudo pagar {coste.oro} de Oro"
                )
            st.log.add(
                "coste_accion", jugador, accion="poner_en_castillo",
                n=0, cartas=[], oro=coste.oro,
                posicion=coste.posicion, texto=coste.texto or None,
                referencia=None,
            )
            return res

        comprometido = False

        def validar_objetivos_actuales(
            motor: Game, directas: Sequence[CardInst],
        ) -> tuple[bool, str]:
            if _validar_activacion_poner is not None:
                puede_activar, motivo_activacion = (
                    _validar_activacion_poner()
                )
                if not puede_activar:
                    return False, motivo_activacion
            try:
                vigentes = _validar_plan_pago_poner_en_castillo(
                    motor, jugador, coste, filtro_oro, coste_impreso,
                    plan_poner, razas_carta=razas_carta,
                    accion_oro=accion_oro,
                    fuente=fuente,
                )
            except CosteNoPagable as exc:
                return False, str(exc)
            if tuple(c.uid for c in directas) != tuple(
                    c.uid for c in vigentes):
                return False, "la selección concreta del coste cambió"
            return True, ""

        def confirmar_pago_antes_del_movimiento() -> str | None:
            nonlocal comprometido
            if _validar_activacion_poner is not None:
                puede_activar, motivo_activacion = (
                    _validar_activacion_poner()
                )
                if not puede_activar:
                    return motivo_activacion
            try:
                vigentes = _validar_plan_pago_poner_en_castillo(
                    game, jugador, coste, filtro_oro, coste_impreso,
                    plan_poner, razas_carta=razas_carta,
                    accion_oro=accion_oro,
                    fuente=fuente,
                )
            except CosteNoPagable as exc:
                return str(exc)
            if tuple(c.uid for c in vigentes) != tuple(
                    c.uid for c in usadas):
                return "la selección concreta del coste cambió antes del pago"
            plan_oro_confirmado = None
            if coste.oro > 0:
                plan_oro_confirmado = _preparar_plan_oro(
                    game, jugador, coste, filtro_oro=filtro_oro,
                    coste_impreso=coste_impreso,
                    razas_carta=razas_carta,
                    seleccion_oro_virtual=(
                        plan_poner.oro_virtual_asignaciones
                    ),
                    oro_fisico_uids=plan_poner.oro_fisico_uids,
                    oro_fisico_copias=plan_poner.oro_fisico_copias,
                    accion_oro=accion_oro,
                    carta_jugada=carta_jugada,
                )
            # Todas las selecciones y ambos componentes del pago ya se
            # validaron. Comprometer ahora, antes de cobrar Oro físico (que
            # puede cambiar la copia fuente) o mover las cartas del lote.
            if _al_comprometer_poner is not None:
                _al_comprometer_poner()
            if coste.oro > 0:
                if not game._pagar_coste(
                        jugador, coste.oro, -1,
                        motivo=coste.texto or "coste poner_en_castillo",
                        filtro_oro=filtro_oro,
                        coste_impreso=coste_impreso,
                        razas_carta=razas_carta,
                        accion_oro=accion_oro,
                        seleccion_oro_virtual=(
                            plan_poner.oro_virtual_asignaciones
                        ),
                        _plan_oro_virtual=plan_oro_confirmado.plan_virtual,
                        _oro_fisico_uids=plan_poner.oro_fisico_uids,
                        _oro_fisico_copias=plan_poner.oro_fisico_copias, carta_jugada=carta_jugada):
                    return f"no se pudo pagar {coste.oro} de Oro"
            st.log.add(
                "coste_accion", jugador, accion="poner_en_castillo",
                n=coste.n, cartas=list(res.cartas), oro=coste.oro,
                posicion=coste.posicion, texto=coste.texto or None,
                referencia=None,
            )
            comprometido = True
            return None

        resultado = game.resolver_varios_poner_en_castillo(
            usadas, plan_poner.posicion, jugador=jugador,
            fuente=fuente, actor=jugador,
            razon="coste_poner_en_castillo",
            revalidar_objetivos=validar_objetivos_actuales,
            _fuente_validacion=None,
            _exigir_todos=True,
            _antes_de_ejecutar=confirmar_pago_antes_del_movimiento,
        )
        res.resolucion_poner_en_castillo = resultado
        if not comprometido:
            if resultado.get("estado") == "pendiente_orden":
                res.estado = "pendiente_decision"
                return res
            raise CosteNoPagable(
                "el plan de poner_en_castillo no pudo confirmarse antes del pago: "
                f"{resultado.get('errores') or resultado.get('estado')}"
            )
        if st.terminada:
            res.estado = "pagado_derrota"
        elif resultado.get("errores"):
            res.estado = "pagado_fallido"
        elif resultado.get("abortar"):
            res.estado = "pagado_abortado"
        elif resultado.get("pendientes"):
            res.estado = "pagado_pendiente"
        return res

    if coste.accion == "subir":
        # Una habilidad puede pertenecer al Oro físico que acaba de pagar su
        # componente numérico. Ese movimiento de zona limpia el uso en la nueva
        # copia según GameState.mover; el llamador puede volver a comprometerlo
        # en la copia vigente, justo antes de que Subir despache sus salidas.
        if _antes_de_resolver_subir is not None:
            _antes_de_resolver_subir()
        res.cartas = [c.uid for c in usadas]
        st.log.add(
            "coste_accion", jugador,
            accion="subir", n=coste.n, cartas=list(res.cartas),
            oro=coste.oro, texto=coste.texto or None, referencia=None,
        )
        resultado = game.resolver_subir(
            usadas, razon="coste_subir", fuente=fuente,
            exigir_todas=True, _prevalidado=True,
        )
        if resultado.subidas != res.cartas:
            raise RuntimeError(
                f"el coste de Subir cambió tras validarse: "
                f"{res.cartas} -> {resultado.subidas}"
            )
        res.resolucion_subir = resultado
        if st.terminada:
            res.estado = "pagado_derrota"
        elif resultado.errores:
            res.estado = "pagado_fallido"
        elif resultado.abortar:
            res.estado = "pagado_abortado"
        elif resultado.pendientes:
            res.estado = "pagado_pendiente"
        st.log.add(
            "coste_subir_resolucion", jugador,
            fuente=fuente.uid if fuente is not None else None,
            cartas=list(res.cartas), estado=res.estado,
            pendientes=len(resultado.pendientes), abortar=resultado.abortar,
            errores=dict(resultado.errores),
            ganador=st.ganador,
        )
        return res

    if coste.accion == "destruir":
        res.cartas = [c.uid for c in usadas]
        if coste.deja_referencia and usadas:
            res.referencia = st.db.get(usadas[0].def_id)
            res.fuerza_referencia = game.fuerza_efectiva(usadas[0])
        st.log.add(
            "coste_accion", jugador,
            accion=coste.accion, n=coste.n, cartas=res.cartas,
            oro=coste.oro, texto=coste.texto or None,
            referencia=(res.referencia.nombre if res.referencia else None),
        )
        movidas = game.destruir_varias(
            usadas, razon="coste_destruir", exigir_todas=True,
            _prevalidado=True,
        )
        if movidas != res.cartas:
            # No hubo intercalación desde la validación previa; que falle aquí
            # indica una alteración estructural del estado, no un pago parcial.
            raise RuntimeError(
                f"el coste de Destruir cambió tras validarse: {res.cartas} -> {movidas}"
            )
        return res

    if coste.accion == "desterrar":
        res.cartas = [c.uid for c in usadas]
        st.log.add(
            "coste_accion", jugador,
            accion=coste.accion, n=len(usadas), cartas=res.cartas,
            oro=coste.oro, texto=coste.texto or None,
            referencia=None,
        )
        movidas = game.desterrar_varias(
            usadas, razon="coste_desterrar", exigir_todas=True,
            _prevalidado=True, fuente_movimiento=fuente,
        )
        if movidas != res.cartas:
            raise RuntimeError(
                f"el coste de Desterrar cambió tras validarse: {res.cartas} -> {movidas}"
            )
        registrar_aviso_cp009()
        return res

    if coste.accion == "desterrar_castillo":
        res.cartas = [c.uid for c in usadas]
        st.log.add(
            "coste_accion", jugador,
            accion=coste.accion, n=coste.n, cartas=res.cartas,
            oro=coste.oro, texto=coste.texto or None,
            referencia=None, de=coste.de, posicion=coste.posicion,
        )
        movidas = game.desterrar_varias(
            usadas, razon="coste_desterrar_castillo", exigir_todas=True,
            _prevalidado=True,
        )
        if movidas != res.cartas:
            raise RuntimeError(
                "el coste de Desterrar del fondo del Castillo cambió tras "
                f"validarse: {res.cartas} -> {movidas}"
            )
        return res

    if coste.accion == "convertir_oro_sin_habilidad":
        from .efectos import _params_conversion, _convertir_cartas
        regla = _params_conversion({"a":"oro","sin_habilidad":True})
        res.cartas = [c.uid for c in usadas]
        hechas = _convertir_cartas(game,jugador,usadas,fuente=fuente,
                                   params=regla,forzar=True,avisar=False)
        if hechas != res.cartas:
            raise RuntimeError("una conversión de coste no coincide con el pago validado")
        st.log.add("coste_accion",jugador,accion=coste.accion,n=1,
                   cartas=res.cartas,oro=coste.oro,texto=coste.texto or None)
        return res

    if coste.accion == "pagar":
        # «Puedes pagarlo» / «paga tres Escudo Nacional»: los Oros fisicos
        # pasan de la Reserva al Oro Pagado.
        res.cartas = [c.uid for c in usadas]
        st.log.add(
            "coste_accion", jugador,
            accion="pagar", n=coste.n, cartas=list(res.cartas),
            oro=coste.oro, texto=coste.texto or None, referencia=None,
        )
        razon = ("coste_pagar"
                 if not coste.pagar_fuente and not coste.fuente_propia
                 else "coste_pagar_fuente")
        for c in usadas:
            st.mover(c, Zone.ORO_PAGADO, razon=razon)
        return res

    if coste.accion == "mostrar":
        res.cartas = [c.uid for c in usadas]
        if coste.deja_referencia and len(usadas) == 1:
            # Vicente #2143: referencia de la carta mostrada, capturada como
            # coste antes de respuestas. En Mano/Cementerio rige fuerza impresa.
            res.referencia = st.definicion_efectiva(usadas[0])
            res.fuerza_referencia = max(0, res.referencia.fuerza or 0)
        for c in usadas:
            st.revelar_publicamente(
                c, motivo="coste_mostrar", jugador=jugador,
            )
        st.log.add(
            "coste_accion", jugador,
            accion="mostrar", n=coste.n, cartas=list(res.cartas),
            oro=coste.oro, texto=coste.texto or None, referencia=None,
        )
        return res

    if coste.accion == "descartar":
        res.cartas = [c.uid for c in usadas]
        if coste.deja_referencia and usadas:
            res.referencia = st.db.get(usadas[0].def_id)
            res.fuerza_referencia = max(0, res.referencia.fuerza or 0)

        def registrar_coste(uids: list[int]) -> None:
            st.log.add(
                "coste_accion", jugador,
                accion=coste.accion, n=coste.n, cartas=list(uids),
                oro=coste.oro, texto=coste.texto or None,
                referencia=(res.referencia.nombre if res.referencia else None),
            )

        movidas = game.descartar_varias(
            jugador, usadas, origen="coste", fuente=fuente,
            registrar_despues_de_mover=registrar_coste,
        )
        if movidas != res.cartas:
            raise RuntimeError(
                f"el coste de Descartar cambió tras validarse: "
                f"{res.cartas} -> {movidas}"
            )
        return res

    if coste.accion in ("barajar", "botar"):
        res.cartas = [c.uid for c in usadas]
        if fuente_pago is not None:
            res.cartas.append(fuente_pago.uid)
    else:
        # `zona`, `coleccion` y `elegibles` ya fueron validados antes de cobrar.
        assert zona is not None and coleccion is not None
        for _ in range(coste.n):
            c = game.rng.choice(elegibles)
            elegibles.remove(c)
            usadas.append(c)
            res.cartas.append(c.uid)

    if coste.deja_referencia:
        res.referencia = st.db.get(usadas[0].def_id)

    # El resultado seleccionado acredita el filtro antes de que deje de ser
    # visible en la Mano. Mostrar una carta no revuelve el Castillo; el
    # barajado que corresponde al coste se realiza después del movimiento.
    if zona is Zone.MANO and coste.filtro is not None:
        for c in usadas:
            if c.zona is not Zone.MANO:
                continue          # en juego ya es pública (8C-3, o_en_juego)
            st.revelar_publicamente(
                c, motivo="demostrar_coste_filtrado", jugador=jugador
            )

    # Ahora se mueven. Primero se registra la referencia porque el log de
    # 'mover' es lo que permite reconstruir la jugada despues.
    st.log.add(
        "coste_accion", jugador,
        accion=coste.accion, n=coste.n, cartas=res.cartas,
        oro=coste.oro, texto=coste.texto or None,
        referencia=res.referencia.nombre if res.referencia else None,
    )
    castillos_a_barajar: set[int] = set()
    #: D.TRIGMOV: zona de origen de cada carta antes de moverla.
    origenes_coste = {c.uid: c.zona for c in usadas}
    for c in usadas:
        if coste.accion == "barajar" and c.zona.en_juego:
            # Barajar una carta de la mesa (p. ej. la propia fuente) es salir
            # del juego: se desanexa si es un Arma, `mover` ya baraja el
            # Castillo de su dueño y se despacha «cuando salga del juego».
            for j in st.jugadores:
                for z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE,
                          Zone.LINEA_APOYO):
                    for portador in j.zona(z):
                        if c.uid in portador.armas:
                            portador.armas.remove(c.uid)
            controlador_previo = st.mover(
                c, Zone.CASTILLO, index="fondo", razon="coste_barajar",
            )
            game.disparar_salida_del_juego(
                c, "coste_barajar", controlador_previo=controlador_previo,
            )
            continue
        destino = {
            "descartar": Zone.CEMENTERIO,
            "desterrar": Zone.DESTIERRO,
            "destruir": Zone.CEMENTERIO,
            "botar": Zone.CEMENTERIO,
        }.get(coste.accion)
        if destino is not None:
            st.mover(c, destino, razon=f"coste_{coste.accion}")
        else:
            # Es el coste de "Barajar": la carta vuelve al Castillo y el mazo
            # entero se baraja (08_glosario.md:36-42). Insertarla en el tope
            # sin barajar, que es lo que hacia `mover` por defecto, dejaba al
            # jugador con sus propias cartas descartadas encima del mazo.
            st.mover(c, Zone.CASTILLO, index="fondo", razon="coste_barajar")
            castillos_a_barajar.add(c.owner)

    for dueno in sorted(castillos_a_barajar):
        st.barajar_castillo(dueno, game.rng, razon="coste_barajar")

    # D.TRIGMOV: "Cuando sea Barajado desde tu mano [por un Aliado]", "Cuando
    # Botes esta carta": las cartas movidas FUERA del juego por el coste.
    items_movida = []
    for c in usadas:
        origen_c = origenes_coste.get(c.uid)
        if origen_c is None or origen_c.en_juego or origen_c is c.zona:
            continue
        item = game._item_movida(
            c, origen_c, f"coste_{coste.accion}", fuente=fuente,
            causante=jugador, desde_tope=(coste.accion == "botar"))
        if item is not None:
            items_movida.append(item)
    if items_movida:
        game.disparar_salidas_lote(items_movida)

    if coste.accion == "botar":
        # F5 lote 124 (#1099/#1212): cada carta Botada como coste consume el
        # cupo de su Castillo.
        st.jugadores[
            jugador].botadas_desterradas_castillo_este_turno += len(usadas)
        registrar_aviso_cp009()

    if coste.accion == "botar" and not st.terminada:
        # Botar como COSTE sigue siendo dano, y el dano se comprueba igual.
        # "puedes Botar dos cartas para jugarlo sin pagar su coste" (Azazel #133)
        # y "puedes Botar tres cartas para jugarlo desde tu Cementerio" (Belfegor
        # #014, #047) pagan SACANDOSE cartas de su propio mazo. Si esas son las
        # ultimas, el Castillo queda en 0 y el jugador pierde en ese instante
        # (02_zonas.md:11), aunque acabe de jugar su carta.
        #
        # Esto NO pasaba: el coste movia las cartas directamente, sin pasar por
        # `botar_castillo`, que es donde vive el chequeo de derrota. O sea que se
        # podia pagar un coste de Botar con el mazo entero y seguir jugando con
        # el Castillo vacio, que es una partida que no puede continuar.
        if not p.castillo:
            st.registrar_perdida(jugador, "castillo_vacio_por_botar_como_coste")
        if res.cartas and getattr(st, "jugar_primera_botada_nombre", None):
            game._ofrecer_jugar_primera_botada(res.cartas)
    return res

