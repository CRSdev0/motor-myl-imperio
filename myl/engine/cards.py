"""Definiciones de carta (inmutables, desde SQLite) e instancias (estado runtime).

Separacion clave:
  * ``CardDef``  -- dato puro, compartido por todas las copias. Viene de la BD.
  * ``CardInst`` -- estado mutable de UNA copia en la partida (zona, fuerza
    modificada, armas equipadas, desde que turno esta en juego...).

Nunca se muta un ``CardDef``. Las cartas salen de la BD y son inmutables, asi
que agregar cartas a la base de datos es agregar *datos*, nunca codigo.
"""

from __future__ import annotations

import os
import re
import sqlite3
from collections.abc import Sequence
from dataclasses import dataclass, field
from enum import Enum
from functools import lru_cache
from typing import Any

DB_FILENAME = "myl_vigilantes.sqlite"


class CardType(str, Enum):
    ALIADO = "Aliado"
    TALISMAN = "Talismán"
    TOTEM = "Tótem"
    ARMA = "Arma"
    ORO = "Oro"

    @property
    def es_aliado(self) -> bool:
        return self is CardType.ALIADO


class Zone(str, Enum):
    """Zonas del DAR Seccion 2."""

    CASTILLO = "Castillo"
    MANO = "Mano"
    CEMENTERIO = "Cementerio"
    DESTIERRO = "Destierro"
    RESERVA_ORO = "Reserva de Oro"
    ORO_PAGADO = "Oro Pagado"
    LINEA_DEFENSA = "Línea de Defensa"
    LINEA_ATAQUE = "Línea de Ataque"
    LINEA_APOYO = "Línea de Apoyo"

    @property
    def en_juego(self) -> bool:
        """Zonas dentro del juego (DAR 2.2-2.6)."""
        return self in (
            Zone.RESERVA_ORO,
            Zone.ORO_PAGADO,
            Zone.LINEA_DEFENSA,
            Zone.LINEA_ATAQUE,
            Zone.LINEA_APOYO,
        )

    @property
    def privada(self) -> bool:
        """Zonas de informacion privada: solo su dueno las ve (DAR 2.1, 2.9)."""
        return self in (Zone.CASTILLO, Zone.MANO)


class CardFlag(int):
    """Flags de identidad de carta (NO de palabras clave).

    OJO: estos flags y los de ``keywords.py`` son sistemas DISTINTOS y antes
    tenian bits que se solapaban (CardFlag.UNICA == KW_FURIA == 1<<0), lo que
    era una bomba de relojería para quien unificara. Ahora:

      * ``CardFlag.UNICA`` -> identidad de carta, campo ``CardDef.flags``
      * ``keywords.KW_*``  -> palabras clave mecanicas, campo ``CardDef.texto_flags``

    No se deben mezclar. Para palabras clave usen siempre keywords.py.
    """

    UNICA = 1 << 0
    SIN_LIMITE_COPIAS = 1 << 1


_RE_SIN_LIMITE_COPIAS = re.compile(
    r"\bpuedes\s+tener\s+m[aá]s\s+de\s+tres\s+copias\b",
    re.IGNORECASE,
)


@dataclass(frozen=True, slots=True)
class CardDef:
    """Definicion inmutable de una carta."""

    id: int
    numero: str
    nombre: str
    slug: str
    tipo: CardType
    raza: str
    raza_slug: str
    rareza: str
    coste_oro: int | None
    fuerza: int | None
    habilidad: str
    sabores: str
    palabras_clave: tuple[str, ...]
    ilustrador: str
    flags: int = 0
    #: Bitmask de keywords MECANICAS detectado del texto de habilidad
    #: (Furia, Imbloqueable, Indestructible, Exhumar, Unica, Azi, ...).
    #: Lo calcula ``parsear_keywords`` al cargar; no se escribe a mano.
    texto_flags: int = 0
    #: El texto original, para poder re-parsear o mostrar el porque.
    texto_flags_str: str = ""
    #: Edicion a la que pertenece la carta (``cartas.edicion_id``). ``None``
    #: en fixtures antiguos que no la declaran.
    edicion_id: int | None = None
    #: Si la carta declara exencion del tope de 3 copias por nombre en mazo.
    sin_limite_copias: bool = False
    #: (Nombre, slug) tal como los trae SQLite, sin los defaults de juego.
    #: None indica una definición creada sin SQLite (p. ej., un fixture).
    raza_catalogo_original: tuple[str | None, str | None] | None = field(
        default=None, compare=False, repr=False)

    # -- helpers ------------------------------------------------------
    @property
    def es_aliado(self) -> bool:
        return self.tipo is CardType.ALIADO

    @property
    def es_oro(self) -> bool:
        return self.tipo is CardType.ORO

    @property
    def es_talismán(self) -> bool:
        return self.tipo is CardType.TALISMAN

    @property
    def es_unica(self) -> bool:
        """Una sola copia permitida. Se consulta por DOS fuentes, porque las dos
        dicen cosas que la otra no dice.

        1) Por NOMBRE (``CardFlag.UNICA``): ``CardDb.load`` marca los nombres
           que tienen alguna impresion Ultra Real / Mega Real. Sin esto, "Miguel"
           Promo creeria admitir 3 copias, porque su impresion es Promo aunque
           exista como Ultra Real con stats identicos.

        2) Por TEXTO (``keywords.KW_UNICA``): 9 cartas dicen literalmente
           "Unica." en su caja de habilidad y NO son Ultra/Mega Real, asi que
           la fuente 1 no las ve. Ejemplos verificados: Sacrificio Solar
           (Promocional), Hervidero de Sangre (Real), Azi Demoniaco (Vasallo),
           Jared (Cortesano), Tesoro de los Cesares (Promo). Sin esta segunda
           fuente se podian meter 3 copias de una carta que dice ser Unica, y
           el validador de mazos lo aceptaba.
        """
        from .keywords import KW_UNICA

        return bool(self.flags & CardFlag.UNICA) or bool(self.texto_flags & KW_UNICA)

    @property
    def es_oro_inicial(self) -> bool:
        """Carta de Oro valida para el setup (DAR 4.2).

        El DAR dice "un Oro **sin habilidad** o **con la habilidad Oro
        Inicial**". En esta edicion hay 4 cartas que cumplen: tres declaran la
        palabra clave "Oro Inicial" en su texto (Los Siete Sellos, Salmon del
        Saber, Terminal P-12) y una no tiene texto alguno (Vigilantes #227).
        """
        if self.tipo is not CardType.ORO:
            return False
        h = self.habilidad.strip()
        if not h:
            return True
        return bool(re.search(r"\bOro Inicial\b", h, re.IGNORECASE))

    def __str__(self) -> str:
        return f"{self.nombre} ({self.tipo.value}{', ' + self.raza if self.raza and self.raza != 'Sin Raza' else ''})"


#: Expiraciones de un efecto temporal (F3 etapa 0). Coinciden con los puntos de
#: turno en los que vence el Oro virtual: fin de turno y comienzo del proximo
#: turno del beneficiario ("hasta tu proximo turno").
EXP_FIN_TURNO = "fin_de_turno"
EXP_PROXIMO_TURNO = "hasta_proximo_turno"
EXP_FIN_PROXIMO_PROPIO = "fin_proximo_turno_propio"
EXP_PERMANENTE = "permanente"
#: Vence al FINAL del turno ordinal ``datos["hasta_turno"]`` (F3 etapa 3: «el
#: proximo turno» de Magog/Gog, que es de otro jugador y dura el turno entero).
EXP_TURNO_ORDINAL = "turno_ordinal"
EXP_MIENTRAS_FUENTE = "mientras_fuente_en_juego"
EXPIRACIONES = frozenset({
    EXP_FIN_TURNO, EXP_PROXIMO_TURNO, EXP_PERMANENTE, EXP_TURNO_ORDINAL, EXP_MIENTRAS_FUENTE,
    EXP_FIN_PROXIMO_PROPIO,
})

#: Claves de efecto que interpretan los accesores efectivos de esta etapa.
#: ``datos["flags"]`` es un bitmask de ``keywords.KW_*`` concedido a la carta.
EFECTO_KEYWORDS = "keywords"
#: ``datos["tipo"]`` es el ``CardType`` actual de la carta mientras este en juego.
EFECTO_TIPO = "tipo"
#: F3 etapa 6 (ECL-008 D4/D5, CP-025): la copia esta CONVERTIDA en otro tipo.
#: ``datos``: ``tipo`` (``CardType``), ``fuerza`` (``int`` fijada por el texto o
#: ``None`` = conserva la impresa, CP-025), ``habilidad`` (``"conserva"`` o
#: ``"sin_habilidad"``), ``raza`` / ``raza_slug`` (``None`` = conserva). Se lee
#: con ``conversion_de`` / ``CardInst.conversion``. ``CardDef`` nunca se muta.
EFECTO_CONVERSION = "conversion"
HABILIDAD_CONSERVA = "conserva"
HABILIDAD_SIN = "sin_habilidad"
#: «No puede ser agrupado» (F3 etapa 3, ECL-008 D11; #144, #082, #108).
#: ``datos``: ``desde_turno`` (turno ordinal desde el que rige; ``None`` = ya),
#: ``hasta_turno`` (con ``EXP_TURNO_ORDINAL``) y ``alcance``: ``"todo"`` (la
#: Agrupacion natural y la agrupacion por efecto) o ``"solo_efecto"``.
EFECTO_NO_AGRUPABLE = "no_agrupable"
#: F3 etapa 1 (ECL-008 D1): la copia PIERDE su habilidad (caja de texto
#: completa, DAR 7.1). Sin carga. Lo lee ``continuas.silenciada``; las keywords
#: efectivas de la instancia se anulan (D13.3).
EFECTO_SILENCIO = "silencio"
#: Silencio ya dictado para SOLO el turno siguiente; no afecta la caja
#: hasta la Agrupación de ese turno. Se purga cuando la copia sale del juego.
EFECTO_SILENCIO_SOLO_SIGUIENTE_TURNO = "silencio_solo_siguiente_turno"
#: F3 etapa 2: «nombra una carta para que pierdan su habilidad en todas las
#: Zonas mientras este Aliado este en juego» (#234). Vive en la FUENTE, que es
#: quien lo registra; ``datos["nombre"]`` es el nombre silenciado. Es un efecto
#: de ETB con duracion, no una continua: si la fuente pierde su habilidad sigue
#: vigente (ECL-008 §B) y se purga cuando la fuente sale del juego.
EFECTO_SILENCIO_NOMBRE = "silencio_nombre"
#: Nombre elegido por la fuente en su ETB (#191 Malleus: «nombra una carta»).
#: Lo consume una continua declarada con ``ambito: "nombrada"``.
EFECTO_NOMBRE_ELEGIDO = "nombre_elegido"
#: F4 oleada 3 (D.FUERZA): modificador de Fuerza por efecto que gana o pierde
#: una carta (``modificar_fuerza``). ``datos["delta"]`` es el entero con signo
#: ya resuelto (y ya filtrado por la Marca de los Justos, E.MARCAJUSTOS). Dura
#: segun su ``expiracion`` (DAR 7.5: sin duracion expresa, por el turno), viaja
#: con la copia dentro del juego y se purga al salir de el
#: (``GameState._renovar_identidad_copia``), igual que el resto de efectos.
EFECTO_FUERZA = "fuerza"
#: F4 oleada 3 (D.DANO 1B-1): modificador del dano de COMBATE que hace esta
#: copia. ``datos["modo"]`` es ``"doble"`` (#033 Enoc) o ``"anula"`` (#223 Hem
#: Hem Real). Es un efecto de OTRA carta aplicado a esta; viaja con la copia
#: dentro del juego y se purga al salir de el, igual que el resto. La lectura
#: unica es ``modificador_dano_combate``. El DAR no fija el orden entre fijar y
#: duplicar (EIM-001, contrato 2): mientras no exista un efecto que fije el
#: dano, solo hay estos dos modos; ``anula`` prevalece sobre ``doble`` (Regla
#: del Negativo, ``07:74-76``).
EFECTO_DANO_COMBATE = "dano_combate"
#: Modos admitidos en ``EFECTO_DANO_COMBATE``.
MODOS_DANO_COMBATE = ("doble", "anula")
#: F4 oleada 3 (D.DANO 1B-2): destino del dano de COMBATE que hace esta copia.
#: ``datos["destino"]`` = ``"destierro"`` (#158/#205/#302 por el turno). Sin el,
#: el destino es el Cementerio. Es independiente del modo (``EFECTO_DANO_COMBATE``):
#: un Aliado puede hacer el doble y enviarlo al Destierro a la vez.
EFECTO_DESTINO_DANO = "destino_dano"
#: Destinos posibles del dano. El Castillo es la zona que se vacia en ambos.
DESTINOS_DANO = ("cementerio", "destierro")
#: F4 oleada 3 (D.KWTEMP): estado temporal de la copia que NO es una palabra
#: clave (``conceder_estado``). ``datos["estado"]`` es uno de ``ESTADOS_TEMPORALES``.
#: Lo lee ``estado_temporal`` (lectura unica, pura). Es un efecto de OTRA carta
#: aplicado a esta: no depende de la habilidad de la copia y el silencio no lo
#: quita. Viaja con la copia dentro del juego y se purga al salir de el.
#: F4 D.FUERZA (#125 Turiel): «tenga Fuerza 0 este turno». Fija la Fuerza
#: EFECTIVA de la copia a ``datos["valor"]`` mientras dure el efecto; se aplica
#: DESPUES de modificadores y auras (es un «tenga», no un «pierde»).
EFECTO_FUERZA_FIJADA = "fuerza_fijada"
#: F4 D.COSTE (#146): modificador TEMPORAL del coste EN JUEGO de la copia
#: (``datos["valor"]`` con signo). Lo lee ``modcoste.coste_en_juego``.
EFECTO_COSTE = "coste"
#: F4 lote 103 (#1193 Zagovornik): reduccion B1 de ESTA copia al jugarla
#: («ese Talisman reduce su coste en un Oro hasta un minimo de 1 por el
#: turno»). ``datos["n"]`` = Oros que reduce; ``datos["minimo"]`` = suelo
#: concurrente. La lee ``Game.coste_efectivo`` y se purga al cambiar de zona
#: como el resto de efectos temporales de la copia.
EFECTO_REDUCCION_JUGAR = "reduccion_jugar"
#: F4 D.RESP (#018/#036 Guerra Celestial): «no puede utilizar las habilidades
#: de esa carta este turno a menos que pague un Oro». Tasa OPCIONAL por uso de
#: habilidad de ESTA copia: ``datos["oro"]`` (entero), ``datos["pagador"]``
#: (jugador que la paga; el rival del controlador del Talismán),
#: ``datos["beneficiario"]`` (quien Roba al cobrarse) y ``datos["roba"]``.
#: Lo lee ``Game.coste_tasa_habilidad`` al ofrecer/activar y lo cobra
#: ``Game.cobrar_tasas_habilidad`` tras el pago. Es un efecto de OTRA carta
#: aplicado a esta; viaja con la copia dentro del juego y se purga al salir de
#: el, como el resto de efectos temporales.
EFECTO_TASA_HABILIDAD = "tasa_habilidad"
#: ``EFECTO_ESTADO``: clave temporal de estado (``conceder_estado``).
EFECTO_ESTADO = "estado"
#: F5 (#1189 Vukodlak): memoria de la OPCION elegida en un ``elegir_entre``
#: con ``registrar``. ``datos`` = ``{"registro", "opcion", "turno"}``. Vive en
#: la copia (se purga al salir de juego) y la consulta la condicion
#: ``opcion_elegida`` para no repetir la eleccion del turno anterior.
EFECTO_OPCION_ELEGIDA = "opcion_elegida"
#: ``no_sale``: «no puede salir del juego» (lo consulta
#: ``GameState.puede_salir_del_juego``); ``debe_atacar``: «debe atacar este
#: turno» (``Game.atacantes_obligados``); ``inmune_oponentes``: «no puede ser
#: afectada por efectos oponentes» (``Game.puede_ser_afectado``);
#: ``no_cancelar_ataque``: «no se puede cancelar su ataque» (#274; lo consulta
#: ``efectos.cancelar_ataque`` además de la restricción impresa de #162).
#: ``no_activa`` (F4 batch G, #108 Lanza del Juramento): «no puede utilizar sus
#: habilidades hasta tu próximo turno»; lo consulta
#: ``continuas.puede_activar_habilidades`` y NO silencia la caja de texto
#: (AMB-129: «utilizar las habilidades» es la activación).
ESTADOS_TEMPORALES = ("no_sale", "debe_atacar", "inmune_oponentes",
                      "tasa_afectar_desterrar_mano", "tasa_afectar_oro",
    "no_modifica_fuerza",
                      "no_cancelar_ataque", "no_cancelable", "no_activa",
                      "no_cambia_control", "no_barajado",
                      # F5 (#1098 Toque Helado): ?no puede atacar ni bloquear?
                      # como estado independiente de la caja de texto.
                      "no_ataque", "no_bloquea",
                      # F4 edicion 168 (#2150 Yekamus): ?no puede ... hacer
                      # dano por el turno?; lo consulta `botar` cuando la
                      # propia carta es la fuente del dano directo.
                      "no_hace_dano",
                      # F5 (#1049 El Demeter): «debe bloquear este turno si
                      # puede»; lo valida `_declarar_bloqueo`.
                      "debe_bloquear",
                      # F4 (#244 Altar de Moloch): solo protege en la fase de
                      # Batalla Mitologica hasta tu proximo turno.
                      "no_sale_batalla",
                      # F5 lote 121 (#1075 Comer Insectos): «su dano no puede
                      # ser prevenido». Lo leen `dano_recibido` (supresiones) y
                      # `_aporte` (prevencion de ventana de combate).
                      "dano_no_prevenible",
                      # F4 D.KWTEMP (#085 Cam): "cambian su habilidad por
                      # Indestructible". Es un ESTADO temporal de la copia: lo
                      # consulta `Game.es_indestructible` y, a diferencia de la
                      # keyword concedida, NO lo apaga el silencio (un estado
                      # tampoco depende de la caja de texto).
                      "indestructible")


def fuerza_fijada(inst: "CardInst") -> int | None:
    """Fuerza EFECTIVA fijada por un efecto (D.FUERZA), o ``None``. Pura.

    Si hay varios, el ultimo aplicado manda (no se acumulan: es un valor, no un
    modificador).
    """
    valor = None
    for e in inst.efectos_temporales:
        if e.clave == EFECTO_FUERZA_FIJADA:
            v = e.datos.get("valor")
            if type(v) is int:
                valor = v
    return valor


def coste_temporal(inst: "CardInst") -> int:
    """Suma de los modificadores temporales del coste en juego (#146). Pura."""
    total = 0
    for e in inst.efectos_temporales:
        if e.clave == EFECTO_COSTE:
            valor = e.datos.get("valor")
            if type(valor) is int:
                total += valor
    return total


def reduccion_coste_jugar(inst: "CardInst") -> tuple[int, int | None]:
    """Reduccion B1 temporal de ESTA copia y su suelo concurrente. Pura.

    F4 lote 103 (#1193 Zagovornik): «ese Talisman reduce su coste en un Oro
    hasta un minimo de 1, por el turno». ``Game.coste_efectivo`` la suma a las
    demas reducciones B1 y aplica el MENOR de los minimos concurrentes (CP-088,
    Glosario «Coste»); nunca sube el coste por encima del que tendria sin
    reducir. Devuelve ``(0, None)`` si no hay ninguna.
    """
    total = 0
    minimos: list[int] = []
    for e in inst.efectos_temporales:
        if e.clave != EFECTO_REDUCCION_JUGAR:
            continue
        n = e.datos.get("n")
        if type(n) is int and n > 0:
            total += n
        m = e.datos.get("minimo")
        if type(m) is int and m >= 0:
            minimos.append(m)
    return total, (min(minimos) if minimos else None)


def estado_temporal(inst: "CardInst", estado: str) -> bool:
    """¿Tiene ``inst`` AHORA el estado temporal ``estado``? Lectura pura (D.KWTEMP).

    Punto unico de lectura de los estados que no son palabras clave. No mira
    la zona (la purga al salir del juego ya la hizo ``_renovar_identidad_copia``)
    ni el silencio: quien lo consulta decide si el estado rige en esa zona.
    """
    for e in inst.efectos_temporales:
        if e.clave == EFECTO_ESTADO and e.datos.get("estado") == estado:
            return True
    return False


def modificador_dano_combate(inst: "CardInst") -> str | None:
    """Modo vigente del dano de combate de ESTA copia (D.DANO 1B-1).

    Lectura pura. Devuelve ``"anula"`` si algun efecto lo suprime,
    ``"doble"`` si alguno lo duplica y ``None`` si no hay ninguno. Los
    reemplazos no se acumulan: dos dobles siguen siendo un doble (EIM-001,
    contrato 2), y ``anula`` prevalece sobre ``doble``.
    """
    modo: str | None = None
    for e in inst.efectos_temporales:
        if e.clave != EFECTO_DANO_COMBATE:
            continue
        valor = e.datos.get("modo")
        if valor == "anula":
            return "anula"
        if valor == "doble":
            modo = "doble"
    return modo


def destino_dano_combate(inst: "CardInst") -> str:
    """Destino del dano de combate de ESTA copia (D.DANO 1B-2).

    Lectura pura. ``"destierro"`` si un efecto por copia lo manda alli;
    ``"cementerio"`` en cualquier otro caso. El destino NO cambia la cantidad
    ni la supresion: solo la zona a la que caen las cartas del Castillo.
    """
    for e in inst.efectos_temporales:
        if (e.clave == EFECTO_DESTINO_DANO
                and e.datos.get("destino") == "destierro"):
            return "destierro"
    return "cementerio"


def fuerza_de_efectos(inst: "CardInst") -> int:
    """Suma de los modificadores de Fuerza por efecto vigentes en ``inst``.

    Lectura pura. Es la suma literal con signo (Glosario «Fuerza»: base mas
    modificadores positivos y negativos); la cota de 0 la aplica quien lee la
    Fuerza (``Game.fuerza_efectiva``), no esta suma.
    """
    total = 0
    for e in inst.efectos_temporales:
        if e.clave == EFECTO_FUERZA:
            total += e.datos.get("delta", 0)
    return total


@dataclass(frozen=True, slots=True)
class EfectoTemporal:
    """Efecto con duracion que vive en UNA copia (``CardInst``), no en el CardDef.

    ``fuente`` es el UID de la carta que lo origina (o None). ``jugador`` es el
    beneficiario cuyo proximo turno lo vence cuando la expiracion es
    ``EXP_PROXIMO_TURNO``. ``datos`` es la carga propia de cada clave.
    """

    clave: str
    fuente: int | None
    expiracion: str
    jugador: int | None = None
    datos: dict[str, Any] = field(default_factory=dict, compare=False)
    orden: int = field(default=0, repr=False, compare=False)


@dataclass(frozen=True, slots=True)
class Conversion:
    """Vista de la conversion vigente de una copia (F3 etapa 6).

    ``fuerza`` ``None`` = «se conserva» (CP-025): la impresa si la carta la
    tiene y 0 si no (un Totem convertido en Aliado sin Fuerza expresa, D5).
    ``habilidad``: ``"conserva"`` o ``"sin_habilidad"``.
    """

    tipo: "CardType"
    fuerza: int | None
    habilidad: str
    raza: str | None
    raza_slug: str | None
    fuente: int | None
    expiracion: str
    jugador: int | None
    #: Habilidad con texto propio concedida por la conversion (F3 etapa 7B), ya
    #: normalizada (``efectos._validar_habilidad_concedida``) o ``None``.
    concedida: dict | None = None
    #: Nombre efectivo mientras dure la conversion (F4 D.CONVERTIR, #075
    #: Valefor: "conviertelo en un Oro de nombre Azi"). ``None`` = conserva el
    #: impreso. Vive en la conversion, asi que se revierte al expirar.
    nombre: str | None = None
    #: Tipo con el que cuenta la ENTRADA que origino la conversion.
    #: ``"origen"`` (defecto, CP-087) = se lee el tipo impreso; ``"convertido"``
    #: = la carta entra como el tipo convertido (p. ej. #024 Estirpe Maldita:
    #: un Oro impreso entra como Aliado y dispara los observadores de Aliado).
    entrada_como: str = "origen"
    #: Coste impreso EFECTIVO mientras dure la conversion (#1112 Valva Bailor:
    #: «Totem sin habilidad de coste 5»). ``None`` = conserva el impreso.
    coste: int | None = None


def conversiones_con_habilidad(inst: "CardInst") -> list["EfectoTemporal"]:
    """Efectos de conversion VIGENTES de la copia que conceden una habilidad.

    F3 etapa 7B. Cada concesion vive lo que dura SU conversion (F3 etapa 7B,
    DUDA: una conversion posterior no retira la concesion de la anterior). Solo
    cuenta en juego. Sin concesiones es la lista vacia (camino rapido).
    """
    if not inst.efectos_temporales or not inst.zona.en_juego:
        return []
    return [e for e in inst.efectos_temporales
            if e.clave == EFECTO_CONVERSION and e.datos.get("concedida")]


def conversion_de(inst: "CardInst") -> "Conversion | None":
    """Conversion VIGENTE de la copia (la ultima aplicada), o ``None``.

    Solo cuenta EN JUEGO: fuera del juego los efectos ya se purgaron y una carta
    es siempre su tipo impreso.
    """
    if not inst.efectos_temporales or not inst.zona.en_juego:
        return None
    ultimo = None
    for efecto in inst.efectos_temporales:
        if efecto.clave == EFECTO_CONVERSION:
            ultimo = efecto
    if ultimo is None:
        return None
    d = ultimo.datos
    return Conversion(
        tipo=d["tipo"], fuerza=d.get("fuerza"),
        habilidad=d.get("habilidad", HABILIDAD_CONSERVA),
        raza=d.get("raza"), raza_slug=d.get("raza_slug"),
        fuente=ultimo.fuente, expiracion=ultimo.expiracion,
        jugador=ultimo.jugador, concedida=d.get("concedida"),
        nombre=d.get("nombre"),
        entrada_como=d.get("entrada_como", "origen"),
        coste=d.get("coste"),
    )


def keywords_efectivas(inst: "CardInst", *, ignorar_silencio: bool = False) -> int:
    """Bitmask de keywords de ESTA copia: las de la instancia mas las concedidas.

    Punto unico de lectura de keywords (F3 etapa 0). Sin efectos temporales es
    exactamente ``inst.texto_flags``. Una copia que ha perdido su habilidad por
    un efecto de instancia (F3 etapa 1) no tiene ninguna keyword, ni impresa ni
    concedida (DAR 7.1 / D13.3); el silencio continuo y por nombre lo aplica
    ``continuas.keywords_con_auras``, que conoce la partida.
    ``ignorar_silencio`` lo usa solo quien ya decidio que la copia esta
    protegida («no puede perder su habilidad»).
    """
    if not ignorar_silencio and any(
            getattr(e, "clave", None) == EFECTO_SILENCIO
            for e in inst.efectos_temporales):
        return 0
    flags = inst.texto_flags
    quitadas = 0
    for efecto in inst.efectos_temporales:
        if getattr(efecto, "clave", None) == EFECTO_KEYWORDS:
            flags |= efecto.datos.get("flags", 0)
            quitadas |= efecto.datos.get("quita", 0)
    # DAR 7.4: el negativo prevalece (perder una habilidad gana a ganarla).
    return flags & ~quitadas


def keywords_quitadas(inst: "CardInst") -> int:
    """Bitmask de keywords que un efecto de instancia QUITA a esta copia
    (D.KWTEMP, ``quitar_keyword``). Lectura pura. ``continuas.keywords_con_auras``
    la aplica tambien sobre las auras: lo quitado prevalece (DAR 7.4)."""
    quitadas = 0
    for efecto in inst.efectos_temporales:
        if getattr(efecto, "clave", None) == EFECTO_KEYWORDS:
            quitadas |= efecto.datos.get("quita", 0)
    return quitadas


def tiene_exhumar(inst: "CardInst") -> bool:
    """¿Esta copia tiene la habilidad Exhumar ahora? (F3 etapa 4, ECL-009 D3).

    Es una caracteristica de la copia: la impresa (``texto_flags``) mas las
    concedidas mientras duren (p. ej. #190 «por el turno»), via
    ``keywords_efectivas``.
    """
    from .keywords import KW_EXHUMAR

    return bool(keywords_efectivas(inst) & KW_EXHUMAR)


@dataclass(slots=True)
class CardInst:
    """Estado mutable de una copia concreta en la partida."""

    uid: int
    def_id: int
    owner: int
    # Quiien la controla. OBLIGATORIO en la mesa y NULO fuera: "en las zonas
    # fuera del juego no hay controlador, solo dueño" (Glosario). Fuera de la
    # mesa manda el dueño, y por eso los verbos que sacan una carta de la mesa
    # (destruir, desterrar, barajar, subir) tienen que mirar `owner` y no este
    # campo. El valor anterior lo devuelve `GameState.mover`, porque el disparador
    # "cuando salga del juego" necesita el último controlador y la carta ya no lo
    # tiene.
    controller: int | None

    @property
    def jugador_de_juego(self) -> int:
        """A quien se le atribuyen los efectos de esta carta.

        En la mesa, el **controlador**. Fuera de la mesa, el **dueño**, porque
        alli no hay controlador (Glosario: "en las zonas fuera del juego no hay
        controlador, solo dueño").

        Existe para que el codigo que necesita un jugador al que atribuir un
        efecto no tenga que decidir la regla cada vez, y sobre todo para que no
        se le pase pasarle `inst.controller` a un sitio que espera un `int` y
        recibe `None` en silencio. Cuando el motor buscase una carta en
        `jugadores[inst.controller]` con la carta ya fuera de la mesa, el
        crash delata el sitio; cuando se le pasa a una funcion que solo lo
        loguea, el `None` no dice nada.
        """
        return self.owner if self.controller is None else self.controller
    zona: Zone
    # --- palabras clave en juego ---
    # Los flags de ESTA instancia, no los de la carta impresa: un efecto puede
    # conceder Indestructible o Imbloqueable temporalmente, y al terminar hay
    # que devolver la carta a su estado impreso. Por eso viven aqui y no se
    # leen de CardDef.
    flags: int = 0
    # --- estado de juego ---
    fuerza_mod: int = 0
    coste_mod: int = 0
    #: Suelo del coste IMPUESTO en esta jugada, no de la carta (DAR 6 B1 y
    #: 08_glosario.md:184-186). "hasta un minimo de 0" (Miguel #001) y "hasta un
    #: minimo de 1" (#250 La Ultima Bestia) son concurrentes si coinciden dos
    #: reducciones, y se toma EL MENOR: 0.
    coste_suelo: int = 0
    #: Recargo sobre la ACCION de jugar, no parte del coste de la carta
    #: (Glosario "Coste Adicional"). Se suma DESPUES de aplicar reducciones
    #: (DAR 6 B2), asi que ninguna reduccion lo descuenta. Jugar Talismanes
    #: cuesta un Oro adicional (#120 Raguel) es el caso del pool.
    coste_adicional: int = 0
    # turno de juego en que esta copia entro a la zona de juego actual.
    # El DAR exige "permanecer en juego desde la ultima Fase de Agrupacion"
    # para poder declarar atacante.
    turno_entrada_juego: int = 0
    # Ganar control no reinicia la entrada. El controlador nuevo espera su
    # Agrupación real; la distinción importa para Furia vs. atacar al entrar.
    espera_agrupacion_por_control: bool = False
    #:_uid de las Armas que porta (un Aliado porta como maximo un Arma).
    armas: list[int] = field(default_factory=list)
    #: "No puede salir del juego" (#085 Cam, #134 Azrael, #151 Azi Demoniaco,
    #: #213 Salmon del Saber, #244 Altar de Moloch). Son 5 cartas de 302.
    #:
    #: Es el TURNO HASTA el que dura, no un booleano, porque el texto siempre dice
    #: "hasta tu proximo turno". Un booleano habria que acordarse de apagarlo al
    #: empezar el turno, y basta con olvidarse una vez para que la proteccion
    #: sea permanente: la carta se vuelve injugable y nada dice por que.
    #:
    #: -1 = sin proteccion. Un numero = el turno en que caduca.
    no_puede_salir_hasta_turno: int = -1
    #: Esta carta se jugó SIN PAGAR SU COSTE IMPRESO. La observan cinco cartas:
    #: Tablas del Juramento #116 (cuenta y restringe), Mar de Azufre #174 (lo
    #: prohibe), Camino del Inca #208 (le pone un Oro adicional), Santa Diestra
    #: #211 (lo puede Anular) y Sacrificio Solar #272/#290 (lo ve al anular).
    #: Sin esta marca, esas cinco cartas no tendrian contra que reaccionar y
    #: fallarian sin dar ningun error.
    jugada_sin_coste_impreso: bool = False
    #: Fuentes con «este turno» leen el turno del Paso B de esta jugada.
    turno_jugada_sin_coste_impreso: int | None = None
    #: carta Anulada al jugarse: va al Cementerio sin efecto, pero cuenta como jugada.
    anulada: bool = False
    #: Un Talismán autorizado desde una zona fuera del juego permanece allí
    #: mientras su efecto se resuelve (DAR 6). Este marcador impide confundir
    #: esa ubicación física con una carta disponible para otra resolución.
    jugandose: bool = False
    #: Recuerda si un efecto movió la carta mientras se resolvía. El cierre
    #: normal del Talismán no debe volver a moverla a su destino predeterminado.
    movida_mientras_se_juega: bool = False
    #: True si la carta esta en juego pero su texto de habilidad NO se esta
    #: resolviendo todavia (Fase 7a). Sirve para que la UI marque esas cartas
    #: como aproximadas y para que las metricas de playtest no las confundan con
    #: cartas plenamente implementadas. El motor NO lo usa para cambiar el
    #: comportamiento: es informacion de honestidad, no una regla.
    habilidad_no_implementada: bool = False
    #: Habilidades ACTIVADAS ya usadas por esta instancia -> (turno, zona) en
    #: que se usaron. Vacio = ninguna usada aqui.
    #:
    #: El limite de "una vez por turno" lo lleva la INSTANCIA, no el jugador, y
    #: hacen falta DOS guards porque el DAR dice dos cosas distintas:
    #:
    #:   * "una vez por turno"  -> guarda por TURNO (07_habilidades.md:84)
    #:   * "al cambiar de zona se considera una copia distinta por lo que
    #:     podria volver a utilizar una habilidad que ya utilizo ese mismo
    #:     turno" -> guarda por ZONA (08_glosario.md "Copia", tercer punto)
    #:
    #: Por eso se guarda el par (turno, zona) y la habilidad se considera
    #: liberada si cambio CUALQUIERA de los dos. Guardar solo el turno
    #: impediria reutilizar tras un ciclo de juego; guardar solo la zona
    #: impediria reutilizar al pasar el turno sin mover la carta.
    #:
    #: Y es un campo de la CardInst, no un contador del jugador: si viviera en
    #: el jugador, una carta que sale y vuelve llegaria con el contador intacto.
    #:
    #: El reinicio por cambio de zona ocurre en ``GameState.mover`` y SOLO alli:
    #: es el unico punto por el que pasa todo cambio de zona, asi que ningun
    #: llamador puede olvidarse de limpiarlo.
    habilidades_usadas: dict[str, tuple[int, str]] = field(default_factory=dict)
    #: Nombre alterno de ESTA instancia, si un efecto se lo cambia.
    #:
    #: Existe por el dictamen 03 (D17.3): al convertirse, #075 Valefor "pasa a
    #: llamarse Azi". El nombre por defecto esta en CardDef y ahi no se toca
    #: nunca, asi que un renombre solo puede vivir en la instancia.
    #:
    #: Vacio = la carta conserva su nombre impreso. No se usa None para
    #: distinguirlo, porque un `or ""` en cualquier consumidor seria el mismo
    #: error en dos sitios.
    nombre_efectivo: str = ""
    #: Turno en que se consumio por ultima vez una habilidad de esta instancia.
    #: Se guarda aparte para no tener que comparar contra cada valor del
    #: diccionario en cada consulta, que es la operacion mas frecuente.
    turno_uso_habilidades: int = -1
    #: Keywords mecanicas de ESTA instancia. Se copian de CardDef.texto_flags
    #: al crear la instancia y pueden cambiar en juego (un efecto puede dar o
    #: quitar Furia, Imbloqueable, etc.), por eso viven aca y no se leen de
    #: CardDef. 0 = la instancia se creo sin keywords (tests viejos).
    texto_flags: int = 0
    #: marcadores libres para efectos (ej. "Racha de X", "Cargado: 2/3").
    marcadores: dict[str, int] = field(default_factory=dict)
    extra: dict[str, Any] = field(default_factory=dict)
    #: Identidad de la copia vigente, distinta de UID, objeto, turno y zona.
    #: GameState la asigna y renueva solo en una transición real de zona.
    identidad_copia: int | None = field(default=None, repr=False, compare=False)
    #: Efectos con duracion sobre ESTA copia (F3 etapa 0). Se conservan al
    #: moverse dentro del juego (ECL-008 P1) y se purgan al salir del juego
    #: (``GameState._renovar_identidad_copia``); expiran por turno en
    #: ``GameState.expirar_efectos_*``. Se leen con ``keywords_efectivas`` y
    #: ``GameState.tipo_efectivo``.
    efectos_temporales: list[EfectoTemporal] = field(
        default_factory=list, repr=False, compare=False,
    )
    #: Zona fuera del juego desde la que ESTA copia entro en juego por ultima
    #: vez (D.COND: «si entro desde tu Cementerio», «si no lo jugaste desde tu
    #: Mano»). ``None`` si nunca ha entrado. ``GameState.mover`` lo escribe solo
    #: al pasar de una zona fuera del juego a una dentro.
    origen_entrada: "Zone | None" = field(default=None, repr=False, compare=False)
    #: Orden de entrada en juego (F3, ECL-013 Q2): contador propio de la partida,
    #: asignado solo al entrar desde fuera del juego. Lo usa el anti-bucle de
    #: DAR 7.7; moverse dentro del juego no lo cambia.
    orden_entrada: "int | None" = field(default=None, repr=False, compare=False)
    #: Orden de anexión de un Arma a su portador actual (FAQ #2188 El Huáscar):
    #: permite distinguir modificadores de Fuerza previos y posteriores a la
    #: duplicación del portador.
    orden_anexion: int = field(default=0, repr=False, compare=False)

    @property
    def conversion(self) -> "Conversion | None":
        """Conversion vigente de esta copia en juego (F3 etapa 6), o ``None``."""
        return conversion_de(self)

    def puede_interactuar(self, *, autorizar_siendo_jugada: bool = False) -> bool:
        """Determina si la carta es elegible para interactuar con efectos y costes ordinarios.

        Una carta que está siendo jugada (jugandose=True) permanece físicamente en
        su zona de origen mientras resuelve, pero está protegida frente a
        interacciones ordinarias (DAR 6.34-36 y dictamen del especialista).
        Solo efectos con autorización expresa pueden interactuar con ella.
        """
        if self.jugandose and not autorizar_siendo_jugada:
            return False
        return True

    # -- cacheado -----------------------------------------------------
    _cache_def: CardDef | None = field(default=None, repr=False, compare=False)

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        n = self._cache_def.nombre if self._cache_def else f"#{self.def_id}"
        return f"<CardInst {self.uid} {n} {self.zona.value}>"


def puede_interactuar(
    carta: CardInst, *, autorizar_siendo_jugada: bool = False
) -> bool:
    """Comprobación reutilizable de elegibilidad para interactuar con cartas.

    Una carta que está siendo jugada (jugandose=True) queda protegida frente a
    interacciones ordinarias (Robar, Buscar, costes, movimientos genéricos).
    """
    return carta.puede_interactuar(autorizar_siendo_jugada=autorizar_siendo_jugada)



def _firma_db(path: str) -> tuple[int, int]:
    """Huella barata del SQLite: invalida la cache si el fichero cambia."""
    st = os.stat(path)
    return st.st_mtime_ns, st.st_size


@lru_cache(maxsize=8)
def _cargar_db_cache(
    path: str, firma: tuple[int, int], edicion_id: int | None,
) -> tuple[dict[int, CardDef], dict[str, Any], dict[int, dict[str, Any]]]:
    """Lee y parsea la base UNA vez por (fichero, firma, edicion).

    Devuelve estructuras compartidas; ``CardDb.load`` copia los diccionarios de
    nivel superior para que mutar una instancia (p. ej. los fixtures de MD-PA)
    no contamine a las demas.
    """
    del firma  # solo clave de cache
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        ed_rows = [dict(r) for r in con.execute(
            "SELECT * FROM ediciones ORDER BY id")]
        ediciones = {int(e["id"]): e for e in ed_rows}
        if edicion_id is not None:
            ed_rows = [e for e in ed_rows if int(e["id"]) == edicion_id]
        if not ed_rows:
            buscada = f" con id {edicion_id}" if edicion_id is not None else ""
            raise ValueError(f"La base {path} no declara una edición{buscada}")
        edicion = ed_rows[0]

        # --- pase 1: que nombres tienen alguna impresion Unica ---
        # Rarezas que implican "una sola copia" (DAR 4.1).
        RAREZAS_UNICAS = {"Ultra Real", "Mega Real"}
        if edicion_id is None:
            filas = [dict(r) for r in con.execute("SELECT * FROM cartas")]
        else:
            filas = [dict(r) for r in con.execute(
                "SELECT * FROM cartas WHERE edicion_id = ?", (edicion_id,))]
        # ONY 132-160 V, fotos oficiales API 160/132 y 160/231:
        # ambos nombres impresos son Ángel Eistibus (SHA de 231:
        # 8006bf1fe6c58080c466693e0f21d77dddd444c88a4b144ec135f4038b3e6167).
        # Overlay de la única impresión mal transcrita antes de agrupar
        # por nombre. No altera identificadores, SQLite ni otros nombres.
        for r in filas:
            if (ediciones.get(r["edicion_id"], {}).get("slug")=="onyria"
                    and (int(r["id"]),str(r["numero"]))==(50231,"3231")):
                if r["nombre"] not in ("Angel Eístibus","Ángel Eistibus"):
                    raise ValueError("Transcripcion ONY #3231 no reconocida")
                r["nombre"]="Ángel Eistibus"
        # ONY JO-037, imagen 160/384: Cienpiés SP (sin guion).
        # Corrección del título impreso exacto en memoria. TIT4059 conserva
        # su guion físico; ninguna homologación o normalización global.
        for r in filas:
            if (ediciones.get(r["edicion_id"], {}).get("slug")=="onyria"
                    and (int(r["id"]),str(r["numero"]))==(50384,"3384")):
                if r["nombre"] not in ("Ciempiés SP","Cienpiés SP"):
                    raise ValueError("Transcripcion ONY #3384 no reconocida")
                r["nombre"]="Cienpiés SP"
        nombres_unicos = {
            str(r["nombre"]) for r in filas
            if r["rareza"] in RAREZAS_UNICAS
        }

        # --- pase 2: keywords mecanicas desde el texto de habilidad ---
        # Data-driven: no se hardcodea ninguna keyword por carta. El
        # parser es keywords.parsear_keywords.
        from .keywords import KEYWORDS, KW_INDESTRUCTIBLE, KW_UNICA, parsear_keywords

        defs: dict[int, CardDef] = {}
        for r in filas:
            kws = tuple(
                k.strip()
                for k in (r["palabras_clave"] or "").split(";")
                if k.strip()
            )
            habilidad = r["habilidad"] or ""
            # La impresion Titanes #4292 (25 Aniversario 19/25, arte API 162/292)
            # dice "se resuelve sin efecto". Corrige la ficha visible, no el SQLite.
            if (int(r["id"]) == 60292 and str(r["numero"]).lstrip("0") == "4292"
                    and ediciones.get(r["edicion_id"], {}).get("slug") == "titanes"):
                habilidad = habilidad.replace("se resuelve su efecto",
                                               "se resuelve sin efecto", 1)
            # ONY 033-160 M / INM-058 / INM-059: fotos oficiales API
            # 160/033, 160/267 y 160/268 dicen Indesterrable, no
            # Indestructible. Corregir transcripcion al cargar, no SQLite.
            if (ediciones.get(r["edicion_id"], {}).get("slug") == "onyria"
                    and (int(r["id"]), str(r["numero"]).lstrip("0")) in {
                        (50033,"3033"), (50267,"3267"), (50268,"3268")}):
                prefijo = ("Indestructible." if str(r["numero"]) == "3033"
                           else "Única. Indestructible.")
                if habilidad.startswith(prefijo):
                    habilidad = habilidad.replace("Indestructible.",
                                                   "Indesterrable.", 1)
                    kws = tuple("Indesterrable" if k == "Indestructible" else k
                                for k in kws)
                elif not habilidad.startswith(prefijo.replace(
                        "Indestructible.","Indesterrable.")):
                    raise ValueError("Transcripcion ONY verificada no reconocida")
            # ONY 110-160 C, imagen API 160/209 (foil). La normal
            # 160/110 #3110 también dice Aliado Sherlock Holmes y su SQL
            # ya es exacto; no tocarla ni cambiar el filtro Holmes de Mycroft.
            if (ediciones.get(r["edicion_id"], {}).get("slug") == "onyria"
                    and int(r["id"]) == 50209 and str(r["numero"]) == "3209"
                    and r["nombre"] == "¡Elemental!" and r["tipo"] == CardType.TALISMAN.value):
                if habilidad.count("Aliado Holmes") == 1:
                    habilidad = habilidad.replace("Aliado Holmes", "Aliado Sherlock Holmes", 1)
                elif habilidad.count("Aliado Sherlock Holmes") != 1:
                    raise ValueError("Transcripcion ONY 110-160 C verificada no reconocida")
            # Foto oficial 160/288, INM-079: Indesterrable del portador,
            # no de esta Arma. Mantener importación SQLite intacta.
            if (int(r["id"])==50288 and str(r["numero"])=="3288"
                    and ediciones.get(r["edicion_id"],{}).get("slug")=="onyria"
                    and r["nombre"]=="Ama-no-Saka-hoko"
                    and r["tipo"]==CardType.ARMA.value):
                anterior="El portador gana 1 de Fuerza y es Indestructible."
                if habilidad.count(anterior)!=1:
                    raise ValueError("Transcripción verificada INM-079 no reconocida")
                habilidad=habilidad.replace(anterior,
                    "El portador gana 1 de Fuerza y es Indesterrable.",1)
            texto_flags = parsear_keywords(habilidad)
            # C12: en las dos impresiones verificadas el Indestructible
            # de la columna SQL describe sólo al PORTADOR, no al Arma.
            # El DSL conserva esa concesión. No tocar el texto ni la BD.
            portador_impreso = {
                (30103, "1103"): "El portador gana 1 de Fuerza e Indestructible.",
                (30104, "1104"): "El portador gana 2 de Fuerza e Indestructible.",
            }.get((int(r["id"]), str(r["numero"]).lstrip("0")))
            if (portador_impreso
                    and ediciones.get(r["edicion_id"], {}).get("slug") == "dracula"
                    and r["tipo"] == CardType.ARMA.value
                    and portador_impreso in habilidad
                    and habilidad.casefold().count("indestructible") == 1
                    and not texto_flags & KW_INDESTRUCTIBLE):
                kws = tuple(k for k in kws if KEYWORDS.get(k,0)!=KW_INDESTRUCTIBLE)
            # La base separa las palabras clave en `palabras_clave` y a veces
            # no las repite al inicio de `habilidad` (p. ej. Exhumar en #1117 o
            # Furia en #1050/#1179 de Dracula). Son declaraciones estructuradas
            # de la carta, no texto libre: se suman al bitmask mecanico.
            for _kw in kws:
                texto_flags |= KEYWORDS.get(_kw.strip(), 0)
            flags = 0
            # Fuente 1 de unicidad: el nombre tiene impresion Ultra/Mega
            # Real. Fuente 2: el texto dice "Unica." (ver es_unica).
            if str(r["nombre"]) in nombres_unicos or (texto_flags & KW_UNICA):
                flags |= CardFlag.UNICA
            sin_limite = bool(_RE_SIN_LIMITE_COPIAS.search(habilidad))
            if sin_limite:
                flags |= CardFlag.SIN_LIMITE_COPIAS
            # Impresion ONY 124-160 V (API 160/124 y 160/223):
            # ambas Mycroft Holmes F2 coste1. Corregir la transcripcion
            # F1 de la normal sin escribir SQLite; otras impresiones intactas.
            fuerza = int(r["fuerza"]) if r["fuerza"] not in (None, "") else None
            if (ediciones.get(r["edicion_id"], {}).get("slug") == "onyria"
                    and str(r["numero"]) == "3124" and r["nombre"] == "Mycroft Holmes"
                    and r["tipo"] == CardType.ALIADO.value and fuerza == 1):
                fuerza = 2
            defs[int(r["id"])] = CardDef(
                id=int(r["id"]),
                numero=r["numero"] or "",
                nombre=r["nombre"],
                slug=r["slug"],
                tipo=CardType(r["tipo"]),
                raza=r["raza"] or "Sin Raza",
                raza_slug=r["raza_slug"] or "noraza",
                rareza=r["rareza"] or "",
                coste_oro=int(r["coste_oro"]) if r["coste_oro"] not in (None, "") else None,
                fuerza=fuerza,
                habilidad=habilidad,
                sabores=r["sabores"] or "",
                palabras_clave=kws,
                ilustrador=r["ilustrador"] or "",
                flags=flags,
                texto_flags=texto_flags,
                texto_flags_str=habilidad,
                edicion_id=(int(r["edicion_id"])
                            if r.get("edicion_id") is not None else None),
                sin_limite_copias=sin_limite,
                raza_catalogo_original=(r["raza"], r["raza_slug"]),
            )
        return defs, edicion, ediciones
    finally:
        con.close()


class CardDb:
    """Cargador de definiciones de carta desde SQLite."""

    def __init__(
        self, defs: dict[int, CardDef], edicion: dict[str, Any],
        ediciones: dict[int, dict[str, Any]] | None = None,
    ) -> None:
        self._defs = defs
        self.edicion = edicion
        self._es_mixta = False
        #: Todas las ediciones conocidas, indexadas por ``ediciones.id``.
        if ediciones is None:
            ediciones = ({int(edicion["id"]): edicion}
                         if edicion and edicion.get("id") is not None else {})
        self.ediciones = ediciones

    @property
    def es_mixta(self) -> bool:
        return self._es_mixta

    @classmethod
    def combinar(cls, *bases: "CardDb") -> "CardDb":
        """Compone explícitamente bases monoedición validadas, sin remapear IDs.

        Una reimpresión conserva su definición de origen, no hereda programas
        por nombre. Una colisión de ID es un error, nunca una sobrescritura.
        """
        if len(bases) < 2:
            raise ValueError("Una base mixta requiere al menos dos ediciones")
        defs = {}
        ediciones = {}
        slugs = set()
        for base in bases:
            edicion_id = base.edicion.get("id")
            slug = base.edicion.get("slug")
            cartas = base.all()
            if (base.es_mixta or type(edicion_id) is not int
                    or not isinstance(slug, str) or not slug.strip()
                    or not cartas or any(c.edicion_id != edicion_id for c in cartas)):
                raise ValueError("Las bases de una composición deben ser monoediciones coherentes")
            if edicion_id in ediciones or slug in slugs:
                raise ValueError(f"Edición repetida en composición: {slug!r}")
            cruzados = defs.keys() & base._defs.keys()
            if cruzados:
                raise ValueError(f"IDs de cartas compartidos: {sorted(cruzados)[:8]}")
            if any(k != c.id for k, c in base._defs.items()):
                raise ValueError(f"Definición incoherente en {slug!r}")
            defs.update(base._defs)
            ediciones[edicion_id] = dict(base.edicion)
            slugs.add(slug)
        resultado = cls(defs, {"slug": "mixta"}, ediciones)
        resultado._es_mixta = True
        return resultado

    def particiones(self) -> tuple["CardDb", ...]:
        """Vistas monoedición conservando metadatos/IDs de la composición."""
        if not self.es_mixta:
            return (self,)
        por_edicion: dict[int, dict[int, CardDef]] = {}
        for did, carta in self._defs.items():
            if did != carta.id or carta.edicion_id not in self.ediciones:
                raise ValueError(f"Definición fuera de la composición: {did}")
            por_edicion.setdefault(carta.edicion_id, {})[did] = carta
        if por_edicion.keys() != self.ediciones.keys():
            raise ValueError("La composición contiene una edición vacía")
        return tuple(
            CardDb(por_edicion[k], dict(self.ediciones[k]))
            for k in sorted(por_edicion)
        )

    def __len__(self) -> int:
        return len(self._defs)

    def __contains__(self, def_id: int) -> bool:
        return def_id in self._defs

    def get(self, def_id: int) -> CardDef:
        return self._defs[def_id]

    def all(self) -> list[CardDef]:
        return list(self._defs.values())

    def by_type(self, t: CardType) -> list[CardDef]:
        return [d for d in self._defs.values() if d.tipo is t]

    def by_race(self, raza_slug: str) -> list[CardDef]:
        return [d for d in self._defs.values() if d.raza_slug == raza_slug]

    def by_name(self, nombre: str) -> list[CardDef]:
        return [d for d in self._defs.values() if d.nombre == nombre]

    def by_edition(self, edicion_id: int) -> list[CardDef]:
        return [d for d in self._defs.values()
                if d.edicion_id == edicion_id]

    # -- carga --------------------------------------------------------
    @classmethod
    def load(cls, path: str | None = None, *,
             edicion_id: int | None = None) -> CardDb:
        if path is None:
            here = os.path.dirname(os.path.abspath(__file__))
            path = os.path.join(here, "..", "..", DB_FILENAME)
        path = os.path.abspath(path)
        if not os.path.exists(path):
            raise FileNotFoundError(
                f"No se encontro {path}. Ejecuta primero scrape_vigilantes.py."
            )
        defs, edicion, ediciones = _cargar_db_cache(
            path, _firma_db(path), edicion_id)
        # Copia superficial por instancia: los ``CardDef`` son inmutables y
        # compartirlos ahorra el parseo; los diccionarios se copian para que
        # los fixtures puedan anadir definiciones sin contaminar la cache.
        return cls(
            dict(defs),
            dict(edicion),
            {int(k): dict(v) for k, v in ediciones.items()},
        )



class Deck:
    """Mazo Castillo: 50 cartas, maximo 3 copias por nombre, salvo Unicas (1)."""

    MAX_COPIAS = 3
    TAMANO = 50
    SIDE_DECK = 15
    MIN_NO_ORO_IMPERIO = 17  # DAR 4.1: 17+ Aliados y/o Armas y/o Totem
    MAX_ALIADOS_SIN_RAZA_RACIAL = 4  # Laboratorio histórico; torneo usa .torneo

    def __init__(self, def_ids: Sequence[int], db: CardDb, nombre: str = "mazo") -> None:
        self.nombre = nombre
        self.db = db
        self.main: list[int] = list(def_ids)
        self.side: list[int] = []

    # -- validacion ---------------------------------------------------
    def validar(self, racial: bool = True) -> list[str]:
        """Devuelve la lista de errores; vacia = mazo legal."""
        e: list[str] = []
        total = len(self.main)
        if total != self.TAMANO:
            e.append(f"El mazo tiene {total} cartas, se requieren {self.TAMANO}.")

        conteo: dict[str, int] = {}
        unicas_por_nombre: dict[str, bool] = {}
        sin_limite_por_nombre: dict[str, bool] = {}
        for did in self.main:
            d = self.db.get(did)
            conteo[d.nombre] = conteo.get(d.nombre, 0) + 1
            unicas_por_nombre.setdefault(d.nombre, d.es_unica)
            if (d.sin_limite_copias
                    or bool(d.flags & CardFlag.SIN_LIMITE_COPIAS)
                    or bool(_RE_SIN_LIMITE_COPIAS.search(d.habilidad or ""))):
                sin_limite_por_nombre[d.nombre] = True
        for nombre, c in conteo.items():
            if sin_limite_por_nombre.get(nombre) and not unicas_por_nombre[nombre]:
                continue
            # Una carta Unica se puede llevar 1 sola copia; el resto, hasta 3.
            tope = 1 if unicas_por_nombre[nombre] else self.MAX_COPIAS
            if c > tope:
                e.append(f"'{nombre}' tiene {c} copias (max {tope}).")

        # side deck: extension del mazo, no puede superar el tope contando ambos
        tot_side: dict[str, int] = {}
        for did in self.side:
            d = self.db.get(did)
            tot_side[d.nombre] = tot_side.get(d.nombre, 0) + 1
            unicas_por_nombre.setdefault(d.nombre, d.es_unica)
            if (d.sin_limite_copias
                    or bool(d.flags & CardFlag.SIN_LIMITE_COPIAS)
                    or bool(_RE_SIN_LIMITE_COPIAS.search(d.habilidad or ""))):
                sin_limite_por_nombre[d.nombre] = True
        for nombre, cs in tot_side.items():
            if sin_limite_por_nombre.get(nombre) and not unicas_por_nombre.get(nombre):
                continue
            tope = 1 if unicas_por_nombre.get(nombre) else self.MAX_COPIAS
            if conteo.get(nombre, 0) + cs > tope:
                e.append(f"side: '{nombre}' supera {tope} copias contando el mazo.")
        if len(self.side) > self.SIDE_DECK:
            e.append(f"side deck de {len(self.side)} cartas (max {self.SIDE_DECK}).")

        # DAR 4.2: el mazo debe traer un Oro valido para el setup
        if not any(self.db.get(d).es_oro_inicial for d in self.main):
            e.append(
                "El mazo no tiene ningun Oro Inicial (se requiere un Oro sin "
                "habilidad o con la habilidad 'Oro Inicial', DAR 4.2)."
            )

        # minimo 17 Aliados + Armas + Totem
        no_oro = sum(
            1
            for did in self.main
            if self.db.get(did).tipo in (CardType.ALIADO, CardType.ARMA, CardType.TOTEM)
        )
        if no_oro < self.MIN_NO_ORO_IMPERIO:
            e.append(
                f"Solo {no_oro} Aliados/Armas/Totem; Imperio exige minimo "
                f"{self.MIN_NO_ORO_IMPERIO}."
            )

        if racial:
            sin_raza = [
                self.db.get(did).nombre
                for did in self.main
                if self.db.get(did).tipo is CardType.ALIADO
                and self.db.get(did).raza_slug == "noraza"
            ]
            if len(sin_raza) > self.MAX_ALIADOS_SIN_RAZA_RACIAL:
                e.append(
                    f"Imperio Racial: {len(sin_raza)} Aliados sin raza "
                    f"(max {self.MAX_ALIADOS_SIN_RAZA_RACIAL})."
                )
            multiraza = sorted(
                {
                    self.db.get(did).raza
                    for did in self.main
                    if self.db.get(did).tipo is CardType.ALIADO
                    and "/" in self.db.get(did).raza
                }
            )
            if multiraza:
                e.append(
                    "Imperio Racial: Aliados multiraza no permitidos: "
                    + ", ".join(multiraza)
                )
        return e

    def validar_torneo(self, *, impresiones_verificadas=(), raza_original=None):
        """Valida el perfil explícito de torneo, no el modo laboratorio."""
        from .torneo import validar_torneo

        return validar_torneo(self, impresiones_verificadas=impresiones_verificadas,
                              raza_original=raza_original)

    def __len__(self) -> int:
        return len(self.main)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Deck {self.nombre} {len(self.main)}+{len(self.side)}>"
