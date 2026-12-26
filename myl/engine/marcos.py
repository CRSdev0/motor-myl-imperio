"""Marcos en curso: jugadas y habilidades que están resolviendo (F1 etapa 4).

El DAR describe una secuencia anidada de procesos A-E (Anexo 2 del glosario).
Un *marco* es la huella de un proceso abierto: se apila en el Paso A de jugar
una carta o de utilizar una habilidad y se retira, en un único punto
(``Game._cerrar_marco``), cuando termina su Paso E o se aborta.

``Game.en_curso`` es solo contabilidad para la ventana de respuesta (Paso D):
dice a qué se responde (el marco más interior) y qué datos fijó la declaración
(identidad de la copia, coste pagado, objetivos capturados). No es una pila de
efectos ni guarda continuaciones: estas viajan en ``programa_restante`` de la
elección ``TipoEleccion.RESPUESTA``.

Límite defensivo de anidación: ``LIMITE_MARCOS`` (ECL-004 «Contrato técnico»).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

#: Anidación máxima de marcos abiertos (`ErrorDeInvariante` al superarla).
LIMITE_MARCOS = 64


@dataclass(eq=False)
class Prevencion:
    """Una prevención aplicada a un marco (F3 etapa 8, ECL-009 D9).

    Protege al objeto elegido (``objeto_uid`` con la ``identidad_copia`` que
    tenía al elegirlo) frente a TODAS las acciones del efecto del marco
    prevenido y solo frente a ese marco. No se traslada a una copia nueva.
    """

    #: Carta fuente de la respuesta que previene y su controlador.
    fuente_uid: int
    controlador: int
    #: Objeto protegido (carta en juego) y su copia en el momento de elegirlo.
    objeto_uid: int | None
    identidad_copia: int | None
    #: Evento que previene: ``afectar_carta``, ``dano_combate``,
    #: ``salir_del_juego`` (con objeto) u ``oro_puesto_en_juego``,
    #: ``mirar_mano``, ``buscar`` o el grupo ``mirar_mano_o_buscar`` (F3 etapa
    #: 8B y ECL-024: sin objeto, ``objeto_uid`` ``None``).
    evento: str = "afectar_carta"
    #: Ya se emitió el aviso público ``accion_prevenida`` de este objeto.
    avisada: bool = False
    #: ECL-024: acciones que cubre una prevención sin objeto. ``1`` = «un Oro»
    #: (un solo Oro del marco); ``None`` = todas las acciones del evento en
    #: ese marco (Colapso Global: todas las miradas de la Mano y todas las
    #: búsquedas).
    cupo: int | None = None
    #: Acciones ya cubiertas por esta prevención.
    usadas: int = 0


@dataclass(eq=False)
class Redireccion:
    """Una redirección de objetivo aplicada a un marco (F4 #251).

    Sustituye, SOLO para el efecto del marco redirigido, el objetivo capturado
    en el Paso A por otra carta EN JUEGO del mismo controlador. No es una
    prevención: el efecto se resuelve, pero sobre otro objetivo. La copia
    original se reconoce por ``identidad_copia`` y no se traslada a una copia
    nueva.
    """

    #: Carta fuente de la respuesta que redirige y su controlador.
    fuente_uid: int | None
    controlador: int
    #: Objetivo original y su copia en el momento de declarar la redirección.
    objeto_uid: int
    identidad_copia: int | None
    #: Nuevo objetivo y su copia en el momento de declarar la redirección.
    nuevo_uid: int
    nueva_identidad: int | None


@dataclass(eq=False)
class Marco:
    """Base de un proceso en curso. Se compara por identidad."""

    id: int
    controlador: int
    #: Pasos del Paso E del marco (con los ``ref`` de objetivos), para predecir
    #: qué acciones va a realizar (``Game.acciones_previstas``, ECL-009 Q16).
    #: Vacío si el marco no tiene efecto que prevenir (un Aliado que entra).
    programa: tuple = ()
    #: Prevenciones aplicadas por respuestas (F3 etapa 8).
    prevenciones: list = field(default_factory=list)
    #: Redirecciones de objetivo aplicadas por respuestas (#251).
    redirecciones: list = field(default_factory=list)
    #: El Paso E de este marco ha empezado (las prevenciones solo actúan en E,
    #: y solo mientras el marco es el más interior).
    en_e: bool = False
    #: F5 lote 134 (#1194 Bathory): copias ya avisadas del evento posterior
    #: ``afectado`` dentro de ESTE marco. La clave es ``(uid, "afectado")``;
    #: garantiza un solo disparo por (marco, copia, evento) aunque varios
    #: verbos del mismo efecto alcancen a la misma carta.
    afectados: set = field(default_factory=set, repr=False)


@dataclass(eq=False)
class MarcoJugada(Marco):
    """Una carta que se está jugando (Pasos A-E de DAR 6)."""

    #: UID de la carta que se juega.
    uid: int = -1
    #: ``identidad_copia`` leída tal cual en la declaración (puede ser ``None``
    #: si la copia aún no tiene token; leerla no la inicializa).
    identidad_copia: int | None = None
    #: Zona de origen (``Zone``) desde la que se declaró.
    origen: Any = None
    #: Momento de la declaración raíz; no depende de que siga viva la UI.
    turno_inicio_vigilia: int | None = None
    #: Coste de Oro pagado en el Paso B (``None`` hasta que se paga).
    coste_pagado: int | None = None
    #: Coste B1 de la jugada (DAR 6.16-18): el coste de la carta tras las
    #: reducciones y sin el coste adicional B2, fijado en el Paso A. Es el que
    #: usa el filtro «de coste X» de `anular` (ECL-005/ECL-009 Q15).
    coste_b1: int | None = None
    #: Disparadas de Oros físicos capturadas en B y pendientes del Paso C.
    contextos_pago_oro: list[dict] = field(default_factory=list, repr=False)
    #: Capturas de objetivos del Paso A (Talismanes con ranuras).
    objetivos: tuple = field(default_factory=tuple)
    #: Flechero: nombres públicos al cumplir Mostrar en el Paso A.
    #: None = no es esta condición; () = condición satisfecha con Mano vacía.
    flechero_nombres_a: tuple[str,...] | None = field(default=None, repr=False)
    #: F4 D.ARMA (#007/#048 Zadquiel): alcance del portador autorizado por el
    #: texto («este Aliado o uno oponente»). Viaja en el marco para que la
    #: revalidacion del Paso E no lo pierda y mande el Arma al Cementerio.
    portadores: str | None = None
    fuente_portadores: int | None = None
    #: La jugada fue Anulada (la marca el verbo `anular`, F1 etapa 5).
    anulada: bool = False
    #: Quién la anuló: ``{"fuente_uid", "controlador", "paso"}`` o ``None``.
    anulada_por: dict | None = None
    #: Destino fijado por el anulador (``cementerio`` | ``destierro``) o ``None``.
    destino_anulador: str | None = None
    #: Inmunidades impresas o dadas por la instrucción que juega la carta,
    #: fijadas en el Paso A/B (ECL-005 Q13). Hoy: ``{"anular"}``.
    inmunidades_fijadas: frozenset = frozenset()
    #: ``destino_si_anulado`` declarado por la carta, fijado en el Paso A.
    destino_si_anulado: str | None = None
    #: F4 edicion 168 (#2229 Haka Pei): destino final fijado por la jugada
    #: disparada (p. ej. ``destierro``) sin alterar la jugada normal desde Mano.
    destino_final_override: str | None = None
    #: Talismán que se mueve físicamente al Destierro al comprometer su jugada.
    destierro_al_declarar: bool = False
    #: Cruzar el Bosque: barajado al comprometer jugada desde Destierro.
    barajar_al_declarar: bool = False
    #: La jugada no pagó su coste impreso (filtro «jugada sin pagar su coste»).
    sin_pagar_coste: bool = False
    #: F5 lote 131 (#1186 Psicofonía): la jugada pagó un Oro ADICIONAL para
    #: que no se puedan jugar cartas ni utilizar habilidades en respuesta a
    #: ella. ``respuestas_legales`` devuelve la lista vacía para este marco.
    sin_respuesta: bool = False
    #: F5 lote 131 (#1196 El Caleuche): la jugada NO fue Anulada sino que se
    #: resolverá SIN EFECTO («si es Talismán, se resuelve sin efecto»). No
    #: dispara «Si es Anulado» ni los eventos de anulación.
    sin_efecto: bool = False
    #: F4 edicion 168 (#2166 Campana Hundida): la carta entra en juego sin
    #: disparar sus propias habilidades al entrar en juego (ETB propio).
    suprimir_etb: bool = False
    #: Caleuche Titanes: fuente pública de la entrada modificada de esta
    #: única jugada. No cambia el controlador ni cuenta como anulación.
    entrada_sin_habilidad_fuente: int | None = None
    #: F5 lote 131 (#1196): UID del portador elegido al declarar un Arma. Lo
    #: usa la entrada en juego de una jugada anulada/convertida.
    portador: int | None = None
    #: Controlador con el que la carta entra en juego cuando difiere del
    #: pagador («juega ... bajo el control de tu oponente»). ``None`` = pagador.
    controlador_entrada: int | None = None
    #: Id del marco al que esta jugada responde (Paso D), si es una respuesta.
    responde_a: int | None = None
    #: La jugada se declaro por la habilidad Exhumar, desde el Cementerio
    #: propio (F3 etapa 4, ECL-009 contrato). Se fija en el Paso A y no cambia
    #: aunque la carta pierda la habilidad despues: un Talisman exhumado va al
    #: Destierro incluso si es Anulado, y la jugada no admite coste alternativo.
    exhumada: bool = False
    #: La jugada se declaró con una reducción de coste de un efecto
    #: (`reduccion_coste`, ECL-026 P3 / CP-088). Se propaga a `carta_jugada`
    #: para que el auditor (R19) distinga un coste reducido de un cobro
    #: incorrecto: el aviso CP-088 no identifica la carta y su posición en el
    #: log se pierde si entre la reducción y el cierre hay otra jugada (por
    #: ejemplo, la respuesta que la Anula).
    reduccion_efecto: bool = False


@dataclass(eq=False)
class MarcoHabilidad(Marco):
    """Una habilidad que se está utilizando (Pasos A-E de DAR 7)."""

    #: UID de la carta fuente.
    fuente: int = -1
    #: ``identidad_copia`` de la fuente al declarar (puede ser ``None``).
    identidad: int | None = None
    #: Clave de la habilidad declarada.
    clave: str = ""
    objetivos: tuple = field(default_factory=tuple)
    #: La habilidad fue Cancelada (la marca el verbo `cancelar`, F1 etapa 6).
    cancelada: bool = False
    #: Quién la canceló: ``{"fuente_uid", "controlador", "paso"}`` o ``None``.
    cancelada_por: dict | None = None
    #: ``"activada"`` o ``"disparada"`` (los marcos de continuas no existen).
    tipo: str = "activada"
    #: F5 lote 135 (#1078 Llamada Sombria): el Paso E de la habilidad llegó a
    #: empezar (se resolvió o está resolviendo), aunque no haya ventana de
    #: respuesta. Distinto de ``en_e``, que además habilita prevenciones.
    ejecutada: bool = False
    #: F5 lote 135 (#1078 Llamada Sombria): programa EFECTIVO del Paso E, con
    #: las referencias de objetivo ya enlazadas a sus capturas. Se conserva
    #: aparte de ``programa`` (que puede ser el declarado) para que un efecto
    #: que repita la habilidad disponga de una instantanea autocontenida.
    programa_efecto: tuple = ()
    #: Nombre publico elegido en el Paso E de ESTA activacion Carmilla #1200.
    carmilla_nombre_e: tuple | None = field(default=None, repr=False, compare=False)
    #: Inmunidades impresas o dadas por la instrucción que utiliza la
    #: habilidad, fijadas en el Paso A/B (ECL-006 Q11/ECL-005 Q13). Hoy:
    #: ``{"cancelar"}``.
    inmunidades_fijadas: frozenset = frozenset()
    #: Id del marco al que esta habilidad responde (Paso D), si lo es.
    responde_a: int | None = None
    #: Casa de Opio: respuesta comprometida; despacho unico por marco.
    casa_opio_respuesta_despachada: bool = field(default=False, repr=False, compare=False)
    #: Tipo (``CardType``) de la fuente fijado en el Paso A (ECL-026 P7):
    #: la prevención de cancelar de #228 lee este tipo, no el que tenga la
    #: fuente después ni su zona.
    tipo_fuente: Any = None


@dataclass(eq=False)
class MarcoEvento(Marco):
    """Ventana de evento (F3 etapa 8B, ECL-009 D8): una acción sin carta ni
    habilidad en curso que una respuesta puede prevenir antes de ocurrir.

    Hoy solo el daño de combate (entre C4.b y C4.c): ``controlador`` es quien
    causa la acción (el atacante). No contiene un Paso E propio: la acción la
    aplica el motor al cerrarse la ventana y las prevenciones se leen en ese
    momento (``en_e`` pasa a verdadero justo antes de aplicarla).
    """

    #: Evento de la ventana (``dano_combate``).
    evento: str = ""
    #: Un evento no es una carta: no tiene inmunidades fijadas (D10 no aplica).
    inmunidades_fijadas: frozenset = frozenset()
