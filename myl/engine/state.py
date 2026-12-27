"""Estado global de la partida y movimientos de carta entre zonas.

Reglas implementadas que son faciles de olvidar:

* **Dano al Castillo**: cada punto de dano se paga con la PRIMERA carta del
  Castillo, que va al Cementerio salvo que active un Escudo de Daño. Si el
  Castillo queda vacio, el dueno pierde.
* **Agrupacion** (DAR 5.A): los Aliados de la Linea de Ataque vuelven a la
  Linea de Defensa y los Oros de Oro Pagado vuelven a la Reserva.
* **Destruir un Aliado** destruye tambien las Armas que porta (regla de Armas).
* **Barajar** siempre es barajar al Castillo de su dueno.
* Al sacar una carta del Cementerio para volver a jugar, hay que
  **mostrarla al oponente** para verificar cual es (DAR 8).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field, replace

from .cards import (
    CardDb, CardDef, CardInst, CardType, EFECTO_CONVERSION, EFECTO_NO_AGRUPABLE,
    EFECTO_FUERZA, EFECTO_KEYWORDS, EFECTO_SILENCIO, EFECTO_SILENCIO_NOMBRE, EFECTO_TIPO,
    EFECTO_SILENCIO_SOLO_SIGUIENTE_TURNO, EXPIRACIONES, estado_temporal,
    EXP_FIN_TURNO, EXP_FIN_PROXIMO_PROPIO, EXP_PERMANENTE, EXP_PROXIMO_TURNO, EXP_TURNO_ORDINAL,
    EfectoTemporal, HABILIDAD_CONSERVA, HABILIDAD_SIN, Zone,
    conversion_de, conversiones_con_habilidad, puede_interactuar,
)
from .log import EventLog
from .rng import Rng
from .timing import TP, es_batalla
from .zones import (
    CRITERIO_CP091, CRITERIO_CP092, EVENTOS_HISTORIAL, LIMITE_MANO,
    PlayerState, RegistroHistorial, TIPOS_HISTORIAL,
)
from .oro_virtual import (
    DURACION_COMIENZO_PROXIMO_TURNO, DURACION_FIN_TURNO,
    validar_generacion_oro,
    restriccion_historica, serializar_restriccion_oro,
)


class ErrorDeInvariante(Exception):    """El motor se ha contradicho a si mismo. Esto es un BUG, no una carta.

    Existe separada de `ErrorDeEfecto` por un motivo muy concreto: el
    despachador de efectos se traga `ValueError` y `TypeError` a proposito, para
    que un efecto mal escrito no reviente la partida. Ese comportamiento es
    correcto para "esta carta no se puede aplicar" y CATASTROFICO para "esta
    linea de codigo esta mal".

    Lo que paso al añadirlo: la guarda de `mover` lanzaba `ValueError` cuando
    faltaba el extremo del Castillo, y el efecto `barajar` se la comio. La
    carta ya habia salido de la mano, no llego a ninguna parte, y el sintoma fue
    que las partidas acababan con 49 cartas de 50. Un bug de programacion
    disfrazado de efecto, y el unico rastro en el log era un texto de error mas.
    """


class _MirarCastilloObsoleto(ErrorDeInvariante):
    """La autorización de una elección de Mirar ya no describe el Castillo."""


@dataclass(frozen=True, slots=True)
class _ContextoMirarCastillo:
    """Capacidad privada ligada a cartas disponibles y disposición de Mirar."""

    sello: object
    jugador: int
    dueno: int
    uids_mirados: tuple[int, ...]
    posiciones_miradas: tuple[int, ...]
    identidades_miradas: tuple[tuple[int, int], ...]
    disposicion: tuple[tuple[int, int], ...]
    interactuabilidad: tuple[bool, ...]
    prefijo_protegido: int
    #: Extremo observado. La devolución al fondo se declara explícitamente
    #: para mantener la semántica de los otros planes de Mirar.
    extremo: str = "tope"
    devolver_resto_al_fondo: bool = False


def es_escudo_dano(cdef: CardDef | None) -> bool:
    """Indica si la habilidad impresa reemplaza daño al Castillo.

    En esta edición, los Escudos de Daño usan la cláusula «dejas de Botar
    cartas». Se consulta la definición de la carta que acaba de salir del
    Castillo, no una identidad concreta, para que la regla siga el texto
    impreso y cubra reimpresiones.
    """
    if cdef is None:
        return False
    hab = (cdef.habilidad or "").lower()
    return "dejas de botar" in hab


def deque_castillo(dst) -> "deque[CardInst]":
    """El Castillo SIEMPRE es un `deque`, con el indice 0 en el TOPE.

    Se comprueba aqui y no en `mover` porque mypy no puede narrowing sobre dos
    comprobaciones separadas, y el coste de que se cuele una `list` es que la
    zona de robo deja de funcionar sin que nada lo diga.
    """
    if not isinstance(dst, deque):
        raise ErrorDeInvariante(
            f"Zone.CASTILLO debe ser un deque, no {type(dst).__name__}: "
            f"la zona de robo depende de appendleft/popleft"
        )
    return dst


@dataclass
class GameState:
    """Estado completo y serializable de una partida.

    Distincion critica: **dueno del turno** vs **prioridad**.

    ``turno_de`` es el jugador que esta ejecutando el turno (roba, descarta,
    avanza de turno). ``activo`` es el jugador activo del turno y coincide con
    ``turno_de`` durante toda la Batalla; ``prioridad`` es quien puede actuar
    AHORA en la Guerra de Talismanes (F1 etapa 2, ECL-004 Q2): alterna entre
    ambos mientras el turno sigue siendo del atacante. Si se confunden, el
    jugador equivocado roba, descarta o ordena sus disparadas del Paso C.
    """

    jugadores: list[PlayerState]
    activo: int
    inactivo: int
    turno: int
    tp: TP
    db: CardDb
    #: jugador dueno del turno en curso. Solo cambia en ``_avanzar_turno``.
    turno_de: int = -1
    log: EventLog = field(default_factory=EventLog)
    #: El último turno propio cerrado de cada jugador. No se deduce de la
    #: paridad: Viaje Temporal puede dar dos turnos seguidos al mismo jugador.
    ultimos_turnos_cerrados: dict[int, int] = field(default_factory=dict, kw_only=True)
    _next_uid: int = 1
    #: Version de cambios que pueden afectar a Armas/portadores. Game la usa
    #: para no recorrer la mesa en cada accion cuando nada relevante cambio.
    _armas_version: int = 0
    #: F5 (#1046 Sombra Eterea): nombres cuyas habilidades ACTIVADAS no pueden
    #: utilizarse hasta el turno indicado (``hasta_turno``; None = permanente).
    activaciones_prohibidas_por_nombre: list = field(default_factory=list)
    #: F5 (#1002/#1021 Paladin Harker): nombres que no pueden JUGARSE aunque
    #: la fuente haya salido del juego. Cada entrada es ``{"nombre",
    #: "hasta_turno", "jugador", "ambos", "fuente"}``; ``hasta_turno`` None =
    #: permanente. Se consulta en ``Game.jugada_prohibida_por_nombre``.
    prohibiciones_jugar_por_nombre: list = field(default_factory=list)
    #: Nombres de carta que pierden su habilidad en todas las Zonas aunque la
    #: fuente haya salido del juego. Cada entrada es ``{"nombre",
    #: "hasta_turno", "fuente"}``; ``hasta_turno`` None = permanente. Se
    #: consulta en ``continuas._estado_silencio_calc`` y caduca al avanzar turno.
    nombres_sin_habilidad: list = field(default_factory=list)
    #: F5 lote 130 (#1230 Ofrenda a los Abuelos): busquedas por efecto del
    #: turno, en orden de produccion. Cada entrada es ``{"jugador",
    #: "castillo", "numero"}``: ``castillo`` es el PROPIETARIO del Castillo
    #: consultado (``None`` si el paso no fija uno) y ``numero`` cuenta las
    #: busquedas de ese jugador en ESE Castillo en el turno. Se limpia al
    #: empezar cada turno.
    busquedas_este_turno: list = field(default_factory=list)
    #: F5 lote 130 (#1230 Ofrenda a los Abuelos): prevenciones armadas «que
    #: busque» sobre un Castillo. Cada entrada es ``{"jugador", "hasta_turno",
    #: "usadas", "fuente"}``; ``jugador`` es el DUENO del Castillo protegido y
    #: la consume el gancho central del verbo ``buscar``
    #: (``Game.consumir_prevencion_busqueda``). Un solo uso.
    prevenciones_busqueda: list = field(default_factory=list)
    #: F5 lote 132 (#1030 Estaca en el Corazón): permisos TEMPORALES para
    #: activar habilidades de cartas FUERA del juego «como si las controlaras».
    #: Cada entrada es ``{"jugador", "zonas", "coste_max", "n", "usadas",
    #: "hasta_turno", "fuente"}``: ``zonas`` son valores de ``Zone`` y el
    #: ``coste_max`` se mide sobre el coste IMPRESO de la carta.
    permisos_activar_fuera: list = field(default_factory=list)
    #: F4 D.COSTE (#098 Clamor de los Justos): recargos de coste TEMPORALES.
    #: Cada entrada es ``{"tipo", "n", "ambito", "jugador", "turno"}``; se
    #: consultan al calcular el coste adicional de jugar una carta de ese tipo
    #: y caducan al terminar el turno en que se concedieron.
    costes_adicionales_temporales: list = field(default_factory=list)
    #: F4 D.COSTE (#037): recargos «afectar a tus Aliados». Cada entrada
    #: ``{"jugador", "n", "hasta_turno"}``; el jugador es el CONTROLADOR
    #: beneficiado y el recargo lo paga su rival hasta ``hasta_turno``.
    recargos_afectar: list = field(default_factory=list)
    #: F4 (#254/#292 Fision Nuclear): proteccion temporal del JUGADOR frente a
    #: efectos de su oponente ("no puedes ser afectado por efectos oponentes").
    #: Cada entrada es {"jugador", "hasta_turno", "fuente"}.
    protecciones_jugador: list = field(default_factory=list)
    #: Fisión Nuclear: (controlador protegido, turno de caducidad, copias).
    protecciones_fision: list = field(default_factory=list, repr=False)
    #: Un pago o rechazo por controlador/efecto; se elimina al cambiar turno.
    decisiones_fision: dict = field(default_factory=dict, repr=False)
    #: #286 Angelus: (marco, verbo) cuyo recargo por acción ya se pagó o rehusó.
    decisiones_recargo_accion: dict = field(default_factory=dict, repr=False)
    #: F4 D.KWTEMP (#070 Danel): "los Talismanes puestos en el Cementerio
    #: este turno no tienen habilidad". ``{"turno", "filtro"}``; vale solo
    #: en el turno en que se concedio.
    cementerio_sin_habilidad: dict | None = None
    #: F4 D.REST (#157 Los Marcados): topes TEMPORALES de bloqueadores. Cada
    #: entrada ``{"jugador", "n", "hasta_turno"}``; ``jugador`` es quien
    #: queda limitado y el tope rige mientras ``turno < hasta_turno``.
    limites_bloqueadores: list = field(default_factory=list)
    #: F5 (#1098 Toque Helado): topes TEMPORALES de atacantes por jugador;
    #: cada entrada es {"jugador", "n", "hasta_turno"}.
    limites_atacantes: list = field(default_factory=list)
    #: Topes TEMPORALES de robos por efectos por turno; cada entrada es
    #: {"jugador", "n", "hasta_turno"}.
    limites_robos_efectos: list = field(default_factory=list)
    #: F5 lote 124 (#1099 Senal de la Bestia): tope TEMPORAL GLOBAL de cartas
    #: que pueden salir de CADA Castillo por Botar/Desterrar en el turno. Cada
    #: entrada es {"n", "hasta_turno"}; no lleva jugador porque el texto no
    #: distingue quien Bota o Destierra, solo el Castillo de origen.
    limites_botar_desterrar_castillo: list = field(default_factory=list)
    #: F5 lote 126 (#1126 Perugia): tope TEMPORAL GLOBAL de cartas jugadas de
    #: CADA tipo por turno. Cada entrada es {"n", "hasta_turno"}; no lleva
    #: jugador porque el texto alcanza a los dos. Se consulta con el
    #: historial de jugadas del jugador que intenta jugar.
    limites_jugadas_por_tipo: list = field(default_factory=list)
    #: F5 lote 127 (#1201 Baobhan-Sith): peajes TEMPORALES para jugar cartas de
    #: un tipo nombrado. Cada entrada es {"tipo", "hasta_turno", "escape",
    #: "fuente"}; el peaje lo paga quien intenta jugar y alcanza a los dos.
    peajes_jugar_por_tipo: list = field(default_factory=list)
    #: Manos descubiertas por un efecto temporal: {"jugador", "hasta_turno",
    #: "fuente"}. Se consulta en ``Game.mano_publica_de``; no oculta Manos.
    manos_publicas_temporales: list = field(default_factory=list)
    #: Entradas en juego que NO son Oro, por turno global. Lo consulta el
    #: limite temporal de entradas no Oro.
    entradas_no_oro_por_turno: dict = field(default_factory=dict)
    #: Entradas en juego que NO son Oro, por ``(turno, jugador)``. Lo
    #: consulta la restriccion continua ``prohibe: "poner_en_juego_no_oro"``.
    entradas_no_oro_por_jugador_turno: dict = field(default_factory=dict)
    entradas_fuera_de_mano_por_jugador_turno: dict = field(default_factory=dict)
    entradas_coste1_por_jugador_turno: dict = field(default_factory=dict)
    prohibiciones_buscar_mirar_mostrar: list = field(default_factory=list)
    recargos_primera_entrada_coste: list = field(default_factory=list)
    reemplazos_cementerio_a_destierro: list = field(default_factory=list)
    protecciones_linea_ataque: list = field(default_factory=list)
    habilidades_activas_en_destierro: list = field(default_factory=list)
    bloqueos_obligados_par: list = field(default_factory=list)
    habilidades_usadas_por_tipo_turno: dict = field(default_factory=dict)
    exhumar_cementerio_hasta_turno: dict = field(default_factory=dict)
    cementerio_aliados_inmune_desterrar_rival_hasta_turno: dict = field(default_factory=dict)
    poner_oro_desde_cementerio_hasta_turno: dict = field(default_factory=dict)
    jugar_tope_castillo_hasta_turno: dict = field(default_factory=dict)
    # Jugador -> turno en que resolvió Liberar Esclavos. Las cuatro
    # facultades terminan al fin de su siguiente turno real.
    liberar_esclavos_hasta_fin_propio: dict = field(default_factory=dict)
    prohibir_jugar_y_poner_hasta_turno: dict = field(default_factory=dict)
    cementerios_silenciados_hasta_turno: int = -1
    tasa_disparadas_hasta_turno: dict = field(default_factory=dict)
    # Jugador afectado -> (jugador que emitió la tasa, monto). El
    # próximo turno se identifica por el jugador real, no por +2.
    tasa_disparadas_hasta_proximo: dict = field(default_factory=dict)
    tasa_habilidades_tipo_hasta_turno: dict = field(default_factory=dict)
    #: Limites temporales de entradas no Oro: {"n", "base", "turno_base",
    #: "hasta_turno"}. ``base`` descuenta lo ya entrado al aplicar el limite.
    limites_entradas_no_oro: list = field(default_factory=list)
    #: Acciones de Oro por efecto realizadas en el turno: clave
    #: ``(turno, jugador, "generar"|"agrupar")`` -> veces.
    acciones_oro_turno: dict = field(default_factory=dict)
    #: F4 edicion 168 (#2072 Animas de Cucao): tipos nombrados cuyas cartas
    #: pierden su habilidad hasta un turno limite.
    tipos_sin_habilidad: list = field(default_factory=list)
    #: F4 edicion 168 (#2072): jugadores que no pueden Botar hasta un turno.
    prohibiciones_botar: list = field(default_factory=list)
    #: Prohibiciones temporales globales de Botar o Desterrar cartas de los
    #: Castillos por efectos (no afecta daño de combate ni costes).
    prohibiciones_botar_desterrar_castillos: list = field(default_factory=list)
    #: F4 edicion 168 (#2184 Plaza de Armas - SP): tipos nombrados cuyas cartas
    #: cuestan un Oro adicional MIENTRAS la fuente siga en juego. Cada entrada
    #: es ``{"tipo", "n", "fuente"}``; la vigencia se comprueba al consultar.
    recargos_por_tipo_nombrado: list = field(default_factory=list)
    #: F4 edicion 168 (#2043 Aun tenemos patria): jugadas de un tipo que no
    #: pueden ser Anuladas por ser la N-esima del turno. Cada entrada es
    #: ``{"jugador", "tipo", "indice", "hasta_turno", "fuente"}``.
    jugadas_no_anulables: list = field(default_factory=list)
    #: Disparadores TEMPORALES concedidos por un efecto. Cada entrada es
    #: ``{"uid", "evento", "clave", "hasta_turno", "fuente"}``; un disparador
    #: declarado con ``temporal: true`` solo se despacha mientras exista una
    #: entrada vigente para su copia, evento y clave.
    disparadores_temporales: list = field(default_factory=list)
    #: Turnos extra programados para el final del turno actual. Cada entrada es
    #: ``{"jugador", "suprimir_dano_rival", "fuente"}``; ``_avanzar_turno`` la
    #: consume conservando el turno del jugador y, si procede, suprime el daño
    #: que recibiría su rival durante ese turno extra.
    turnos_extra: list = field(default_factory=list)
    #: F4 edicion 168 (#2092 Ambrosio O'Higgins): Aliados que no pueden ser
    #: declarados atacantes hasta un turno limite. Cada entrada es
    #: ``{"uid", "hasta_turno", "fuente"}``. Se consulta en
    #: ``continuas.puede_atacar_con``.
    prohibiciones_atacar: list = field(default_factory=list)
    prohibiciones_bloquear: list = field(default_factory=list)
    inmune_dano_directo_hasta_turno: dict = field(default_factory=dict)
    bonus_fuerza_aliados_permanente: dict = field(default_factory=dict)
    tasas_nombre_mientras_fuente: list = field(default_factory=list)
    #: F4 edicion 168 (#2014/#2180 Escarapela Nacional): jugadores que no
    #: pueden poner Oros en juego en su proximo turno. Cada entrada es
    #: ``{"jugador", "hasta_turno", "fuente"}``.
    prohibiciones_poner_oro: list = field(default_factory=list)
    #: F4 edicion 168 (#2111 Chon Chon): historial de busquedas por turno,
    #: para ?si buscaste en el Castillo oponente este turno o el anterior?.
    busquedas_historial: list = field(default_factory=list)
    #: F4 edicion 168 (#2218 Creacion de Temaukel): jugadores que no pueden
    #: Buscar cartas hasta un turno limite. Cada entrada:
    #: ``{"jugador", "hasta_turno", "fuente"}``.
    prohibiciones_buscar: list = field(default_factory=list)
    #: F4 edicion 168 (#2146 Huaso Bueras): prohibiciones temporales globales
    #: de jugar cartas de un coste impreso concreto hasta ``hasta_turno``.
    #: Cada entrada: ``{"coste", "hasta_turno", "fuente", "jugador"}``.
    prohibiciones_jugar_coste: list = field(default_factory=list)
    #: F4 edicion 168 (#2249 Terremoto): peajes temporales por declarar
    #: atacante a un Aliado concreto hasta ``hasta_turno``.
    #: Cada entrada: ``{"uid", "identidad", "accion", "n", "hasta_turno", "fuente"}``.
    peajes_atacar: list = field(default_factory=list)
    #: F4 edicion 168 (#2218 Creacion de Temaukel): jugadores que no pueden
    #: Robar cartas por efectos hasta un turno limite (no bloquea el robo
    #: natural de Fase Final). Cada entrada: ``{"jugador", "hasta_turno", "fuente"}``.
    prohibiciones_robar_efectos: list = field(default_factory=list)
    #: F4 oleada 3 / D.AURA2 (#107 Tercer Sello): AURAS GLOBALES TEMPORALES.
    #: A diferencia de una continua normal, que vive en una carta y desaparece
    #: con ella, esta regla vive en el ESTADO y alcanza por igual a los Aliados
    #: que ya estan en juego y a los que ENTRAN despues («los Aliados que estan
    #: o entren en juego»), que es justo lo que ``modificar_fuerza(todas)`` no
    #: puede dar: ese verbo escribe el modificador en las cartas que existen
    #: AHORA y una carta que entra luego no lo hereda.
    #: Cada entrada es ``{"jugador", "turno", "fuerza",
    #: "bloquea_disparo_fuerza", "ambito", "fuente"}``: ``fuerza`` se suma a la
    #: Fuerza efectiva de los Aliados EN JUEGO (``Game.fuerza_efectiva``) y
    #: ``bloquea_disparo_fuerza`` es el umbral de Fuerza con el que el Aliado no
    #: puede disparar sus habilidades (``continuas.puede_disparar_habilidades``);
    #: ``None`` = no bloquea. Caduca al comenzar el proximo turno de ``jugador``
    #: (``expirar_efectos_comienzo_turno``).
    #: F4 #160 Martires usa la misma lista para una regla de DURACION DE FASE:
    #: ``{"jugador", "turno", "prohibe_jugar", "prohibe_activar",
    #: "duracion": "fin_batalla", "fuente"}``. Se consulta en
    #: ``continuas.prohibicion_global`` y caduca al entrar en la Fase
    #: Final (``expirar_reglas_batalla``), no al cambiar de turno.
    #: F4 lote K (#135 Despertar de Behemot): la misma entrada con
    #: ``"duracion": "fin_turno"`` y ``"alcance": "controlador"``; caduca en el
    #: paso c (``expirar_reglas_turno``).
    reglas_globales_temporales: list = field(default_factory=list)
    #: F5 lote 116 (#1039 Rey de los Locolicos): «el proximo Talisman que
    #: juegues este turno reduce su coste en un Oro, hasta un minimo de 1 y no
    #: puede ser Anulado». El Talisman no existe cuando se resuelve el ETB, asi
    #: que no se marca una copia: el bono es de UN SOLO USO y vive aqui. Lo lee
    #: ``Game.coste_efectivo`` (B1) y el marco de la jugada (inmunidad de
    #: anulacion); lo consume ``Game._jugar_carta`` al pagar el primer Talisman
    #: del turno. Entrada: ``{"jugador", "reduccion", "minimo", "no_anulable",
    #: "hasta_turno", "fuente"}``.
    bonos_proximo_talisman: list = field(default_factory=list)
    #: F4 D.MOSTRAR (#301 Escritura Sagrada): PERMISO TEMPORAL para jugar
    #: cartas reveladas del Castillo propio. Cada entrada es
    #: ``{"jugador", "owner", "uid", "identidad", "turno", "coste_min",
    #: "fuente"}``: el permiso vale solo en el turno en que se concedio, solo
    #: para esa copia concreta (``identidad``) y mientras siga en el Castillo.
    #: No crea una zona nueva ni saca la carta del mazo: la jugada es ordinaria
    #: y paga su coste (``Game.permiso_jugar_castillo``).
    permisos_jugar_castillo: list = field(default_factory=list)
    #: E.ESCRITURA (#301): castillos abiertos dinamicamente este turno.
    castillos_abiertos: list = field(default_factory=list)
    #: Secuencia monotónica de identidades de copia dentro de esta partida.
    _siguiente_identidad_copia: int = 1
    #: Sello no adivinable para las capacidades privadas de Mirar.
    _sello_contexto_mirar: object = field(
        default_factory=object, repr=False, compare=False, init=False,
    )
    ganador: int | None = None
    duelo_nulo: bool = False

    @property
    def terminada(self) -> bool:
        """Un juego puede concluir sin ganador por pérdidas simultáneas."""
        return self.duelo_nulo or (self.ganador is not None)

    #: True cuando la Guerra de Talismanes ya no puede continuar.
    guerra_terminada: bool = False
    #: Cesiones de prioridad consecutivas (regla anti-loop del DAR C3).
    pases_consecutivos: int = 0
    #: D.MOMENTOS: ventana abierta al comienzo de una fase (``vigilia_inicio``,
    #: ``agrupacion_propia``, ``bloqueo``, ...). Mientras no sea ``None``, las
    #: acciones legales del jugador con el turno son solo las compatibles con
    #: ese momento más «cerrar ventana»; la fase continúa después.
    ventana_fase: str | None = None
    #: D.MOMENTOS (#086 Elias, AMB-127): jugador al que pertenece la ventana de
    #: fase abierta. ``None`` = el jugador del turno (contrato historico); el
    #: rival solo la abre si una carta declara un momento de defensa
    #: (``bloqueo_defensor``). Decide quien puede actuar y cerrarla.
    ventana_fase_jugador: int | None = None
    #: Ventanas de fase ya abiertas en el turno (``clave:TP:jugador``); evita
    #: reabrir la misma tras cerrarla. Se limpia al cambiar de turno.
    ventanas_fase_hechas: set = field(default_factory=set, repr=False)
    #: D.CONTROL: controles «por el turno» que vuelven a su controlador en el
    #: paso c. Cada entrada: ``{uid, controlador_original, controlador_temporal,
    #: identidad}``. Si la carta salió del juego o cambió de copia, se descarta.
    devoluciones_control: list = field(default_factory=list, repr=False)
    #: Quien tiene la prioridad en la Guerra de Talismanes. -1 = sin fijar
    #: (se lee como el dueno del turno). Solo la Guerra la hace distinta de
    #: ``turno_de``; ``activo`` nunca se intercambia con ella (ECL-004 Q2).
    prioridad: int = -1
    #: Ver `__post_init__`: RNG propio para los barajados internos del estado.
    rng: Rng | None = None
    #: F3 etapa 2: «el proximo Aliado o Totem que entre en juego bajo el control
    #: de tu oponente entra sin habilidad» (#193). Cada entrada es un dict
    #: ``{"controlador", "tipos", "fuente", "jugador"}``; ``GameState.mover`` la
    #: consume al entrar la carta, ANTES de que nadie capture su ETB.
    entradas_sin_habilidad: list = field(default_factory=list, repr=False)
    #: F4 oleada 3 (D.KWTEMP): ``uid -> (flags, fuente)`` de las cartas que
    #: «entran en juego con Furia» (#095, #113). Se consume en ``mover`` al
    #: entrar la copia, ANTES de capturar su ETB; cualquier otro cambio de zona
    #: de esa UID (jugada anulada, etc.) lo descarta.
    keywords_al_entrar: dict = field(default_factory=dict, repr=False)
    #: ``uid -> (delta_fuerza, fuente)`` para cartas que entran en juego
    #: con modificador permanente de Fuerza. Se consume en ``mover`` al entrar.
    fuerza_al_entrar: dict = field(default_factory=dict, repr=False)
    #: F4 edicion 168 (#2237 Behemot): cartas jugadas con «en la Fase Final,
    #: Barajalo». Se consume al entrar en juego (o se descarta si es Anulada).
    barajar_ff_al_entrar: dict = field(default_factory=dict, repr=False)
    _cb_barajar_ff: Any = field(default=None, repr=False)
    #: Optimizacion de ``continuas.silenciada``: se pone a True (y ya no se baja)
    #: la primera vez que se registra un efecto de silencio en alguna carta. Sin
    #: efectos de silencio ni declaraciones que silencien, ninguna carta puede
    #: haber perdido su habilidad y la consulta es O(1).
    _silencio_posible: bool = field(default=False, repr=False, compare=False)
    # FAQ Titanes: continuas que ya silenciaban una Terminal al agruparse.
    # Solo se guarda para la copia recién trasladada (no es un silencio nuevo).
    _silenciadores_terminal_agrupada: dict[int, frozenset] = field(
        default_factory=dict, repr=False)
    #: F4 D.FUERZA (E.MARCAJUSTOS, CP-089): ordinal del turno en el que se
    #: resolvio una Marca de los Justos; rige solo mientras ``turno`` coincida.
    marca_justos_turno: int = field(default=-1, repr=False, compare=False)
    marca_justos_orden: int = field(default=0, repr=False, compare=False)
    #: ECL-026 P6: salidas de Armas enviadas al Cementerio por quedarse sin
    #: portador (conversion o su expiracion); ``Game`` las despacha.
    salidas_armas_pendientes: list = field(
        default_factory=list, repr=False, compare=False)
    #: Referencia debil al ``Game`` (la fija ``Game.__init__``): el predicado
    #: ``puede_salir_del_juego`` necesita las continuas y el silencio.
    _juego: object = field(default=None, repr=False, compare=False)
    _siguiente_orden_entrada: int = field(default=1, repr=False, compare=False)
    #: F4 edicion 168 (#2223 Ta Kona): efectos diferidos al final de la Batalla
    #: Mitológica actual y contador de Batallas Mitológicas adicionales este turno.
    efectos_fin_batalla: list = field(default_factory=list, repr=False, compare=False)
    #: FAQ Imperio 01-05-2026 (Vudu #1232): efectos resueltos a concluir
    #: en C. Tupla (turno, jugador, id de marco, UID publico de fuente).
    vudu_final_pendientes: list[tuple[int, int, int, int]] = field(
        default_factory=list, repr=False)
    batallas_extra_pendientes: int = field(default=0, repr=False, compare=False)
    #: Marcas temporales por turno para jugar sin coste la primera carta
    #: botada con un nombre determinado (dict: turno, beneficiario, objetivo,
    #: nombre, usada, fuente).
    jugar_primera_botada_nombre: list = field(
        default_factory=list, repr=False, compare=False)
    #: Ultima carta efectivamente movida al Castillo por ``barajar`` en este
    #: turno: ``(turno, uid, nombre_norm)`` o ``None``.
    _ultima_barajada_efecto: Any = field(default=None, repr=False, compare=False)

    def __post_init__(self) -> None:
        if self.turno_de == -1:
            self.turno_de = self.activo
        for jugador in self.jugadores:
            for inst in jugador.todas():
                self.identidad_copia(inst)
        #: RNG del ESTADO, para los barajados que ocurren DENTRO de el (el
        #: arrastre de Armas al Castillo). El `Game` tiene el suyo para las
        #: decisiones de los efectos; este es aparte a proposito, para que
        #: barajar un mazo por un arrastre no gaste el azar que le tocaba a un
        #: efecto posterior. Sin esto, `mover` no tendria como barajar.
        if self.rng is None:
            self.rng = Rng(0)

    def quien_tiene_prioridad(self) -> int:
        """Jugador con la prioridad de la Guerra (por defecto, el del turno)."""
        if type(self.prioridad) is int and 0 <= self.prioridad < len(self.jugadores):
            return self.prioridad
        return self.turno_de

    # -- acceso ------------------------------------------------------
    def jugador(self, i: int) -> PlayerState:
        return self.jugadores[i]

    def rival(self, i: int) -> int:
        return 1 - i

    def nuevo_uid(self) -> int:
        self._next_uid += 1
        return self._next_uid - 1

    def identidad_copia(self, inst: CardInst) -> int:
        """Devuelve una identidad estable hasta el próximo cambio de zona.

        Algunas fixtures agregan cartas a las colecciones después de construir
        GameState; por eso la identidad también se asigna de forma perezosa. El
        token se renueva al completar cualquier transición real de zona. La
        ruta común es ``mover()``; Robo, Botar/daño y Agrupar también lo hacen
        porque actualizan sus colecciones directamente. Reordenar dentro de una
        zona, como el Castillo, conserva la identidad.
        """
        identidad = inst.identidad_copia
        if identidad is None:
            identidad = self._siguiente_identidad_copia
            self._siguiente_identidad_copia += 1
            inst.identidad_copia = identidad
        elif type(identidad) is not int or identidad < 1:
            raise ErrorDeInvariante(
                f"identidad de copia inválida para UID {inst.uid}: {identidad!r}"
            )
        else:
            self._siguiente_identidad_copia = max(
                self._siguiente_identidad_copia, identidad + 1,
            )
        return identidad

    def _renovar_identidad_copia(
        self, inst: CardInst, *, conserva_control_temporal: bool = False,
    ) -> int:
        """Renueva el token; un traslado en mesa puede conservar el préstamo."""
        anterior = inst.identidad_copia
        identidad = self._siguiente_identidad_copia
        self._siguiente_identidad_copia += 1
        inst.identidad_copia = identidad
        self._silenciadores_terminal_agrupada.pop(inst.uid, None)
        if conserva_control_temporal and anterior is not None:
            # Cambio de copia para objetivos/usos no equivale a salir del
            # juego. Solo sigue vigente el préstamo de la copia que se movió
            # entre zonas en juego sin cambiar de controlador.
            for devolucion in self.devoluciones_control:
                if (devolucion["uid"] == inst.uid
                        and devolucion["identidad"] == anterior
                        and devolucion["controlador_temporal"] == inst.controller):
                    devolucion["identidad"] = identidad
        # F3 etapa 0 / ECL-008 P1: los efectos con duracion sobreviven a un
        # cambio de zona DENTRO del juego (aunque la copia sea nueva) y se
        # purgan al salir del juego. Todas las rutas de cambio de zona renuevan
        # la identidad aqui y fijan antes ``inst.zona``, asi que este es el
        # punto unico de purga.
        if inst.efectos_temporales:
            if not inst.zona.en_juego:
                inst.efectos_temporales.clear()
                inst.orden_anexion = 0
            else:
                # ECL-029 P7: un silencio puesto en el Cementerio (#300) dura
                # mientras la carta siga allí; cualquier cambio de zona lo
                # termina (la copia nueva no lo hereda, 08:102-104).
                inst.efectos_temporales[:] = [
                    e for e in inst.efectos_temporales
                    if not e.datos.get("fuera_de_juego")]
        elif not inst.zona.en_juego:
            inst.orden_anexion = 0
        return identidad

    # -- efectos temporales (F3 etapa 0) --------------------------------
    def agregar_efecto_temporal(
        self, inst: CardInst, clave: str, *, fuente: int | None = None,
        expiracion: str = EXP_FIN_TURNO, jugador: int | None = None,
        **datos,
    ) -> EfectoTemporal:
        """Agrega un efecto con duracion a ESTA copia y lo devuelve.

        ``EXP_PROXIMO_TURNO`` necesita beneficiario: por defecto el controlador
        de la carta.
        """
        self._armas_version += 1
        if expiracion not in EXPIRACIONES:
            raise ErrorDeInvariante(f"expiración de efecto inválida: {expiracion!r}")
        if expiracion in (EXP_PROXIMO_TURNO, EXP_FIN_PROXIMO_PROPIO):
            if jugador is None:
                jugador = inst.controller
            if type(jugador) is not int or not 0 <= jugador < len(self.jugadores):
                raise ErrorDeInvariante(
                    "un efecto 'hasta el próximo turno' requiere un beneficiario válido"
                )
            if expiracion == EXP_FIN_PROXIMO_PROPIO:
                datos["creado_en_turno"] = self.turno
        orden = self._siguiente_orden_entrada
        self._siguiente_orden_entrada += 1
        efecto = EfectoTemporal(
            clave=clave, fuente=fuente, expiracion=expiracion,
            jugador=jugador, datos=dict(datos), orden=orden,
        )
        inst.efectos_temporales.append(efecto)
        if clave in (EFECTO_SILENCIO, EFECTO_SILENCIO_NOMBRE):
            self._silencio_posible = True
        return efecto

    def _todas_con_efectos(self):
        for j in self.jugadores:
            for c in j.todas():
                if c.efectos_temporales:
                    yield c

    def _expirar_efectos(self, vence) -> None:
        """Quita de cada copia los efectos que ``vence(efecto)`` da por vencidos.

        F3 etapa 7A (CP-074, ECL-008 D4): si el vencimiento cambia el tipo de
        una carta EN JUEGO (expira una conversion) y su zona no es la de su tipo
        recuperado, se reubica como CP-071 pero en sentido inverso, sin ETB ni
        salida. Las Armas de un Aliado que deja de serlo van al Cementerio. Se
        reubica DESPUES de quitar todos los efectos vencidos.
        """
        cambios: list[tuple[CardInst, CardType, tuple | None]] = []
        sin_concesion: list[CardInst] = []
        hubo_vencimiento = False
        for c in self._todas_con_efectos():
            # Oro de prueba (def_id < 0): no tiene tipo impreso que recuperar.
            real = c.def_id >= 0
            antes = self.tipo_efectivo(c) if real else None
            tenia = len(conversiones_con_habilidad(c))
            copia_efectos = tuple(c.efectos_temporales)
            nuevos = [e for e in copia_efectos if not vence(e)]
            if len(nuevos) != len(c.efectos_temporales):
                hubo_vencimiento = True
            c.efectos_temporales[:] = nuevos
            if real and c.zona.en_juego and self.tipo_efectivo(c) is not antes:
                anterior_nu=next((e.datos.get("nugalahad_portador") for e in reversed(copia_efectos)
                    if e.clave==EFECTO_CONVERSION and e not in nuevos
                    and "nugalahad_portador" in e.datos),None)
                cambios.append((c,antes,anterior_nu))
            if tenia and len(conversiones_con_habilidad(c)) != tenia:
                sin_concesion.append(c)
        if hubo_vencimiento:
            # MD-PA D07/F08: el vencimiento puede cambiar la capacidad o la
            # silenciacion de un portador; la revalidacion de Armas no puede
            # saltarse por cache de version.
            self._armas_version += 1
        for c, antes, nu_portador in cambios:
            self._reubicar_tras_expirar_conversion(c, antes, nu_portador=nu_portador)
        # F3 etapa 7B: al expirar una concesion se retiran las disparadas
        # concedidas del registro (el Game las vuelve a derivar de la carta).
        cb = getattr(self, "_callback_concesion_cambia", None)
        if cb is not None:
            for c in sin_concesion:
                cb(c)

    def _reubicar_tras_expirar_conversion(
        self, inst: CardInst, anterior: CardType, *, nu_portador: tuple | None = None,
    ) -> None:
        tipo = self.tipo_efectivo(inst)
        zona_antes = inst.zona
        if anterior is CardType.ALIADO and tipo is not CardType.ALIADO:
            self._enviar_armas_sin_portador(inst)
        if anterior is CardType.ARMA and tipo is not CardType.ARMA:
            for _j in self.jugadores:
                for _z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE):
                    for _portador in _j.zona(_z):
                        if inst.uid in _portador.armas:
                            _portador.armas.remove(inst.uid)
                            self._armas_version += 1
        if inst.zona not in self._ZONAS_DE_TIPO[tipo]:
            entrada = inst.turno_entrada_juego
            self.mover(inst, self._ZONA_DE_TIPO[tipo],
                       razon="conversion_expira", controlador=inst.controller)
            inst.turno_entrada_juego = entrada
        if tipo is CardType.ARMA and nu_portador is not None:
            # FAQ Titanes: el Arma de Nu-Galahad vuelve a su portador original
            # si permanece y puede portarla. No es jugar ni una nueva entrada.
            juego=self._juego() if callable(self._juego) else self._juego
            p=next((j.find(nu_portador[0]) for j in self.jugadores
                    if j.find(nu_portador[0]) is not None), None)
            puede=(juego is not None and p is not None and p.zona.en_juego
                   and p.orden_entrada==nu_portador[1] and inst.controller in (0,1)
                   and p in juego._portadores_legales_arma(inst.controller,inst))
            if puede:
                if inst.uid not in p.armas:
                    p.armas.append(inst.uid)
                    self._armas_version+=1
            elif p is not None:
                self._enviar_arma_sin_portador(p,inst,"arma_sin_portador")
            else:
                previo=inst.controller
                self.mover(inst,Zone.CEMENTERIO,razon="arma_sin_portador")
                self.salidas_armas_pendientes.append({"inst":inst,"razon":"arma_sin_portador",
                    "controlador_previo":previo,"portador_previo":nu_portador[0]})
        self.log.add("conversion_expira", inst.controller, carta=inst.uid,
                     nombre=self.nombre_de(inst), de_tipo=anterior.value,
                     a_tipo=tipo.value, zona_antes=zona_antes.value,
                     zona=inst.zona.value)
        # CP-074: solo auditoria, una vez por expiracion efectiva.
        self.log.registrar_criterio_provisional_aplicado(
            "CP-074", "2026-10-18",
            "CONVERSION-TEMPORAL-EXPIRA-RECUPERA-TIPO-Y-ZONA",
            destinatarios=(), solo_auditoria=True,
            jugador_aplicacion=inst.controller,
        )

    def permiso_liberar_esclavos(self, jugador: int, legado: dict) -> bool:
        return (jugador in self.liberar_esclavos_hasta_fin_propio
                or legado.get(jugador, -1) >= self.turno)

    def expirar_efectos_fin_turno(self) -> None:
        """Al final del turno vencen los efectos de duracion «hasta la Fase Final»."""
        if self.liberar_esclavos_hasta_fin_propio.get(self.turno_de, self.turno) < self.turno:
            self.liberar_esclavos_hasta_fin_propio.pop(self.turno_de, None)
        # E.ESCRITURA (#301): al terminar el turno se baraja el Castillo abierto.
        rng = self.rng or Rng(0)
        for entrada in list(self.castillos_abiertos):
            if entrada.get("turno") != self.turno:
                continue
            self.barajar_castillo(
                entrada["owner"], rng, razon="escritura_sagrada_fin_turno")
            self.log.add("barajar_castillo", entrada["jugador"],
                         castillo=entrada["owner"],
                         razon="escritura_sagrada_fin_turno")
        self.castillos_abiertos[:] = [
            e for e in self.castillos_abiertos if e.get("turno") != self.turno]
        self._expirar_efectos(
            lambda e: e.expiracion == EXP_FIN_TURNO
            or (e.expiracion == EXP_FIN_PROXIMO_PROPIO
                and self.turno_de == e.jugador
                and e.datos.get("creado_en_turno", self.turno) < self.turno)
            or (e.expiracion == EXP_TURNO_ORDINAL
                and e.datos.get("hasta_turno", -1) <= self.turno))
        # F4 D.DANO 1C: supresiones del daño recibido. Las de fin de turno y las
        # de ordinal («este y el siguiente turno») vencen en el paso c.
        for j in self.jugadores:
            j.supresiones_dano[:] = [
                s for s in j.supresiones_dano
                if not (s.get("hasta") == "fin_turno"
                        or (s.get("hasta") == "turno_ordinal"
                            and s.get("hasta_turno", -1) <= self.turno))
            ]

    def suprimir_dano(
        self, jugador: int, *, via: str = "todo", hasta: str = "fin_turno",
        hasta_turno: int | None = None, fuente: int | None = None,
    ) -> dict:
        """«No recibes (ese) daño»: registra una supresion del daño RECIBIDO.

        D.DANO 1C. ``via``: ``combate`` (solo daño de combate), ``directo``
        (solo el Botar de un efecto) o ``todo``. ``hasta``: ``fin_turno`` (paso
        c), ``inicio_turno_propio`` (paso 1 de la Agrupacion del jugador) o
        ``turno_ordinal`` (hasta el final del turno ``hasta_turno``, para «este
        y el siguiente turno»). No es una respuesta: no abre Paso D.
        """
        if type(jugador) is not int or not 0 <= jugador < len(self.jugadores):
            raise ErrorDeInvariante(f"jugador inválido en suprimir_dano: {jugador!r}")
        if via not in ("combate", "directo", "todo"):
            raise ErrorDeInvariante(f"vía de supresión no válida: {via!r}")
        if hasta not in ("fin_turno", "inicio_turno_propio", "turno_ordinal"):
            raise ErrorDeInvariante(f"duración de supresión no válida: {hasta!r}")
        if hasta == "turno_ordinal" and type(hasta_turno) is not int:
            raise ErrorDeInvariante(
                "la supresión por turno ordinal requiere `hasta_turno` entero")
        entrada = {"via": via, "hasta": hasta, "hasta_turno": hasta_turno,
                   "turno": self.turno, "fuente": fuente}
        self.jugadores[jugador].supresiones_dano.append(entrada)
        self.log.add("dano_suprimido", jugador, via=via, hasta=hasta,
                     hasta_turno=hasta_turno, fuente=fuente)
        return entrada

    def dano_suprimido(self, jugador: int, via: str) -> bool:
        """¿El daño ``via`` que iba a recibir ``jugador`` está suprimido? PURA."""
        for s in self.jugadores[jugador].supresiones_dano:
            if s.get("via") in ("todo", via):
                return True
        return False

    def expirar_efectos_comienzo_turno(self, jugador: int) -> None:
        """Al comenzar el turno de ``jugador`` vencen sus «hasta tu próximo turno»."""
        # Furia de Titán: expira de forma definitiva al primer turno
        # posterior de su dueño, aunque no haya alternancia entre turnos.
        self.protecciones_linea_ataque[:] = [
            regla for regla in self.protecciones_linea_ataque
            if not (regla.get("duracion") == "proximo_turno"
                    and regla.get("dueno_efecto") == jugador
                    and self.turno > int(regla.get("turno_activacion", -1)))
        ]
        self._expirar_efectos(
            lambda e: e.expiracion == EXP_PROXIMO_TURNO and e.jugador == jugador)
        # F4 oleada 3 (#107 Tercer Sello): las auras GLOBALES temporales caducan
        # al comenzar el proximo turno de QUIEN las creo («hasta tu proximo
        # turno»), no al final del turno en que se resolvieron. Asi siguen
        # vigentes durante todo el turno del rival, que es lo que el texto pide.
        self.reglas_globales_temporales[:] = [
            r for r in self.reglas_globales_temporales
            if r.get("jugador") != jugador
        ]
        # D.DANO 1C: «hasta tu próximo turno» para el daño recibido.
        self.jugadores[jugador].supresiones_dano[:] = [
            s for s in self.jugadores[jugador].supresiones_dano
            if s.get("hasta") != "inicio_turno_propio"
        ]

    def expirar_reglas_batalla(self) -> None:
        """Concluyen las reglas globales que duran «el resto de la Batalla».

        #160 Mártires: «Cuando ataque, no se pueden utilizar habilidades ni
        jugar cartas por el resto de la Batalla Mitológica». La duración no es
        un turno sino un tramo de fase, así que no puede colgar de
        ``expirar_efectos_comienzo_turno``: se retiran al entrar en la Fase
        Final, que es el punto en que la Batalla Mitológica ha terminado por
        cualquiera de sus caminos (``Game._resolver_no_decision``).
        """
        self.reglas_globales_temporales[:] = [
            r for r in self.reglas_globales_temporales
            if r.get("duracion") != "fin_batalla"
        ]

    def expirar_reglas_turno(self) -> None:
        """Concluyen las reglas globales que duran "el resto del turno".

        #135 Despertar de Behemot (F4 lote K, AMB-174): caduca en el paso c de
        la Fase Final, el mismo cierre en que vencen los efectos de fin de
        turno; asi cubre tambien la Fase Final libre y no alcanza al turno
        siguiente.
        """
        self.reglas_globales_temporales[:] = [
            r for r in self.reglas_globales_temporales
            if r.get("duracion") != "fin_turno"
        ]
        # F5 lote 116 (#1039): los bonos «este turno» caducan con el.
        self.expirar_bonos_proximo_talisman()
        # F4 edicion 168 (#2075 Cruzar la Cordillera): los peajes con duracion
        # «hasta el final de tu proximo turno» vencen en el paso c de ese turno.
        self.peajes_jugar_por_tipo[:] = [
            entrada for entrada in self.peajes_jugar_por_tipo
            if not (entrada.get("expira_fin_turno")
                    and int(entrada.get("hasta_turno", 0)) <= self.turno)
        ]
        # F4 edicion 168 (#2146 Huaso Bueras / #2249 Terremoto): purga entradas
        # que vencen antes del turno siguiente (``st.turno + 1 >= hasta_turno``).
        self.prohibiciones_jugar_coste[:] = [
            entrada for entrada in self.prohibiciones_jugar_coste
            if int(entrada.get("hasta_turno", 0)) > self.turno + 1
        ]
        self.peajes_atacar[:] = [
            entrada for entrada in self.peajes_atacar
            if int(entrada.get("hasta_turno", 0)) > self.turno + 1
        ]

    def expirar_bonos_proximo_talisman(self) -> None:
        """Caducan los bonos de «el proximo Talisman ... este turno» (#1039).

        Se llama desde ``expirar_reglas_turno`` (paso c): el bono vale solo en
        el turno en que se creo.
        """
        self.bonos_proximo_talisman[:] = [
            b for b in self.bonos_proximo_talisman
            if b.get("hasta_turno", 0) > self.turno
        ]

    def consumir_bono_proximo_talisman(
        self, jugador: int, *, tipo: str = "talisman",
        coste_impreso: int | None = None,
    ) -> dict | None:
        """Retira o descuenta un uso del bono de proximas jugadas (#1039, #2032)."""
        for i, bono in enumerate(self.bonos_proximo_talisman):
            if bono.get("jugador") != jugador:
                continue
            if bono.get("hasta_turno", 0) <= self.turno:
                continue
            if bono.get("tipo", "talisman") != tipo:
                continue
            cmin = bono.get("coste_min")
            if type(cmin) is int and (
                    type(coste_impreso) is not int or coste_impreso < cmin):
                continue
            restantes = int(bono.get("usos", 1)) - 1
            if restantes > 0:
                bono["usos"] = restantes
                return dict(bono)
            return self.bonos_proximo_talisman.pop(i)
        return None

    def silenciar(
        self, inst: CardInst, *, fuente: int | None = None,
        expiracion: str = EXP_FIN_TURNO, jugador: int | None = None,
        fuera_de_juego: bool = False, hasta_turno: int | None = None,
    ) -> EfectoTemporal:
        """La copia pierde su habilidad (F3 etapa 1; ECL-008 D1, DAR 7.1).

        Efecto de INSTANCIA con duracion: la carta se queda sin caja de texto
        (continuas, activadas, disparadas, keywords y habilidades concedidas)
        hasta que expire o salga del juego (D13.4). No revierte nada ya resuelto.
        La proteccion «no puede perder su habilidad» la aplica el verbo
        (``efectos.perder_habilidad``) y, de forma derivada,
        ``continuas.silenciada``.
        """
        if fuera_de_juego:
            # ECL-029 P7: carta en el Cementerio (#300); ``fuera_de_juego``
            # lo purga ``_renovar_identidad_copia`` al cambiar de zona.
            return self.agregar_efecto_temporal(
                inst, EFECTO_SILENCIO, fuente=fuente, expiracion=expiracion,
                jugador=jugador, fuera_de_juego=True,
                **({"hasta_turno": hasta_turno} if hasta_turno is not None else {}),
            )
        return self.agregar_efecto_temporal(
            inst, EFECTO_SILENCIO, fuente=fuente, expiracion=expiracion,
            jugador=jugador,
            **({"hasta_turno": hasta_turno} if hasta_turno is not None else {}),
        )

    def programar_silencio_solo_siguiente_turno(
        self, inst: CardInst, *, fuente: int | None = None,
        jugador: int | None = None,
    ) -> None:
        """Afecta solo la copia vigente, sin silenciarla en el turno actual."""
        ordinal = self.turno + 1
        self.agregar_efecto_temporal(
            inst, EFECTO_SILENCIO_SOLO_SIGUIENTE_TURNO, fuente=fuente,
            expiracion=EXP_TURNO_ORDINAL, jugador=jugador,
            desde_turno=ordinal, hasta_turno=ordinal,
        )
        self.log.add("silencio_programado", jugador, carta=inst.uid,
                     fuente=fuente, desde_turno=ordinal, hasta_turno=ordinal)

    def activar_silencios_solo_siguiente_turno(self) -> None:
        """Inicia efectos resueltos, antes de agrupar y sin reabrir una respuesta."""
        for inst in tuple(self._todas_con_efectos()):
            for e in tuple(inst.efectos_temporales):
                if (e.clave != EFECTO_SILENCIO_SOLO_SIGUIENTE_TURNO
                        or e.datos.get("desde_turno") != self.turno):
                    continue
                inst.efectos_temporales.remove(e)
                if not inst.zona.en_juego:
                    continue
                sil = self.silenciar(inst, fuente=e.fuente, jugador=e.jugador)
                sil.datos["origen"] = "perder_habilidad"
                self.log.add("perder_habilidad", e.jugador, carta=inst.uid,
                             nombre=self.nombre_de(inst), duracion="solo_siguiente_turno",
                             fuente=e.fuente, copias=False)

    def registrar_entrada_sin_habilidad(
        self, *, controlador: int, tipos: tuple, fuente: int | None = None,
        jugador: int | None = None, expiracion: str = EXP_PROXIMO_TURNO,
    ) -> dict:
        """«El proximo [tipos] que entre en juego bajo el control de ``controlador``
        entra sin habilidad hasta el comienzo del proximo turno de ``jugador``».

        Solo se registra; se consume en ``mover`` al entrar la carta (antes de
        capturar su ETB). ``jugador`` es el beneficiario del plazo (por defecto
        el propio controlador de la carta que entra: «su proximo turno»).
        """
        if type(controlador) is not int or not 0 <= controlador < len(self.jugadores):
            raise ErrorDeInvariante("controlador inválido en entrada sin habilidad")
        tipos = tuple(tipos)
        if not tipos or any(not isinstance(t, CardType) for t in tipos):
            raise ErrorDeInvariante("tipos inválidos en entrada sin habilidad")
        pendiente = {
            "controlador": controlador, "tipos": tipos, "fuente": fuente,
            "jugador": controlador if jugador is None else jugador,
        }
        if expiracion == EXP_FIN_TURNO:
            pendiente["expiracion"] = EXP_FIN_TURNO
        elif expiracion != EXP_PROXIMO_TURNO:
            raise ErrorDeInvariante("expiración inválida en entrada sin habilidad")
        self.entradas_sin_habilidad.append(pendiente)
        return pendiente

    def registrar_keywords_al_entrar(
        self, uid: int, flags: int, *, fuente: int | None = None,
    ) -> None:
        """«Esa carta entra en juego con [keywords]» (D.KWTEMP, #095 / #113).

        Registra, para la UID de la carta que se va a jugar, las palabras clave
        con las que entrara. ``mover`` las aplica como efecto permanente de la
        copia al entrar en juego (antes de su ETB) y descarta el registro en
        cualquier otro cambio de zona de esa UID.
        """
        if type(uid) is not int or type(flags) is not int or flags <= 0:
            raise ErrorDeInvariante("registro de keywords al entrar no valido")
        self.keywords_al_entrar[uid] = (flags, fuente)

    def registrar_fuerza_al_entrar(
        self, uid: int, delta: int, *, fuente: int | None = None,
    ) -> None:
        """Registra un bono/penalización permanente de Fuerza al entrar en juego."""
        if type(uid) is not int or type(delta) is not int or delta == 0:
            raise ErrorDeInvariante("registro de fuerza al entrar no valido")
        prev_delta, _prev_f = self.fuerza_al_entrar.get(uid, (0, None))
        self.fuerza_al_entrar[uid] = (prev_delta + delta, fuente)

    def _aplicar_keywords_al_entrar(self, inst: CardInst, entra: bool) -> None:
        pend_ff = self.barajar_ff_al_entrar.pop(inst.uid, None)
        if pend_ff is not None and entra and self._cb_barajar_ff is not None:
            self._cb_barajar_ff(inst, pend_ff)
        pend_f = self.fuerza_al_entrar.pop(inst.uid, None)
        if pend_f is not None and entra:
            delta_f, fuente_f = pend_f
            if delta_f:
                self.agregar_efecto_temporal(
                    inst, EFECTO_FUERZA, fuente=fuente_f,
                    expiracion=EXP_PERMANENTE, delta=delta_f,
                )
                self.log.add("fuerza_al_entrar", inst.controller,
                             carta=inst.uid, nombre=self.nombre_de(inst),
                             delta=delta_f, fuente=fuente_f)
        pend = self.keywords_al_entrar.pop(inst.uid, None)
        if pend is None or not entra:
            return
        flags, fuente = pend
        self.agregar_efecto_temporal(
            inst, EFECTO_KEYWORDS, fuente=fuente, expiracion=EXP_PERMANENTE,
            flags=flags,
        )
        self.log.add("keyword_al_entrar", inst.controller, carta=inst.uid,
                     nombre=self.nombre_de(inst), flags=flags, fuente=fuente)

    def asignar_orden_entrada(self, inst: CardInst) -> int:
        """Asigna a ``inst`` el siguiente orden de entrada en juego (ECL-013 Q2)."""
        inst.orden_entrada = self._siguiente_orden_entrada
        self._siguiente_orden_entrada += 1
        return inst.orden_entrada

    def _aplicar_entradas_sin_habilidad(self, inst: CardInst) -> None:
        """Consume los reemplazos pendientes que cubran a ``inst`` al entrar.

        ECL-013 Q3: cuenta el tipo con que entra; una sola carta (la proxima
        que cumpla) consume TODOS los pendientes que la cubren; si es inmune o
        esta protegida el efecto se agota sin silenciarla.
        """
        if not self.entradas_sin_habilidad or inst.controller is None:
            return
        tipo = self.db.get(inst.def_id).tipo if inst.def_id >= 0 else None
        cubiertos = [p for p in self.entradas_sin_habilidad
                     if p["controlador"] == inst.controller
                     and p.get("uid", inst.uid) == inst.uid
                     and tipo in p["tipos"]]
        if not cubiertos:
            return
        for p in cubiertos:
            self.entradas_sin_habilidad.remove(p)
        pend = cubiertos[0]
        puede = getattr(self, "_puede_silenciar_al_entrar", None)
        if puede is not None and not puede(inst, pend["fuente"]):
            self.log.add("entra_sin_habilidad_agotada", inst.controller,
                         carta=inst.uid, nombre=self.nombre_de(inst),
                         pendientes=len(cubiertos))
            return
        efecto = self.silenciar(
            inst, fuente=pend["fuente"],
            expiracion=pend.get("expiracion", EXP_PROXIMO_TURNO),
            jugador=pend["jugador"])
        efecto.datos["origen"] = "entrada_sin_habilidad"
        self.log.add("entra_sin_habilidad", inst.controller,
                     carta=inst.uid, nombre=self.nombre_de(inst),
                     fuente=pend["fuente"])
        # ECL-008 §E (CP-049): solo auditoria, una vez por entrada efectiva.
        self.log.registrar_criterio_provisional_aplicado(
            "CP-049", "2026-10-08",
            "ENTRA-SIN-HABILIDAD-ANTES-DE-CAPTURAR-SU-ETB",
            destinatarios=(), solo_auditoria=True,
            jugador_aplicacion=inst.controller,
        )

    def tipo_efectivo(self, inst: CardInst) -> CardType:
        """Tipo actual de la copia: el impreso salvo una conversion EN JUEGO.

        ``CardDef`` nunca se muta. Sin efectos de tipo devuelve el impreso.
        """
        if inst.def_id == self.ORO_PRUEBA_DEF_ID:
            # El Oro de prueba (def_id -1) no esta en CardDb y es un Oro: sin
            # esta salida, cualquier lectura de tipo en juego reventaba con
            # KeyError -1 (lo destapo la condicion de #185 Morgana).
            return CardType.ORO
        if inst.efectos_temporales and inst.zona.en_juego:
            actual = None
            for efecto in inst.efectos_temporales:
                if efecto.clave in (EFECTO_TIPO, EFECTO_CONVERSION):
                    actual = efecto.datos.get("tipo", actual)
            if actual is not None:
                return actual
        return self.db.get(inst.def_id).tipo

    def definicion_efectiva(self, inst: CardInst) -> CardDef:
        """``CardDef`` con que se evalua ``inst`` AHORA (F3 etapa 6).

        La definicion impresa salvo una conversion en juego: entonces es una
        COPIA derivada (``dataclasses.replace``) con el tipo, la Fuerza, la raza
        y la caja de texto vigentes. ``CardDef`` nunca se muta. Los filtros
        (que reciben un ``CardDef``) ven asi el tipo convertido, y una copia sin
        habilidad (por conversion o por silencio de instancia) tiene
        ``habilidad == ""``, que es lo que lee el filtro ``sin_habilidad``.
        """
        d = self.db.get(inst.def_id)
        if not inst.efectos_temporales or not inst.zona.en_juego:
            return d
        conv = conversion_de(inst)
        silenciada = any(e.clave == EFECTO_SILENCIO
                         for e in inst.efectos_temporales)
        if conv is None and not silenciada:
            return d
        cambios: dict = {}
        if conv is not None:
            cambios["tipo"] = conv.tipo
            if conv.raza is not None:
                cambios["raza"] = conv.raza
                cambios["raza_slug"] = conv.raza_slug or conv.raza.lower()
            if conv.tipo is CardType.ALIADO:
                cambios["fuerza"] = self.fuerza_base_convertida(d, conv)
            if conv.tipo is CardType.ORO and d.coste_oro is not None:
                # ECL-025 U6 (CP-044): mientras sea Oro, una carta no Oro
                # convertida NO tiene coste (03:26); los filtros de coste no
                # la cuentan con su coste impreso.
                cambios["coste_oro"] = None
            if conv.coste is not None:
                # #1112 Valva Bailor: «Totem sin habilidad de coste 5».
                cambios["coste_oro"] = conv.coste
        if silenciada or (conv is not None
                          and conv.habilidad == HABILIDAD_SIN):
            cambios["habilidad"] = ""
        return replace(d, **cambios) if cambios else d

    @staticmethod
    def fuerza_base_convertida(d: CardDef, conv) -> int:
        """Fuerza BASE de un Aliado convertido (ECL-008 D5, CP-025).

        La que fija el texto (``conv.fuerza``); si no, la impresa si la carta
        la tiene (un Aliado que vuelve a serlo la recupera), y 0 si no (un
        Totem u Oro convertido en Aliado sin Fuerza expresa).
        """
        if conv.fuerza is not None:
            return conv.fuerza
        return d.fuerza if d.fuerza is not None and d.tipo is CardType.ALIADO else 0

    #: Zona dentro del juego que corresponde a cada tipo cuando el texto no
    #: indica otra (ECL-008 D4: Aliado->Defensa, Totem->Apoyo, Oro->Reserva).
    _ZONA_DE_TIPO = {
        CardType.ALIADO: Zone.LINEA_DEFENSA,
        CardType.TOTEM: Zone.LINEA_APOYO,
        CardType.ARMA: Zone.LINEA_APOYO,
        CardType.ORO: Zone.RESERVA_ORO,
    }
    _ZONAS_DE_TIPO = {
        CardType.ALIADO: (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE),
        CardType.TOTEM: (Zone.LINEA_APOYO,),
        CardType.ARMA: (Zone.LINEA_APOYO,),
        CardType.ORO: (Zone.RESERVA_ORO, Zone.ORO_PAGADO),
    }

    def convertir(
        self, inst: CardInst, tipo: CardType, *, fuente: int | None = None,
        expiracion: str = EXP_PERMANENTE, jugador: int | None = None,
        fuerza: int | None = None, sin_habilidad: bool = False,
        raza: str | None = None, raza_slug: str | None = None,
        habilidad: dict | None = None, zona: Zone | None = None,
        nombre: str | None = None, entrada_como: str | None = None,
        coste: int | None = None,
    ) -> EfectoTemporal:
        """Convierte ``inst`` (en juego) en ``tipo`` (F3 etapa 6; ECL-008 D4/D5).

        ``habilidad`` (F3 etapa 7B): habilidad con texto propio concedida, ya
        validada; vive en el efecto, asi que comparte duracion, purga al salir
        del juego y silencio con la conversion. ``zona``: zona de destino cuando
        el texto la indica (#151 «ponlo en tu Oro Pagado»); debe ser una de las
        zonas del tipo.

        NO es salir ni entrar del juego: sin ETB ni salida, la copia conserva
        sus efectos con duracion (incluida esta conversion) y el turno en que
        entro. Si el tipo cambia y la zona actual no es la de su nuevo tipo, se
        reubica en la zona de su controlador que le corresponde (D4); ese
        movimiento interno reinicia el «una vez por turno» (D3 sin cambios) y
        renueva ``identidad_copia`` (ECL-006). Un Aliado que deja de serlo envia
        al Cementerio sus Armas anexadas (08:405-406). ``fuerza`` ``None``
        conserva la Fuerza (CP-025). Las validaciones de legalidad (inmunidad,
        «no puede ser convertido», jugandose) las hace el llamador.
        """
        if not inst.zona.en_juego:
            raise ErrorDeInvariante("solo se convierte una carta en juego")
        if not isinstance(tipo, CardType) or tipo is CardType.TALISMAN:
            raise ErrorDeInvariante(f"tipo de conversion invalido: {tipo!r}")
        anterior = self.tipo_efectivo(inst)
        efecto = self.agregar_efecto_temporal(
            inst, EFECTO_CONVERSION, fuente=fuente, expiracion=expiracion,
            jugador=jugador, tipo=tipo, fuerza=fuerza,
            habilidad=HABILIDAD_SIN if sin_habilidad else HABILIDAD_CONSERVA,
            raza=raza, raza_slug=raza_slug,
            **({"concedida": habilidad} if habilidad else {}),
            **({"nombre": nombre} if nombre else {}),
            **({"entrada_como": entrada_como}
               if entrada_como is not None else {}),
            **({"coste": coste} if coste is not None else {}),
        )
        # MD-PA F01/F04: una carta anexada que deja de ser Arma rompe la
        # relacion de portacion. NO va al Cementerio: sigue en juego con su
        # nuevo tipo. Al revertir la conversion no se reanexa sola.
        if anterior is CardType.ARMA and tipo is not CardType.ARMA:
            for _jugador in self.jugadores:
                for _zona in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE):
                    for _portador in _jugador.zona(_zona):
                        if inst.uid in _portador.armas:
                            _portador.armas.remove(inst.uid)
        if sin_habilidad:
            efecto_sil = self.silenciar(
                inst, fuente=fuente, expiracion=expiracion, jugador=jugador)
            efecto_sil.datos["origen"] = "conversion"
            if habilidad:
                efecto_sil.datos["reemplaza_texto"] = True
        if anterior is CardType.ALIADO and tipo is not CardType.ALIADO:
            self._enviar_armas_sin_portador(inst)
        if zona is not None and zona not in self._ZONAS_DE_TIPO[tipo]:
            raise ErrorDeInvariante(
                f"zona {zona.value!r} no corresponde al tipo {tipo.value!r}")
        destino = zona if zona is not None else self._ZONA_DE_TIPO[tipo]
        if (inst.zona is not zona if zona is not None
                else (tipo is not anterior
                      and inst.zona not in self._ZONAS_DE_TIPO[tipo])):
            entrada = inst.turno_entrada_juego
            self.mover(inst, destino,
                       razon="convertir", controlador=inst.controller)
            inst.turno_entrada_juego = entrada
        return efecto

    def _capturar_contexto_mirar_castillo(
        self, dueno: int, jugador: int, cartas_miradas: tuple[CardInst, ...],
        extremo: str = "tope", *, devolver_resto_al_fondo: bool = False,
    ) -> _ContextoMirarCastillo:
        """Autoriza referencias obtenidas por Mirar, no UID suministradas."""
        self._armas_version += 1
        from .cards import Zone

        if (type(dueno) is not int or not 0 <= dueno < len(self.jugadores)
                or type(jugador) is not int
                or not 0 <= jugador < len(self.jugadores)):
            raise ErrorDeInvariante("jugador o dueño inválido al capturar Mirar")
        if (not isinstance(cartas_miradas, tuple)
                or any(not isinstance(carta, CardInst) for carta in cartas_miradas)):
            raise ErrorDeInvariante(
                "Mirar debe autorizar referencias de carta, no UID suministradas"
            )
        uids_mirados = tuple(carta.uid for carta in cartas_miradas)
        if (any(type(uid) is not int for uid in uids_mirados)
                or len(set(uids_mirados)) != len(uids_mirados)):
            raise ErrorDeInvariante("las cartas miradas tienen UID inválidas")

        castillo = self.jugadores[dueno].castillo
        cartas = list(castillo)
        interactuabilidad = tuple(puede_interactuar(carta) for carta in cartas)
        posiciones_disponibles = tuple(
            indice for indice, interactuable in enumerate(interactuabilidad)
            if interactuable
        )
        if extremo not in ("tope", "fondo"):
            raise ErrorDeInvariante(
                f"extremo de Mirar invalido: {extremo!r}")
        if extremo == "fondo" and len(cartas_miradas):
            posiciones_miradas = posiciones_disponibles[-len(cartas_miradas):]
        else:
            posiciones_miradas = posiciones_disponibles[:len(cartas_miradas)]
        esperadas = tuple(cartas[indice] for indice in posiciones_miradas)
        if (len(esperadas) != len(cartas_miradas)
                or any(actual is not observada for actual, observada in zip(
                    esperadas, cartas_miradas,
                ))):
            raise ErrorDeInvariante(
                "Mirar solo puede autorizar las primeras cartas interactuables "
                "obtenidas del Castillo"
            )
        vistos: set[int] = set()
        disposicion: list[tuple[int, int]] = []
        for carta in cartas:
            if type(carta.uid) is not int or carta.uid in vistos:
                raise ErrorDeInvariante(
                    "el Castillo contiene UID inválidas o duplicadas al capturar Mirar"
                )
            vistos.add(carta.uid)
            if carta.owner != dueno or carta.zona is not Zone.CASTILLO:
                raise ErrorDeInvariante(
                    f"la carta {carta.uid} no concuerda con su Castillo físico"
                )
            ubicacion = self._tenedor_de(carta)
            if (ubicacion is None or ubicacion[0] is not self.jugadores[dueno]
                    or ubicacion[1] is not Zone.CASTILLO):
                raise ErrorDeInvariante(
                    f"la carta {carta.uid} no está solo en el Castillo de P{dueno}"
                )
            disposicion.append((carta.uid, self.identidad_copia(carta)))

        identidades_por_uid = dict(disposicion)
        identidades = tuple(
            (uid, identidades_por_uid[uid]) for uid in uids_mirados
        )
        prefijo_protegido = 0
        for interactuable in interactuabilidad:
            if interactuable:
                break
            prefijo_protegido += 1
        return _ContextoMirarCastillo(
            sello=self._sello_contexto_mirar,
            jugador=jugador,
            dueno=dueno,
            uids_mirados=uids_mirados,
            posiciones_miradas=posiciones_miradas,
            identidades_miradas=identidades,
            disposicion=tuple(disposicion),
            interactuabilidad=interactuabilidad,
            prefijo_protegido=prefijo_protegido,
            extremo=extremo,
            devolver_resto_al_fondo=devolver_resto_al_fondo,
        )

    def _validar_contexto_mirar_castillo(
        self, contexto: _ContextoMirarCastillo, jugador: int,
    ) -> tuple[list[CardInst], dict[int, CardInst]]:
        """Revalida capacidad, disposición completa y copias antes de mutar."""
        from .cards import Zone

        if (not isinstance(contexto, _ContextoMirarCastillo)
                or contexto.sello is not self._sello_contexto_mirar):
            raise ErrorDeInvariante(
                "la operación de Mirar no presenta una autorización vigente"
            )
        if (type(contexto.dueno) is not int
                or not 0 <= contexto.dueno < len(self.jugadores)
                or type(contexto.jugador) is not int
                or not 0 <= contexto.jugador < len(self.jugadores)
                or not isinstance(contexto.uids_mirados, tuple)
                or any(type(uid) is not int for uid in contexto.uids_mirados)
                or len(set(contexto.uids_mirados)) != len(contexto.uids_mirados)
                or not isinstance(contexto.posiciones_miradas, tuple)
                or any(type(indice) is not int
                       for indice in contexto.posiciones_miradas)
                or not isinstance(contexto.disposicion, tuple)
                or any(not isinstance(par, tuple) or len(par) != 2
                       or type(par[0]) is not int or type(par[1]) is not int
                       for par in contexto.disposicion)
                or len({uid for uid, _ in contexto.disposicion})
                    != len(contexto.disposicion)
                or not isinstance(contexto.interactuabilidad, tuple)
                or any(type(valor) is not bool
                       for valor in contexto.interactuabilidad)
                or len(contexto.interactuabilidad) != len(contexto.disposicion)
                or type(contexto.prefijo_protegido) is not int
                or not 0 <= contexto.prefijo_protegido <= len(contexto.disposicion)
                or not isinstance(contexto.identidades_miradas, tuple)
                or contexto.identidades_miradas != tuple(
                    (uid, dict(contexto.disposicion).get(uid))
                    for uid in contexto.uids_mirados
                )):
            raise ErrorDeInvariante("el contexto capturado de Mirar está mal formado")
        posiciones_disponibles = tuple(
            indice for indice, interactuable in enumerate(
                contexto.interactuabilidad,
            ) if interactuable
        )
        if contexto.extremo not in ("tope", "fondo"):
            raise ErrorDeInvariante(
                f"extremo del contexto de Mirar no valido: {contexto.extremo!r}")
        n_mirados = len(contexto.uids_mirados)
        if contexto.extremo == "tope":
            posiciones_esperadas = posiciones_disponibles[:n_mirados]
        else:
            posiciones_esperadas = (posiciones_disponibles[-n_mirados:]
                                    if n_mirados else ())
        if (len(contexto.posiciones_miradas) != n_mirados
                or len(set(contexto.posiciones_miradas))
                    != len(contexto.posiciones_miradas)
                or contexto.posiciones_miradas != posiciones_esperadas
                or any(not 0 <= indice < len(contexto.disposicion)
                       for indice in contexto.posiciones_miradas)
                or tuple(contexto.disposicion[indice][0]
                         for indice in contexto.posiciones_miradas)
                    != contexto.uids_mirados
                or any(not contexto.interactuabilidad[indice]
                       for indice in contexto.posiciones_miradas)
                or contexto.prefijo_protegido != next((
                    indice for indice, interactuable in enumerate(
                        contexto.interactuabilidad,
                    ) if interactuable
                ), len(contexto.interactuabilidad))):
            raise ErrorDeInvariante(
                "las posiciones del contexto de Mirar no son primeras cartas "
                "interactuables"
            )
        if type(jugador) is not int or jugador != contexto.jugador:
            raise ErrorDeInvariante(
                "la operación de Mirar intenta usar otra identidad de jugador"
            )
        castillo = self.jugadores[contexto.dueno].castillo
        actual = tuple(
            (c.uid, c.identidad_copia) for c in castillo
        )
        if actual != contexto.disposicion:
            raise _MirarCastilloObsoleto(
                "el Castillo cambió desde que Mirar autorizó la elección"
            )
        interactuabilidad_actual = tuple(
            puede_interactuar(carta) for carta in castillo
        )
        if interactuabilidad_actual != contexto.interactuabilidad:
            raise _MirarCastilloObsoleto(
                "cambió la protección de interacción de una carta del Castillo "
                "mientras Mirar esperaba una elección"
            )

        por_uid: dict[int, CardInst] = {}
        for uid, identidad in contexto.identidades_miradas:
            coincidencias = [
                c for p in self.jugadores for zona in Zone
                for c in p.zona(zona) if c.uid == uid
            ]
            if len(coincidencias) != 1:
                raise _MirarCastilloObsoleto(
                    f"la carta mirada {uid} ya no está en una única zona"
                )
            carta = coincidencias[0]
            ubicacion = self._tenedor_de(carta)
            if (carta.owner != contexto.dueno
                    or carta.zona is not Zone.CASTILLO
                    or carta.identidad_copia != identidad
                    or ubicacion is None
                    or ubicacion[0] is not self.jugadores[contexto.dueno]
                    or ubicacion[1] is not Zone.CASTILLO):
                raise _MirarCastilloObsoleto(
                    f"la copia mirada {uid} dejó de estar autorizada"
                )
            por_uid[uid] = carta
        return list(castillo), por_uid

    def nombre_de(self, inst: CardInst) -> str:
        """Nombre de la carta, respetando un renombre POR INSTANCIA.

        El dictamen 03 (D17.3) establece que #075 Valefor, al convertirse, pasa
        **a llamarse** "Azi": no es que acquire una marca, es que su nombre
        cambia. Como el nombre por defecto vive en ``CardDef`` y ahi no se toca
        nunca, el renombre tiene que vivir en la instancia.

        Sin este campo, un Valefor convertido no contaria como Oro de nombre Azi
        para el efecto de Dagon, que es justo para lo que existe el renombre.
        """
        if inst.def_id == self.ORO_PRUEBA_DEF_ID:
            return "Oro"
        # F4 D.CONVERTIR (#075 Valefor): la conversion puede renombrar la copia
        # mientras dure ("conviertelo en un Oro de nombre Azi"); al expirar, el
        # nombre vuelve solo porque vive en el efecto.
        from .cards import conversion_de

        conversion = conversion_de(inst)
        if conversion is not None and conversion.nombre:
            return conversion.nombre
        if getattr(inst, "nombre_efectivo", ""):
            return inst.nombre_efectivo
        return self.db.get(inst.def_id).nombre

    def revelar_publicamente(
        self,
        inst: CardInst,
        *,
        motivo: str,
        jugador: int | None = None,
        destinatarios: tuple[int, ...] | list[int] | None = None,
    ) -> None:
        """Revela una carta concreta y deja constancia pública.

        El evento se emite por carta, nunca con una lista de candidatos de una
        mano o un Castillo privado. ``zona_origen`` se captura aquí, antes de
        que cualquier movimiento pueda ocultar la carta en otra zona.
        """
        if destinatarios is None:
            destinatarios = tuple(p.indice for p in self.jugadores)
        publico = sorted(set(int(p) for p in destinatarios))
        actor = inst.jugador_de_juego if jugador is None else jugador
        self.log.add(
            "mostrar_carta",
            actor,
            uid=inst.uid,
            nombre=self.nombre_de(inst),
            zona_origen=inst.zona.value,
            motivo=motivo,
            destinatarios=publico,
            publica=True,
        )

    def mostrar_mano_publicamente(
        self, jugador: int, *, motivo: str, actor: int | None = None
    ) -> list[int]:
        """Muestra la mano completa, registrando sus cartas una a una."""
        # Una carta que se está jugando desde la Mano ya es pública y no es
        # parte de la Mano consultable (F1 B3).
        mano = [c for c in self.jugadores[jugador].mano
                if not c.jugandose]
        for inst in mano:
            self.revelar_publicamente(inst, motivo=motivo, jugador=actor)
        return [inst.uid for inst in mano]

    # -- movimientos de carta -----------------------------------------
    #: def_id del Oro artificial creado por ``oro_de_prueba``. Negativo a
    #: proposito: asi es imposible que un test lo confunda con una carta real.
    ORO_PRUEBA_DEF_ID = -1

    def oro_de_prueba(self, jugador: int) -> CardInst:
        """Crea un Oro artificial y lo mete en la Reserva de ``jugador``.

        Para tests y para el setup de la UI. Los Oros de la edicion son cartas
        con texto propio; este es un Oro neutro sin habilidad, que es justo lo
        que hace falta para FIJAR el saldo de Oro de forma determinista en un
        test, en vez de depender de lo que salio en el reparto.

        El ``def_id`` es negativo para que sea imposible confundirlo con una
        carta real, y ``nombre_de`` tiene un caso explicito para el.
        """
        inst = CardInst(
            uid=self.nuevo_uid(),
            def_id=self.ORO_PRUEBA_DEF_ID,
            owner=jugador,
            controller=jugador,
            zona=Zone.RESERVA_ORO,
        )
        inst.turno_entrada_juego = self.turno
        self.jugadores[jugador].reserva_oro.append(inst)
        return inst


    def _tenedor_de(self, inst: CardInst) -> tuple["PlayerState", Zone] | None:
        """(jugador, zona) donde esta la carta ``inst`` AHORA MISMO, o ``None``.

        Se busca en las zonas de los DOS jugadores, y no en
        `jugadores[inst.controller]` como haria `mover` antes, porque esa
        suposicion es justo el bug: una carta de P0 controlada por P1 NO esta en
        las zonas de P1, y buscarla ahi no la encuentra. Entonces `mover` no la
        quitaba de P0 y aun asi la metia en el destino: la carta acababa en dos
        zonas a la vez, y el log registrando un solo movimiento.

        Los uid son unicos en la partida, asi que no hay ambiguedad de cual es
        "la" carta. Si apareciera en dos zonas seria un duplicado ya existente, y
        se devuelve el primero: la duplicacion hay que detectarla, no tolerarla.
        """
        for j in self.jugadores:
            for z in Zone:
                if inst in j.zona(z):
                    return j, z
        return None

    def _anotar_movimiento(self, inst: CardInst, origen: Zone, destino: Zone,
                           razon: str = "",
                           controlador_origen: int | None = None) -> None:
        """Avisa a Game de un cambio de zona (registros de paso, D.CANT).

        Lo llama `mover` y las rutas que cambian de zona sin pasar por el
        (robar, danar/botar Castillo, agrupar): todas renuevan la identidad de
        la copia justo antes.
        """
        cb = getattr(self, "_callback_movimiento", None)
        if cb is not None:
            try:
                cb(inst, origen, destino, razon,
                   controlador_origen=controlador_origen)
            except TypeError:
                cb(inst, origen, destino, razon)

    def mover(
        self,
        inst: CardInst,
        destino: Zone,
        *,
        index: int | str | None = None,
        razon: str = "",
        controlador: int | None = None,
        destinatario_mano: int | None = None,
        barajar_castillo: bool = True,
        arrastrar_armas: bool = True,
        privado_para: tuple[int, ...] | None = None,
        cierre_jugada: bool = False,
        autorizar_siendo_jugada: bool = False,
        tipo_historial_entrada: str | None = None,
    ) -> int | None:
        """Mueve una carta entre zonas, logueando el evento.

        EL INVARIANTE, y es lo unico que decide a donde va la carta:

        * **En la mesa**, la ubicacion depende del **controlador**. Jugar una
          carta la pone en la linea de quien pasa a controlarla, y eso es
          correcto y no se toca.
        * **Fuera de la mesa** (Castillo, Mano, Cementerio, Destierro), depende
          del **dueño**, y la carta se queda **sin controlador**: "en las zonas
          fuera del juego no hay controlador, solo dueño" (Glosario).
        * Excepción declarada: `destinatario_mano` permite colocarla en la Mano
          física indicada, conservando dueño y `controller=None`. Solo se admite
          para Zone.MANO; el llamador debe haber recibido autorización textual
          explícita. No altera el destino de ningún movimiento posterior.
        * **Protección de cartas siendo jugadas**: si `inst.jugandose` es True,
          un movimiento ordinario se rechaza. Solo se permite si `cierre_jugada` es
          True (resolución o finalización reglamentaria de la jugada) o si
          `autorizar_siendo_jugada` es True (interacción excepcional autorizada).


        Devuelve el **controlador que tenia ANTES** del movimiento, o ``None`` si
        no tenia. No se puede leer despues: al salir de la mesa el campo se limpia
        a proposito, asi que lo que lo necesita (el disparador "cuando salga del
        juego") tiene que recibirlo de aqui. Devolverlo en vez de guardarlo en un
        atributo es lo que hace imposible que uno se quede con el valor viejo por
        descuido.
        """
        origen = inst.zona
        if destino is Zone.CEMENTERIO and self.reemplazos_cementerio_a_destierro:
            tipo_eff = self.tipo_efectivo(inst)
            for _rep in self.reemplazos_cementerio_a_destierro:
                if _rep.get("duracion") == "proximo_turno":
                    if (self.turno > int(_rep.get("turno_activacion", -1))
                            and self.turno_de == _rep.get("dueno_efecto")):
                        continue
                elif self.turno > int(_rep.get("hasta_turno", -1)):
                    continue
                _fil = str(_rep.get("filtro") or "").strip().casefold()
                if (_fil == "talisman" and tipo_eff is CardType.TALISMAN) or _fil == "cualquiera":
                    destino = Zone.DESTIERRO
                    break
        if destino is Zone.CEMENTERIO and self._juego is not None:
            _j_mv = self._juego()
            if _j_mv is not None:
                from . import continuas as _C_mv
                if _C_mv.restricciones_sobre(_j_mv, inst, "reemplazar_cementerio_a_destierro"):
                    destino = Zone.DESTIERRO
        # F5 lote 129 (#1059 Valva Albe): cuenta los Totems que salen de la
        # Linea de Apoyo de su controlador en este turno. Se cuenta ANTES del
        # movimiento, con el tipo/control efectivos de origen; si solo cambia
        # de una zona de Apoyo a otra no cuenta.
        if (origen is Zone.LINEA_APOYO and destino is not Zone.LINEA_APOYO
                and self.tipo_efectivo(inst) is CardType.TOTEM):
            quien = (inst.controller if inst.controller is not None
                     else inst.owner)
            if type(quien) is int and 0 <= quien < len(self.jugadores):
                self.jugadores[quien].totems_salidos_apoyo_este_turno += 1
        # Un Arma que sale del juego deja de estar anexada a su portador. Sin
        # esto, el portador conserva un uid que ya no está en juego y un
        # movimiento posterior del portador (p. ej. al fondo del Castillo)
        # busca un Arma incoherente.
        portador_previo = None
        if origen.en_juego and not destino.en_juego:
            for _j in self.jugadores:
                for _z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE,
                           Zone.LINEA_APOYO):
                    for _portador in _j.zona(_z):
                        if inst.uid in _portador.armas:
                            portador_previo = _portador.uid
                            _portador.armas.remove(inst.uid)
        if type(arrastrar_armas) is not bool:
            raise ErrorDeInvariante("arrastrar_armas debe ser booleano estricto")
        if inst.jugandose and not cierre_jugada and not autorizar_siendo_jugada:
            raise ErrorDeInvariante(
                f"mover(): la carta {inst.uid} ({self.nombre_de(inst)}) está siendo "
                f"jugada y no se puede mover sin autorización expresa o cierre reglamentario"
            )
        if destinatario_mano is not None:
            if destino is not Zone.MANO:
                raise ErrorDeInvariante(
                    "destinatario_mano solo se admite al mover a Zone.MANO"
                )
            if (type(destinatario_mano) is not int
                    or not 0 <= destinatario_mano < len(self.jugadores)):
                raise ErrorDeInvariante(
                    f"destinatario de Mano inválido: {destinatario_mano!r}"
                )
        if origen is destino:
            return inst.controller

        # Al sacar una carta de la mesa y mandarla al Castillo, se revuelve el
        # Castillo de cada dueño afectado. Un Aliado puede arrastrar Armas de
        # dueños distintos, así que se capturan antes del movimiento.
        mazos_a_barajar: set[int] = set()
        if destino is Zone.CASTILLO and origen.en_juego:
            mazos_a_barajar.add(inst.owner)
            uids_armas = set(inst.armas)
            if uids_armas:
                mazos_a_barajar.update(
                    candidata.owner
                    for jugador in self.jugadores
                    for candidata in jugador.todas()
                    if candidata.uid in uids_armas
                )

        # VALIDAR ANTES DE TOCAR NADA. Este metodo quita la carta de la zona de
        # origen, cambia `inst.zona` y solo despues la agrega al destino. Si la
        # validacion del destino va al final, un fallo deja la carta FUERA de
        # todas las zonas: no esta en la mano de la que salio, y nunca llego al
        # Castillo. La partida sigue con 49 cartas de 50 y no hay ningun sitio
        # donde mirar.
        #
        # Y ahora hay una validacion MAS, que es la que evita los duplicados: la
        # carta tiene que estar de verdad en alguna zona. Antes, si no se
        # encontraba, `mover` la anadia al destino sin haberla retirado de ninguna
        # parte, y ahi es donde una carta de P0 controlada por P1 se colgaba en
        # las dos zonas.
        donde = self._tenedor_de(inst)
        if donde is None:
            raise ErrorDeInvariante(
                f"mover(): la carta {inst.uid} ({self.nombre_de(inst)}) no esta en "
                f"ninguna zona, pero su zona declarada es '{origen.value}'. No se "
                f"puede mover una carta que no esta en su sitio: se anadiria al "
                f"destino sin haberse retirado, y la partida tendria una carta de "
                f"mas."
            )
        tenedor, zona_real = donde
        # Una carta en dos zonas a la vez es un duplicado ya existente, y
        # quitarla de una y meterla en otra la dejaria en las dos. Se rechaza en
        # vez de elegir la primera: un duplicado silencioso sale tres pasos
        # despues como un recuento de cartas que no cuadra.
        duplicados = [(j2.indice, z2.value) for j2 in self.jugadores
                      for z2 in Zone if inst in j2.zona(z2)]
        if len(duplicados) > 1:
            raise ErrorDeInvariante(
                f"mover(): la carta {inst.uid} ({self.nombre_de(inst)}) esta en "
                f"{len(duplicados)} zonas a la vez: {duplicados}. Sincroniza antes "
                f"de mover, o la cuenta de cartas no cuadrara nunca."
            )
        if destino is Zone.CASTILLO:
            if index not in ("tope", "fondo") and type(index) is not int:
                raise ErrorDeInvariante(
                    "mover() al Castillo sin extremo válido requiere 'tope', 'fondo' o un índice "
                    f"entero estricto; se recibió {index!r}."
                )
            dueno_destino = self.jugadores[
                inst.controller if (destino.en_juego and inst.controller is not None)
                else inst.owner
            ]
            if not isinstance(dueno_destino.zona(Zone.CASTILLO), deque):
                raise ErrorDeInvariante(
                    "Zone.CASTILLO debe ser un deque: la zona de robo depende de "
                    "appendleft/popleft"
                )
        # Quitar de la zona en la que esta DE VERDAD, que no es necesariamente la
        # del controlador.
        #
        # Y la zona real tiene que ser la que la carta DECLARA. Si no, la carta ya
        # esta en un sitio que el motor no sabe, y moverla a medias la duplica.
        if zona_real is not origen:
            raise ErrorDeInvariante(
                f"mover(): la carta {inst.uid} dice estar en '{origen.value}' pero "
                f"esta en '{zona_real.value}' de P{tenedor.indice}. Sincroniza antes "
                f"de mover: si se quita de una zona y se mete en otra sin pasar por "
                f"aqui, la partida acaba con una carta de mas."
            )
        if origen.en_juego and not destino.en_juego:
            # Un ETB ya capturado puede resolverse después de que su fuente
            # salga. Conservamos las características de esa copia en el punto
            # exacto anterior a la transición; Game instala el callback porque
            # el snapshot depende de características efectivas del motor.
            capturar_salida = getattr(self, "_callback_salida_juego", None)
            if capturar_salida is not None:
                capturar_salida(inst, origen, inst.controller,
                                 portador_previo)
        if inst.jugandose:
            inst.movida_mientras_se_juega = True
        tenedor.zona(origen).remove(inst)

        # El controlador previo se guarda ANTES de limpiar nada, y se devuelve.
        controlador_previo: int | None = inst.controller
        self._armas_version += 1
        if destino.en_juego:
            # ENTRAR en juego: el controlador se ASIGNA. Si el que entra no lo
            # dice, es el dueño, que es quien puede estar jugandola. Se escribe
            # siempre, no solo cuando falta: asi una carta que vuelve a la mesa
            # nunca se queda con el controlador de la vez anterior.
            inst.controller = (controlador if controlador is not None
                               else (inst.controller if inst.controller is not None
                                     else inst.owner))
            if not origen.en_juego:
                inst.espera_agrupacion_por_control = False
            elif controlador_previo != inst.controller:
                inst.espera_agrupacion_por_control = True
            if not origen.en_juego and origen is not Zone.MANO and inst.controller is not None:
                _k_fm = (self.turno, inst.controller)
                self.entradas_fuera_de_mano_por_jugador_turno[_k_fm] = (
                    self.entradas_fuera_de_mano_por_jugador_turno.get(_k_fm, 0) + 1
                )
        else:
            # SALIR de la mesa: no hay controlador, solo dueño (Glosario). Sin
            # esto la carta conserva un controlador que ya no significa nada, y
            # el siguiente que la mueva la buscara en las zonas de un jugador al
            # que ya no pertenece.
            inst.controller = None
            inst.espera_agrupacion_por_control = False

        if destino.en_juego and not origen.en_juego:
            inst.origen_entrada = origen
            self.asignar_orden_entrada(inst)
        inst.zona = destino
        if inst.def_id == 60041 and origen.en_juego and not destino.en_juego:
            # Kuchiku: la salida cierra la vigencia incluso en un lote,
            # que no necesariamente pasa por la ruta de salida individual.
            from .cards import EXP_MIENTRAS_FUENTE
            self._expirar_efectos(lambda e: e.clave == EFECTO_SILENCIO
                                 and e.expiracion == EXP_MIENTRAS_FUENTE
                                 and e.fuente == inst.uid)
        jugador_destino = (
            destinatario_mano
            if destino is Zone.MANO and destinatario_mano is not None
            else (inst.controller
                  if destino.en_juego and inst.controller is not None
                  else inst.owner)
        )
        dst = self.jugadores[jugador_destino].zona(destino)
        if destino is Zone.CASTILLO:
            # El Castillo es un deque con el indice 0 en el TOPE. Verificado a
            # mano, no por comentario: `botar_castillo` saca de ahi, y el DAR
            # dice que "Robar" y "Botar" toman siempre del tope.
            #
            # Este metodo USABA poner la carta en el tope cuando no se le pasaba
            # indice, y el comentario de al lado decia que entraba "al FONDO".
            # Codigo y comentario se contradecian, y el codigoacia el equivocado.
            #
            # La resolucion ya no es adivinar: segun el dictamen, en las 302
            # cartas hay EXACTAMENTE tres formas de que una carta entre al
            # Castillo, y las tres dicen donde va: "Baraja" (inserta y baraja el
            # mazo entero), "pon en el fondo" y "pon en el tope". No existe
            # ninguna que diga "pon en el Castillo" a secas. Asi que exigir el
            # extremo no es pereza: es la unica forma de que un default
            # equivocado no llegue nunca a la mesa.
            if index == "fondo":
                dst.append(inst)
            elif index == "tope":
                deque_castillo(dst).appendleft(inst)
            elif index is None:
                # No se puede llegar aqui: la validacion de arriba ya lo impidio
                # antes de tocar la carta. Se deja por si alguien llama a este
                # bloque con otro camino.
                raise ErrorDeInvariante("mover() al Castillo sin extremo")
            else:
                deque_castillo(dst).insert(int(index), inst)
        elif index is not None:
            dst.append(inst)
        else:
            dst.append(inst)

        if destino.en_juego and not origen.en_juego:
            # F3 ECL-022 / ECL-013 Q2: fija la antigüedad en la entrada misma,
            # antes de cualquier reemplazo o callback de entrada.
            inst.turno_entrada_juego = self.turno

        # Un cambio real de zona crea otra copia según el contrato del Glosario.
        # El ordenamiento en sitio del Castillo no pasa por este punto.
        self._renovar_identidad_copia(
            inst, conserva_control_temporal=(
                origen.en_juego and destino.en_juego
                and controlador_previo is not None
                and controlador_previo == inst.controller
            ),
        )

        if (self.keywords_al_entrar or self.barajar_ff_al_entrar
                or self.fuerza_al_entrar):
            # D.KWTEMP: «entra en juego con Furia» (antes de capturar el ETB).
            self._aplicar_keywords_al_entrar(
                inst, destino.en_juego and not origen.en_juego)
        if destino.en_juego and not origen.en_juego:
            # F3 etapa 2: «entra sin habilidad» la pierde ANTES de capturar su
            # ETB (el efecto de reemplazo precede a la entrada efectiva).
            self._aplicar_entradas_sin_habilidad(inst)
            cb_entrada = getattr(self, "_callback_entrada_juego", None)
            if cb_entrada is not None:
                # ``tipo_historial_entrada`` permite declarar el tipo con el que
                # cuenta la entrada cuando la carta se convierte justo al
                # entrar (p. ej. un Oro impreso que entra como Aliado). Sin
                # declaracion se conserva la lectura ordinaria del tipo.
                if tipo_historial_entrada is None:
                    cb_entrada(inst)
                else:
                    cb_entrada(inst, tipo_carta=tipo_historial_entrada)

        # Al cambiar de zona la carta es copia DISTINTA y puede volver a usar
        # las habilidades que ya habia usado este turno (DAR 8 Glosario "Copia",
        # tercer punto). El reinicio va AQUI y no en los llamadores porque este
        # es el unico punto por el que pasa todo cambio de zona: si el reset
        # estuviera en el codigo de "jugar carta" o en el de combate, bastaria
        # un movimiento nuevo para que se colara una carta con el contador
        # sucio. El early-return de arriba (origen is destino) protege de que un
        # no-movimiento consuma el limite sin motivo.
        if inst.habilidades_usadas:
            inst.habilidades_usadas.clear()

        datos_mover = {
            "de": origen.value,
            "a": destino.value,
            "dueno": inst.owner,
            "controlador_previo": controlador_previo,
            "razon": razon or None,
        }
        # El evento de movimiento también es el log público del juego. Una
        # carta que sale de una zona pública ya es conocida, aunque su destino
        # sea privado: Destierro/Cementerio -> Castillo no debe borrar del
        # historial publico cuál carta se incorporó al mazo. En cambio, un
        # movimiento entre zonas privadas no puede filtrar identidad si no hubo
        # una revelación previa.
        if not origen.privada or not destino.privada:
            datos_mover.update(
                carta=inst.uid,
                def_id=inst.def_id,
                nombre=self.nombre_de(inst),
                identidad_publica=True,
            )
        else:
            datos_mover["carta_oculta"] = True
        if privado_para is None:
            self.log.add("mover", jugador_destino, **datos_mover)
        else:
            self.log.add_privado(
                "mover", jugador_destino,
                destinatarios=privado_para, **datos_mover,
            )
        # F4 D.CANT: registro de movimientos de un paso previo (Game lo
        # instala; sin Game no hay nadie a quien avisar).
        self._anotar_movimiento(inst, origen, destino, razon,
                                controlador_origen=tenedor.indice)
        # Mostrar/Revelar no vacía el Castillo; este chequeo se ejecuta solo
        # cuando la carta ya fue retirada físicamente de esa zona. El estado de
        # derrota es inmediato y debe quedar fijado antes de disparar ETB u otras
        # acciones que el llamador pudiera ejecutar tras el movimiento.
        if (origen is Zone.CASTILLO and destino is not Zone.CASTILLO
                and not self.jugadores[tenedor.indice].castillo
                and not self.terminada):
            if (razon or "").startswith("mirar_a_"):
                motivo_perdida = "castillo_vacio_al_mirar"
            elif razon == "coste_botar":
                # Mantiene el motivo específico del pago, aunque la detección
                # inmediata se centralice aquí junto al movimiento efectivo.
                motivo_perdida = "castillo_vacio_por_botar_como_coste"
            else:
                motivo_perdida = "castillo_vacio"
            self.registrar_perdida(tenedor.indice, motivo_perdida)
        if arrastrar_armas and destino is Zone.CEMENTERIO:
            self._arrastrar_armas(inst, destino, "portador_a_cementerio")
        elif arrastrar_armas and origen.en_juego and not destino.en_juego:
            # El arrastre NO es solo al Cementerio. La regla es "el Arma va a la
            # MISMA zona a la que va el Aliado", y las zonas de salida son tres.
            # Esta version solo arrastraba al Cementerio, con lo que al
            # Desterrar o al Barajar un Aliado sus Armas se quedaban colgando de
            # una carta ya fuera de juego: ni en la mano de nadie, ni en el
            # Castillo, ni en ninguna zona. La invariante de 50 cartas se
            # cumplia de milagro, no por correcto.
            self._arrastrar_armas(inst, destino, "portador_sale_de_juego")

        if (barajar_castillo and destino is Zone.CASTILLO and origen.en_juego
                and mazos_a_barajar):
            rng = self.rng or Rng(0)
            for dueno in sorted(mazos_a_barajar):
                self.barajar_castillo(dueno, rng, razon=razon)

        # Se devuelve el controlador PREVIO, no el actual: al salir de la mesa el
        # campo vale None a proposito, y lo que lo necesita (el disparador "cuando
        # salga del juego") tiene que poder mirar quien la controlaba antes de
        # irse. Devolverlo aqui y no guardarlo en la carta es lo que hace
        # imposible quedarse con el valor viejo por descuido.
        return controlador_previo

    def colocar_bloque_castillo(
        self, dueno: int, cartas: Sequence[CardInst], extremo: str,
    ) -> None:
        """Ordena cartas recién llegadas como un bloque, sin otro movimiento.

        La primitiva mover() registra una sola entrada por carta y permite
        desactivar su barajado/arrastre automático. Este paso ubica ese bloque
        elegido en el extremo solicitado, conserva el orden del resto del mazo
        y no genera salidas, eventos ni consumo de RNG.
        """
        if type(dueno) is not int or not 0 <= dueno < len(self.jugadores):
            raise ErrorDeInvariante(f"dueño de Castillo inválido: {dueno!r}")
        if extremo not in ("tope", "fondo"):
            raise ErrorDeInvariante(
                f"extremo inválido para bloque de Castillo: {extremo!r}"
            )
        uids = [c.uid for c in cartas]
        if len(uids) != len(set(uids)):
            raise ErrorDeInvariante("el bloque de Castillo contiene UID duplicadas")
        castillo = self.jugadores[dueno].castillo
        for carta in cartas:
            if carta.owner != dueno or carta.zona is not Zone.CASTILLO:
                raise ErrorDeInvariante(
                    f"la carta {carta.uid} no pertenece al Castillo de P{dueno}"
                )
            ubicacion = self._tenedor_de(carta)
            if (ubicacion is None or ubicacion[0] is not self.jugadores[dueno]
                    or ubicacion[1] is not Zone.CASTILLO):
                raise ErrorDeInvariante(
                    f"la carta {carta.uid} no está físicamente en el Castillo de P{dueno}"
                )

        for carta in cartas:
            castillo.remove(carta)
        if extremo == "tope":
            castillo.extendleft(reversed(cartas))
        else:
            castillo.extend(cartas)

    def reordenar_tope_castillo(
        self,
        contexto: _ContextoMirarCastillo,
        orden: tuple[int, ...] | list[int],
        *,
        jugador: int,
    ) -> None:
        """Reordena solo las posiciones autorizadas, sin cambiar zonas/copias.

        El índice 0 del deque es el tope: ``orden[0]`` será la siguiente carta
        que se robe. Una capacidad emitida al mirar liga la selección a las
        identidades y disposición completa observadas. Se valida todo antes de
        escribir en el Castillo, y las posiciones no miradas conservan su orden.
        """
        if not isinstance(orden, (tuple, list)) or any(
                type(uid) is not int for uid in orden):
            raise ErrorDeInvariante("el orden de Mirar requiere UID enteras estrictas")
        nuevo_orden = tuple(orden)
        miradas = contexto.uids_mirados if isinstance(
            contexto, _ContextoMirarCastillo,
        ) else ()
        if len(set(nuevo_orden)) != len(nuevo_orden):
            raise ErrorDeInvariante("el orden propuesto contiene duplicados")
        if len(nuevo_orden) != len(miradas) or set(nuevo_orden) != set(miradas):
            raise ErrorDeInvariante(
                "el orden debe contener exactamente todos los UID mirados"
            )

        actual, por_uid = self._validar_contexto_mirar_castillo(
            contexto, jugador,
        )
        dueno = contexto.dueno
        castillo = self.jugadores[dueno].castillo
        reordenado = list(actual)
        for posicion, uid in zip(contexto.posiciones_miradas, nuevo_orden):
            reordenado[posicion] = por_uid[uid]

        # Reordenar una zona no es cambiar de zona: no pasa por mover(), no
        # reinicia habilidades usadas y no dispara efectos de salida/entrada.
        castillo.clear()
        castillo.extend(reordenado)
        self.log.add_privado(
            "mirar_orden",
            jugador,
            destinatarios=(jugador,),
            dueno_castillo=dueno,
            uids_mirados=list(miradas),
            orden=list(nuevo_orden),
            convencion="orden[0] es el siguiente robo",
        )

    def resolver_reparto_mirado_castillo(
        self,
        contexto: _ContextoMirarCastillo,
        uids_mano: tuple[int, ...] | list[int],
        uids_fondo: tuple[int, ...] | list[int],
        orden_tope: tuple[int, ...] | list[int],
        *,
        jugador: int,
        uids_cementerio: tuple[int, ...] | list[int] = (),
        uids_destierro: tuple[int, ...] | list[int] = (),
        barajar_resto: bool = False,
        orden_fondo: tuple[int, ...] | list[int] | None = None,
        orden_movimientos: tuple[int, ...] | list[int] | None = None,
    ) -> None:
        """Resuelve destinos elegidos para las cartas observadas del Castillo.

        Todas las identidades y el orden se validan antes del primer cambio.
        Solo los traslados efectivos a la Mano o al Cementerio usan ``mover``;
        las cartas asignadas al tope o al fondo se reordenan dentro del mismo
        deque, conservando su estado de copia. El grupo que vuelve al tope
        ocupa, en su orden confirmado, las primeras posiciones físicas
        capturadas de las cartas miradas; las cartas no miradas conservan su
        orden y las asignadas al fondo se añaden al final. Si ``barajar_resto``
        es cierto, se mezclan las cartas supervivientes solo después de los
        movimientos y únicamente si el Castillo no quedó vacío.
        """
        from .cards import Zone

        def uids_estrictas(valores, etiqueta: str) -> tuple[int, ...]:
            if not isinstance(valores, (tuple, list)) or any(
                    type(uid) is not int for uid in valores):
                raise ErrorDeInvariante(
                    f"{etiqueta} requiere una secuencia de UID enteras estrictas"
                )
            return tuple(valores)

        mirados = (contexto.uids_mirados if isinstance(
            contexto, _ContextoMirarCastillo,
        ) else ())
        a_mano = uids_estrictas(uids_mano, "el destino Mano de Mirar")
        a_cementerio = uids_estrictas(
            uids_cementerio, "el destino Cementerio de Mirar",
        )
        a_destierro = uids_estrictas(
            uids_destierro, "el destino Destierro de Mirar",
        )
        al_fondo = uids_estrictas(uids_fondo, "el destino fondo de Mirar")
        al_tope = uids_estrictas(orden_tope, "el orden tope de Mirar")
        if orden_fondo is not None:
            orden_fondo = uids_estrictas(orden_fondo, "el orden fondo de Mirar")
        if orden_movimientos is not None:
            orden_movimientos = uids_estrictas(
                orden_movimientos, "el orden de movimientos de Mirar",
            )
        if len(set(mirados)) != len(mirados):
            raise ErrorDeInvariante("la lista de cartas miradas contiene duplicados")
        destinos = (*a_mano, *a_cementerio, *a_destierro, *al_fondo, *al_tope)
        if len(set(destinos)) != len(destinos):
            raise ErrorDeInvariante("una carta mirada tiene más de un destino")
        if len(destinos) != len(mirados) or set(destinos) != set(mirados):
            raise ErrorDeInvariante(
                "Mano, Cementerio, Destierro, fondo y tope deben asignar "
                "exactamente todas las cartas miradas"
            )
        if orden_fondo is not None:
            if (len(orden_fondo) != len(al_fondo)
                    or len(set(orden_fondo)) != len(orden_fondo)
                    or set(orden_fondo) != set(al_fondo)):
                raise ErrorDeInvariante(
                    "el orden del fondo debe contener exactamente sus cartas asignadas"
                )
            al_fondo = orden_fondo
        if contexto.extremo == "fondo" and (al_fondo or barajar_resto):
            raise ErrorDeInvariante(
                "Mirar del fondo no admite cartas al fondo ni barajar el resto")
        if orden_movimientos is not None:
            destinos_movidos = (*a_mano, *a_cementerio, *a_destierro)
            if (len(orden_movimientos) != len(destinos_movidos)
                    or len(set(orden_movimientos)) != len(orden_movimientos)
                    or set(orden_movimientos) != set(destinos_movidos)):
                raise ErrorDeInvariante(
                    "el orden de movimientos debe contener exactamente las cartas "
                    "asignadas a Mano o Cementerio"
                )

        antes, por_uid = self._validar_contexto_mirar_castillo(
            contexto, jugador,
        )
        dueno = contexto.dueno
        castillo = self.jugadores[dueno].castillo

        # Las referencias se capturan antes de mover; ningún UID se vuelve a
        # buscar después de que cambien las colecciones.
        cartas_mano = [por_uid[uid] for uid in a_mano]
        cartas_cementerio = [por_uid[uid] for uid in a_cementerio]
        cartas_destierro = [por_uid[uid] for uid in a_destierro]
        cartas_fondo = [por_uid[uid] for uid in al_fondo]
        cartas_tope = [por_uid[uid] for uid in al_tope]
        mirados_set = set(mirados)

        destinos_por_uid = {
            **{c.uid: Zone.MANO for c in cartas_mano},
            **{c.uid: Zone.CEMENTERIO for c in cartas_cementerio},
            **{c.uid: Zone.DESTIERRO for c in cartas_destierro},
        }
        orden_real = (tuple(orden_movimientos) if orden_movimientos is not None
                      else (*a_mano, *a_cementerio, *a_destierro))
        # El lote debe estar completamente habilitado antes del primer mover():
        # mover() mantiene la prohibición ordinaria de las cartas que se están
        # jugando, pero comprobarla dentro del bucle podría dejar movimientos
        # previos aplicados si una carta posterior adquirió esa protección.
        for uid in orden_real:
            if not puede_interactuar(por_uid[uid]):
                raise _MirarCastilloObsoleto(
                    f"la carta mirada {uid} dejó de poder interactuar antes del movimiento"
                )
        for uid in orden_real:
            carta = por_uid[uid]
            destino = destinos_por_uid[uid]
            self.mover(
                carta, destino,
                razon=("mirar_a_mano" if destino is Zone.MANO
                       else "mirar_a_destierro" if destino is Zone.DESTIERRO
                       else "mirar_a_cementerio"),
                privado_para=((jugador,) if destino is Zone.MANO else None),
            )
            # La derrota por Castillo vacío es una comprobación continua:
            # mover la última carta desde el Castillo a la Mano decide la
            # partida en ese mismo instante, igual que Robar o Botar la última.
            # Se comprueba tras cada movimiento, antes de completar la
            # resolución del reparto mirado.
            if not self.jugadores[dueno].castillo and not self.terminada:
                self.registrar_perdida(dueno, "castillo_vacio_al_mirar")

        # Reemplaza las primeras posiciones originalmente miradas por el
        # orden confirmado al tope. Las cartas protegidas/no observadas quedan
        # en sus posiciones relativas, incluso cuando una protección está en
        # medio del tramo observado. Las miradas enviadas al fondo o movidas
        # salen de esos huecos y las del fondo se anexan después del resto.
        orden_devuelto_fondo: list[CardInst] = []
        if contexto.extremo == "fondo":
            no_miradas = [carta for carta in antes if carta.uid not in mirados_set]
            if contexto.devolver_resto_al_fondo:
                # FAQ Imperio 26-10-2026, Sarcófago Impío: mismo extremo.
                castillo_reconstruido = no_miradas
                orden_devuelto_fondo = cartas_tope
            else:
                castillo_reconstruido = [*cartas_tope, *no_miradas]
        else:
            tope_por_posicion = dict(zip(
                contexto.posiciones_miradas[:len(cartas_tope)], cartas_tope,
            ))
            castillo_reconstruido = []
            for indice, carta in enumerate(antes):
                carta_tope = tope_por_posicion.get(indice)
                if carta_tope is not None:
                    castillo_reconstruido.append(carta_tope)
                elif carta.uid not in mirados_set:
                    castillo_reconstruido.append(carta)

        castillo.clear()
        castillo.extend([*castillo_reconstruido, *cartas_fondo, *orden_devuelto_fondo])
        self.log.add_privado(
            "mirar_destinos_resueltos", jugador,
            destinatarios=(jugador,),
            dueno_castillo=dueno,
            uids_mirados=list(mirados),
            a_mano=[c.uid for c in cartas_mano],
            a_cementerio=[c.uid for c in cartas_cementerio],
            al_fondo=[c.uid for c in cartas_fondo],
            orden_tope=[] if contexto.devolver_resto_al_fondo else [c.uid for c in cartas_tope],
            orden_fondo=[c.uid for c in (*cartas_fondo, *orden_devuelto_fondo)],
        )
        # ECL-027 P2 (DAR 08:45-49): sin «resto» (todas las miradas se
        # llevaron a la Mano o al Cementerio y ninguna sigue en el Castillo) no
        # hay nada que Barajar, y Mirar no es buscar ni mostrar: no se baraja.
        hay_resto = bool(cartas_tope or cartas_fondo)
        if barajar_resto and hay_resto and castillo and not self.terminada:
            if self.rng is None:
                raise ErrorDeInvariante(
                    "Mirar con barajar_resto requiere el RNG compartido del juego"
                )
            self.barajar_castillo(
                dueno, self.rng, razon="mirar_barajar_resto",
                solo_interactuables=True,
            )
            # ECL-028 H3 (CP-091): las cartas del "resto" que vuelven al
            # Castillo son cartas Barajadas por quien ejecuta la instruccion
            # (08:45-49). No se anota nada sin resto (Barajar 0 cartas).
            self.registrar_historial(
                jugador, "barajo", cantidad=len(cartas_tope) + len(cartas_fondo))
            if self.historial_leido("barajo"):
                self.log.registrar_criterio_provisional_aplicado(
                    *CRITERIO_CP091, destinatarios=(), solo_auditoria=True,
                    jugador_aplicacion=jugador)

    def _enviar_armas_sin_portador(
        self, portador: CardInst, razon: str = "portador_deja_de_ser_aliado",
    ) -> None:
        """Las Armas de un Aliado que deja de serlo van al Cementerio
        (08:405-409) y SALEN DEL JUEGO (ECL-026 P6, CP-071 revisado).

        Mueve igual que antes (``_arrastrar_armas``) y deja anotada la salida
        de cada Arma (con el controlador que tenia) en
        ``salidas_armas_pendientes``: ``Game.despachar_armas_sin_portador`` la
        entrega al despachador comun de salidas («Cuando salga del juego»,
        #141, #172, #235). NO es una destruccion: no pasa por Destruir.
        """
        previos: list[tuple[CardInst, int | None]] = []
        for uid in list(portador.armas):
            for dueno in self.jugadores:
                arma = dueno.find(uid)
                if arma is not None:
                    if arma.zona.en_juego:
                        previos.append((arma, arma.controller))
                    break
        self._arrastrar_armas(portador, Zone.CEMENTERIO, razon)
        for arma, previo in previos:
            if arma.zona is Zone.CEMENTERIO:
                self.salidas_armas_pendientes.append({
                    "inst": arma, "razon": "arma_sin_portador",
                    "controlador_previo": previo})

    def _enviar_arma_sin_portador(
        self, portador: CardInst, arma: CardInst | None, razon: str,
    ) -> bool:
        """Desanexa UNA Arma y la envia al Cementerio de su dueño.

        Reutiliza la salida comun: conserva el controlador previo y deja la
        Arma en ``salidas_armas_pendientes`` para que ``Game`` despache las
        habilidades de salida. No es una destruccion: el motivo se registra
        con ``razon`` y no se emite ningun evento de destruccion.
        """
        if arma is None:
            return False
        portador_previo = portador.uid
        if arma.uid in portador.armas:
            portador.armas.remove(arma.uid)
        if not arma.zona.en_juego:
            return False
        controlador_previo = arma.controller
        self.mover(arma, Zone.CEMENTERIO, razon=razon, barajar_castillo=False)
        if arma.zona is Zone.CEMENTERIO:
            self.salidas_armas_pendientes.append({
                "inst": arma, "razon": "arma_sin_portador",
                "controlador_previo": controlador_previo,
                "portador_previo": portador_previo})
            return True
        return False

    def _arrastrar_armas(self, portador: CardInst, destino: Zone, razon: str) -> None:
        """Las Armas que porta un Aliado siguen al Aliado a SU MISMA zona.

        Dictamen (Regla de Arrastre de Zona de Destino, 03_tipos_de_carta.md:12-15
        y el Ejemplo Oficial de la Ballesta): "Cuando un Aliado que porta un Arma
        sale del juego, el Arma es enviada a la misma Zona de destino que ese
        Aliado, pero correspondiente al **dueno del Arma**".

        Tres consecuencias, y las tres importan:

        * **La zona es la del Aliado, no el Cementerio.** Barajado -> Castillo.
          Subido a la mano -> mano. Desterrado -> **Destierro**.
        * **Eldueño es el del Arma, no el del portador ni su controlador.** Con la
          Ballesta, un Arma del rival jugada en mi Aliado, si mi Aliado se va, el
          Arma vuelve a la mano **de su dueno**, que no soy yo. El codigo viejo
          buscaba en `portador.controller`, que es justo el caso que el ejemplo
          oficial del DAR pone.
        * **Arrastrar no es destruir.** Un Arma enviada al Destierro no dispara
          "cuando un Arma sea destruida". Por eso no se emite el evento de
          destruccion aqui.

        Lo que NO se aplica aqui es la regla de "Arma sin portador valido -> al
        Cementerio": esa es para cuando el Aliado **se queda** en juego y ya no
        puede portar el Arma (perdió la capacidad de llevar dos, o dej�� de ser
        del tipo que el Arma admite). Se resuelve en otro sitio, porque es otro
        caso: el Aliado sigue en juego.
        """
        if not portador.armas:
            return
        juego = self._juego() if callable(self._juego) else self._juego
        con_reemplazo_salida = (
            juego is not None
            and razon in ("portador_a_cementerio", "portador_sale_de_juego")
        )
        for uid in list(portador.armas):
            arma = None
            for dueno in self.jugadores:
                candidata = dueno.find(uid)
                if candidata is not None:
                    arma = candidata
                    break
            if arma is None:
                continue
            if con_reemplazo_salida and arma.zona.en_juego:
                entrada_arma = getattr(juego, "habilidades", {}).get(arma.def_id) or {}
                modo_salir = entrada_arma.get("al_salir_portador")
                if (modo_salir in ("subir_o_cambiar_portador",
                                   "cambiar_portador_opcional")
                        and self.tipo_efectivo(arma) is CardType.ARMA):
                    from . import continuas as _C

                    if not _C.silenciada(juego, arma):
                        if modo_salir == "cambiar_portador_opcional":
                            jug_arma = (arma.owner if arma.controller is None
                                        else arma.controller)
                            otros = [
                                c for c in juego._portadores_legales_arma(
                                    jug_arma, arma, portadores="propios")
                                if c.uid != portador.uid
                            ]
                            if not otros:
                                # Sin otro portador legal, sale con el portador.
                                pass
                            else:
                                if arma.uid in portador.armas:
                                    portador.armas.remove(arma.uid)
                                self._armas_version += 1
                                juego._resolver_al_salir_portador_arma(
                                    arma, arma.controller, portador.uid,
                                    modo=modo_salir,
                                    destino=destino, razon=razon,
                                )
                                continue
                        else:
                            if arma.uid in portador.armas:
                                portador.armas.remove(arma.uid)
                            self._armas_version += 1
                            juego._resolver_al_salir_portador_arma(
                                arma, arma.controller, portador.uid,
                                modo=modo_salir,
                                destino=destino, razon=razon,
                            )
                            continue
            # Se usa `mover()` para conservar la zona, el dueño y el registro
            # normal del cambio. `mover()` resuelve por dueño las zonas fuera
            # del juego, incluido el Castillo; la mezcla del Castillo la hace
            # el movimiento del portador una sola vez por dueño.
            self.mover(
                arma, destino,
                index=("fondo" if destino is Zone.CASTILLO else None),
                razon=razon,
                barajar_castillo=False,
            )
        portador.armas.clear()

    def barajar_castillo(
        self,
        dueno: int,
        rng: Rng,
        razon: str = "",
        *,
        solo_interactuables: bool = False,
    ) -> None:
        """Baraja el Castillo de ``dueno``.

        Se usa en el inicio, en el mulligan y tras una búsqueda en el Castillo:

        * Tras preparar los mazos al inicio de la partida.
        * Tras el mulligan de pago, para que la mano reordenada no revele nada.
        * Tras una BUSQUEDA en el Castillo: "Siempre que se busque una carta en
          un Castillo, ese Castillo debe ser barajado posteriormente, se haya
          encontrado o no el objeto de busqueda" (Glosario "Buscar"). Sin esto
          la composicion del Castillo se filtraria y la siguiente busqueda
          seria predecible.

        OJO: este metodo estaba duplicado en el fichero y la segunda definicion
        pisaba a la primera, rompiendo la llamada del mulligan (que pasa
        ``razon``). Una definicion duplicada que pisa a otra es la clase de bug
        que solo aparece al leer el fichero entero, no al ejecutar la ruta que
        uno tiene en la cabeza.
        """
        j = self.jugadores[dueno]
        if solo_interactuables:
            # Mirar con `barajar_resto` mezcla las cartas que siguen siendo
            # interactuables en sus posiciones actuales. Una carta protegida
            # no se manipula ni pierde su hueco por este barajado.
            posiciones = [
                indice for indice, carta in enumerate(j.castillo)
                if puede_interactuar(carta)
            ]
            cartas = [j.castillo[indice] for indice in posiciones]
            rng.shuffle(cartas)
            for indice, carta in zip(posiciones, cartas):
                j.castillo[indice] = carta
        else:
            cartas = list(j.castillo)
            rng.shuffle(cartas)
            j.castillo.clear()
            j.castillo.extend(cartas)
        self.log.add(
            "barajar_castillo", dueno, n=len(j.castillo), razon=razon or None,
        )

    def barajar_cementerio(
        self, dueno: int, rng: Rng, n: int | None = None, al_mazo: bool = True
    ) -> list[CardInst]:
        """Baraja cartas del Cementerio. Si ``al_mazo`` las devuelve al Castillo,
        si no las sube a la mano.

        Siempre se muestran al oponente para verificar cuales son (DAR 8).

        IMPORTANTE: usa ``mover()`` en vez de quitar de la lista a mano. Una
        version anterior hacia ``c.zona = MANO`` sin agregar la carta a
        ``j.mano``, y las cartas se perdian: el fuzz lo detecto como
        "I1: 48 cartas en zonas (esperado 50)".
        """
        j = self.jugadores[dueno]
        fuente = j.cementerio
        if n is not None and n <= 0:
            # Barajar 0 no altera el Castillo ni mueve cartas. En particular,
            # ``fuente[-0:]`` equivale a la lista completa en Python.
            return []
        elegidas = fuente[-n:] if n is not None else list(fuente)
        if not elegidas:
            return []
        destino = Zone.CASTILLO if al_mazo else Zone.MANO
        if destino is Zone.CASTILLO:
            # Revelar el lote completo antes de que la primera carta pase a la
            # zona privada. Este evento no baraja; el barajado de abajo sigue
            # siendo el único que corresponde a esta operación.
            for c in elegidas:
                self.revelar_publicamente(
                    c, motivo="barajada_desde_cementerio", jugador=dueno
                )
        for c in elegidas:
            # "fondo" es arbitrario a proposito: acto seguido se baraja el mazo
            # entero, asi que la posicion final es uniforme sea cual sea. Se pasa
            # un extremo explicito porque `mover` al Castillo no admite defecto.
            self.mover(c, destino,
                       index=("fondo" if destino is Zone.CASTILLO else None),
                       razon="barajar_cementerio")
        if destino is Zone.CASTILLO:
            # Dictamen de la especialista (08_glosario.md:36-42): "Barajar" es
            # revolver el MAZO CASTILLO ENTERO. La version anterior insertaba la
            # carta en un indice al azar y dejaba el resto del mazo en su orden,
            # con lo que el resultado era una MEZCLA de "no hacer nada" y
            # "barajar": la carta nueva quedaba en posicion aleatoria, pero
            # todo lo demas conservaba su sitio.
            #
            # No es lo mismo, y hay un caso donde se nota: si el turno anterior
            # mandaste un Aliado al fondo del Castillo (#013 Asmodeus), con el
            # codigo viejo ese Aliado seguia abajo para siempre. El texto dice
            # que "un efecto de Barajar destruye cualquier orden previo".
            self.barajar_castillo(dueno, rng, razon="barajar_cementerio")
        self.log.add(
            "barajar_cementerio",
            dueno,
            n=len(elegidas),
            destino=destino.value,
            mostradas=(destino is Zone.CASTILLO),
        )
        return elegidas

    # -- robo y limite de mano ---------------------------------------
    def puede_salir_del_juego(self, inst: CardInst,
                              fuente: CardInst | None = None) -> bool:
        """¿Puede esta carta pasar de la mesa a una zona fuera de juego?

        Y aqui hay una pregunta previa que parece obvia y no lo es: **solo se
        pregunta si la carta esta EN JUEGO**. "No puede salir del juego" (#085,
        #134, #151, #213, #244) es una habilidad CONTINUA, y las continuas solo
        funcionan mientras la carta esta en juego en la mesa, "salvo que la carta
        indique expresamente lo contrario" (DAR 7.2 y 7.3).

        Y mover una carta del Cementerio al Castillo NO es salir del juego: el
        Cementerio ya es una zona fuera de juego (DAR 2.7), asi que una carta que
        esta ahi no tiene proteccion continua activa. Antes esta comprobacion
        solo miraba el contador de turnos, y el resultado era que Altar de Moloch
        en el Cementerio no se podia barajar nunca, con una proteccion que alli no
        existe. #011 Leviathan ("No puede ser Barajado") si es una immunity
        especifica y标本 su propia keyword, no esta.

        La caducidad va por numero de turno, no con un booleano que haya que
        apagar. "Hasta tu proximo turno" significa que en cuanto vuelve a
        empezar su turno, la proteccion ya no aplica, y con un numero eso sale
        solo. Con un booleano, olvidarse de apagarlo al empezar el turno
        convertiria la proteccion en permanente, que es el fallo invisible mas
        caro que hay: la carta se vuelve injugable y nada dice por que.
        """
        from . import continuas as C

        if not C.esta_en_juego(inst):
            return True
        # El marcador es el turno en el que la proteccion CADUCA, no el ultimo
        # turno en el que sigue viva. "Hasta tu proximo turno" significa que en
        # cuanto vuelve a empezar su turno ya no aplica. Con la comparacion al
        # reves (protegida mientras el turno sea MENOR) la proteccion duraba un
        # turno de mas, que es justo el fallo de "no puede salir del juego".
        # El marcador es un efecto de OTRA carta aplicado a esta: no depende
        # de la habilidad de la carta y el silencio no lo quita.
        if (inst.no_puede_salir_hasta_turno >= 0
                and self.turno < inst.no_puede_salir_hasta_turno):
            return False
        # F4 oleada 3 (D.KWTEMP): «no puede salir del juego» concedido por un
        # efecto con duracion (#159 Jafet): estado temporal de la copia, lectura
        # unica ``cards.estado_temporal``; tampoco depende de su habilidad.
        if inst.efectos_temporales and estado_temporal(inst, "no_sale"):
            return False
        if (fuente is not None and inst.zona is Zone.LINEA_ATAQUE
                and self.protecciones_linea_ataque):
            for _pr in self.protecciones_linea_ataque:
                if (_pr.get("uid") != inst.uid or inst.identidad_copia is None
                        or _pr.get("identidad_copia") != inst.identidad_copia):
                    continue
                if _pr.get("duracion") == "proximo_turno":
                    if (self.turno > int(_pr.get("turno_activacion", -1))
                            and self.turno_de == _pr.get("dueno_efecto")):
                        continue
                elif self.turno > int(_pr.get("hasta_turno", -1)):
                    continue
                return False
        # #244 Altar de Moloch: la misma proteccion, pero SOLO mientras el
        # punto de temporizacion pertenece a la Batalla Mitologica («en Batalla
        # Mitologica ... hasta tu proximo turno»). La caducidad de turno la
        # lleva el propio efecto temporal; la fase se consulta aqui para no
        # sobreproteger fuera del combate.
        if (inst.efectos_temporales
                and estado_temporal(inst, "no_sale_batalla")
                and isinstance(self.tp, TP) and es_batalla(self.tp)):
            return False
        # ECL-026 P2: la habilidad «No puede salir del juego» (impresa o
        # concedida, #151) es una restriccion de la propia carta: desaparece
        # si pierde la habilidad. PREDICADO UNICO de todas las rutas.
        juego = self._juego() if self._juego is not None else None
        if juego is not None and C.restriccion_propia_salir_del_juego(
                juego, inst, fuente):
            return False
        if juego is not None:
            for _rs in C.restricciones_sobre(juego, inst, "salir_del_juego"):
                if not _rs.fuentes_bloqueadas or C.fuente_bloqueada(
                        juego, _rs, fuente, inst.jugador_de_juego):
                    return False
        return True

    def robar(self, dueno: int, n: int = 1, rng: Rng | None = None) -> list[CardInst]:
        """Roba ``n`` cartas del TOPE del Castillo a la mano.

        "Robar. Tomar una carta del tope de un Mazo Castillo y ponerla en la mano"
        (08_glosario.md:475-478). Una a una: un "Roba 3" son tres robos
        sucesivos de 1 carta (08_glosario.md:479-480), que es lo que hace el
        bucle, y por eso un futuro "cuando robas una carta" veria 3 eventos.

        Protección durante la jugada (DAR 6.34-36 y dictamen del especialista):
        Si una carta en el tope o en el Castillo está siendo jugada
        (jugandose=True), está protegida de interacciones ordinarias:
        no se roba a sí misma, se omite y se toma la siguiente carta legal en orden
        desde el tope sin extraer ni reordenar las cartas protegidas.
        Sigue contando físicamente para comprobar si el Castillo está vacío. Si no
        quedan cartas elegibles pero el Castillo aún contiene cartas protegidas,
        se obtienen cero cartas sin declarar derrota en ese momento.

        La perdida se comprueba AL FINAL sobre la colección física del Castillo.
        """
        j = self.jugadores[dueno]
        robadas: list[CardInst] = []
        for _ in range(n):
            candidata = next((c for c in j.castillo if puede_interactuar(c)), None)
            if candidata is None:
                if not robadas and not j.castillo:
                    self.log.add("robar_mazo_vacio", dueno,
                                 pedido=n, robadas=len(robadas))
                break
            j.castillo.remove(candidata)
            candidata.zona = Zone.MANO
            # La Mano es zona FUERA del juego: al robar, la carta pierde el
            # controlador. Esta ruta no pasa por `mover` porque robar manipula
            # la lista directamente (y tiene que respectar el orden del deque,
            # que es el tope), asi que la normalizacion va aqui. Sin esto una
            # carta robada conservaba un controlador que ya no significa nada.
            candidata.controller = None
            j.mano.append(candidata)
            self._renovar_identidad_copia(candidata)
            self._anotar_movimiento(candidata, Zone.CASTILLO, Zone.MANO, "robar")
            robadas.append(candidata)
        self.log.add("robar", dueno, n=len(robadas), cartas=[c.uid for c in robadas],
                     castillo_restante=len(j.castillo))
        if not j.castillo and not self.terminada:
            self.registrar_perdida(dueno, "castillo_vacio_al_robar")
        return robadas

    def exceso_mano(self, dueno: int) -> int:
        j = self.jugadores[dueno]
        if j.sin_limite_mano_hasta_turno and self.turno <= j.sin_limite_mano_hasta_turno:
            return 0
        return max(0, len(j.mano) - LIMITE_MANO)

    # OJO: no existe un ``descartar_por_limite`` aqui a proposito. El descarte
    # por limite de mano es una DECISION del jugador (elige QUE descartar), asi
    # que va por Game.acciones_legales() -> Action.descartar(uids) -> mover().
    # Una version anterior de este metodo descartaba las primeras n cartas sin
    # preguntar, y nunca se llamo: era codigo muerto que ademas habria
    # contradicho las reglas.

    # -- dano --------------------------------------------------------
    def generar_oro_virtual(
        self, jugador: int, n: int = 1, filtro="", *, restriccion=None,
        duracion: str = DURACION_FIN_TURNO,
        efecto_al_usar: dict | None = None,
    ) -> int:
        """Genera ``n`` Oros VIRTUALES para el jugador.

        NO crea cartas. El DAR Glosario "Generar" es explicito: "no son cartas
        fisicas". Cada llamada añade un lote independiente con identidad,
        restricción y vencimiento propios. La duración ordinaria expira al final
        del turno de generación; la duración especial usa el siguiente inicio
        del turno del beneficiario.
        """
        regla, vence = validar_generacion_oro(
            jugador, n, len(self.jugadores), filtro,
            restriccion=restriccion, duracion=duracion,
        )
        j = self.jugadores[jugador]
        if n == 0:
            return j.oro_virtual

        credito = j.agregar_credito_oro_virtual(
            n, regla, duracion=vence, turno_generacion=self.turno,
            inicio_turno_vencimiento=(
                j.inicios_turno + 1
                if vence == DURACION_COMIENZO_PROXIMO_TURNO else None
            ),
            efecto_al_usar=efecto_al_usar,
        )
        filtro_compat = restriccion_historica(regla)
        datos_generacion = dict(
            credito_id=credito.identificador, cantidad=n, total=j.oro_virtual,
            filtro=filtro_compat or None,
            restriccion=serializar_restriccion_oro(regla),
            duracion=vence, turno_generacion=self.turno,
        )
        if credito.inicio_turno_vencimiento is not None:
            datos_generacion["inicio_turno_vencimiento"] = (
                credito.inicio_turno_vencimiento
            )
        self.log.add(
            "oro_virtual_generado", jugador,
            **datos_generacion,
        )
        # F4 D.HIST (#025/#065): el Oro generado es un hecho del turno. No crea
        # una carta, así que no pasa por `_registrar_entrada_para_limites`;
        # sin este registro, «generó más de un Oro» no se podría consultar.
        self.registrar_historial(
            jugador, "genero", tipo_carta="oro", cantidad=n,
        )
        return j.oro_virtual

    def ataco_en_turno_propio_anterior(self, jugador: int) -> bool:
        """«Si atacaste en tu anterior turno» (#136; ECL-025, CP-086). PURA.

        El último turno PROPIO completo del jugador: en su turno, el
        anterior a este (``ataco_turno_anterior``); en el turno del rival
        (p. ej. #136 jugado en la Guerra de Talismanes como defensor), el
        último turno propio ya terminado, que aún está en ``ataco_este_turno``
        porque el desplazamiento solo ocurre al empezar el turno propio.
        """
        j = self.jugadores[jugador]
        if self.turno_de == jugador:
            return bool(j.ataco_turno_anterior)
        return bool(j.ataco_este_turno)

    def jugo_tipo_en_turno_propio_anterior(self, jugador: int, tipo: str) -> bool:
        j = self.jugadores[jugador]
        clave = str(tipo).strip().casefold()
        if self.turno_de == jugador:
            return clave in j.tipos_jugados_turno_anterior
        return clave in j.tipos_jugados_este_turno

    # -- historial del turno (F4 oleada 3, D.HIST) ----------------------
    _NOMBRE_TIPO_HISTORIAL = {
        CardType.ALIADO: "aliado", CardType.TOTEM: "totem",
        CardType.ARMA: "arma", CardType.ORO: "oro",
        CardType.TALISMAN: "talisman",
    }

    def historial_leido(self, evento: str) -> bool:
        """¿Alguna carta de la partida (en cualquier zona) lee ``evento`` del
        historial? PURA. Un criterio del historial (CP-091) solo avisa si puede
        cambiar un resultado."""
        lee = getattr(self, "_lectores_historial", {}).get(evento)
        return bool(lee) and any(
            c.def_id in lee for j in self.jugadores for c in j.todas())

    def tipo_historial(self, inst: CardInst) -> str:
        """Nombre del tipo actual de ``inst`` en el historial."""
        if inst.def_id < 0:               # Oro de prueba, sin definicion
            return "oro"
        return self._NOMBRE_TIPO_HISTORIAL[self.tipo_efectivo(inst)]

    def registrar_historial(
        self, jugador: int, evento: str, *, inst: CardInst | None = None,
        tipo_carta: str | None = None, coste: int | None = None,
        cantidad: int = 1, def_id: int | None = None,
        objeto: CardInst | None = None,
    ) -> RegistroHistorial:
        """Anota un hecho del turno en curso en el historial de ``jugador``.

        No escribe en el log ni usa RNG (las huellas de partida no cambian).
        Con ``inst`` toma de ella ``uid``, ``token`` (orden de entrada en
        juego), ``def_id`` y, si no se da, el tipo. ``objeto`` (F5 lote 134)
        es la segunda copia de un hecho que relaciona DOS cartas: hoy solo
        «bloqueo» (``inst`` = bloqueador, ``objeto`` = atacante bloqueado).
        """
        if evento not in EVENTOS_HISTORIAL:
            raise ErrorDeInvariante(f"evento de historial desconocido: {evento!r}")
        if tipo_carta is not None and tipo_carta not in TIPOS_HISTORIAL:
            raise ErrorDeInvariante(f"tipo de historial desconocido: {tipo_carta!r}")
        uid = token = None
        if inst is not None:
            uid, token = inst.uid, inst.orden_entrada
            def_id = inst.def_id if def_id is None else def_id
            if tipo_carta is None:
                tipo_carta = self.tipo_historial(inst)
        objeto_uid = objeto_token = None
        if objeto is not None:
            objeto_uid, objeto_token = objeto.uid, objeto.orden_entrada
        registro = RegistroHistorial(
            turno=self.turno, evento=evento, tipo_carta=tipo_carta,
            coste=coste, uid=uid, token=token, def_id=def_id,
            cantidad=cantidad, objeto_uid=objeto_uid,
            objeto_token=objeto_token,
        )
        self.jugadores[jugador].historial.append(registro)
        if evento in ("jugada", "jugada_sin_coste") and tipo_carta:
            self.jugadores[jugador].tipos_jugados_este_turno.add(str(tipo_carta).strip().casefold())
        return registro

    def turno_historial(self, jugador: int, cual: str) -> int | None:
        """Turno global que designa ``cual`` para ``jugador``. PURA.

        ``este`` = el turno en curso. ``anterior_propio`` = el turno anterior
        DE ESE JUGADOR, no necesariamente dos turnos atrás: usa quien
        concluyó efectivamente cada turno. ``None`` si no existe.
        """
        if cual == "este":
            return self.turno
        if cual == "anterior_propio":
            if self.turno <= 1:
                return None
            if self.turno - 1 in self.ultimos_turnos_cerrados.values():
                return self.ultimos_turnos_cerrados.get(jugador)
            # Conserva fixtures que fijan un punto ya avanzado sin pasar
            # por la transición real. Una partida en curso siempre tiene
            # registrado qué jugador cerró el turno previo.
            turno = self.turno - (2 if self.turno_de == jugador else 1)
            return turno if turno >= 1 else None
        if cual == "anterior":
            # F5 lote 122 (#1054 Capit?n del Demeter): ?desde tu turno
            # anterior? incluye el turno global inmediatamente anterior.
            turno = self.turno - 1
            return turno if turno >= 1 else None
        return None

    def contar_historial(
        self, jugador: int, cual: str, evento,
        *, tipos: "tuple | None" = None, coste_min: int | None = None,
        coste_max: int | None = None, def_ok=None,
        uid: int | None = None, token: int | None = None,
    ) -> int:
        """Suma de ``cantidad`` de los registros que cumplen los criterios.
        PURA (no escribe nada). ``def_ok`` es un predicado sobre ``def_id``;
        ``uid``/``token`` acotan a una copia concreta.

        ``evento`` puede ser un nombre o una colección. Una colección suma
        los hechos; Trono del Cielo exige umbrales separados por la FAQ.
        """
        eventos = (evento,) if isinstance(evento, str) else tuple(evento)
        turno = self.turno_historial(jugador, cual)
        if turno is None:
            return 0
        total = 0
        for r in self.jugadores[jugador].historial:
            if r.turno != turno or r.evento not in eventos:
                continue
            if tipos is not None and r.tipo_carta not in tipos:
                continue
            if coste_min is not None and (r.coste is None or r.coste < coste_min):
                continue
            if coste_max is not None and (r.coste is None or r.coste > coste_max):
                continue
            if def_ok is not None and (r.def_id is None or not def_ok(r.def_id)):
                continue
            if uid is not None and (r.uid != uid or r.token != token):
                continue
            total += r.cantidad
        return total

    def _podar_historial(self) -> None:
        """Guarda la ventana ordinal y el último turno real de cada jugador."""
        minimo = self.turno - 2
        for j in self.jugadores:
            if j.historial and j.historial[0].turno < minimo:
                anterior = self.ultimos_turnos_cerrados.get(j.indice)
                j.historial[:] = [
                    r for r in j.historial
                    if r.turno >= minimo or r.turno == anterior]

    def registrar_inicio_turno_oro_virtual(self, jugador: int) -> None:
        """Avanza la identidad temporal del beneficiario y expira lo vencido.

        El contador es local a cada jugador. En el punto real de inicio se
        incrementa y se eliminan primero los créditos preexistentes cuyo
        objetivo ya llegó; cualquier generación posterior a este punto queda
        asociada al siguiente inicio, no expira retroactivamente.
        """
        if type(jugador) is not int or not 0 <= jugador < len(self.jugadores):
            raise ValueError(f"jugador inválido al iniciar turno: {jugador!r}")
        j = self.jugadores[jugador]
        j.inicios_turno += 1
        self._podar_historial()         # F4 D.HIST: reinicio por turno
        # F3 etapa 8C-2 (#136): «atacaste en tu anterior turno».
        j.ataco_turno_anterior = j.ataco_este_turno
        j.ataco_este_turno = False
        self.expirar_efectos_comienzo_turno(jugador)
        vencidos = []
        for credito in j.creditos_oro_virtual:
            if credito.duracion != DURACION_COMIENZO_PROXIMO_TURNO:
                continue
            if type(credito.inicio_turno_vencimiento) is not int:
                raise ErrorDeInvariante(
                    f"el crédito virtual {credito.identificador} de P{jugador} "
                    "no tiene un vencimiento por inicio de turno válido"
                )
            if credito.inicio_turno_vencimiento <= j.inicios_turno:
                vencidos.append(credito)
        self._eliminar_creditos_oro_virtual(
            j, vencidos,
            beneficiario=jugador,
            punto_expiracion="comienzo_turno",
            inicio_turno=j.inicios_turno,
        )

    def _eliminar_creditos_oro_virtual(
        self, jugador: PlayerState, vencidos: list, **datos_evento,
    ) -> None:
        if not vencidos:
            return
        total = sum(c.cantidad for c in vencidos)
        creditos_evento = []
        for credito in vencidos:
            datos = {
                "credito_id": credito.identificador,
                "cantidad": credito.cantidad,
                "restriccion": serializar_restriccion_oro(credito.restriccion),
                "duracion": credito.duracion,
                "turno_generacion": credito.turno_generacion,
            }
            if credito.inicio_turno_vencimiento is not None:
                datos["inicio_turno_vencimiento"] = credito.inicio_turno_vencimiento
            creditos_evento.append(datos)
        self.log.add(
            "oro_virtual_expira", jugador.indice,
            perdidos=total, creditos=creditos_evento, **datos_evento,
        )
        ids = {c.identificador for c in vencidos}
        jugador.creditos_oro_virtual[:] = [
            c for c in jugador.creditos_oro_virtual
            if c.identificador not in ids
        ]
        if not jugador.creditos_oro_virtual:
            jugador._oro_virtual_filtro_compat = ""

    def limpiar_oro_virtual(self) -> None:
        """Al final del turno, expira el Oro virtual ordinario no gastado.

        "Los Oros generados duran solo por el turno en el que fueron
        generados" (DAR 8 Glosario "Generar").
        """
        for j in self.jugadores:
            vencidos = [
                credito for credito in j.creditos_oro_virtual
                if credito.duracion == DURACION_FIN_TURNO
                and credito.turno_generacion <= self.turno
            ]
            self._eliminar_creditos_oro_virtual(j, vencidos)

    def _restante_botar_desterrar_castillo(self, dueno: int) -> int | None:
        cb = getattr(self, "_callback_restante_botar_desterrar", None)
        return cb(dueno) if cb is not None else None

    def botar_castillo(self, dueno: int, cantidad: int,
                       destino: Zone = Zone.CEMENTERIO,
                       es_dano: bool = True,
                       causante: int | None = None,
                       no_reducible: bool = False,
                       *, _ronda_simultanea: dict | None = None) -> int:
        """Bota hasta ``cantidad`` cartas del tope del Castillo de ``dueno``.

        "Botar" NO es descartar de la mano ni robar: es **dano al Castillo**. El
        DAR Glosario "Botar" lo define asi, y las reglas que importan:

        1. Las cartas caen **del tope** del Castillo, una a una. El jugador
           afectado NO elige cuales: van por orden.
        2. Se resuelve "en medida de lo posible": si se piden 4 y hay 2, se
           botan 2 y el efecto termina sin error.
        3. Si el Castillo llega a 0 en medio del proceso, el jugador **pierde en
           ese instante** (DAR 2.1: "Si en algun momento del juego, no tienes
           cartas en el Mazo Castillos, pierdes el juego"). No se espera al fin
           de la fase.

        ``destino`` es el Cementerio salvo que el daño se envie al Destierro
        (08_glosario.md:193-196), que es lo que hacen el Segundo Sello #140 y el
        Carro Egipcio #186. En ese caso las cartas **nunca tocan el Cementerio**,
        pero siguen siendo daño.

        Cuando ``es_dano`` es verdadero, un Escudo de Daño que salga del Castillo
        se Destierra y cancela los puntos de daño restantes. Si esta primitiva
        se usa para un coste de Botar, debe pasarse ``es_dano=False``. El pago
        actual de costes mueve sus cartas por su propia ruta y tampoco activa
        Escudos. El retorno cuenta también la carta que activó el Escudo, porque
        ya fue botada del Castillo.

        Y el punto que parece obvio y no lo es: **enviar el daño al Destierro no
        salva a nadie.** La condición de derrota mira el TAMAÑO DEL CASTILLO, no
        la zona de destino de las cartas (02_zonas.md:11). Se vacia igual y se
        pierde igual. Por eso el chequeo de derrota va DESPUES del bucle y mira
        `len(j.castillo)`, y no "quedan cartas en alguna parte". Es la version mas
        letal del daño: la victima pierde las cartas para siempre, sin recycling
        por Cementerio ni con Exhumar.
        """
        j = self.jugadores[dueno]
        if destino not in (Zone.CEMENTERIO, Zone.DESTIERRO):
            raise ErrorDeInvariante(
                f"el dano solo va al Cementerio o al Destierro, no a {destino.value}"
            )
        #: D.TRIGMOV: UIDs que salieron del Castillo en la ULTIMA llamada (los
        #: lee quien despacha "cuando Botes esta carta", sin rehacer la cuenta).
        self.ultimas_botadas = []
        if (_ronda_simultanea is None and es_dano and not no_reducible
                and self._consumir_escudo_dano(dueno, cantidad, "directo")):
            return 0
        solicitado = cantidad
        restante = self._restante_botar_desterrar_castillo(dueno)
        if restante is not None:
            if restante <= 0:
                self.log.add("botar_limite_castillo", dueno, pedido=cantidad,
                             restante=0)
                if _ronda_simultanea is None and not j.castillo and not self.terminada:
                    self.registrar_perdida(dueno, "castillo_vacio_al_botar")
                return 0
            if cantidad > restante:
                self.log.add("botar_recortado_limite_castillo", dueno,
                             pedido=cantidad, permitido=restante)
                cantidad = restante
        botadas: list[int] = []
        corte_escudo = False
        corte_interrumpe = False
        carta_escudo: int | None = None
        for _ in range(cantidad):
            if not j.castillo:
                break
            c = j.castillo.popleft()   # del TOPE
            cdef = self.db.get(c.def_id) if self.db else None
            if es_dano and es_escudo_dano(cdef):
                # El escudo reemplaza el resto del daño, pero la propia carta
                # que lo activa ya salió del Castillo y se Destierra.
                c.zona = Zone.DESTIERRO
                j.zona(Zone.DESTIERRO).append(c)
                self._renovar_identidad_copia(c)
                self._anotar_movimiento(c, Zone.CASTILLO, Zone.DESTIERRO, "dano")
                corte_escudo = True
                carta_escudo = c.uid
                botadas.append(c.uid)
                self.log.add(
                    "escudo_dano", dueno, carta=c.uid, def_id=c.def_id,
                    danos_cancelados=cantidad - len(botadas),
                )
                break
            c.zona = destino
            j.zona(destino).append(c)
            self._renovar_identidad_copia(c)
            self._anotar_movimiento(c, Zone.CASTILLO, destino, "dano")
            botadas.append(c.uid)
            cb_interrumpe = getattr(self, "_callback_interrumpe", None)
            if cb_interrumpe is not None and cb_interrumpe(
                    c, Zone.CASTILLO, "dano", causante):
                # "Dejas de Botar o Desterrar cartas" (#089).
                corte_interrumpe = True
                break
        self.ultimas_botadas = list(botadas)
        if botadas:
            j.botadas_desterradas_castillo_este_turno += len(botadas)
            j.botadas_castillo_2076_este_turno += len(botadas)
        self.log.add(
            "botar_castillo", dueno,
            pedido=solicitado, botado=len(botadas), cartas=botadas,
            destino=destino.value,
            castillo_restante=len(j.castillo),
            corte_escudo=corte_escudo, carta_escudo=carta_escudo,
        )
        if _ronda_simultanea is not None:
            _ronda_simultanea["corte"] = corte_escudo or corte_interrumpe
        elif not j.castillo and not self.terminada:
            self.registrar_perdida(dueno, "castillo_vacio_al_botar")
        return len(botadas)


    def _consumir_escudo_dano(self, dueno: int, cantidad: int, via: str) -> bool:
        """«Prevén el próximo daño que fueras a recibir» (#192, F3 etapa 8C-2;
        ECL-009 D8.6, CP-085): una prevención que NO es una respuesta. Si el
        Castillo de ``dueno`` va a recibir daño (> 0) y tiene un escudo
        diferido, se consume el más antiguo y el daño NO ocurre (sin ventana ni
        respuesta). ``via``: ``directo`` (Botar de un efecto) o ``combate``."""
        j = self.jugadores[dueno]
        if cantidad <= 0 or not j.escudos_dano:
            return False
        # Un escudo con duracion «este turno» caduca sin usarse al cambiar el
        # turno; se poda aqui para que nunca prevenga dano de un turno futuro.
        j.escudos_dano[:] = [
            e for e in j.escudos_dano
            if e.get("hasta_turno") is None
            or int(e["hasta_turno"]) >= self.turno
        ]
        if not j.escudos_dano:
            return False
        escudo = j.escudos_dano.pop(0)
        self.log.add(
            "dano_prevenido_por_escudo", dueno, cantidad=cantidad, via=via,
            fuente=escudo.get("fuente"),
        )
        self.log.registrar_criterio_provisional_aplicado(
            "CP-085", "2026-10-23",
            "ESCUDO-DIFERIDO-PREVIENE-EL-PROXIMO-DANO-SIN-RESPUESTA",
            destinatarios=(), solo_auditoria=True, jugador_aplicacion=dueno,
        )
        return True

    def danar_castillo(self, dueno: int, cantidad: int,
                        destino: Zone = Zone.CEMENTERIO,
                        causante: int | None = None) -> int:
        """Aplica ``cantidad`` de dano al Castillo de ``dueno``.

        Cada punto de dano lleva la primera carta del Castillo a la zona de
        destino. Devuelve el dano realmente aplicado.

        ``destino`` existe por el mismo motivo que en ``botar_castillo``: el
        Segundo Sello #140 ("su dano de combate es enviado al Destierro") y el
        Carro Egipcio #186 dicen que el dano de combate puede no tocar el
        Cementerio. Y el jugador sigue perdiendo igual: la derrota mira el
        TAMANO del Castillo.

        Los Escudos de Daño se resuelven carta por carta: la carta que los activa
        va al Destierro, el daño pendiente se cancela y el Castillo conserva las
        cartas que aún no habían salido. Si el Escudo era la última carta del
        Castillo, la condición de derrota igualmente se comprueba al terminar.
        """
        if destino not in (Zone.CEMENTERIO, Zone.DESTIERRO):
            raise ErrorDeInvariante(
                f"el dano solo va al Cementerio o al Destierro, no a {destino.value}"
            )
        j = self.jugadores[dueno]
        self.ultimas_botadas = []
        if self._consumir_escudo_dano(dueno, cantidad, "combate"):
            return 0
        solicitado = cantidad
        restante = self._restante_botar_desterrar_castillo(dueno)
        if restante is not None:
            if restante <= 0:
                self.log.add("danar_castillo_limite", dueno, pedido=cantidad,
                             restante=0)
                if not j.castillo and not self.terminada:
                    self.registrar_perdida(dueno, "castillo_vacio")
                return 0
            if cantidad > restante:
                self.log.add("danar_castillo_recortado_limite", dueno,
                             pedido=cantidad, permitido=restante)
                cantidad = restante
        aplicado = 0
        perdidas: list[int] = []
        corte_escudo = False
        carta_escudo: int | None = None
        en_combate_previo = getattr(self, "_en_dano_combate", False)
        causante_combate_previo = getattr(self, "_causante_dano_combate", None)
        self._en_dano_combate = True
        self._causante_dano_combate = causante
        try:
            for _ in range(cantidad):
                if not j.castillo:
                    break
                c = j.castillo.popleft()
                cdef = self.db.get(c.def_id) if self.db else None
                if es_escudo_dano(cdef):
                    c.zona = Zone.DESTIERRO
                    j.zona(Zone.DESTIERRO).append(c)
                    self._renovar_identidad_copia(c)
                    self._anotar_movimiento(c, Zone.CASTILLO, Zone.DESTIERRO, "dano")
                    perdidas.append(c.uid)
                    aplicado += 1
                    corte_escudo = True
                    carta_escudo = c.uid
                    self.log.add(
                        "escudo_dano", dueno, carta=c.uid, def_id=c.def_id,
                        danos_cancelados=cantidad - aplicado,
                    )
                    break
                c.zona = destino
                j.zona(destino).append(c)
                self._renovar_identidad_copia(c)
                self._anotar_movimiento(c, Zone.CASTILLO, destino, "dano")
                perdidas.append(c.uid)
                aplicado += 1
                cb_interrumpe = getattr(self, "_callback_interrumpe", None)
                if cb_interrumpe is not None and cb_interrumpe(
                        c, Zone.CASTILLO, "dano", causante):
                    break
        finally:
            self._en_dano_combate = en_combate_previo
            self._causante_dano_combate = causante_combate_previo
        self.ultimas_botadas = list(perdidas)
        if perdidas:
            j.botadas_desterradas_castillo_este_turno += len(perdidas)
        self.log.add(
            "danar_castillo",
            dueno,
            pedido=solicitado,
            aplicado=aplicado,
            cartas=perdidas,
            destino=destino.value,
            castillo_restante=len(j.castillo),
            corte_escudo=corte_escudo,
            carta_escudo=carta_escudo,
        )
        if len(j.castillo) == 0:
            self.registrar_perdida(dueno, "castillo_vacio")
        return aplicado

    def registrar_perdidas_simultaneas(self, duenos, motivo: str) -> None:
        """Concluye después de chequear a todos los afectados en el mismo instante."""
        afectados = sorted(set(duenos))
        if not afectados or self.terminada:
            return
        if len(afectados) == len(self.jugadores) and len(afectados) > 1:
            for dueno in afectados:
                self.jugadores[dueno].ha_perdido = True
            self.duelo_nulo = True
            self.log.add("fin", None, duelo_nulo=True, perdedores=afectados,
                         motivo=motivo)
            return
        self.registrar_perdida(afectados[0], motivo)

    def registrar_perdida(self, dueno: int, motivo: str) -> None:
        if self.terminada or self.jugadores[dueno].ha_perdido:
            return
        self.jugadores[dueno].ha_perdido = True
        self.ganador = self.rival(dueno)
        self.log.add("fin", self.ganador, perdedor=dueno, motivo=motivo)

    # -- Agrupacion --------------------------------------------------
    #: Destino de cada zona «agrupable» (DAR glosario 08:3-8): el Aliado de la
    #: Linea de Ataque va a la Defensa y el Oro del Oro Pagado a la Reserva.
    _DESTINO_AGRUPAR = {
        Zone.LINEA_ATAQUE: Zone.LINEA_DEFENSA,
        Zone.ORO_PAGADO: Zone.RESERVA_ORO,
    }

    def puede_agruparse(self, inst: CardInst, *,
                        por_efecto: bool = True) -> tuple[bool, str]:
        """¿Puede ``inst`` agruparse ahora? Consulta PURA (F3 etapa 3, ECL-008 D11).

        Agrupar *es* el movimiento Ataque->Defensa u Oro Pagado->Reserva: una
        carta que no cambiaria de zona (Aliado ya en Defensa, Oro ya en Reserva)
        no cuenta como agrupada. «No puede ser agrupado» (efecto temporal
        ``no_agrupable``) bloquea tanto la Agrupacion natural como la
        agrupacion por efecto, salvo ``alcance: "solo_efecto"``, que solo
        bloquea la segunda (DAR glosario 08:7-8: se agrupa automaticamente «a
        menos que algun efecto de carta o habilidad no lo permita»).
        """
        if inst.zona not in self._DESTINO_AGRUPAR:
            return False, f"{inst.zona.value} no es una zona de la que se agrupe"
        for efecto in inst.efectos_temporales:
            if efecto.clave != EFECTO_NO_AGRUPABLE:
                continue
            desde = efecto.datos.get("desde_turno")
            if desde is not None and self.turno < desde:
                continue
            if (efecto.datos.get("alcance", "todo") == "solo_efecto"
                    and not por_efecto):
                continue
            return False, "no puede ser agrupado"
        return True, ""

    def agrupar_carta(self, inst: CardInst, *, por_efecto: bool = True) -> bool:
        """Agrupa UNA carta concreta; ``False`` (sin mutar nada) si no puede.

        No crea copia a efectos de entrada o salida (la carta sigue en juego y
        conserva sus efectos con duracion, ECL-008 P1); renueva la identidad
        como cualquier movimiento (ECL-006), igual que la Agrupacion natural.
        ``por_efecto=False`` es el paso de la Fase de Agrupacion: no emite el
        evento individual (``agrupar`` lista las cartas movidas).
        """
        if not self.puede_agruparse(inst, por_efecto=por_efecto)[0]:
            return False
        destino = self._DESTINO_AGRUPAR[inst.zona]
        origen = inst.zona
        donde = self._tenedor_de(inst)
        if donde is None or donde[1] is not origen:
            raise ErrorDeInvariante(
                f"agrupar_carta(): la carta {inst.uid} no esta en {origen.value}"
            )
        tenedor = donde[0]
        silenciadores = frozenset()
        if origen is Zone.ORO_PAGADO and self._juego is not None:
            juego = self._juego()
            if juego is not None:
                from .continuas import silenciadores_terminal_en_pagado
                silenciadores = silenciadores_terminal_en_pagado(juego, inst)
        tenedor.zona(origen).remove(inst)
        inst.zona = destino
        tenedor.zona(destino).append(inst)
        self._renovar_identidad_copia(inst, conserva_control_temporal=True)
        if silenciadores:
            self._silenciadores_terminal_agrupada[inst.uid] = silenciadores
        self._anotar_movimiento(inst, origen, destino, "agrupar")
        if por_efecto:
            self.log.add(
                "agrupar_carta",
                inst.controller if inst.controller is not None else inst.owner,
                carta=inst.uid, origen=origen.value, destino=destino.value,
            )
        return True

    def agrupar(self, dueno: int) -> None:
        """Fase de Agrupacion: Linea de Ataque -> Defensa, Oro Pagado -> Reserva.

        Respeta «no puede ser agrupado» (ECL-008 D11): una carta bloqueada se
        queda donde esta y se anota en ``bloqueadas`` (solo si hay alguna).
        """
        j = self.jugadores[dueno]
        movidos_a: list[int] = []
        bloqueadas: list[int] = []
        for c in list(j.linea_ataque):
            if self.agrupar_carta(c, por_efecto=False):
                movidos_a.append(c.uid)
            else:
                bloqueadas.append(c.uid)
        movidos_o: list[int] = []
        for c in list(j.oro_pagado):
            if self.agrupar_carta(c, por_efecto=False):
                movidos_o.append(c.uid)
            else:
                bloqueadas.append(c.uid)
        # Esto sólo lo ejecuta la Agrupación natural. Agrupar una carta
        # por un efecto no hace que el nuevo controlador ya haya pasado su fase.
        for c in j.todas():
            if c.zona.en_juego and c.controller == dueno:
                c.espera_agrupacion_por_control = False
        j.oro_puesto_este_turno = False
        extra = {"bloqueadas": bloqueadas} if bloqueadas else {}
        self.log.add(
            "agrupar",
            dueno,
            aliados_a_defensa=movidos_a,
            oros_a_reserva=movidos_o,
            **extra,
        )
        if bloqueadas:
            # CP-052 (ECL-008 D11): «no puede ser agrupado» bloquea tambien la
            # Agrupacion natural. Solo auditoria; una vez por Agrupacion.
            self.log.registrar_criterio_provisional_aplicado(
                "CP-052", "2026-10-08",
                "NO-PUEDE-SER-AGRUPADO-BLOQUEA-AGRUPACION-NATURAL",
                destinatarios=(), solo_auditoria=True,
                jugador_aplicacion=dueno,
            )

    def snapshot(self) -> dict:
        """Estado compacto, suficiente para debugging y para tests."""
        return {
            "turno": self.turno,
            "tp": self.tp.name,
            "turno_de": self.turno_de,
            "activo": self.activo,
            "prioridad": self.prioridad,
            "ganador": self.ganador,
            "jugadores": [
                {
                    "nombre": p.nombre,
                    "castillo": len(p.castillo),
                    "mano": len(p.mano),
                    "cementerio": len(p.cementerio),
                    "reserva_oro": len(p.reserva_oro),
                    "oro_pagado": len(p.oro_pagado),
                    "defensa": len(p.linea_defensa),
                    "ataque": len(p.linea_ataque),
                    "apoyo": len(p.linea_apoyo),
                    "inicios_turno": p.inicios_turno,
                }
                for p in self.jugadores
            ],
        }
