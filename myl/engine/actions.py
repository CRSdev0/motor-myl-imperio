"""Acciones de juego y enumeracion de acciones legales.

Este es el contrato central del simulador:

    El motor ofrece acciones legales; las listas del bot pueden estar acotadas.
    El bot elige UN elemento de esa lista.

El bot nunca muta el estado, y el motor nunca consulta al bot. Sin esta
separacion no hay MCTS, ni playtest masivo, ni replay verificable, ni forma de
depurar "por que la IA hizo eso".
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ActionType(str, Enum):
    # --- setup (DAR Seccion 4) ---
    MULLIGAN_QUEDARSE = "mulligan_quedarse"
    MULLIGAN_CAMBIAR = "mulligan_cambiar"  # normal: roba una carta menos
    MULLIGAN_CAMBIAR_GRATIS = "mulligan_cambiar_gratis"

    # --- turno ---
    PONER_ORO = "poner_oro"
    #: "No pongo un Oro de la mano esta vez". Es DISTINTA de OMITIR_BATALLA:
    #: decidir sobre el Oro de turno cierra SOLO esa ventana y continua en la
    #: Vigilia; omitir la batalla cierra la Vigilia entera. Confundirlas hacia
    #: que un jugador que no pone Oro se salte la Vigilia completa.
    CERRAR_VENTANA_ORO = "cerrar_ventana_oro"
    #: Cierra la ventana de una carta jugada «al comienzo de una Fase»
    #: (D.MOMENTOS, `Game.ventana_fase`): la fase sigue su curso normal.
    CERRAR_VENTANA_FASE = "cerrar_ventana_fase"
    JUGAR_CARTA = "jugar_carta"
    INTENTAR_JUGAR_TOPE = "intentar_jugar_tope"
    ACTIVAR_HABILIDAD = "activar_habilidad"
    DESCARTAR = "descartar"

    # --- Batalla Mitologica ---
    DECLARAR_ATAQUE = "declarar_ataque"
    DECLARAR_BLOQUEO = "declarar_bloqueo"
    PASAR_PRIORIDAD = "pasar_prioridad"
    # El identificador antiguo significa cerrar Vigilia y entrar en
    # Batalla si hay un atacante legal. Se conserva para replays existentes.
    OMITIR_BATALLA = "omitir_batalla"
    CERRAR_VIGILIA = "omitir_batalla"
    # Opción explícita DAR 5.C: ir a Fase Final sin iniciar Batalla.
    SALTAR_BATALLA = "saltar_batalla"

    # --- Fase Final ---
    #: Cierra el paso b de la Fase Final (DAR 5.D.b): no se juega ni se usa
    #: nada mas y el turno continua en el paso c.
    CERRAR_FASE_FINAL = "cerrar_fase_final"

    # --- elecciones del jugador (Fase 6b) ---
    #: Elige las cartas de una eleccion pendiente. `uids` lleva las elegidas;
    #: pueden ser varias si el paso es "hasta N" y el jugador decide tomar menos.
    ELEGIR_CARTAS = "elegir_cartas"
    #: Elige una de las opciones de un menu ("Elige un efecto").
    ELEGIR_OPCION = "elegir_opcion"
    #: Elige el siguiente elemento del orden privado, sin enumerar permutaciones.
    #: Suele ser una UID; los despachos simultáneos pueden usar el token
    #: etiquetado que entrega EleccionPendiente.orden_etiquetas.
    ELEGIR_ORDEN = "elegir_orden"

    # --- ventana de respuesta (Paso D, F1 etapa 4) ---
    #: "No respondo" en el Paso D. Es DISTINTA de PASAR_PRIORIDAD (Guerra de
    #: Talismanes): consume el turno de la ventana de respuesta sin tocar la
    #: prioridad ni el contador de pases.
    NO_RESPONDER = "no_responder"

    def __str__(self) -> str:  # pragma: no cover
        return self.value


def _es_par(x) -> bool:
    """True si ``x`` es un par (bloqueador, atacante) de enteros."""
    return (
        isinstance(x, (tuple, list))
        and len(x) == 2
        and all(isinstance(v, int) for v in x)
    )


def _normalizar_pares(x) -> list[tuple[int, int]]:
    """Acepta un par suelto o un iterable de pares, y devuelve una lista de pares."""
    if x is None:
        return []
    if _es_par(x):
        return [tuple(x)]  # type: ignore[misc]
    return [tuple(p) for p in x]  # type: ignore[misc]


@dataclass(frozen=True, slots=True)
class Action:
    """Una accion legal. Inmutable, hashable y comparable.

    ``uids`` y ``pares`` van normalizados y ordenados para que dos acciones
    equivalentes tengan el mismo ``key()``. Eso es lo que permite a MCTS
    deduplicar el espacio de busqueda.
    """

    tipo: ActionType
    #: uid de la carta principal (la que se juega, la que activa, el Oro, etc.)
    uid: int | None = None
    #: objetivo principal opcional (Aliado donde se juega un Arma, etc.)
    objetivo: int | None = None
    #: conjunto ordenado de uids (atacantes, bloqueadores, cartas a descartar)
    uids: tuple[int, ...] = ()
    #: lista ordenada de tuplas (bloqueador_uid, atacante_uid)
    pares: tuple[tuple[int, int], ...] = ()
    #: Decision del jugador (ej. "quedarse" o "cambiar", al Cyber)
    eleccion: str = ""
    #: Esta carta se juega SIN PAGAR SU COSTE IMPRESO. Es un campo de verdad y
    #: no `meta`, porque `meta` esta declarado como "no afecta a la semantica" y
    #: esto SI la afecta: decide si se cobran Oros, si es legal (#174 lo prohibe),
    #: si gasta el cupo del turno (#116) y lo ven cinco cartas mas.
    #:
    #: Y no es un alias de "sin coste": Camino del Inca #208 hace que jugar gratis
    #: cueste 1 Oro ADICIONAL, y esa carta sigue contando como jugada sin coste
    #: impreso (dictamen, punto 3). Por eso el campo dice lo que dice y no "gratis".
    sin_coste: bool = False
    #: Asignación separada de créditos virtuales, como pares (ID local, cantidad).
    #: No contiene UID de cartas y su validación pertenece al plan común de pago.
    seleccion_oro_virtual: Any = None
    #: Esta carta se juega DESDE EL CEMENTERIO por su habilidad Exhumar (F3
    #: etapa 4, DAR glosario 08:233-256). Es un campo de verdad: decide el
    #: origen, impide el coste alternativo y manda al Destierro al Talisman.
    via_exhumar: bool = False
    #: Esta carta se juega DESDE EL DESTIERRO propio por un permiso impreso
    #: («Puedes jugarlo de tu Destierro pagando su coste», Uriel #004; ECL-029
    #: P1): no es una activada, es la misma jugada que Exhumar con otra zona.
    via_destierro: bool = False
    #: Esta carta se juega DESDE EL CASTILLO propio por un permiso TEMPORAL
    #: concedido por un efecto («juega mostrando las primeras dos cartas de tu
    #: Castillo y puedes jugar cartas de coste 1 o mas de ahi pagando su coste,
    #: por el turno», #301 Escritura Sagrada): la jugada es ordinaria (paga su
    #: coste, respeta tiempos y respuesta) y el permiso vive en el ESTADO,
    #: ligado a la copia revelada y al turno. No es Exhumar ni una activada.
    via_castillo: bool = False
    #: Metadatos libres para el bot (no afectan la semantica).
    meta: dict[str, Any] = field(default_factory=dict, compare=False)

    # -- normalizacion ----------------------------------------------
    @staticmethod
    def _ord(uids: Iterable[int]) -> tuple[int, ...]:
        return tuple(sorted(uids))

    @classmethod
    def jugar(cls, uid: int, objetivo: int | None = None,
              sin_coste: bool = False, *,
              seleccion_oro_virtual=None, via_exhumar: bool = False,
              seleccion_coste=(), via_destierro: bool = False,
              via_castillo: bool = False) -> Action:
        """Juega una carta. ``seleccion_coste`` (ECL-024, #276/#291): las
        cartas elegidas para pagar un coste ALTERNATIVO de selección («Desterrar
        una carta de tu mano»); vacío para el coste impreso o un alternativo sin
        elección (Azazel, Botar del tope). Se transporta en ``uids``."""
        return cls(ActionType.JUGAR_CARTA, uid=uid, objetivo=objetivo,
                   sin_coste=sin_coste,
                   seleccion_oro_virtual=seleccion_oro_virtual,
                   via_exhumar=via_exhumar,
                   via_destierro=via_destierro,
                   via_castillo=via_castillo,
                   uids=tuple(seleccion_coste))

    @classmethod
    def oro(cls, uid: int) -> Action:
        return cls(ActionType.PONER_ORO, uid=uid)

    @classmethod
    def habilidad(
        cls, uid: int, objetivo: int | None = None,
        seleccion: Iterable[int] | int | None = None,
        *, seleccion_oro_virtual=None,
    ) -> Action:
        """Activa una habilidad, con UID síncronas para un coste de cartas.

        La selección se transporta en ``uids`` para reutilizar el contrato de
        acción existente. No se normaliza ni ordena aquí: el pagador común debe
        poder rechazar tipos no enteros y duplicados sin coerción.
        """
        if seleccion is None:
            uids = ()
        else:
            try:
                uids = tuple(seleccion)  # type: ignore[arg-type]
            except TypeError:
                uids = (seleccion,)
        return cls(ActionType.ACTIVAR_HABILIDAD, uid=uid, objetivo=objetivo,
                   uids=uids,
                   seleccion_oro_virtual=seleccion_oro_virtual)

    @classmethod
    def elegir_cartas(cls, uids: Iterable[int]) -> Action:
        """Resuelve una eleccion de cartas. ``uids`` puede estar vacio.

        Vacia a proposito: en un "Baraja HASTA dos cartas" el jugador puede
        decidir no barajar ninguna, y eso tiene que ser una ACCION LEGAL. Si
        exigir al menos una, el "hasta" volveria a ser el maximo de siempre.
        """
        return cls(ActionType.ELEGIR_CARTAS, uids=cls._ord(uids))

    @classmethod
    def elegir_opcion(cls, clave: str) -> Action:
        return cls(ActionType.ELEGIR_OPCION, eleccion=clave)

    @classmethod
    def elegir_orden(cls, uid: int) -> Action:
        """Elige el siguiente identificador del orden que se está formando."""
        return cls(ActionType.ELEGIR_ORDEN, uid=int(uid))

    @classmethod
    def atacar(cls, atacantes: Iterable[int]) -> Action:
        """Declarar ataque. El DAR exige al menos un atacante (C1c)."""
        a = cls._ord(atacantes)
        if not a:
            raise ValueError("Declarar ataque requiere al menos un Aliado")
        return cls(ActionType.DECLARAR_ATAQUE, uids=a)

    @classmethod
    def bloquear(cls, asignaciones, *,
                 max_por_bloqueador: dict[int, int] | None = None) -> Action:
        """Declarar bloqueos. Acepta de las dos formas:

            Action.bloquear((bloqueador, atacante))            # un par suelto
            Action.bloquear([(b1, a1), (b2, a2)])            # varios pares

        Reglas (DAR C2): un bloqueador bloquea a un unico atacante, no es
        obligatorio bloquear a todos, y un bloqueador en la Linea de Ataque
        no puede bloquear.

        ``max_por_bloqueador`` (F4 D.COMBATE, #086 Elias / AMB-127) transporta
        los topes AMPLIADOS de los Aliados que pueden bloquear a varios. Es
        solo una pista de validacion del constructor: el motor revalida el
        tope contra el tablero en ``_declarar_bloqueo``. Sin el, la regla
        general sigue siendo uno por bloqueador.

        Nota: antes solo aceptaba la forma con lista y el motor pasaba un par
        suelto, reventando con ``TypeError: 'int' object is not iterable``.
        No se notaba porque sin jugar cartas nunca se llegaba a
        DECLARAR_BLOQUEO.
        """
        pares_in = _normalizar_pares(asignaciones)
        p: tuple[tuple[int, int], ...] = tuple(
            (int(b), int(a)) for b, a in sorted(tuple(x) for x in pares_in)
        )
        bloq = [b for b, _ in p]
        atq = [a for _, a in p]
        topes = {int(b): int(n) for b, n in (max_por_bloqueador or {}).items()}
        for bloqueador in set(bloq):
            if bloq.count(bloqueador) > max(1, topes.get(bloqueador, 1)):
                raise ValueError("Un bloqueador no puede bloquear a dos atacantes")
        if len(set(atq)) != len(atq):
            raise ValueError("Un atacante no puede ser bloqueado dos veces")
        return cls(ActionType.DECLARAR_BLOQUEO, pares=p)

    @classmethod
    def pasar(cls) -> Action:
        return cls(ActionType.PASAR_PRIORIDAD)

    @classmethod
    def no_responder(cls) -> Action:
        """Consume el turno del Paso D sin responder (ECL-004 Q1)."""
        return cls(ActionType.NO_RESPONDER)

    @classmethod
    def descartar(cls, uids: Iterable[int]) -> Action:
        u = cls._ord(uids)
        if not u:
            raise ValueError("Descartar requiere al menos una carta")
        return cls(ActionType.DESCARTAR, uids=u)

    # -- identidad ---------------------------------------------------
    def key(self) -> tuple:
        """Identidad canonica. Dos acciones equivalentes -> misma key."""
        return (
            self.tipo.value,
            self.uid,
            self.objetivo,
            self.uids,
            self.pares,
            self.eleccion,
            repr(self.seleccion_oro_virtual),
            self.via_exhumar,
            self.via_destierro,
            self.via_castillo,
            # F3 etapa 5: jugar pagando el coste impreso y jugar «sin pagar su
            # coste» (Azazel, coste alternativo) son acciones distintas.
            self.sin_coste,
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Action):
            return NotImplemented
        return self.key() == other.key()

    def __hash__(self) -> int:
        return hash(self.key())

    def __str__(self) -> str:
        d = [f"{self.tipo.value}"]
        if self.uid is not None:
            d.append(f"uid={self.uid}")
        if self.objetivo is not None:
            d.append(f"obj={self.objetivo}")
        if self.uids:
            d.append(f"uids={list(self.uids)}")
        if self.pares:
            d.append(f"pares={list(self.pares)}")
        if self.eleccion:
            d.append(f"->{self.eleccion}")
        if self.seleccion_oro_virtual is not None:
            d.append(f"creditos_oro={self.seleccion_oro_virtual!r}")
        if self.via_exhumar:
            d.append("exhumar")
        if self.via_destierro:
            d.append("destierro")
        if self.via_castillo:
            d.append("castillo")
        return " ".join(d)


def deduplicar(acciones: Sequence[Action]) -> list[Action]:
    """Elimina duplicados conservando el orden (util tras generar candidatos)."""
    vistos: set[tuple] = set()
    out: list[Action] = []
    for a in acciones:
        k = a.key()
        if k not in vistos:
            vistos.add(k)
            out.append(a)
    return out
