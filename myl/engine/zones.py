"""Zonas de juego y estado por jugador (DAR Seccion 2).

Puntos delicados implementados aqui:

* El **Castillo** es simultaneamente el mazo y los puntos de vida. Cada punto
  de dano se paga con la primera carta del Castillo, que va al Cementerio.
  Si el Castillo queda vacio, el jugador pierde.
* Las zonas **en juego** (Reserva/Oro Pagado/Lineas) son publicas; Castillo y
  Mano son **informacion privada**. El log distingue ambos casos.
* La **Linea de Ataque** no puede bloquear (DAR 2.5).
* Cada bloqueador bloquea a un unico atacante, y no es obligatorio bloquear
  a todos (DAR C2).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from .cards import CardInst, Zone, keywords_efectivas
from .keywords import KW_FURIA, KW_NO_ATAQUE
from .oro_virtual import (
    CreditoOroVirtual, DURACION_FIN_TURNO, normalizar_restriccion_oro,
    planificar_consumo_oro_virtual, restriccion_historica,
    validar_duracion_oro,
)

#: Cuantas cartas oprime la mano. DAR 2.9
LIMITE_MANO = 8
#: Mano inicial. DAR 4.2
MANO_INICIAL = 8


#: Eventos del historial del turno (F4 oleada 3, D.HIST). Ver
#: ``GameState.registrar_historial``.
EVENTOS_HISTORIAL = (
    "jugada", "jugada_sin_coste", "entrada", "ataque", "dano_hecho",
    "dano_recibido", "barajo",
    # F5 lote 134 (#1194 Bathory): «un Aliado que lo haya bloqueado este turno
    # o el anterior». Se registra por pareja (bloqueador, atacante) en el
    # historial del CONTROLADOR DEL ATAQUE, para que «lo haya bloqueado» se
    # pueda consultar por la copia atacante (`objeto_uid`).
    "bloqueo",
    # F4 D.HIST (#025/#065 Trono del Cielo): «si en su turno anterior tu
    # oponente generó […] más de un Oro». El Oro VIRTUAL no entra en juego (no
    # es una carta), así que necesita su propio hecho: «entrada» no lo cubre.
    "genero",
    # Habilidades resueltas (activadas y disparadas) en el turno.
    "habilidad",
    # Cartas que salieron del juego por un efecto en el turno (registradas
    # sobre el controlador del efecto causante).
    "salida_efecto",
)
#: Avisos de criterio provisional del historial y de Raguel (ECL-028): solo
#: auditoria, una vez por aplicacion efectiva y nunca desde consultas.
#: CP-091: "dano" abarca el Botar de efectos (H7) y "Barajaste cartas" cuenta
#: el "Barajalo" de un Talisman y el "Baraja el resto" (H3).
CRITERIO_CP091 = (
    "CP-091", "2026-11-01",
    "HISTORIAL-DANO-INCLUYE-BOTAR-Y-BARAJO-INCLUYE-BARAJALO-Y-RESTO",
)
#: CP-092: Raguel (#120) = un Oro por turno, por cualquier via, y solo en el
#: turno propio.
CRITERIO_CP092 = (
    "CP-092", "2026-11-01", "RAGUEL-UN-ORO-POR-TURNO-Y-SOLO-EN-EL-TURNO-PROPIO",
)
#: Nombre del tipo de carta en el historial y en las condiciones declarativas.
TIPOS_HISTORIAL = ("aliado", "totem", "arma", "oro", "talisman")


@dataclass
class RegistroHistorial:
    """Un hecho del turno (F4 oleada 3, D.HIST). Solo lectura de reglas.

    ``turno`` es el turno GLOBAL en que ocurrio. ``uid``/``token`` identifican
    la copia en juego (``token`` = ``CardInst.orden_entrada``, estable mientras
    la carta no sale del juego aunque cambie de Linea). ``coste`` es el coste
    B1 de una jugada (DAR 6.16-18) y ``cantidad`` el dano o las cartas.
    """

    turno: int
    evento: str
    tipo_carta: str | None = None
    coste: int | None = None
    uid: int | None = None
    token: int | None = None
    def_id: int | None = None
    cantidad: int = 1
    #: F5 lote 134 (#1194 Bathory): segunda copia del hecho, cuando el suceso
    #: relaciona DOS cartas. Hoy solo lo usa «bloqueo»: ``uid`` es el
    #: bloqueador y ``objeto_uid`` el atacante al que bloqueó, de modo que
    #: «un Aliado que LO haya bloqueado» se consulta por la copia atacante.
    objeto_uid: int | None = None
    objeto_token: int | None = None


@dataclass
class PlayerState:
    """Estado completo de un jugador."""

    indice: int
    nombre: str
    deck_ids: list[int] = field(default_factory=list)

    # --- zonas fuera de juego ---
    castillo: deque[CardInst] = field(default_factory=deque)
    mano: list[CardInst] = field(default_factory=list)
    cementerio: list[CardInst] = field(default_factory=list)
    destierro: list[CardInst] = field(default_factory=list)

    # --- zonas dentro del juego ---
    reserva_oro: list[CardInst] = field(default_factory=list)
    oro_pagado: list[CardInst] = field(default_factory=list)
    linea_defensa: list[CardInst] = field(default_factory=list)
    linea_ataque: list[CardInst] = field(default_factory=list)
    linea_apoyo: list[CardInst] = field(default_factory=list)

    # --- estado de partida ---
    #: Poner 1 Oro de la mano a la Reserva es la PRIMERA accion de juego
    #: permitida en la Vigilia. Cualquier otra accion de juego cierra esa
    #: ventana para el resto del turno (DAR 5.B: "La primera carta que debes
    #: poner en juego es una carta de Oro, si no lo haces de esta manera no
    #: podras poner un Oro de tu mano durante el resto del turno").
    ha_hecho_accion_en_vigilia: bool = False
    oro_puesto_este_turno: bool = False
    #: Cartas agrupadas por este jugador en el turno (tope declarado por una
    #: restriccion global, p. ej. «solo se pueden agrupar hasta cinco»).
    agrupadas_este_turno: int = 0
    #: Cartas robadas por efectos en el turno (tope temporal global).
    robos_efecto_este_turno: int = 0
    descartes_prevencion_dano_este_turno: int = 0
    #: Regla de cuota de Oro en Vigilia: ordinal del turno en
    #: que este jugador ya puso un Oro «como si fuera su Vigilia» (impide
    #: resolver dos Escarapelas en la misma Vigilia oponente).
    oro_como_vigilia_turno: int = -1
    #: Número monotónico de inicios reales del turno de este jugador.
    #: Distingue «el próximo turno propio» del turno global.
    inicios_turno: int = 0

    # --- Oro VIRTUAL (DAR 8 Glosario "Generar") ---
    #: Fuente única de verdad de Oro generado. Cada lote conserva identidad,
    #: cantidad, restricción y vencimiento propios; nunca es una CardInst.
    creditos_oro_virtual: list[CreditoOroVirtual] = field(default_factory=list)
    _siguiente_credito_oro_virtual: int = field(default=1, repr=False)
    _oro_virtual_filtro_compat: str = field(default="", repr=False)

    # -- jugar sin pagar el coste impreso (Fase 6b) ---------------------
    #: Cuantas cartas se han jugado SIN PAGAR SU COSTE IMPRESO este turno.
    #: Lo lleva Tablas del Juramento #116: su disparador salta "por segunda
    #: vez", y su restriccion en mesa prohibe jugar gratis "mas de una vez por
    #: turno". Son dos cosas distintas y por eso el numero se cuenta siempre, y
    #: el limite se comprueba aparte: con la carta en mesa la segunda jugada es
    #: ILEGAL, y con la carta en mano la segunda hace DISPARAR el Oro.
    jugadas_sin_coste_este_turno: int = 0
    #: F4 edicion 168 (#2237 Behemot): Talismanes declarados en Vigilia este turno
    #: (cuentan anulados y previos a la entrada de Behemot).
    talismanes_jugados_en_vigilia: int = 0
    #: Cartas jugadas este turno (cuentan desde el final del Paso B; ECL-005
    #: Q9). Se reinicia al empezar el turno del jugador.
    jugadas_este_turno: int = 0
    #: F5 (#1050 Lobos de los Carpatos): cartas Barajadas desde un Cementerio
    #: por este jugador en el turno. Se reinicia al empezar su turno.
    barajadas_cementerio_este_turno: int = 0
    #: F5 lote 129 (#1059 Valva Albe): Totems que salieron de la Linea de
    #: Apoyo de este jugador en el turno global. Se reinicia al empezar el
    #: turno. Lo consulta el ETB para que el oponente Descarte 0..2.
    totems_salidos_apoyo_este_turno: int = 0
    #: F5 lote 124 (#1099 / #1212): cartas que salieron de ESTE Castillo por
    #: Botar o Desterrar en el turno global. El tope es por Castillo y combina
    #: ambos verbos; se reinicia al empezar cada turno.
    botadas_desterradas_castillo_este_turno: int = 0
    #: F4 edicion 168 (#2076 Duelo Magico): cartas Botadas de ESTE Castillo en
    #: el turno. Se separa del contador anterior, que tambien suma Desterrar,
    #: porque el limite del Duelo solo cuenta Botar.
    botadas_castillo_2076_este_turno: int = 0
    #: F4 edicion 168 (#2076 Duelo Magico): cartas de la Mano de este jugador
    #: Descartadas o Desterradas en el turno. Se reinicia al empezar su turno.
    cartas_mano_2076_este_turno: int = 0
    #: F3 etapa 8C-2 (#136, D.HIST minimo): ¿declaro al menos un Aliado
    #: atacante en su turno en curso / en su turno propio anterior? Registro
    #: puro de lectura; ``GameState.registrar_inicio_turno_oro_virtual`` mueve
    #: el primero al segundo al comenzar cada turno propio.
    ataco_este_turno: bool = False
    ataco_turno_anterior: bool = False
    tipos_jugados_este_turno: set[str] = field(default_factory=set)
    tipos_jugados_turno_anterior: set[str] = field(default_factory=set)
    #: F4 oleada 3 / D.HIST: hechos del turno en curso y de los dos anteriores
    #: (``RegistroHistorial``). Lo escribe ``GameState.registrar_historial`` y
    #: lo poda ``registrar_inicio_turno_oro_virtual``; las condiciones
    #: ``historial`` lo leen sin mutar nada.
    historial: list = field(default_factory=list)
    #: F3 etapa 8C-2 (#192, CP-085): escudos diferidos «Prevén el próximo daño
    #: que fueras a recibir». Cada uno es ``{"fuente": uid, "turno": n}``; se
    #: consumen solos (sin respuesta ni ventana) en el primer daño al Castillo
    #: (``GameState.botar_castillo``/``danar_castillo`` con ``es_dano``).
    escudos_dano: list = field(default_factory=list)
    prevenciones_dano_por_descarte: list = field(default_factory=list)
    #: F4 D.CONTCEM (#140): ?el dano directo de tus Sello aumenta en 1 este
    #: turno?. Se guarda el incremento y el turno en que se concedio; la
    #: consulta solo lo aplica en ese mismo turno y el paso c lo limpia.
    bonus_dano_sello: int = 0
    bonus_dano_sello_turno: int = -1
    #: F4 D.DANO 1C: supresiones del daño RECIBIDO («no recibes daño de combate
    #: hasta tu próximo turno», «los jugadores no reciben daño de combate este y
    #: el siguiente turno», «reduce a 0 todo el Daño que fueras a recibir este
    #: turno», #109). Cada entrada: ``{"via": "combate"|"directo"|"todo",
    #: "hasta": "fin_turno"|"inicio_turno_propio"|"turno_ordinal",
    #: "hasta_turno": int|None, "fuente": uid|None}``. Son booleanas: dos no se
    #: acumulan. Se purgan en el paso c o al comenzar el turno propio.
    supresiones_dano: list = field(default_factory=list)
    sin_limite_mano_hasta_turno: int = 0
    #: Maximo de jugadas gratis por turno. -1 = sin limite.
    limite_jugadas_sin_coste: int = -1
    #: Prohibicion absoluta de jugar gratis (Mar de Azufre #174). Con esto a
    #: True, la jugada no se puede ni DECLARAR: no es "se cobra lo que falte",
    #: es que la opcion no existe.
    prohibe_jugar_sin_coste: bool = False

    @property
    def oro_virtual(self) -> int:
        """Vista agregada de los lotes activos (no sustituye compatibilidad)."""
        return sum(c.cantidad for c in self.creditos_oro_virtual)

    @oro_virtual.setter
    def oro_virtual(self, cantidad: int) -> None:
        """Adaptador para fixtures/código histórico que asigna un saldo.

        Una asignación explícita reemplaza los lotes por uno sintético. El
        motor de pagos no usa este setter y las generaciones reales agregan
        lotes mediante ``agregar_credito_oro_virtual``.
        """
        if type(cantidad) is not int or cantidad < 0:
            raise ValueError("oro_virtual debe ser un entero estricto no negativo")
        self.creditos_oro_virtual.clear()
        if cantidad:
            restriccion = normalizar_restriccion_oro(
                self._oro_virtual_filtro_compat,
            )
            self.creditos_oro_virtual.append(CreditoOroVirtual(
                identificador=self._siguiente_credito_oro_virtual,
                cantidad=cantidad, restriccion=restriccion,
                duracion=DURACION_FIN_TURNO, turno_generacion=-1,
                jugador_generacion=self.indice,
            ))
            self._siguiente_credito_oro_virtual += 1

    @property
    def oro_virtual_filtro(self) -> str | None:
        """Vista heredada, no apta para representar restricciones compuestas."""
        if not self.creditos_oro_virtual:
            return self._oro_virtual_filtro_compat
        vistas = {
            restriccion_historica(c.restriccion)
            for c in self.creditos_oro_virtual
        }
        if len(vistas) == 1:
            return next(iter(vistas))
        return None

    @oro_virtual_filtro.setter
    def oro_virtual_filtro(self, filtro: str) -> None:
        """Adaptador histórico para fixtures con un único lote sintético."""
        restriccion = normalizar_restriccion_oro(filtro)
        if len(self.creditos_oro_virtual) > 1:
            raise ValueError(
                "oro_virtual_filtro no puede reescribir créditos independientes"
            )
        self._oro_virtual_filtro_compat = filtro
        if self.creditos_oro_virtual:
            self.creditos_oro_virtual[0].restriccion = restriccion

    def agregar_credito_oro_virtual(
        self, cantidad: int, restriccion, *, duracion: str,
        turno_generacion: int, inicio_turno_vencimiento: int | None = None,
        efecto_al_usar: dict | None = None,
    ) -> CreditoOroVirtual:
        """Crea un lote virtual con ID estable dentro de este pagador."""
        if type(cantidad) is not int or cantidad <= 0:
            raise ValueError("cada crédito debe contener un entero positivo")
        regla = normalizar_restriccion_oro(restriccion)
        vence = validar_duracion_oro(duracion)
        credito = CreditoOroVirtual(
            identificador=self._siguiente_credito_oro_virtual,
            cantidad=cantidad, restriccion=regla, duracion=vence,
            turno_generacion=turno_generacion, jugador_generacion=self.indice,
            inicio_turno_vencimiento=inicio_turno_vencimiento,
            efecto_al_usar=dict(efecto_al_usar) if isinstance(efecto_al_usar, dict) else None,
        )
        self._siguiente_credito_oro_virtual += 1
        self.creditos_oro_virtual.append(credito)
        return credito

    def planificar_consumo_oro_virtual(
        self, cantidad: int, filtro: str = "", *,
        coste_impreso: int | None = None, razas_carta=None, seleccion=None,
        accion: str = "jugar_carta",
        carta_jugada: tuple[int, int] | None = None,
    ):
        """Devuelve un plan puro; los filtros restringidos solo valen al jugar."""
        return planificar_consumo_oro_virtual(
            self.creditos_oro_virtual, cantidad, tipo_carta=filtro,
            coste_impreso=coste_impreso, razas_carta=razas_carta,
            seleccion=seleccion, accion=accion, carta_jugada=carta_jugada,
        )

    def consumir_plan_oro_virtual(
        self, asignaciones, *, carta_jugada: tuple[int, int] | None = None,
        accion: str = "jugar_carta",
    ) -> int:
        """Aplica un plan ya validado y devuelve el total debitado."""
        from .oro_virtual import normalizar_asignacion_oro_virtual

        try:
            asignaciones = normalizar_asignacion_oro_virtual(asignaciones)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"plan de consumo de Oro virtual inválido: {exc}") from exc
        por_id = {c.identificador: c for c in self.creditos_oro_virtual}
        # Valida el paquete completo antes de descontar el primer crédito. Una
        # referencia obsoleta en la última entrada nunca deja débitos parciales.
        for identificador, cantidad in asignaciones:
            credito = por_id.get(identificador)
            if credito is None:
                raise ValueError(
                    f"el crédito virtual {identificador} ya no existe para P{self.indice}"
                )
            if cantidad > credito.cantidad:
                raise ValueError(
                    f"el crédito virtual {identificador} cambió después de validarlo"
                )
            if credito.restriccion.una_identidad and (
                    carta_jugada is None or carta_jugada[1] < 1
                    or not credito.admite_carta(carta_jugada, accion)):
                raise ValueError("el crédito de una identidad no sirve para este pago")
        consumido = 0
        for identificador, cantidad in asignaciones:
            credito = por_id[identificador]
            if credito.restriccion.una_identidad:
                credito.carta_vinculada = carta_jugada
            credito.cantidad -= cantidad
            consumido += cantidad
        self.creditos_oro_virtual[:] = [
            c for c in self.creditos_oro_virtual if c.cantidad > 0
        ]
        if not self.creditos_oro_virtual:
            self._oro_virtual_filtro_compat = ""
        return consumido

    def oro_virtual_disponible(
        self, filtro: str = "", *, coste_impreso: int | None = None,
        razas_carta=None, carta_jugada: tuple[int, int] | None = None,
    ) -> int:
        """Suma créditos compatibles con el contexto concreto de pago.

        Sin tipo de carta solo cuenta Oro libre. La vista total ``oro_virtual``
        no puede usarse como atajo para esta comprobación.
        """
        return self.planificar_consumo_oro_virtual(
            self.oro_virtual, filtro, coste_impreso=coste_impreso,
            razas_carta=razas_carta, carta_jugada=carta_jugada,
        ).disponible

    def n_oro_total(
        self, filtro: str = "", *, coste_impreso: int | None = None,
        razas_carta=None,
    ) -> int:
        """Oro físico más créditos compatibles con el contexto declarado."""
        return self.n_oro_disponible + self.oro_virtual_disponible(
            filtro, coste_impreso=coste_impreso, razas_carta=razas_carta,
        )

    mulligans_usados: int = 0
    mulligan_gratis_usado: bool = False
    ha_perdido: bool = False

    # -- consultas ---------------------------------------------------
    @property
    def vivo(self) -> bool:
        return not self.ha_perdido

    @property
    def n_oro_disponible(self) -> int:
        return len(self.reserva_oro)

    def zona(self, z: Zone) -> list[CardInst] | deque[CardInst]:
        return getattr(self, _attr(z))  # type: ignore[return-value]

    def find(self, uid: int) -> CardInst | None:
        for c in self.todas():
            if c.uid == uid:
                return c
        return None

    def todas(self) -> list[CardInst]:
        out: list[CardInst] = []
        for z in ZONAS_ORDEN:
            out.extend(self.zona(z))
        return out

    def aliados_en_juego(self) -> list[CardInst]:
        return [*self.linea_defensa, *self.linea_ataque]

    def puede_atacar(self, turno_actual: int, game=None) -> list[CardInst]:
        """Aliados que pueden declarar atacante este turno.

        Regla base (DAR C1c): solo los Aliados que estaban bajo control de su
        controlador desde la ultima Fase de Agrupacion. Un Aliado con Furia
        rompe esa restriccion: puede atacar el mismo turno que entra en juego.

        Una carta con "No puede atacar" queda fuera SIEMPRE, incluso con Furia.

        Con ``game`` (F4 oleada 1) se consultan ademas la Furia concedida o
        quitada por continuas y las restricciones ``atacar`` sobre cartas
        (Gadriel: «los Aliados de Fuerza 0 no pueden atacar»). Sin ``game`` el
        resultado es el historico (solo keywords impresas y de efectos).
        """
        if game is None:
            return [
                a
                for a in self.linea_defensa
                if not self._no_ataca(a)
                and ((not a.espera_agrupacion_por_control
                      and a.turno_entrada_juego < turno_actual)
                     or self._tiene_furia(a)
                     or (not a.espera_agrupacion_por_control
                         and self._tiene_ataque_al_entrar(a)))
            ]
        return [
            a
            for a in self.linea_defensa
            if not game.es_no_atacable(a)
            and ((not a.espera_agrupacion_por_control
                  and a.turno_entrada_juego < turno_actual)
                 or game.es_con_furia(a)
                 or (not a.espera_agrupacion_por_control
                     and game.es_ataque_al_entrar(a)))
            and game.puede_atacar_aliado(a)[0]
        ]

    @staticmethod
    def _tiene_furia(ali: CardInst) -> bool:
        return bool(keywords_efectivas(ali) & KW_FURIA)

    @staticmethod
    def _tiene_ataque_al_entrar(ali: CardInst) -> bool:
        from .keywords import KW_ATAQUE_AL_ENTRAR

        return bool(keywords_efectivas(ali) & KW_ATAQUE_AL_ENTRAR)

    @staticmethod
    def _no_ataca(ali: CardInst) -> bool:
        return bool(keywords_efectivas(ali) & KW_NO_ATAQUE)

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"<P{self.indice} {self.nombre} castillo={len(self.castillo)} "
            f"mano={len(self.mano)} oros={len(self.reserva_oro)} "
            f"aliados={len(self.aliados_en_juego())}>"
        )


#: Orden canonico de zonas. El Castillo va primero porque su carta superior
#: es la que se paga como dano.
ZONAS_ORDEN: tuple[Zone, ...] = (
    Zone.CASTILLO,
    Zone.MANO,
    Zone.LINEA_DEFENSA,
    Zone.LINEA_ATAQUE,
    Zone.LINEA_APOYO,
    Zone.RESERVA_ORO,
    Zone.ORO_PAGADO,
    Zone.CEMENTERIO,
    Zone.DESTIERRO,
)

_ATTR = {
    Zone.CASTILLO: "castillo",
    Zone.MANO: "mano",
    Zone.CEMENTERIO: "cementerio",
    Zone.DESTIERRO: "destierro",
    Zone.RESERVA_ORO: "reserva_oro",
    Zone.ORO_PAGADO: "oro_pagado",
    Zone.LINEA_DEFENSA: "linea_defensa",
    Zone.LINEA_ATAQUE: "linea_ataque",
    Zone.LINEA_APOYO: "linea_apoyo",
}


def _attr(z: Zone) -> str:
    return _ATTR[z]
