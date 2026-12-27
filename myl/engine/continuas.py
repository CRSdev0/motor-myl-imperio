"""Habilidades continuas: auras que se evaluan al instante, no al final del turno.

Que es una habilidad continua
----------------------------
Una habilidad disparada se resuelve UNA vez, cuando llega su momento. Una
habilidad continua se mantiene mientras la carta que la otorga este en juego, y
su valor se consulta cada vez que algo lo necesita.

El DAR lo dice sin ambiguedad (Glosario, "Fuerza", 08_glosario.md:268-272):

    "Para efectos de cartas y habilidades, se considera como 'Fuerza' de un
     Aliado en juego, la suma de su Fuerza base [...] y los modificadores de
     Fuerza, ya sean positivos o negativos. Esta suma total representa la Fuerza
     del Aliado en juego y es la referencia para resolver efectos [...]"

Y DAR 7.2 (07_habilidades.md:30-36) dice que las continuas "comienzan a
funcionar desde que la carta entra en juego, incluso antes de que se disparen
las habilidades de entrada de esa carta u otras".

Las dos frases juntas dictan la arquitectura, y son la reason de que este modulo
no exista antes:

1. **No hay paso de recalculo.** La Fuerza no se recalcula "al final de la fase":
   se consulta cuando se necesita. Por eso ``fuerza_efectiva`` suma aqui, en el
   momento de la consulta, y no en un refresco que alguien tiene que acordarse de
   llamar. Un motor con "refresh" se desincroniza en cuanto una carta entra o
   sale de juego en un sitio que nadie refresco, y el error aparece tres turnos
   despues, cuando ya no se sabe de donde vino.

2. **La suma es conmutativa y aditiva** (D16.1, D16.3): dos Tronos del Dragon
   dan +2, no +1. No es "el mayor valor" ni "el ultimo aplicado". Por eso todo se
   acumula en una lista de modificadores y se suma al final.

Que NO decide este modulo
-------------------------
``D7.2`` (el alcance de "mientras atacan" en el Trono del Dragon) quedo como
**NO DETERMINADO POR EL DAR**. El default conservador que se implementa esta
documentado en ``datos/programas_6b.json`` y en el propio efecto
``inmune_fuera_juego``, y es *por efecto*, no *por aura*: el +1 de Fuerza se
aplica a todos los Aliados, y solo la proteccion se restringe a los que atacan.
Si la Fe de Erratas lo resuelve al reves, se cambia un campo y no la
arquitectura.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Callable

from .zones import Zone

if TYPE_CHECKING:  # pragma: no cover
    from .game import Game
    from .cards import CardInst


#: Zonas que el DAR considera "dentro del juego" (D10.4). Un Oro en el
#: Cementerio o en el Castillo NO cuenta para una continua que diga "que
#: controles": control implies zona dentro del juego, y el glosario es explicito
#: en que una carta en el Cementerio oponente "no es controlada por el oponente
#: ya que no es una zona dentro del juego" (08_glosario.md:124-128).
#:
#: Para D10.4 el conteo de Oros se limita a las dos zonas donde un Oro puede estar
#: EN JUEGO: la Reserva y el Oro Pagado. Un Oro no va a las lineas.
ZONAS_EN_JUEGO = (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO)
ZONAS_ORO_EN_JUEGO = (Zone.RESERVA_ORO, Zone.ORO_PAGADO)

#: El JSON de datos nombra las zonas como cadenas ("Reserva de Oro"), porque un
#: enum en un archivo de datos es ilegible para quien lo lea. Se traducen aqui, en
#: un solo sitio, para que cambiar el nombre de una zona no obligue a reescribir
#: los programas.
_ALIAS_ZONA = {
    "reserva": Zone.RESERVA_ORO,
    "reserva de oro": Zone.RESERVA_ORO,
    "reserva_oro": Zone.RESERVA_ORO,
    "oro pagado": Zone.ORO_PAGADO,
    "oro_pagado": Zone.ORO_PAGADO,
    "linea de defensa": Zone.LINEA_DEFENSA,
    "linea de ataque": Zone.LINEA_ATAQUE,
    "linea de apoyo": Zone.LINEA_APOYO,
    "castillo": Zone.CASTILLO,
    "mano": Zone.MANO,
    "cementerio": Zone.CEMENTERIO,
    "destierro": Zone.DESTIERRO,
}


def _zona_por_nombre(nombre: str) -> Zone | str:
    return _ALIAS_ZONA.get(str(nombre).strip().lower(), nombre)


@dataclass
class Aura:
    """Una habilidad continua que esta ACTIVA ahora mismo.

    No es la carta: es el efecto concreto que esa carta esta PRESENTANDO en este
    instante. Se recalcula desde cero en cada consulta, asi que una carta que
    sale de juego simplemente deja de aparecer y su efecto desaparece sin que
    nadie tenga que "quitarla" de ningun sitio. Ese es el motivo de que no
    exista ningun registro de auras vivas: evitar el estado que se desincroniza.

    Es OPUESTA al registro de disparadores (``triggers.py``), que si guarda
    estado, porque un disparador tiene que recordarse de si ya se disparo. Una
    continua no "se dispara": esta o no esta, segun el estado actual.
    """

    clave: str
    fuente_uid: int
    jugador: int
    texto: str
    fuerza: int = 0
    #: Fuerza por cada elemento contado (Dagon: 2 por cada Oro Azi). Es una
    #: lista de ``(contador, params, valor)``, no un valor: la cantidad se
    #: consulta en cada evaluacion, y por eso no puede precalcularse al construir
    #: el aura.
    fuerza_por: list = field(default_factory=list)
    #: Keywords otorgadas a los Aliados que cumplen el ambito.
    keywords: list = field(default_factory=list)
    #: No puede ser afectado por habilidades de cartas fuera del juego (D7.4).
    #: #130: valor FIJADO del dano de combate de los Aliados alcanzados.
    dano_combate_valor: int | None = None
    #: #130 Sem (dictamen 2026-11-07): si no es ``None``, TODA instancia de
    #: dano de combate del turno se reemplaza por este valor DESPUES del
    #: calculo, para los dos jugadores. La fuente final del dano es la carta.
    dano_combate_global: int | None = None
    #: Expansiones: zonas a las que se limita una continua que actua
    #: FUERA del juego (silencio por tipo en todas las zonas). Vacio = solo en
    #: juego (comportamiento historico).
    zonas: tuple = ()
    #: Capacidad de Armas que concede esta aura al portador/objetivo.
    #: ``None`` = no la modifica; 1 es el limite normal.
    capacidad_armas: int | None = None
    #: El aumento de capacidad exige que las Armas anexadas tengan NOMBRES
    #: distintos («hasta dos Armas de distinto nombre»). Se consulta al portar
    #: y en la revalidacion; no altera la capacidad por si solo.
    armas_distintas: bool = False
    #: MD-PA A09: «puede portar cualquier numero de Armas». Se representa con
    #: un centinela alto en ``capacidad_armas`` al consultar; al cesar el aura
    #: vuelve el limite ordinario.
    capacidad_armas_ilimitada: bool = False
    #: MD-PA G04: raza/raza_slug que el aura concede al objetivo. Vacio = no
    #: la modifica. Se consulta en ``Game.raza_efectiva`` para los requisitos
    #: de portador categoricos.
    raza: str = ""
    raza_slug: str = ""
    #: MD-PA A05: peso de esta Arma para el limite de portacion. ``None`` =
    #: no lo modifica (peso 1). Un Arma con peso 0 no consume capacidad.
    peso_armas: int | None = None
    #: F5 (#1065/#1090): ventanas extra en las que el controlador puede JUGAR
    #: cartas de un tipo desde la Mano. Cada entrada es ``{"tipo", "ventana"}``.
    permite_jugar: list = field(default_factory=list)
    #: F5 (#1240/#1067): los Aliados alcanzados por esta aura pueden bloquear
    #: Aliados Imbloqueables. Se consulta en ``Game._validar_bloqueo``, en la
    #: oferta de bloqueos y en el bloqueo forzado.
    bloquea_imbloqueables: bool = False
    #: F4 edicion 168 (#2234 Hiva): mientras haya una fuente activa, los Oros
    #: de un jugador que no controla Aliados no disparan sus habilidades.
    prohibe_oros_sin_aliados: bool = False
    #: F4 edicion 168 (#2194 Salitre): ?puedes poner Oros en juego de tu
    #: Cementerio como si estuvieran en tu mano?. Permiso de origen global
    #: mientras la fuente este en juego.
    permite_oro_cementerio: bool = False
    #: F5 (#1060/#1067): los Aliados alcanzados DEBEN atacar este turno si
    #: pueden. Se consulta en ``Game.atacantes_obligados``.
    debe_atacar: bool = False
    #: F4 edicion 168 (#2206 Patria Vieja): «no son Destruidos cuando
    #: bloquean». No es una keyword: el bloqueador sigue en juego y el
    #: atacante se resuelve con normalidad. Se consulta en
    #: ``Game._plan_dano_combate``.
    no_destruido_al_bloquear: bool = False
    inmune_fuera_juego: bool = False
    #: La proteccion solo mientras ataca. OJO: se aplica SOLO a
    #: ``inmune_fuera_juego``, nunca a ``fuerza`` (ver D7.2 arriba).
    inmune_solo_atacando: bool = False
    #: ambito: a quien se aplica. "aliados_propios" = a los Aliados que
    #: controla ``jugador`` (D7.3, D9.3: control, no propiedad).
    #:
    #: Ambitos de la oleada 1 (D.AURA2): ``portador`` (el Aliado que porta la
    #: fuente), ``aliados_oponentes``, ``aliados_todos``, ``oros_propios``,
    #: ``oros_oponentes`` y ``oros_todos``. Expansiones:
    #: ``cartas_propias`` / ``cartas_oponentes`` / ``cartas_todas`` (el
    #: ``filtro`` decide el tipo). Ver ``alcanza_aura``.
    ambito: str = "aliados_propios"
    #: "Tus DEMAS Aliados...": la fuente no se afecta a si misma.
    excluye_fuente: bool = False
    excluye_portador: bool = False
    duplicar_fuerza: bool = False
    #: Restringe el ambito (raza, nombre, coste, estado, tipo...). Ver
    #: ``cumple_filtro``. Un filtro con una clave desconocida NO se cumple.
    filtro: dict = field(default_factory=dict)
    #: Keywords que la aura QUITA ("los Aliados oponentes pierden Imbloqueable").
    #: DAR 7.4: entre ganar y perder la misma keyword prevalece perderla.
    quita_keywords: list = field(default_factory=list)
    #: Fuerza por cada elemento contado con los contadores de la oleada 1.
    #: Lista de ``(contador, contar, valor)``; el contador recibe
    #: ``(game, aura, contar, inst)`` (los de ``CONTADORES`` conservan su
    #: firma historica y van en ``fuerza_por``).
    fuerza_por2: list = field(default_factory=list)
    #: F4 oleada 3 (D.DANO 1B-1): modificador continuo del dano de COMBATE que
    #: hacen los Aliados alcanzados por el aura. ``"doble"`` (#183 Heracles,
    #: Heroes que controlas) o ``"anula"``; ``""`` = no toca el dano.
    dano_combate: str = ""
    #: Solo alcanza al atacante que resulto BLOQUEADO (#077 Moloch: «los Aliados
    #: bloqueados no hacen dano»). El estado se pasa al consultar, no se lee del
    #: aura: «bloqueado» es el atacante con bloqueador vivo en C4 (05:65-67).
    dano_combate_solo_bloqueados: bool = False
    #: F4 oleada 3 (D.DANO 1B-2): destino del dano de combate de los alcanzados.
    #: ``"destierro"`` (#203, #247, #248 condicionado, #267) o ``""`` = Cementerio.
    destino_dano: str = ""
    #: F5 (#1068 Mina Murray): aumento del dano DIRECTO (Botar) de las cartas
    #: alcanzadas por el aura. Lo lee ``Game.bonus_dano_fuente`` al resolver el
    #: Botar de un efecto cuya fuente sea una de esas cartas; a diferencia de
    #: ``bonus_dano_sello`` es continuo mientras el aura este activa.
    bonus_dano_directo: int = 0
    #: F5 (#1085 Manicomio): al JUGAR un Aliado alcanzado por esta aura se
    #: lanza 1dN y, con la paridad indicada (``"impar"``/``"par"``), esa
    #: entrada no dispara el ETB propio. Es una prerrogativa del juego, no una
    #: habilidad de la carta que entra: ``Game._resolver_entrada_jugada`` la
    #: consulta antes de ``_registrar_y_disparar_etb``.
    dado_sin_etb: tuple = ()
    #: F5 lote 117 (#1007 Lady Mina Harker): «tu oponente juega con su mano
    #: descubierta». No altera ninguna regla: lo consulta
    #: ``Game.mano_publica_de`` para clientes y bots.
    mano_publica: bool = False
    #: F4 (#1199 Baron Vordenburg): «el ataque de tus Aliados no puede ser
    #: cancelado». Continua que protege a los alcanzados frente a
    #: ``efectos.cancelar_ataque``; mismo criterio que el estado temporal
    #: ``no_cancelar_ataque`` de una copia (#274), pero sin caducar por turno.
    no_cancelar_ataque: bool = False
    #: F4 D.DANO (#152 Azi del Abismo): reduccion del dano recibido por el
    #: CASTILLO del jugador del aura. Cada entrada es ``(contador, params,
    #: valor)``; con ``contar`` cuenta los Oros Azi controlados y resta
    #: ``valor`` por cada uno. Se consulta en ``Game.dano_recibido``.
    reduccion_dano_castillo: list = field(default_factory=list)
    reduccion_dano_castillo2: list = field(default_factory=list)
    reduccion_dano_directo: int = 0
    reduccion_dano_directo_alcance: str = 'ambos'
    #: F4 D.COSTE (#183 Heracles): recargos B2 que impone esta carta mientras
    #: esta en juego. Cada entrada es ``{"n": int, "filtro": dict | None}``:
    #: el rival paga ``n`` Oros adicionales al hacer objetivo a una carta del
    #: jugador del aura que pase ``filtro``. Se consulta en
    #: ``Game.recargo_por_afectar``/``recargo_afectar_max``.
    recargos_afectar: list = field(default_factory=list)
    #: F4 D.COSTE (#286 Angelus): recargos B2 por ACCION (verbo) sobre cartas.
    #: Cada entrada es ``{"n", "verbos", "tipos", "minimo"}``: el rival paga
    #: ``n`` Oros adicionales cuando una accion suya (``verbos``) alcanza una
    #: carta de los ``tipos`` indicados controlada por el jugador del aura,
    #: siempre que ese jugador controle al menos ``minimo`` cartas de esos
    #: tipos. Se consulta en ``Game.recargo_por_accion``/``recargo_accion_max``.
    recargos_accion: list = field(default_factory=list)
    #: F4 D.COMBATE (#086 Elias): «no recibe dano de los Aliados bloqueados por
    #: este Aliado». El unico dano observable de un atacante bloqueado en este
    #: motor es su aportacion al Castillo (EIM-001: el DAR no cuantifica dano a
    #: Aliados); el aura ANULA esa aportacion, pero solo la de los Aliados que
    #: ESTE bloqueador bloquea. No es un ``dano_combate`` global: no toca a los
    #: demas atacantes ni la comparacion de Fuerzas (CP-079).
    anula_dano_de_bloqueados: bool = False
    #: F4 D.COMBATE (#086 Elias): «puede bloquear hasta dos Aliados». Numero
    #: MAXIMO de atacantes que este Aliado puede bloquear a la vez (1 = regla
    #: general del DAR C2). Se consulta en
    #: ``Game.limite_bloqueos_por_aliado``.
    bloquea_hasta: int = 1
    #: F4 D.FUERZA (#063 Trompeta del Apocalipsis): «el portador pierde su
    #: Fuerza» se modela como un valor FIJADO mientras el aura este activa.
    #: ``None`` = el aura no fija la Fuerza. Se aplica DESPUES de base,
    #: modificadores y auras, y varias fijaciones se combinan por el MINIMO
    #: (la perdida prevalece; misma regla del negativo que D.KWTEMP). Asi el
    #: efecto desaparece solo cuando el Arma deja de estar en juego o cambia
    #: de portador, sin escribir nada en la copia.
    fuerza_fijada: int | None = None
    #: F4 D.COSTE: recargos de Oro por activar habilidades de las cartas
    #: alcanzadas por esta aura («utilizar sus habilidades cuesta un Oro
    #: adicional»). Cada entrada es un entero >= 1; los suma
    #: ``Game.coste_tasa_habilidad``.
    tasas_habilidad: list = field(default_factory=list)
    #: «Tú tienes la prioridad en Guerra de Talismanes»: concede al controlador
    #: de la fuente la prioridad inicial de la Guerra.
    prioridad_guerra: bool = False
    #: «No pueden ser bloqueados por Aliados de mayor Fuerza».
    no_bloqueable_por_mayor_fuerza: bool = False
    #: «Tú controlas el Bloqueo oponente»: el controlador del aura decide
    #: los bloqueos del defensor cuando ataca.
    controla_bloqueo_oponente: bool = False
    #: F4 (#170 Daga del Bandido): recargo de Oro mientras corre una FASE
    #: concreta del turno de su controlador. Cada entrada es
    #: ``{"n", "fases": tuple[str], "ambitos": tuple[str]}``; los ambitos son
    #: ``jugar`` (coste de jugar cartas) y ``habilidades`` (activar). Lo
    #: consulta ``Game.recargo_por_fase`` y se cobra como B2.
    recargos_fase: list = field(default_factory=list)
    #: F4 edicion 168 (#2002/#2168 Bernardo, #2080/#2179 Plaza de Armas):
    #: recargos B2 por TIPO de carta al jugar. Cada entrada es
    #: ``{"n", "tipos", "fases", "alcance"}``; ``fases`` vacio = cualquier
    #: fase y ``alcance`` (``ambos``/``propio``/``rival``) es relativo al
    #: dueno del aura. Lo consulta ``continuas.recargos_jugar``.
    recargos_jugar: list = field(default_factory=list)


# ---------------------------------------------------------------------------
# Condiciones
# ---------------------------------------------------------------------------
# Cada condición decide si un aura esta activa. Se evaluan contra el estado
# actual, sin memoizar: si algo cambia, la siguiente consulta ya ve el cambio.

ZONAS_MESA = ZONAS_EN_JUEGO + ZONAS_ORO_EN_JUEGO


def cartas_en_juego_de(game: "Game", jugador: int) -> list["CardInst"]:
    """Cartas de ``jugador`` que estan EN JUEGO (lineas, Reserva y Oro Pagado).

    Se recorre por ZONA y no por "todas las zonas del jugador", porque una carta
    en la mano o en el Cementerio no esta en juego aunque sea suya. El glosario
    es explicito en que la mansion en una zona dentro del juego es lo que da
    control (08_glosario.md:124-128).
    """
    p = game.state.jugadores[jugador]
    salida: list[CardInst] = []
    for z in ZONAS_MESA:
        salida.extend(p.zona(z))
    return salida


def esta_en_juego(inst: "CardInst") -> bool:
    """¿Esta carta ``inst`` EN JUEGO (en una de las cinco zonas de la mesa)?

    Es la forma canonica de preguntar por la mansion en el juego, y la que usan
    las inmunidades: "Si un efecto no especifica que Zonas de juego afecta, debe
    entenderse que su alcance aplica solo a cartas en juego"
    (`08_glosario.md:14-15`). Mar de Azufre #174 solo es inmune MIENTRAS esta en
    la mesa: en el Castillo, el Cementerio o el Destierro se le busca y se le
    manda donde se quiera sin problema.

    Y la reason de fondo: las habilidades CONTINUAS solo funcionan mientras la
    carta esta en juego en la mesa, "salvo que la carta indique expresamente lo
    contrario" (DAR 7.2 y 7.3). Por eso "No puede salir del juego" no protege a
    una carta que esta en el Cementerio: ahi no hay ninguna continua activa, y
    ademas mover del Cementerio al Castillo no es siquiera salir del juego
    (el Cementerio ya es zona fuera de juego, DAR 2.7).

    Las cinco zonas son las tres lineas (`ZONAS_EN_JUEGO`) mas las dos de Oro
    (`ZONAS_ORO_EN_JUEGO`). Los Oros no van a las lineas y un Totem tampoco va a
    la Reserva, pero "en juego" para el proposito de una inmunidad son las cinco
    y por eso se concatenan en `ZONAS_MESA`.

    No lleva `game`: solo depende de la zona de la carta, y meterlo obligaria a
    que todo el mundo tenga un `Game` a mano. Los que si lo tienen pasan
    `esta_en_juego(inst)` y se acepta igual.
    """
    return inst.zona in ZONAS_MESA




def buscar_por_uid(game: "Game", uid: int) -> "CardInst | None":
    """Localiza una carta por uid en las zonas de AMBOS jugadores.

    Existe porque ``GameState`` no tiene indice global de cartas: cada
    ``PlayerState`` tiene sus zonas y su ``find``, y el uid es global. Un indice
    global cachearia referencias a cartas que ya cambiaron de zona, que es una
    forma garantizada de devolver una carta que ya no esta donde se busca.
    """
    for j in (0, 1):
        c = game.state.jugadores[j].find(uid)
        if c is not None:
            return c
    return None


def _aliados_en_juego(game: "Game", jugador: int) -> list["CardInst"]:
    """Aliados que ``jugador`` CONTROLA y estan en juego.

    Control y no propiedad (D7.3, D9.3): una carta en una zona dentro del juego
    la controla su dueño de zona, asi que un Aliado propio en la Linea de
    Defensa del rival lo controla el rival, no su dueño original.
    """
    from .cards import CardType

    return [c for c in cartas_en_juego_de(game, jugador)
            if game.state.tipo_efectivo(c) is CardType.ALIADO]


def cond_raza_minima(game: "Game", jugador: int, n: int) -> bool:
    """D7.1: "tres o mas Aliados de la misma Raza".

    La lectura es "Aliados que COMPARTEN una misma raza entre si", no "Aliados de
    una raza concreta". Asi que se agrupa por raza y se mira el grupo mas grande.
    2 Humanos + 2 Azi NO cumple: ningun grupo llega a 3.

    Se cuentan las razas ADQUIRIDAS tambien, no solo las impresas: un Aliado
    Bandido cuenta como Bandido aunque su icono no lo diga. Si solo se mirara la
    raza impresa, un mazo de Bandidos con Sellos no activaria la continua, que es
    justo el caso que el texto quiere cubrir.
    """
    from . import filtros as F

    context = F.Contexto(nombre_referencia="")
    conteo: dict[str, int] = {}
    for inst in _aliados_en_juego(game, jugador):
        d = game.state.definicion_efectiva(inst)
        # Una carta puede tener varias razas adquiridas ("Se considera Azi y
        # Bandido"), asi que cuenta en todos los grupos que tenga. Y la lista de
        # razas sale de filtros.razas_de, que es la MISMA que usa el filtro
        # "una carta Azi": si divergieran, Dagon seria Azi para su ETB y no lo
        # seria para su propia Fuerza, que es un fallo que no se veria nunca.
        for slug in F.razas_de(d):
            conteo[slug] = conteo.get(slug, 0) + 1
    return any(v >= n for v in conteo.values())


def cond_en_zona(game: "Game", uid: int, zonas: tuple) -> bool:
    """La carta que otorga el aura esta en una de estas zonas.

    Es la condicion de Libro de Enoc: su comportamiento depende ENTERO de si esta
    en la Reserva o en el Oro Pagado, que es el caso raro de una carta cuya
    habilidad continua cambia de texto segun la zona.

    Se comparan objetos ``Zone``, no sus nombres. Una version anterior comparaba
    ``inst.zona.name`` (una cadena) contra la tupla, que contiene ``Zone``, asi
    que la comparacion era siempre False y la continua nunca se activaba. El
    sintoma era desconcertante: la carta estaba en la zona correcta, el log
    declaraba la carta como completa, y el efecto no pasaba nunca.
    """
    inst = buscar_por_uid(game, uid)
    return inst is not None and inst.zona in zonas


def cond_portador_cumple(game: "Game", uid: int, filtro_nombre: str) -> bool:
    """¿El Aliado que porta la fuente pasa el filtro declarado? (PURA).

    #170 Daga del Bandido: «El portador gana 2 de Fuerza y SI ES UN BANDIDO, a
    tu oponente le cuesta un Oro adicional...». La condicion mira al PORTADOR
    de la Arma fuente, no a la fuente: el filtro ``nombre_bandido`` lee el
    arquetipo impreso de la copia. Sin portador unico devuelve ``False``.
    """
    from . import filtros as F

    if not filtro_nombre:
        return True
    fuente = buscar_por_uid(game, uid)
    if fuente is None:
        return False
    try:
        predicado = F.filtro_por_nombre(str(filtro_nombre))
    except (KeyError, ValueError):
        return False
    portadores = [
        c for j in game.state.jugadores
        for c in cartas_en_juego_de(game, j.indice)
        if fuente.uid in c.armas
    ]
    if len(portadores) != 1:
        return False
    portador = portadores[0]
    return bool(predicado(
        game.def_filtrable(portador),
        F.Contexto(game=game, instancia=portador),
    ))


#: Registro de condiciones. Se anade aqui, no dentro de la evaluacion, para que
#: anadir una condicion nueva no obligue a tocar el codigo que la invoca.
CONDICIONES: dict[str, Callable[..., bool]] = {
    "raza_minima": lambda g, j, n: cond_raza_minima(g, j, n),
    "en_zona": lambda g, j, uid, zonas: cond_en_zona(g, uid, zonas),
    # F4 (#170 Daga del Bandido): "si el portador es un Bandido".
    "portador_cumple": lambda g, j, uid, filtro: cond_portador_cumple(
        g, uid, filtro),
}


# ---------------------------------------------------------------------------
# Conteo para "fuerza por cada X" (D10.2, D10.4)
# ---------------------------------------------------------------------------

def contar_oro_raza(game: "Game", jugador: int, raza: str, zonas: tuple) -> int:
    """Cuantos Oros de esa Raza controla ``jugador`` en zonas dentro del juego.

    D10.2 es importante: un Oro cuenta si **el Oro** es de esa raza, por nombre,
    por texto continuo ("Se considera Azi") o por conversion. Los Oros NO
    heredan la raza de los Aliados que controla el mismo jugador. La lectura
    alternativa ("todo Oro mio es Azi porque Dagon es Azi") se descartó
    explicitamente en el dictamen, y es la tentadora porque produce un efecto
    que se realimenta a si mismo: con ella, Dagon contaria sus propios Oros y el
    numero creeria solo.

    D10.4: solo cuentan los Oros en zonas dentro del juego. Un Oro en el
    Cementerio no esta controlado y no cuenta.
    """
    from . import filtros as F
    from .cards import CardType

    filtro = F.de_raza(raza)
    ctx = F.Contexto(nombre_referencia="")
    total = 0
    p = game.state.jugadores[jugador]
    for z in zonas:
        for c in p.zona(z):
            d = game.state.definicion_efectiva(c)
            if d.tipo is CardType.ORO and filtro(d, ctx):
                total += 1
    return total



def contar_oro_azi(game: "Game", jugador: int, raiz: str, zonas: tuple) -> int:
    """Cuantos NOMBRES DISTINTOS de ``raiz`` controla ``jugador`` en Oros.

    Dos cosas aqui, y las dos son el dictamen 03:

    **Filtra por ARQUETIPO, no por raza.** D21.1 увокати que "Se considera Azi
    en todas las Zonas" no existe en ninguna carta. Dagon no es Azi: es Dragon,
    y busca "una carta **de nombre** Azi". Contar por raza daria cero siempre.

    **Cuenta nombres UNICOS, no cartas** (D19.1). Tres copias de #175 Escamas de
    Azi son el mismo nombre, y aportan +2 una sola vez. Es la parte que mas
    veces se implementaria mal: con conteo de instancias, tres copias darian +6.

    Se usa un conjunto de nombres normalizados, asi que "Azi" y "Azi" (con y sin
    tilde) son el mismo, pero "Escamas de Azi" y "Azi" son dos.
    """
    from . import arquetipos as AQ
    from . import filtros as F
    from .cards import CardType

    clave = AQ.normalizar(raiz)
    grupo = AQ.ARQUETIPOS.get(clave, frozenset())
    p = game.state.jugadores[jugador]
    nombres: set[str] = set()
    for z in zonas:
        for c in p.zona(z):
            d = game.state.definicion_efectiva(c)
            if d.tipo is not CardType.ORO:
                continue
            nombre = game.state.nombre_de(c)
            de_catalogo = d.numero.lstrip('0') in {str(n) for n in grupo}
            de_instancia = AQ.normalizar(nombre) == clave
            if de_catalogo or de_instancia:
                nombres.add(nombre)
    return len(nombres)


CONTADORES: dict[str, Callable[..., int]] = {
    "oro_azi": contar_oro_azi,
}


# ---------------------------------------------------------------------------
# Evaluacion
# ---------------------------------------------------------------------------

@dataclass
class _Declaracion:
    """Lo que dice el JSON de una carta. No es el Aura: es la regla."""

    clave: str
    texto: str
    condiciones: list = field(default_factory=list)
    efectos: list = field(default_factory=list)
    ambito: str = "aliados_propios"
    #: Solo para restricciones: a quien alcanzan y que les queda prohibido.
    #: Vacio en las auras, que no prohiben nada.
    objetivo: str = ""
    #: "activar" o "disparar". Ver ``Restriccion.prohibe`` para por que son
    #: cosas distintas y por que el campo existe: confundirlas hacia que
    #: El Bandido Egipcio silenciara los ETB de los 14 Oros del pool en vez de
    #: impedirles activar su "una vez en turno".
    prohibe: str = ""
    #: Nombre viejo del campo, por si algun JSON lo usa todavia.
    negacion: str = ""
    #: Costes impuestos a una acción mientras esta declaración pasiva está
    #: activa. Buscar consume solo la forma declarativa documentada por su
    #: resolver; el verbo no interpreta texto impreso.
    costes_adicionales: list = field(default_factory=list)
    #: Oleada 1 (D.AURA2 / D.REST2). ``excluye_fuente`` y ``filtro`` acotan el
    #: ambito de una aura o de una restriccion de cartas; ``alcance`` dice a
    #: quien alcanza una restriccion respecto del CONTROLADOR de la fuente
    #: ("controlador", "oponente" o "ambos"); ``n`` es el numero de las
    #: restricciones con cantidad (``limite_atacantes``).
    excluye_fuente: bool = False
    excluye_portador: bool = False
    duplicar_fuerza: bool = False
    filtro: dict = field(default_factory=dict)
    alcance: str = "ambos"
    n: int | None = None
    #: Limite maximo de veces/entradas por turno en restricciones continuas.
    max_por_turno: int | None = None
    #: Contador dinamico de las restricciones con cantidad: se evalua sobre el
    #: jugador alcanzado (``limite_atacantes`` con ``contar: "oro"``).
    contar: str = ""
    #: ECL-026 P1: tipo que la propia carta debe tener para que esta
    #: declaracion funcione (``"aliado"``, ``"totem"``, ``"arma"``, ``"oro"``,
    #: ``"talisman"``); vacio = no exige tipo.
    requiere_tipo: str = ""
    #: F4 D.CONTCEM: zona de la FUENTE en la que esta declaración está activa.
    #: Vacío = en juego (comportamiento histórico); ``"cementerio"`` = solo
    #: mientras la copia fuente esté en el Cementerio de su dueño.
    zona: str = ""
    #: F4 D.CONTCEM (#117): ``""`` = cualquier fuente; ``"talisman_oponente"``
    #: = solo efectos de Talismanes del rival.
    fuentes_bloqueadas: str = ""
    #: F4 D.CONTCEM (#140): zona de las cartas ALCANZADAS cuando la restricción
    #: protege cartas fuera del juego («los Sello en tu Cementerio»). Vacío =
    #: alcance normal por selector (solo cartas en juego); ``todas`` alcanza
    #: cualquier zona.
    objetivo_zona: str = ""
    #: F5 (#1044): `propio`/`rival` limita por dueño de la carta alcanzada.
    propietario: str = ""
    #: F4 D.HIST (#230): solo en ``ser_anulado`` sobre ``jugadas_propias``.
    #: ``{"tipo_carta", "coste_min", "turno": "propio"}``: la inmunidad cubre
    #: SOLO la primera jugada del jugador que cumple esos criterios este turno
    #: («la primera Arma o Tótem de coste 2 o más que juegues en tu turno»).
    primera_jugada: dict = field(default_factory=dict)

    #: Zonas ALCANZADAS por una continua (``zonas`` en la seccion
    #: ``continuas``). Vacio = solo cartas en juego (comportamiento historico).
    #: ``"todas"`` = cualquier zona. No confundir con ``zonas``, que en las
    #: restricciones son las zonas de ORIGEN (#045).
    zonas_alcance: tuple = ()
    #: F4 D.REST (#299): eventos a los que se acota `disparar`
    #: (`etb|entrada`). Vacio = todos.
    solo_evento: str = ""
    en_cualquier_zona: bool = False
    tipo_carta: str = ""
    escape: Any = None
    #: F4 #045: zonas de ORIGEN a las que se acota la restriccion y peaje
    #: "a menos que" que la levanta ({"accion", "desde", "n"}).
    zonas: tuple = ()
    #: F4 (#221 Was): acota `ser_cancelado` a UNA habilidad concreta de la
    #: fuente (su `clave`). Vacio = todas sus habilidades.
    habilidad: str = ""
    #: F5 (#1229 Tamales): la restriccion `activar` solo prohibe si el jugador
    #: que activa controla OTRA copia (mismo nombre) de la carta. False =
    #: prohibicion incondicional.
    otra_copia: bool = False

    def _tiene_efecto(self, tipo: str) -> bool:
        # Memoizado en la instancia: ``efectos`` no cambia tras cargarse y la
        # consulta de silencio la pregunta en cada llamada.
        cache = self.__dict__.setdefault("_efectos_por_tipo", {})
        if tipo not in cache:
            cache[tipo] = any(isinstance(e, dict) and e.get("tipo") == tipo
                              for e in self.efectos)
        return cache[tipo]

    @property
    def silencia(self) -> bool:
        """F3 etapa 2: la declaracion hace que otras cartas pierdan su habilidad."""
        return self._tiene_efecto("silencia")

    @property
    def protege_habilidad(self) -> bool:
        """«No puede perder su habilidad» (#046 en la Reserva)."""
        return self._tiene_efecto("no_pierde_habilidad")

    def normalizar(self) -> None:
        """Traduce a ``Zone`` los nombres de zona que vienen del JSON.

        Se hace UNA VEZ, al cargar, y no en cada evaluacion. Si se hiciera al
        evaluar, habria dos caminos posibles para resolver un nombre de zona y
        bastaba con que uno de los dos se olvidara de traducirlo para que una
        carta funcionara en un efecto y no en otro. Con este error concreto ya
        paso: la condicion ``en_zona`` normalizaba sus zonas, pero el contador
        ``oro_raza`` no, y Dagon reventaba con ``KeyError: 'Oro pagado'`` al
        consultar su Fuerza.
        """
        for cond in self.condiciones:
            if "zonas" in cond:
                cond["zonas"] = tuple(_zona_por_nombre(z) for z in cond["zonas"])
        if self.zonas_alcance:
            self.zonas_alcance = tuple(
                "todas" if str(z).strip().casefold() in ("todas", "cualquiera", "*")
                else _zona_por_nombre(z) for z in self.zonas_alcance)
        for ef in self.efectos:
            contar = ef.get("contar")
            if isinstance(contar, dict) and "zonas" in contar:
                contar["zonas"] = tuple(_zona_por_nombre(z) for z in contar["zonas"])


#: ECL-026 P1: valores de ``requiere_tipo`` y el tipo de carta que exigen.
TIPOS_REQUERIDOS = {
    "aliado": "Aliado", "totem": "Tótem", "arma": "Arma", "oro": "Oro",
    "talisman": "Talismán",
}


def validar_requiere_tipo(valor, etiqueta: str = "") -> str:
    """``requiere_tipo`` normalizado; ``""`` si no hay. Un valor desconocido es
    un error de datos (no se ignora en silencio)."""
    if valor in (None, ""):
        return ""
    if valor not in TIPOS_REQUERIDOS:
        raise ValueError(
            f"{etiqueta}requiere_tipo no valido: {valor!r} "
            f"(admite {', '.join(TIPOS_REQUERIDOS)})")
    return valor


def tipo_requerido_cumplido(game: "Game", inst: "CardInst", requiere) -> bool:
    """¿``inst`` es AHORA del tipo que exige una habilidad suya? (ECL-026 P1;
    PURA). Sin exigencia, siempre. La conversion solo existe en juego: fuera
    del juego la carta es su tipo impreso (``tipo_efectivo``)."""
    if not requiere:
        return True
    validar_requiere_tipo(requiere)
    return game.state.tipo_efectivo(inst).value == TIPOS_REQUERIDOS[requiere]


def auras_de(game: "Game", jugador: int, *, registrar: bool = True) -> list[Aura]:
    """Auras activas de ``jugador`` (ver ``_auras_de_calc``).

    Dentro de una consulta pura de nivel superior (``_memo_consulta``, ver
    ``_estado_silencio``) se memoriza por jugador. Si calcularlas habria
    registrado algun evento (condicion desconocida), no se memoriza, para que
    el log sea identico al de la version sin memo. Los llamadores solo leen.
    """
    memo = game.__dict__.get("_memo_consulta")
    if memo is None or getattr(game, "_silencio_hipotetico", None) is not None:
        return _auras_de_calc(game, jugador, registrar=registrar)
    clave = ("auras", jugador)
    r = memo.get(clave)
    if r is not None:
        return list(r)
    n = len(game.state.log.events)
    r = _auras_de_calc(game, jugador, registrar=registrar)
    if len(game.state.log.events) == n:
        memo[clave] = r
    return list(r)


def _auras_de_calc(game: "Game", jugador: int, *, registrar: bool = True) -> list[Aura]:
    """Todas las auras activas que otorga ``jugador`` ahora mismo.

    Se recalcula entero en cada llamada. Con 200 cartas y una partida de 2, esto
    es barato; y "barato y siempre correcto" gana a "rapido y hay que acordarse
    de invalidarlo" en un motor donde un error de estado aparece cinco turnos
    despues y no se puede depurar.
    """
    declaraciones = getattr(game, "continuas_declaradas", None) or {}
    salida: list[Aura] = []
    estado_silencio = _estado_silencio(game)
    cementerios_sin_habilidad = _permanecen_cementerios_silenciados(game)
    fuentes = list(cartas_en_juego_de(game, jugador))
    fuentes += list(game.state.jugadores[jugador].zona(Zone.CEMENTERIO))
    fuentes += list(game.state.jugadores[jugador].zona(Zone.DESTIERRO))
    for inst in fuentes:
        en_cementerio = inst.zona is Zone.CEMENTERIO
        en_destierro = inst.zona is Zone.DESTIERRO
        decls = declaraciones.get(inst.def_id, ())
        if inst.efectos_temporales:
            extra = declaraciones_concedidas(inst, "continuas")
            if extra:
                decls = list(decls) + extra
        # Una carta que ha perdido su habilidad no presenta ninguna continua
        # (F3 etapa 1; DAR 7.1). Un solo calculo del silencio por llamada.
        if decls and (inst.uid in estado_silencio.uids
                      or en_cementerio and cementerios_sin_habilidad
                      and not _ajo_protege_del_silencio_global(game, inst, estado_silencio)):
            continue
        for decl in decls:
            zona_decl = str(getattr(decl, "zona", "") or "").casefold()
            if zona_decl == "cementerio":
                if not en_cementerio:
                    continue
            elif zona_decl == "destierro":
                if not en_destierro:
                    continue
            elif zona_decl in ("reserva_oro", "reserva"):
                if inst.zona.value != "Reserva de Oro":
                    continue
            elif en_cementerio or (en_destierro and not game.habilidad_activa_en_destierro(inst)):
                continue          # las continuas ordinarias no rigen fuera de juego
            if getattr(decl, "requiere_tipo", "") and not tipo_requerido_cumplido(
                    game, inst, decl.requiere_tipo):
                continue          # ECL-026 P1: la carta ya no es de ese tipo
            if not _cumple(
                game, jugador, inst.uid, decl.condiciones, registrar=registrar,
            ):
                continue
            aura = Aura(
                clave=decl.clave,
                fuente_uid=inst.uid,
                jugador=jugador,
                texto=decl.texto,
                ambito=decl.ambito,
                excluye_fuente=bool(getattr(decl, "excluye_fuente", False)),
                excluye_portador=bool(getattr(decl, "excluye_portador", False)),
                filtro=dict(getattr(decl, "filtro", None) or {}),
                zonas=tuple(getattr(decl, "zonas_alcance", ()) or ()),
            )
            for ef in decl.efectos:
                _aplicar_efecto(aura, ef)
            if (aura.fuerza or aura.fuerza_por or aura.fuerza_por2
                    or aura.fuerza_fijada is not None
                    or aura.tasas_habilidad
                    or aura.prioridad_guerra
                    or aura.duplicar_fuerza
                    or aura.keywords or aura.quita_keywords
                    or aura.inmune_fuera_juego or aura.dano_combate
                    or aura.dano_combate_valor is not None
                    or aura.dano_combate_global is not None
                    or aura.destino_dano or aura.no_cancelar_ataque
                    or aura.reduccion_dano_castillo
            or aura.reduccion_dano_castillo2
                    or aura.reduccion_dano_directo
                    or aura.recargos_afectar or aura.recargos_accion
                    or aura.recargos_fase
                    or aura.recargos_jugar
                    or aura.bonus_dano_directo
                    or aura.dado_sin_etb
                    or aura.mano_publica
                    or aura.anula_dano_de_bloqueados or aura.bloquea_hasta > 1
                    or aura.capacidad_armas is not None
                    or aura.capacidad_armas_ilimitada
                    or aura.peso_armas is not None
                    or aura.permite_jugar
                    or aura.bloquea_imbloqueables or aura.debe_atacar
                    or aura.no_destruido_al_bloquear
                    or aura.prohibe_oros_sin_aliados
                    or aura.permite_oro_cementerio
                    or aura.raza or aura.raza_slug
                    or aura.no_bloqueable_por_mayor_fuerza
                    or aura.controla_bloqueo_oponente):
                salida.append(aura)
    return salida


def _cumple(game: "Game", jugador: int, uid: int, condiciones: list,
            *, registrar: bool = True) -> bool:
    for cond in condiciones:
        tipo = cond.get("tipo")
        fn = CONDICIONES.get(tipo)
        if fn is None:
            # Condiciones declarativas de la oleada 1 (D.COND): registro comun
            # de ``condiciones.py``, compartido con activadas, disparadores y
            # el constructor ``si``. Un tipo que ningun registro conoce NO se
            # asume cierto: se ignora la aura/restriccion y se deja constancia.
            from . import condiciones as COND

            if COND.es_tipo_soportado(cond):
                fuente = buscar_por_uid(game, uid)
                if not COND.evaluar(game, jugador, cond, fuente=fuente):
                    return False
                continue
            # Una condicion desconocida NO se asume cierta: se ignora la aura.
            # Asumirla cierta seria fabricar un efecto que la carta no tiene, que
            # es el peor fallo posible en este motor (no se ve en el log, solo en
            # el balance). Que quede registrado como error de datos.
            if registrar:
                game.state.log.add(
                    "continua_condicion_desconocida", jugador,
                    clave=cond.get("tipo"),
                )
            return False
        args = [game, jugador]
        if tipo == "raza_minima":
            args.append(int(cond.get("n", 3)))
        elif tipo == "en_zona":
            # Las zonas YA vienen normalizadas a Zone (ver _Declaracion
            # .normalizar), asi que aqui no se traduce nada.
            args.extend([uid, tuple(cond.get("zonas", ()))])
        elif tipo == "portador_cumple":
            args.extend([uid, str(cond.get("filtro", ""))])
        if not fn(*args):
            return False
    return True


def _aplicar_efecto(aura: Aura, ef: dict) -> None:
    tipo = ef.get("tipo")
    if tipo == "fuerza":
        aura.fuerza += int(ef.get("valor", 0))
    elif tipo == "fuerza_fijar":
        # F4 D.FUERZA (#063): «el portador pierde su Fuerza» = Fuerza FIJA 0
        # mientras el aura este activa. Un valor negativo no tiene sentido
        # (la lectura nunca baja de 0) y se rechaza como dato invalido.
        valor = ef.get("valor", 0)
        if type(valor) is not int or valor < 0:
            raise ValueError(
                f"fuerza_fijar de {aura.clave!r} exige un entero no negativo")
        aura.fuerza_fijada = (
            valor if aura.fuerza_fijada is None
            else min(aura.fuerza_fijada, valor))
    elif tipo == "tasa_habilidad":
        # «Utilizar sus habilidades cuesta un Oro adicional»: recargo
        # continuo sobre las cartas que alcanza el aura.
        n = ef.get("n", 1)
        if type(n) is not int or n < 1:
            raise ValueError(
                f"tasa_habilidad de {aura.clave!r} exige un entero >= 1")
        aura.tasas_habilidad.append(n)
    elif tipo == "prioridad_guerra":
        aura.prioridad_guerra = True
    elif tipo == "no_bloqueable_por_mayor_fuerza":
        aura.no_bloqueable_por_mayor_fuerza = True
    elif tipo == "controla_bloqueo_oponente":
        aura.controla_bloqueo_oponente = True
    elif tipo == "duplicar_fuerza":
        # FAQ #2188 El Huascar: duplicacion de Fuerza del portador en orden
        # de entrada/anexion.
        aura.duplicar_fuerza = True
    elif tipo == "fuerza_por":
        contar = dict(ef.get("contar") or {})
        nombre = str(contar.get("tipo", ""))
        fn = CONTADORES.get(nombre)
        if fn is not None:
            aura.fuerza_por.append((fn, contar, int(ef.get("valor", 0))))
        elif nombre in CONTADORES2:
            aura.fuerza_por2.append(
                (CONTADORES2[nombre], contar, int(ef.get("valor", 0))))
    elif tipo == "keyword":
        kw = ef.get("keyword")
        if kw and kw not in aura.keywords:
            aura.keywords.append(kw)
    elif tipo == "quita_keyword":
        kw = ef.get("keyword")
        if kw and kw not in aura.quita_keywords:
            aura.quita_keywords.append(kw)
    elif tipo == "capacidad_armas":
        valor = ef.get("n", ef.get("valor"))
        if valor in ("ilimitada", "ilimitado", "infinita", "infinito"):
            aura.capacidad_armas_ilimitada = True
        elif type(valor) is int and valor >= 0:
            aura.capacidad_armas = (
                valor if aura.capacidad_armas is None
                else max(aura.capacidad_armas, valor))
        if ef.get("distintas") is True:
            aura.armas_distintas = True
    elif tipo == "peso_armas":
        # MD-PA A05: «esta Arma no cuenta para el limite» = peso 0. Varias
        # declaraciones se combinan por el minimo (0 prevalece).
        valor = ef.get("n", ef.get("valor"))
        if type(valor) is int and valor >= 0:
            aura.peso_armas = (
                valor if aura.peso_armas is None
                else min(aura.peso_armas, valor))
    elif tipo == "permite_jugar":
        tipo_carta = str(
            ef.get("carta_tipo", ef.get("tipo_carta", ""))
        ).strip().lower()
        ventana = str(ef.get("ventana", "")).strip().lower()
        # LIB #2106: "Puedes jugar tus Aliados al comienzo del Bloqueo".
        # DAR C2b no limita ese permiso al jugador defensor; el motor
        # abre el mismo instante con etiquetas distintas segun el asiento.
        # Solo este productor exacto; otros permisos conservan su semantica.
        if (aura.clave=="cont:husares_aliados_en_bloqueo"
                and tipo_carta=="aliado" and ventana=="bloqueo"):
            for momento in ("bloqueo","bloqueo_defensor"):
                aura.permite_jugar.append({"tipo":tipo_carta,"ventana":momento})
            return
        if (tipo_carta in ("aliado", "arma", "totem", "talisman")
                and ventana in ("guerra", "bloqueo_defensor",
                                "fase_final_propia", "fase_final_oponente",
                                # D.MOMENTOS: �al comienzo de la Vigilia
                                # oponente� abre la ventana `vigilia_inicio`
                                # para el RIVAL del jugador del turno.
                                "vigilia_oponente")):
            aura.permite_jugar.append(
                {"tipo": tipo_carta, "ventana": ventana})
    elif tipo == "prohibe_oros_sin_aliados":
        aura.prohibe_oros_sin_aliados = True
    elif tipo == "permite_oro_cementerio":
        aura.permite_oro_cementerio = True
    elif tipo == "bloquea_imbloqueables":
        # F5 (#1240 Espada Ceremonial, #1067 Elijah): «pueden bloquear
        # Aliados Imbloqueables». Es una excepcion al veto de bloqueo, no una
        # keyword: se consulta con ``puede_bloquear_imbloqueables``.
        aura.bloquea_imbloqueables = True
    elif tipo == "debe_atacar":
        # F5 (#1060 Sanziana): «deben atacar si pueden». Se
        # consulta en ``Game.atacantes_obligados``.
        aura.debe_atacar = True
    elif tipo == "no_destruido_al_bloquear":
        # F4 edicion 168 (#2206 Patria Vieja): «no son Destruidos cuando
        # bloquean». Se consulta en ``Game._plan_dano_combate``.
        aura.no_destruido_al_bloquear = True
    elif tipo == "raza":
        # MD-PA G04: «el portador es de raza X». La raza efectiva se consulta
        # en cada revalidacion; al cesar el aura, el requisito se reexamina.
        aura.raza = str(ef.get("raza", "") or "")
        aura.raza_slug = str(ef.get("raza_slug", "") or "")
    elif tipo == "inmune_fuera_juego":
        aura.inmune_fuera_juego = True
        aura.inmune_solo_atacando = bool(ef.get("solo_atacando", False))
    elif tipo == "recargo_afectar":
        valor = int(ef.get("n", ef.get("valor", 1)))
        filtro = ef.get("filtro")
        if valor:
            zona = str(ef.get("zona", "") or "").strip().casefold()
            aura.recargos_afectar.append({
                "n": valor,
                "filtro": dict(filtro) if isinstance(filtro, dict) else None,
                # F5 (#1123 Zweihander): el recargo alcanza SOLO al portador
                # de la fuente y, si se declara, solo mientras este en `zona`.
                "solo_portador": bool(ef.get("solo_portador", False)),
                "aliados_fuerza_maxima": ef.get("aliados_fuerza_maxima") is True,
                "zona": zona if zona in ("linea_ataque", "linea_defensa",
                                        "linea_apoyo") else "",
                # F5 lote 119 (#1214 Aubrey): «en Guerra de Talismanes»; si se
                # declara, el recargo solo rige en esas fases.
                "fases": tuple(
                    str(f) for f in (ef.get("fases") or ())
                    if str(f) in ("AGRUPACION", "VIGILIA", "BATALLA",
                                  "FASE_FINAL")),
            })
    elif tipo == "recargo_accion":
        # F4 D.COSTE (#286 Angelus): recargo por verbo sobre cartas de ciertos
        # tipos. El TEXTO de la carta decide los verbos y los tipos; el motor
        # no conoce a Angelus. Solo se guardan declaraciones completas.
        # F4 lote C (#087 Abel): ``filtro`` opcional acota las cartas que
        # cuentan y las que reciben el recargo (p. ej. solo Heroes).
        valor = int(ef.get("n", ef.get("valor", 1)))
        verbos = ef.get("verbos")
        tipos = ef.get("tipos")
        minimo = int(ef.get("minimo", 0))
        filtro = ef.get("filtro")
        if (valor > 0 and isinstance(verbos, (list, tuple))
                and verbos and isinstance(tipos, (list, tuple)) and tipos):
            aura.recargos_accion.append({
                "n": valor,
                "verbos": tuple(str(v) for v in verbos),
                "tipos": tuple(str(t) for t in tipos),
                "minimo": max(0, minimo),
                "filtro": dict(filtro) if isinstance(filtro, dict) else None,
            })
    elif tipo == "recargo_fase":
        # F4 (#170): «a tu oponente le cuesta un Oro adicional jugar cartas en
        # tu Vigilia». El TEXTO decide la fase y los ambitos; el motor no
        # conoce a la Daga. Solo se guardan declaraciones completas.
        valor = int(ef.get("n", ef.get("valor", 1)))
        fases = ef.get("fases")
        ambitos = ef.get("ambitos")
        fases_validas = {"AGRUPACION", "VIGILIA", "BATALLA", "FASE_FINAL"}
        if (valor > 0 and isinstance(fases, (list, tuple)) and fases
                and isinstance(ambitos, (list, tuple)) and ambitos
                and all(str(f) in fases_validas for f in fases)
                and all(str(a) in ("jugar", "habilidades") for a in ambitos)):
            aura.recargos_fase.append({
                "n": valor,
                "fases": tuple(str(f) for f in fases),
                "ambitos": tuple(str(a) for a in ambitos),
            })
    elif tipo == "recargo_jugar":
        valor = int(ef.get("n", ef.get("valor", 1)))
        tipos = ef.get("tipos")
        fases = ef.get("fases") or ()
        alcance = str(ef.get("alcance", "ambos")).strip().casefold()
        fases_validas = {"AGRUPACION", "VIGILIA", "BATALLA", "FASE_FINAL"}
        if (valor > 0 and isinstance(tipos, (list, tuple)) and tipos
                and alcance in ("ambos", "propio", "rival")
                and all(str(f) in fases_validas for f in fases)):
            aura.recargos_jugar.append({
                "n": valor,
                "tipos": tuple(str(t).strip().casefold() for t in tipos),
                "fases": tuple(str(f) for f in fases),
                "alcance": alcance,
                "filtro": dict(ef.get("filtro") or {}),
            })
    elif tipo == "reducir_dano_castillo":
        contar = dict(ef.get("contar") or {})
        nombre = str(contar.get("tipo", ""))
        fn = CONTADORES.get(nombre)
        valor = int(ef.get("valor", 0))
        if fn is not None and valor:
            aura.reduccion_dano_castillo.append((fn, contar, valor))
        elif nombre in CONTADORES2 and valor:
            aura.reduccion_dano_castillo2.append((CONTADORES2[nombre], contar, valor))
    elif tipo == "dano_combate":
        # F4 oleada 3 (D.DANO 1B-1): modificador continuo del dano de combate
        # (#077 «los bloqueados no hacen dano», #183 «tus Heroes hacen doble
        # dano»). `anula` prevalece (Regla del Negativo, EIM-001).
        modo = str(ef.get("modo", ""))
        if modo in ("doble", "anula"):
            if modo == "anula" or not aura.dano_combate:
                aura.dano_combate = modo
        elif modo == "fijar":
            # #130 Sem: el dano de combate es un valor fijado.
            valor = ef.get("valor")
            if type(valor) is int and valor >= 0:
                aura.dano_combate_valor = valor
        aura.dano_combate_solo_bloqueados = bool(
            ef.get("solo_bloqueados", False))
        if ef.get("destino") == "destierro":
            # D.DANO 1B-2: el mismo efecto puede llevar modo Y destino.
            aura.destino_dano = "destierro"
    elif tipo == "no_cancelar_ataque":
        # #1199: proteccion continua frente a «cancela el ataque de ...».
        aura.no_cancelar_ataque = True
    elif tipo == "reducir_dano_directo":
        valor = ef.get("valor")
        if type(valor) is int and valor > 0:
            aura.reduccion_dano_directo += valor
            aura.reduccion_dano_directo_alcance = str(ef.get("alcance", "ambos")).casefold()
    elif tipo == "bonus_dano_directo":
        # F5 (#1068 Mina Murray): «el dano directo de tus Totems aumenta en 2».
        # No se aplica como modificador de la carta: lo lee
        # ``Game.bonus_dano_fuente`` al resolver el Botar de una fuente
        # alcanzada por el aura.
        valor = ef.get("valor")
        if type(valor) is int and valor > 0:
            aura.bonus_dano_directo += valor
    elif tipo == "dado_sin_etb":
        # F5 (#1085 Manicomio): «para jugar un Aliado de coste 2 o menos debe
        # lanzarse un dado; si sale impar, no dispara sus habilidades al
        # entrar en juego». Solo se guarda la declaracion; la tirada la hace
        # la ruta de entrada al JUGAR (no al poner en juego).
        caras = ef.get("caras", 6)
        paridad = str(ef.get("paridad", "impar"))
        if type(caras) is int and caras >= 2 and paridad in ("par", "impar"):
            aura.dado_sin_etb = (caras, paridad)
    elif tipo == "mano_publica":
        # F5 lote 117 (#1007): «tu oponente juega con su mano descubierta».
        aura.mano_publica = True
    elif tipo == "dano_combate_global":
        # #130 Sem (dictamen 2026-11-07): «el dano de combate es cinco» es un
        # reemplazo de la INSTANCIA completa, no por atacante. Se aplica a los
        # dos jugadores.
        valor = ef.get("valor")
        if type(valor) is int and valor >= 0:
            aura.dano_combate_global = valor
    elif tipo == "dano_de_bloqueados":
        # F4 D.COMBATE (#086 Elias): el dano de los Aliados que ESTE bloqueador
        # bloquea no le alcanza, asi que no aporta al Castillo (AMB-127). Modo
        # unico admitido: ``anula``. No se mezcla con ``dano_combate``: ese
        # alcanza al atacante por su condicion, no por quien lo bloquea.
        if str(ef.get("modo", "anula")) == "anula":
            aura.anula_dano_de_bloqueados = True
    elif tipo == "bloqueo_multiple":
        # F4 D.COMBATE (#086 Elias): «puede bloquear hasta dos Aliados».
        valor = ef.get("n")
        if type(valor) is int and valor > 1:
            aura.bloquea_hasta = max(aura.bloquea_hasta, valor)
    # Un efecto desconocido se ignora en silencio a proposito: el JSON puede
    # llevar efectos que el motor todavia no implementa, y que el programa se
    # marque como incompleto. Romper aqui impediria jugar la parte que SI sabe.


def fuerza_de_aura(game: "Game", aura: Aura, inst: "CardInst") -> int:
    """Cuanta Fuerza aporta ESTA aura a ESTA carta concreta."""
    total = aura.fuerza
    for fn, contar, valor in aura.fuerza_por:
        raza = str(contar.get("raza", ""))
        zonas = tuple(contar.get("zonas") or ZONAS_ORO_EN_JUEGO)
        total += valor * fn(game, aura.jugador, raza, zonas)
    for fn, contar, valor in aura.fuerza_por2:
        total += valor * fn(game, aura, contar, inst)
    return total



def recargos_afectar(game: "Game", jugador: int) -> list[dict]:
    """Recargos B2 continuos que las cartas de ``jugador`` imponen (PURA).

    #183 Heracles: "Los Talismanes y habilidades oponentes que hagan objetivo a
    un Heroe que controles cuestan un Oro adicional". Devuelve una entrada por
    recargo vigente: ``{"n", "filtro"}``. El filtro alcanza a la CARTA
    objetivo, no al jugador.
    """
    from .cards import CardType

    salida: list[dict] = []
    for aura in auras_de(game, jugador, registrar=False):
        portador_uid = None
        if any(rec.get("solo_portador") for rec in aura.recargos_afectar):
            for c in cartas_en_juego_de(game, aura.jugador):
                if aura.fuente_uid is not None and aura.fuente_uid in c.armas:
                    portador_uid = c.uid
                    break
        mas_fuertes = None
        for rec in aura.recargos_afectar:
            uid = portador_uid if rec.get("solo_portador") else None
            if rec.get("aliados_fuerza_maxima"):
                if mas_fuertes is None:
                    fuerzas = [(c.uid,game.fuerza_efectiva(c))
                               for c in cartas_en_juego_de(game, aura.jugador)
                               if game.state.tipo_efectivo(c) is CardType.ALIADO]
                    cima = max((f for _,f in fuerzas),default=None)
                    # Si hay empate, todas las cartas de fuerza máxima
                    # satisfacen el predicado, no se cobran por separado.
                    mas_fuertes = tuple(u for u,f in fuerzas if f==cima)
                if not mas_fuertes:
                    continue
                uid = mas_fuertes
            filtro = rec.get("filtro")
            # ONY #3024: "este Aliado", including an actual granted copy of
            # this exact active aura. Do not bind other taxes by name/scope.
            if (aura.clave == "cont:allan_recargo_afectarle"
                    and aura.ambito == "solo_fuente"
                    and aura.texto == "A tu oponente le cuesta un Oro adicional jugar cartas o utilizar habilidades que afecten a este Aliado."
                    and rec == {"n":1,"filtro":{"nombre_exacto":"Allan Quatermain"},
                               "solo_portador":False,"aliados_fuerza_maxima":False,
                               "zona":"","fases":()}
                    and type(aura.fuente_uid) is int):
                uid = aura.fuente_uid
                filtro = None
            salida.append({
                "jugador": aura.jugador, "n": rec["n"],
                "filtro": filtro,
                "objetivo_uid": uid,
                "objetivo_dinamico": bool(rec.get("aliados_fuerza_maxima")),
                "zona": rec.get("zona", ""),
                "fases": rec.get("fases", ()),
            })
    return salida


def recargos_accion(game: "Game", jugador: int) -> list[dict]:
    """Recargos B2 por ACCION continuos que imponen las cartas de ``jugador``.

    #286 Angelus: "Anular o Desterrar tus Armas y Totem cuesta un Oro
    adicional". Cada entrada es ``{"jugador", "n", "verbos", "tipos",
    "minimo", "filtro"}``; el filtro alcanza a la CARTA alcanzada por la
    accion (y, con ``filtro``, tambien acota las cartas que satisfacen la
    condicion, #087 Abel). PURA.
    """
    salida: list[dict] = []
    for aura in auras_de(game, jugador, registrar=False):
        for rec in aura.recargos_accion:
            salida.append({"jugador": aura.jugador, **rec})
    return salida


def recargos_fase(game: "Game", jugador: int) -> list[dict]:
    """Recargos B2 ligados a una FASE del turno de ``jugador`` (PURA).

    #170 Daga del Bandido: «a tu oponente le cuesta un Oro adicional jugar
    cartas ... en tu Vigilia». Cada entrada es ``{"jugador", "n", "fases",
    "ambitos"}``; ``jugador`` es el CONTROLADOR de la fuente (el dueño de la
    Vigilia), no quien paga. La fase y el ambito se comparan en
    ``Game.recargo_por_fase``.
    """
    salida: list[dict] = []
    for aura in auras_de(game, jugador, registrar=False):
        for rec in aura.recargos_fase:
            salida.append({"jugador": aura.jugador,
                           "fuente_uid": aura.fuente_uid, **rec})
    return salida


def recargos_jugar(
    game: "Game", inst: "CardInst", jugador: int, *,
    excluir_fuentes: set[int] | None = None,
) -> int:
    """Recargo B2 por TIPO de carta al jugar ``inst`` como ``jugador`` (PURA).

    F4 edicion 168 (#2002/#2168 Bernardo O'Higgins, #2080/#2179 Plaza de
    Armas, FAQ #2063 Paula Jaraquemada): «los Talisman y Totem cuestan un Oro
    adicional», «jugar Talismanes en Vigilia cuesta un Oro adicional».
    ``excluir_fuentes`` evita duplicar el recargo cuando la misma carta fuente
    ya aplicó su recargo por fase (FAQ Paula Jaraquemada: +1, no +2).
    """
    from .timing import FASE_DE_TP

    st = game.state
    tipo = st.tipo_historial(inst)
    fase = FASE_DE_TP.get(st.tp, "")
    total = 0
    for dueno in (0, 1):
        for aura in auras_de(game, dueno, registrar=False):
            if excluir_fuentes and aura.fuente_uid in excluir_fuentes:
                continue
            for rec in getattr(aura, "recargos_jugar", ()):
                if rec["alcance"] == "propio" and jugador != dueno:
                    continue
                if rec["alcance"] == "rival" and jugador == dueno:
                    continue
                if tipo not in rec["tipos"]:
                    continue
                if rec["fases"] and fase not in rec["fases"]:
                    continue
                if rec.get("filtro") and not cumple_filtro(
                        game, inst, rec["filtro"], permitir_fuerza=True):
                    continue
                total += int(rec["n"])
    return total



def reduccion_dano_castillo(game: "Game", jugador: int) -> int:
    """Cuanto reduce el dano recibido por el Castillo de ``jugador`` (PURA).

    #152 Azi del Abismo: el Oro Azi convertido gana "Reduce el dano recibido
    por tu Castillo en 1 por cada Oro Azi que controles". La continua vive en
    la habilidad concedida por la conversion, asi que caduca con ella; aqui se
    suman todas las auras del jugador que declaren ``reducir_dano_castillo``.
    """
    total = 0
    for aura in auras_de(game, jugador, registrar=False):
        for fn, contar, valor in aura.reduccion_dano_castillo:
            raiz = str(contar.get("raiz", "azi"))
            zonas = tuple(contar.get("zonas") or ZONAS_ORO_EN_JUEGO)
            total += valor * int(fn(game, aura.jugador, raiz, zonas))
        for fn2, contar2, valor2 in getattr(aura, "reduccion_dano_castillo2", ()):
            total += valor2 * int(fn2(game, aura, contar2, None))
    return max(0, total)



def reduccion_dano_directo(game: "Game", jugador: int) -> int:
    """Reduccion continua numerica al dano directo recibido por ``jugador``. PURA."""
    total = 0
    for j in range(len(game.state.jugadores)):
        for aura in auras_de(game, j, registrar=False):
            if aura.reduccion_dano_directo <= 0:
                continue
            alc = aura.reduccion_dano_directo_alcance
            if alc in ("controlador", "propio") and aura.jugador != jugador:
                continue
            if alc in ("rival", "oponente") and aura.jugador == jugador:
                continue
            total += aura.reduccion_dano_directo
    return total

def modos_dano_combate(
    game: "Game", inst: "CardInst", *, bloqueado: bool,
) -> set[str]:
    """Modos continuos que alcanzan el dano de combate de ``inst`` (D.DANO 1B-1).

    Consulta PURA. Devuelve un subconjunto de ``{"doble", "anula"}``. Las auras
    con ``dano_combate_solo_bloqueados`` no alcanzan a un atacante no bloqueado;
    el llamador decide quien prevalece (``anula`` sobre ``doble``, EIM-001).
    """
    modos: set[str] = set()
    for a in auras_que_afectan(game, inst, registrar=False):
        if not a.dano_combate:
            continue
        if a.dano_combate_solo_bloqueados and not bloqueado:
            continue
        modos.add(a.dano_combate)
    return modos


def dano_combate_global(game: "Game"):
    """``(valor, instancia)`` del reemplazo global de dano de combate, o None.

    #130 Sem (dictamen 2026-11-07): afecta a cualquier instancia de dano de
    combate del turno, de los DOS jugadores. PURA.
    """
    for jugador in (0, 1):
        for aura in auras_de(game, jugador, registrar=False):
            if aura.dano_combate_global is None:
                continue
            fuente = game._buscar_instancia(aura.fuente_uid)
            if fuente is not None:
                return aura.dano_combate_global, fuente
    return None


def dano_combate_fijado(game: "Game", inst: "CardInst", *,
                        bloqueado: bool) -> int | None:
    """Valor FIJADO del dano de combate de ``inst``, o ``None`` (#130). PURA."""
    valor = None
    for a in auras_que_afectan(game, inst, registrar=False):
        if a.dano_combate_valor is None:
            continue
        if a.dano_combate_solo_bloqueados and not bloqueado:
            continue
        valor = a.dano_combate_valor
    return valor


def anula_dano_de_bloqueados(game: "Game", inst: "CardInst") -> bool:
    """¿``inst`` no recibe el dano de los Aliados que bloquea? (PURA)

    F4 D.COMBATE (#086 Elias, AMB-127). Solo mira las continuas que alcanzan a
    ``inst`` (``ambito: solo_fuente`` en la carta real) y que declaran el efecto
    ``dano_de_bloqueados``. El llamador decide cuando aplica: en
    ``Game._plan_dano_combate``, por cada atacante que ESTE bloqueador bloquea.
    """
    for a in auras_que_afectan(game, inst, registrar=False):
        if a.anula_dano_de_bloqueados:
            return True
    return False


def limite_bloqueos_por_aliado(game: "Game", inst: "CardInst") -> int:
    """Cuantos atacantes puede bloquear ``inst`` a la vez (PURA).

    Regla general del DAR C2: uno. Una continua con el efecto
    ``bloqueo_multiple`` (#086 Elias: «puede bloquear hasta dos Aliados») lo
    eleva; si varias se declaran, prevalece la mas permisiva. El llamador
    valida el tope al declarar el bloqueo y lo usa para ofrecer acciones.
    """
    tope = 1
    for a in auras_que_afectan(game, inst, registrar=False):
        if a.bloquea_hasta > tope:
            tope = a.bloquea_hasta
    return tope


def no_cancelar_ataque(game: "Game", inst: "CardInst") -> bool:
    """¿Alguna continua impide cancelar el ataque de ``inst``? PURA.

    #1199 Baron Vordenburg: «el ataque de tus Aliados no puede ser cancelado».
    Se consulta desde ``efectos.cancelar_ataque`` junto al estado temporal de
    la copia (#274). Una proteccion continua no depende de que la fuente siga
    siendo la misma copia: si el aura ya no alcanza, deja de proteger sola.
    """
    for a in auras_que_afectan(game, inst, registrar=False):
        if a.no_cancelar_ataque:
            return True
    return False


def destino_dano_combate(game: "Game", inst: "CardInst", *,
                        elecciones_renfield: dict | None = None) -> str:
    """Destino continuo del dano de combate de ``inst`` (D.DANO 1B-2).

    Consulta PURA. ``"destierro"`` si CUALQUIER aura que lo alcanza lo manda
    alli (#203, #247, #248, #267); ``"cementerio"`` en otro caso. No mira
    ``bloqueado``: el destino no depende del bloqueo (el filtro de #248 es
    ``portando_arma`` y lo resuelve ``alcanza_aura``).
    """
    for a in auras_que_afectan(game, inst, registrar=False):
        # Interpretación local #1072: el empate de esta fuente es una
        # elección del controlador en C4, no un reemplazo colectivo.
        if (elecciones_renfield and a.clave == "cont:renfield_menor_fuerza_destierro"
                and a.fuente_uid in elecciones_renfield
                and elecciones_renfield[a.fuente_uid] != (inst.uid, inst.identidad_copia)):
            continue
        if a.destino_dano == "destierro":
            return "destierro"
    return "cementerio"


# ---------------------------------------------------------------------------
# Filtros de ambito (D.AURA2 / D.REST2)
# ---------------------------------------------------------------------------
#: Claves de filtro que dependen de la Fuerza EFECTIVA de la carta (que a su
#: vez suma auras). Solo se admiten en restricciones: una aura cuyo ambito
#: dependiera de la Fuerza que ella misma modifica seria circular (DAR 7.7), asi
#: que alli la clave se trata como desconocida y el filtro no se cumple.
_CLAVES_FUERZA = ("fuerza_max", "fuerza_min", "fuerza_igual")


def cumple_filtro(game: "Game", inst: "CardInst", filtro: dict | None, *,
                  permitir_fuerza: bool = False,
                  fuente_uid: int | None = None) -> bool:
    """¿La carta ``inst`` pasa el ``filtro`` declarativo?

    Claves: ``raza`` (``filtros.de_raza``), ``nombre`` (arquetipo,
    ``filtros.de_nombre``), ``nombre_exacto`` (nombre propio de la carta,
    ``filtros.de_nombre_exacto``: #109 «a Lucifer»), ``tipo`` (nombre de un
    filtro registrado),
    ``coste_min``/``coste_max``/``coste_igual`` (coste impreso), ``mayor_coste``
    (Aliados con el coste impreso máximo entre los controlados; ``"unico"``
    exige un máximo no compartido), ``estado``
    (``bloqueando`` o ``atacando``), ``portando_arma`` (bool), ``furia_ajena``
    (bool; #1184: Furia de una fuente ANTERIOR en el orden de entrada) y, solo
    con ``permitir_fuerza``, ``fuerza_max``/``fuerza_min``/``fuerza_igual``. Una
    clave desconocida hace que el filtro NO se cumpla (falla cerrado).
    """
    if not filtro:
        return True
    from . import filtros as F

    if inst.def_id < 0:
        # Oro de prueba / ficha sin definicion en la DB: ningun filtro de
        # carta real lo alcanza y `definicion_efectiva` lanzaria KeyError.
        return False
    d = game.state.definicion_efectiva(inst)
    ctx = F.Contexto(nombre_referencia="", game=game, instancia=inst)
    for clave, valor in filtro.items():
        if clave == "raza":
            if not F.de_raza(str(valor))(d, ctx):
                return False
        elif clave == "nombre":
            if not F.de_nombre(str(valor))(d, ctx):
                return False
        elif clave == "nombre_exacto":
            if not F.de_nombre_exacto(str(valor))(d, ctx):
                return False
        elif clave == "tipo":
            try:
                f = F.filtro_por_nombre(str(valor))
            except KeyError:
                return False
            if not f(d, ctx):
                return False
        elif clave in ("coste_min", "coste_max", "coste_igual"):
            coste = d.coste_oro
            if type(coste) is not int or type(valor) is not int:
                return False
            if clave == "coste_min" and coste < valor:
                return False
            if clave == "coste_max" and coste > valor:
                return False
            if clave == "coste_igual" and coste != valor:
                return False
        elif clave == "estado":
            if valor == "bloqueando":
                if inst.uid not in getattr(game, "bloqueos", {}):
                    return False
            elif valor == "atacando":
                if inst.zona is not Zone.LINEA_ATAQUE:
                    return False
            else:
                return False
        elif clave == "portando_arma":
            if bool(inst.armas) is not bool(valor):
                return False
        elif clave == "filtro_nombre":
            from . import filtros as _F_cf
            _pred = _F_cf.filtro_por_nombre(str(valor))
            if not game.pasa_filtro_coste(_pred, inst, _F_cf.Contexto(game=game, instancia=inst)):
                return False
        elif clave == "zona":
            _zmap = {
                "linea_defensa": Zone.LINEA_DEFENSA,
                "linea_ataque": Zone.LINEA_ATAQUE,
                "linea_apoyo": Zone.LINEA_APOYO,
                "reserva_oro": Zone.RESERVA_ORO,
                "oro_pagado": Zone.ORO_PAGADO,
            }
            _z_esp = _zmap.get(str(valor).strip().casefold())
            if _z_esp is None or inst.zona is not _z_esp:
                return False
        elif clave == "fuerza_menor_que_portador":
            if not valor or not permitir_fuerza or fuente_uid is None:
                return False
            _f_arma = game._buscar_instancia(fuente_uid)
            _port_ref = game._portador_de_arma(_f_arma) if _f_arma is not None else None
            _port = (game._buscar_instancia(_port_ref) if type(_port_ref) is int else _port_ref)
            if _port is None:
                return False
            if game.fuerza_efectiva(inst) >= game.fuerza_efectiva(_port):
                return False
        elif clave == "furia_ajena":
            # F5 (#1184 Milena): «si ya tenía Furia» se mide sin la propia
            # concesión de esta aura y con las continuas anteriores en el
            # orden de entrada (DAR 7.4: la primera en juego manda). El
            # contexto temporal lo consume `auras_que_afectan` para no
            # reentrar en la misma aura ni en las posteriores.
            from .keywords import KW_FURIA

            if fuente_uid is None:
                return False
            fuente = game._buscar_instancia(fuente_uid)
            orden = getattr(fuente, "orden_entrada", None)
            if orden is None:
                # Los fixtures de prueba no pasan por la entrada de juego y
                # no fijan `orden_entrada`; el UID conserva el orden de
                # creacion y evita que el filtro quede inerte.
                orden = getattr(fuente, "uid", None)
            if orden is None:
                return False
            previo = getattr(game, "_furia_ajena_orden", None)
            game._furia_ajena_orden = orden
            try:
                flags = keywords_con_auras(game, inst, registrar=False)
            finally:
                if previo is None:
                    delattr(game, "_furia_ajena_orden")
                else:
                    game._furia_ajena_orden = previo
            if bool(flags & KW_FURIA) is not bool(valor):
                return False
        elif clave == "mayor_coste":
            # F5 (#1088 Carro Szgany): «tu Aliado de mayor coste». Se compara
            # el coste IMPRESO (misma base que coste_min/max/igual) entre los
            # Aliados EN JUEGO que controla el controlador de la carta. Con
            # empate pasan todos los empatados a ese maximo; `"unico"` exige
            # que el maximo no este compartido (falla cerrada). Cualquier otro
            # valor falla cerrado para que una errata no conceda de mas.
            modo = "todos" if valor is True else str(valor).strip().casefold()
            if modo not in ("todos", "unico"):
                return False
            if not inst.zona.en_juego or inst.controller is None:
                return False
            from .cards import CardType as _CardType

            coste = d.coste_oro
            if type(coste) is not int:
                return False
            controlados = [
                c for z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE,
                            Zone.LINEA_APOYO)
                for c in game.state.jugadores[inst.controller].zona(z)
                if c.controller == inst.controller and c.def_id >= 0
                and game.state.tipo_efectivo(c) is _CardType.ALIADO
            ]
            costes = [game.state.definicion_efectiva(c).coste_oro
                      for c in controlados]
            costes = [c for c in costes if type(c) is int]
            if coste not in costes:
                return False
            maximo = max(costes)
            if coste != maximo:
                return False
            if modo == "unico":
                return costes.count(maximo) == 1
            return True
        elif clave == "fuerza_menor_que_fuente" and permitir_fuerza:
            # F5 lote 127 (#1201 Baobhan-Sith): «Aliados oponentes de Fuerza
            # menor a este Aliado». Se compara la Fuerza EFECTIVA y de forma
            # estricta; la fuente se resuelve por UID para no depender de que
            # el llamador tenga la instancia a mano (restricciones continuas).
            if valor is not True or fuente_uid is None:
                return False
            fuente = game._buscar_instancia(fuente_uid)
            if (fuente is None or not fuente.zona.en_juego
                    or not inst.zona.en_juego):
                return False
            if game.fuerza_efectiva(inst) >= game.fuerza_efectiva(fuente):
                return False
        elif clave in _CLAVES_FUERZA and permitir_fuerza:
            f = game.fuerza_efectiva(inst)
            if type(valor) is not int:
                return False
            if clave == "fuerza_max" and f > valor:
                return False
            if clave == "fuerza_min" and f < valor:
                return False
            if clave == "fuerza_igual" and f != valor:
                return False
        else:
            return False
    return True


# ---------------------------------------------------------------------------
# Ambito de una aura
# ---------------------------------------------------------------------------
AMBITOS_OROS = ("oros_propios", "oros_oponentes", "oros_todos")


def alcanza_aura(game: "Game", a: Aura, inst: "CardInst", *,
                 permitir_fuerza: bool = False) -> bool:
    """¿La aura ``a`` se aplica a la carta ``inst``?

    Ambitos (el texto de la carta decide cual):

    * ``aliados_propios``: Aliados que controla el jugador de la aura.
    * ``aliados_oponentes`` / ``aliados_todos``.
    * ``aliado_menor_fuerza``: Aliados que controla el jugador de la aura y
      cuya Fuerza EFECTIVA es la menor entre sus Aliados en juego (F5 #1072
      Renfield). Con empate, alcanza a todos los empatados. La Fuerza se lee
      sin esta propia aura (que no la modifica) para cortar la reentrada.
    * ``cartas_propias`` / ``cartas_oponentes`` / ``cartas_todas``: cualquier
      carta; el ``filtro`` decide el tipo (p. ej. Totems). Con ``zonas``
      alcanza fuera del juego; sin ``zonas``, solo cartas en juego.
    * ``solo_fuente``: la propia carta (Dagon).
    * ``portador``: el Aliado que porta la fuente (``fuente_uid in armas``).
    * ``oros_propios`` / ``oros_oponentes`` / ``oros_todos``: Oros EN JUEGO.

    ``excluye_fuente`` ("tus demas Aliados") y ``filtro`` se aplican despues.
    Sin ``zonas``, los ambitos de Aliados, Oros y cartas exigen que el objetivo
    este en juego; con ``zonas`` alcanzan las zonas declaradas (``"todas"`` =
    cualquiera). ``aliados_propios`` y ``solo_fuente`` no cambian.
    """
    from .cards import CardType

    # C1-55/C1-06L: la inmunidad a efectos de Armas se aplica al efecto
    # (también a una continua), no impide la anexión por sí sola.
    if a.fuente_uid is not None:
        fuente_aura = game._buscar_instancia(a.fuente_uid)
        if (fuente_aura is not None
                and game.state.tipo_efectivo(fuente_aura) is CardType.ARMA
                and game._inmune_a_arma(inst, fuente_aura)):
            return False
    tipo = game.state.tipo_efectivo(inst)
    amb = a.ambito
    jugador_inst = inst.jugador_de_juego
    if jugador_inst is None:
        jugador_inst = inst.owner
    zonas = getattr(a, "zonas", ())
    if zonas and not ("todas" in zonas or inst.zona in zonas):
        return False
    if amb == "aliados_propios":
        if tipo is not CardType.ALIADO or jugador_inst != a.jugador:
            return False
    elif amb == "aliado_menor_fuerza":
        if tipo is not CardType.ALIADO or jugador_inst != a.jugador:
            return False
        # «Tu Aliado» es siempre EN JUEGO, aunque una declaracion traiga
        # `zonas`: una copia en Mano/Cementerio/Destierro no se compara.
        if inst.zona not in ZONAS_EN_JUEGO:
            return False
        # Guarda de reentrada para los caminos que leen Fuerza sin pasar
        # `excluir_ambito` (filtros/condiciones de otra aura): mientras se
        # calcula el minimo, esta aura no se evalua (no modifica la Fuerza).
        if getattr(game, "_menor_fuerza_en_curso", False):
            return False
        propios = [
            c for c in game.state.jugadores[a.jugador].todas()
            if c.zona in ZONAS_EN_JUEGO
            and game.state.tipo_efectivo(c) is CardType.ALIADO
            and c.jugador_de_juego == a.jugador
        ]
        if not propios:
            return False
        memo = game.__dict__.get("_memo_consulta")
        clave = ("menor_fuerza", a.jugador)
        minimo = memo.get(clave) if memo is not None else None
        game._menor_fuerza_en_curso = True
        try:
            if minimo is None:
                minimo = min(
                    game.fuerza_efectiva(
                        c, excluir_ambito="aliado_menor_fuerza")
                    for c in propios)
                if memo is not None:
                    memo[clave] = minimo
            es_minimo = (
                game.fuerza_efectiva(
                    inst, excluir_ambito="aliado_menor_fuerza")
                == minimo)
        finally:
            del game._menor_fuerza_en_curso
        if not es_minimo:
            return False
    elif amb == "solo_fuente":
        if tipo is not CardType.ALIADO or a.fuente_uid != inst.uid:
            return False
    elif amb in ("aliados_oponentes", "aliados_todos"):
        if tipo is not CardType.ALIADO:
            return False
        if not zonas and inst.zona not in ZONAS_EN_JUEGO:
            return False
        if amb == "aliados_oponentes" and jugador_inst == a.jugador:
            return False
    elif amb in ("cartas_propias", "cartas_oponentes", "cartas_todas"):
        if not zonas and not inst.zona.en_juego:
            return False
        if amb == "cartas_propias" and jugador_inst != a.jugador:
            return False
        _j_eff = jugador_inst if jugador_inst is not None else inst.owner
        if amb == "cartas_oponentes" and _j_eff == a.jugador:
            return False
    elif amb == "portador":
        if (tipo is not CardType.ALIADO
                or (not zonas and inst.zona not in ZONAS_EN_JUEGO)
                or a.fuente_uid not in inst.armas):
            return False
    elif amb == "fuente":
        # F3 etapa 2: la propia carta, de cualquier tipo («no puede perder su
        # habilidad» de un Oro). ``solo_fuente`` sigue exigiendo un Aliado.
        if a.fuente_uid != inst.uid:
            return False
    elif amb == "nombrada":
        if not zonas and not inst.zona.en_juego:
            return False
        fuente_n = (game._buscar_instancia(a.fuente_uid)
                    if a.fuente_uid is not None else None)
        nombre_n = _nombre_elegido(fuente_n) if fuente_n is not None else None
        if not nombre_n or game.state.nombre_de(inst) != nombre_n:
            return False
    elif amb in AMBITOS_OROS:
        if tipo is not CardType.ORO or inst.zona not in ZONAS_ORO_EN_JUEGO:
            return False
        if amb == "oros_propios" and jugador_inst != a.jugador:
            return False
        if amb == "oros_oponentes" and jugador_inst == a.jugador:
            return False
    else:
        return False
    if a.excluye_fuente and a.fuente_uid == inst.uid:
        return False
    if a.excluye_portador and a.fuente_uid in inst.armas:
        return False
    return cumple_filtro(game, inst, a.filtro, permitir_fuerza=permitir_fuerza,
                         fuente_uid=a.fuente_uid)


# ===================================================================
# AURAS GLOBALES TEMPORALES (F4 oleada 3, #107 Tercer Sello)
# ===================================================================
# Una continua normal necesita una CARTA en juego que la presente. «Hasta tu
# proximo turno, los Aliados que estan o entren en juego pierden 3 de Fuerza»
# no encaja en ese molde: el Talisman se resuelve y se va al Cementerio, pero
# el efecto sigue vivo y alcanza TAMBIEN a los Aliados que entran despues. Por
# eso la regla vive en ``GameState.reglas_globales_temporales`` y se consulta
# en cada lectura de Fuerza, igual que un aura: no hay nada que "aplicar" a
# cada carta nueva, asi que no puede olvidarse de aplicarse.
#
# El precio de no registrar nada es que la regla tiene que caducar por si
# misma: lo hace ``expirar_efectos_comienzo_turno`` del jugador que la creo.

def reglas_globales_vigentes(game: "Game") -> list[dict]:
    """Auras GLOBALES temporales activas ahora mismo (PURA).

    Se devuelve una copia de la lista que vive en el estado; los llamadores
    solo leen. La caducidad ya se aplico al comenzar el turno de su creador,
    asi que no hay que comparar turnos aqui (y hacerlo seria una segunda fuente
    de verdad sobre lo mismo).
    """
    reglas = getattr(game.state, "reglas_globales_temporales", None)
    return list(reglas) if reglas else []


def _alcanzada_por_regla_global(game: "Game", inst: "CardInst") -> bool:
    """¿La regla global alcanza a ``inst``?

    «Los Aliados que estan o entren en juego»: solo Aliados EN JUEGO. Una carta
    en la Mano, el Castillo, el Cementerio o el Destierro no esta en juego
    (`02_zonas.md:12`) y conserva su Fuerza impresa para cualquier filtro que la
    mire (coste, busquedas...). Se mira el tipo EFECTIVO: una carta convertida
    en Oro deja de ser Aliado y deja de estar alcanzada (DAR 7.3/D10).
    """
    from .cards import CardType

    if inst.zona not in ZONAS_EN_JUEGO:
        return False
    return game.state.tipo_efectivo(inst) is CardType.ALIADO


def prohibicion_global(
    game: "Game", jugador: int, accion: str, inst: "CardInst | None" = None,
) -> str:
    """Motivo por el que una regla global temporal impide ``accion``, o ``""``.

    #160 Mártires: «Cuando ataque, no se pueden utilizar habilidades ni jugar
    cartas por el resto de la Batalla Mitológica». Es una prohibición GLOBAL
    (sin sujeto: alcanza a los dos jugadores, 08_glosario.md:230-232), de
    duración de FASE y no de turno, así que no cabe en una ``Restriccion``
    colgada de una carta: la fuente puede salir del juego y la regla sigue. Vive
    en ``GameState.reglas_globales_temporales`` con ``duracion: "fin_batalla"``.

    F4 lote K (#135 Despertar de Behemot, AMB-174): «No puedes jugar cartas ni
    utilizar habilidades por el resto del turno» usa la MISMA regla con
    ``duracion: "fin_turno"`` y ``alcance: "controlador"``. La única diferencia
    es el momento en que caduca (paso c, ``expirar_reglas_turno``) y que no
    exige estar en la Batalla.

    Se consulta en dos puntos únicos, ``puede_activar_habilidades`` y
    ``puede_jugar_carta``, que son los que usan todas las rutas (acciones
    legales, validación de la jugada y Paso A de la declaración). Además de la
    caducidad explícita, se exige que el punto de temporización siga siendo el
    que corresponde: una regla de Batalla que sobreviviera a un camino no
    previsto no puede silenciar la Vigilia, y una «por el turno» no puede
    alcanzar el turno siguiente. PURA.
    """
    reglas = getattr(game.state, "reglas_globales_temporales", None)
    if not reglas:
        return ""
    from .timing import TP, es_batalla

    tp = game.state.tp
    en_batalla = isinstance(tp, TP) and es_batalla(tp)
    campo = "prohibe_activar" if accion == "activar" else "prohibe_jugar"
    for r in reglas:
        duracion = r.get("duracion")
        if duracion == "fin_batalla":
            if not en_batalla:
                continue
        elif duracion == "fin_turno":
            if r.get("turno") != game.state.turno:
                continue
        elif duracion == "fin_resolucion":
            # #2029 Cancha Rayada: solo mientras siga en curso el marco de la
            # fuente que impuso la regla.
            if not any(
                    getattr(m, "fuente", None) == r.get("fuente")
                    or getattr(m, "uid", None) == r.get("fuente")
                    for m in getattr(game, "en_curso", ())):
                continue
        else:
            continue
        if not r.get(campo):
            continue
        tipo = str(r.get("tipo", "") or "").strip()
        if (tipo and accion == "jugar" and inst is not None
                and _slug_tipo(game.state.tipo_efectivo(inst))
                != _slug_tipo(tipo)):
            continue
        alcance = str(r.get("alcance", "ambos") or "ambos")
        if alcance == "controlador" and jugador != r.get("jugador"):
            continue
        if alcance == "oponente" and jugador == r.get("jugador"):
            continue
        if duracion == "fin_turno":
            motivo = ("una regla global de este turno prohíbe "
                      f"{'utilizar habilidades' if accion == 'activar' else 'jugar cartas'}")
        else:
            motivo = ("una regla global de la Batalla Mitológica prohíbe "
                      f"{'utilizar habilidades' if accion == 'activar' else 'jugar cartas'}")
        return motivo
    return ""


#: Nombre histórico (F4 lote I, #160): la regla de Batalla es un caso de
#: ``prohibicion_global``. Se conserva para no romper importaciones.
prohibicion_global_batalla = prohibicion_global


def fuerza_de_reglas_globales(game: "Game", inst: "CardInst") -> int:
    """Cuanta Fuerza aportan las auras globales temporales a ``inst`` (PURA).

    Se suma en cada consulta de ``Game.fuerza_efectiva``, de modo que alcanza a
    los Aliados que ya estaban y a los que entran DESPUES sin ningun registro
    por carta. El ``ambito`` se deja declarado para que otra carta pueda acotar
    el suyo (de momento solo existe ``"aliados_todos"``).
    """
    reglas = getattr(game.state, "reglas_globales_temporales", None)
    if not reglas:
        return 0                 # camino rapido: la inmensa mayoria de consultas
    if not _alcanzada_por_regla_global(game, inst):
        return 0
    total = 0
    for r in reglas:
        if str(r.get("ambito", "aliados_todos")) != "aliados_todos":
            continue
        valor = r.get("fuerza", 0)
        if type(valor) is int:
            total += valor
    return total



def motivo_sin_disparo_por_fuerza(game: "Game", inst: "CardInst") -> str:
    """Motivo por el que una regla global impide a ``inst`` disparar, o ``""``.

    #107 Tercer Sello: «si tienen Fuerza 0 no pueden disparar sus habilidades».
    Se consulta la Fuerza EFECTIVA en el momento del disparo, asi que un Aliado
    que ENTRA con la regla activa ya se evalua con la Fuerza que le queda.
    El umbral se compara con ``<=`` porque la lectura de Fuerza nunca es
    negativa (``Game.fuerza_efectiva`` la acota en 0): con umbral 0, «Fuerza 0»
    y «Fuerza 0 o menos» son el mismo conjunto.
    """
    reglas = getattr(game.state, "reglas_globales_temporales", None)
    if not reglas:
        return ""
    umbrales = [r.get("bloquea_disparo_fuerza") for r in reglas
                if type(r.get("bloquea_disparo_fuerza")) is int]
    if not umbrales:
        return ""
    if not _alcanzada_por_regla_global(game, inst):
        return ""
    fuerza = game.fuerza_efectiva(inst)
    minimo = min(umbrales)
    if fuerza > minimo:
        return ""
    return (f"{game.state.nombre_de(inst)} tiene Fuerza {fuerza} "
            f"(regla global: no dispara con Fuerza {minimo} o menos)")


def auras_que_afectan(game: "Game", inst: "CardInst", *,
                      registrar: bool = True,
                      excluir_ambito: str | None = None,
                      permitir_fuerza: bool = False) -> list[Aura]:
    """Auras (de AMBOS jugadores) que aplican a una carta concreta.

    Antes solo se miraban las auras del controlador de la carta; con los
    ambitos ``aliados_oponentes`` y ``aliados_todos`` una carta tambien recibe
    las auras del rival. El alcance de cada una lo decide ``alcanza_aura``
    (ver el texto de ``Aura.ambito``). Se recalcula entero en cada consulta.

    ``excluir_ambito`` omite las auras de ese ambito. Lo usa el ambito
    ``aliado_menor_fuerza`` al leer la Fuerza para calcular el minimo: como esa
    aura no modifica la Fuerza, excluirla no cambia el resultado y corta la
    reentrada (``alcanza_aura`` -> ``fuerza_efectiva`` -> ``alcanza_aura``).
    """
    propio_memo = (
        "_memo_consulta" not in game.__dict__
        and getattr(game, "_silencio_hipotetico", None) is None
    )
    if propio_memo:
        game.__dict__["_memo_consulta"] = {}
    try:
        salida: list[Aura] = []
        propio = inst.jugador_de_juego
        orden_limite = getattr(game, "_furia_ajena_orden", None)
        for j in (propio, 1 - propio):
            for a in auras_de(game, j, registrar=registrar):
                if excluir_ambito is not None and a.ambito == excluir_ambito:
                    continue
                if orden_limite is not None:
                    # #1184: ?ya ten?a Furia? solo mira fuentes ANTERIORES. Se
                    # descarta la propia aura y las posteriores ANTES de evaluar
                    # su filtro, para cortar la reentrada.
                    fuente = (game._buscar_instancia(a.fuente_uid)
                              if a.fuente_uid is not None else None)
                    orden = getattr(fuente, "orden_entrada", None)
                    if orden is None:
                        orden = getattr(fuente, "uid", None)
                    if orden is None or orden >= orden_limite:
                        continue
                if alcanza_aura(game, a, inst,
                                permitir_fuerza=permitir_fuerza):
                    salida.append(a)
        return salida
    finally:
        if propio_memo:
            game.__dict__.pop("_memo_consulta", None)


def tasas_habilidad_continuas(
    game: "Game", inst: "CardInst", jugador: int,
) -> int:
    """Recargos continuos de Oro por activar habilidades de ``inst``. PURA.

    Suma las ``Aura.tasas_habilidad`` de las auras que alcanzan la carta. El
    filtro puede usar la Fuerza efectiva («Aliados de Fuerza 4 o más»), por eso
    se evalúa con ``permitir_fuerza=True``.
    """
    if inst.def_id < 0:
        return 0
    propio = inst.jugador_de_juego
    if type(propio) is not int:
        propio = jugador if type(jugador) is int else inst.owner
    if type(propio) is not int:
        return 0
    total = 0
    for j in (propio, 1 - propio):
        for a in auras_de(game, j, registrar=False):
            if not a.tasas_habilidad:
                continue
            if not inst.zona.en_juego and not getattr(a, "zonas", ()):
                continue
            if alcanza_aura(game, a, inst, permitir_fuerza=True):
                total += sum(a.tasas_habilidad)
    return total


def prioridad_guerra_de(game: "Game", jugador: int) -> bool:
    """¿El jugador tiene una fuente en juego que le da prioridad en la Guerra?"""
    return any(a.prioridad_guerra for a in auras_de(game, jugador))


def actualizar_prioridad_guerra(game: "Game") -> int | None:
    """DAR 7.4 / FAQ Garfio Pirata: antiguedad solo si sigue activa.

    Se llama en transiciones de juego, no al consultar las acciones legales.
    Cada clave identifica la habilidad de una copia en su presencia actual.
    Al dejar de aplicarse se quita; si reaparece, se anade al final.
    Si varias empiezan juntas, rige su orden de entrada al juego.
    """
    defs = game._defs_prioridad_guerra
    if not defs:
        return None
    fuentes = {
        inst.uid: inst
        for j in (0, 1)
        for inst in cartas_en_juego_de(game, j)
        if (inst.def_id in defs
            or (inst.efectos_temporales and any(
                ef.get("tipo") == "prioridad_guerra"
                for decl in declaraciones_concedidas(inst, "continuas")
                for ef in decl.efectos)))
    }
    actuales = [
        (fuentes[a.fuente_uid], a)
        for j in (0, 1) if any(c.controller == j for c in fuentes.values())
        for a in auras_de(game, j, registrar=False)
        if a.prioridad_guerra and a.fuente_uid in fuentes
    ]
    actuales.sort(key=lambda par: (
        par[0].orden_entrada is None, par[0].orden_entrada or 0,
        par[0].uid, par[1].clave))
    vigentes = {
        (inst.uid, inst.orden_entrada, aura.clave): aura.jugador
        for inst, aura in actuales
    }
    orden = game._orden_prioridad_guerra
    game._orden_prioridad_guerra = {
        clave: vigentes[clave] for clave in orden if clave in vigentes
    }
    game._orden_prioridad_guerra.update(
        (clave, jugador) for clave, jugador in vigentes.items()
        if clave not in orden)
    return next(iter(game._orden_prioridad_guerra.values()), None)


def no_bloqueable_por_mayor_fuerza(game: "Game", inst: "CardInst") -> bool:
    """¿Una aura impide que ``inst`` sea bloqueado por Aliados de mayor Fuerza? PURA."""
    return any(
        a.no_bloqueable_por_mayor_fuerza
        for a in auras_que_afectan(game, inst, registrar=False)
    )


def controla_bloqueo_oponente(game: "Game", jugador: int) -> bool:
    """¿``jugador`` controla la declaración de Bloqueo del oponente? PURA."""
    return any(
        a.controla_bloqueo_oponente
        for a in auras_de(game, jugador, registrar=False)
    )


def dado_sin_etb_que_afecta(
    game: "Game", inst: "CardInst", *, registrar: bool = False,
) -> tuple | None:
    """Regla ``dado_sin_etb`` que alcanza a ``inst`` (PURA con registrar=False).

    F5 (#1085 Manicomio). Devuelve ``(caras, paridad, controlador_del_efecto)`` de la primera aura que
    alcanza a la carta, o ``None``. Varias copias no acumulan tiradas: basta
    una regla.
    """
    for a in auras_que_afectan(game, inst, registrar=registrar):
        if a.dado_sin_etb:
            return (*a.dado_sin_etb, a.jugador)
    return None


def puede_bloquear_imbloqueables(game: "Game", inst: "CardInst") -> bool:
    """¿Alguna continua que alcanza a ``inst`` le deja bloquear Imbloqueables?

    PURA (``registrar=False``): es una consulta de legalidad. F5 (#1240
    Espada Ceremonial, #1067 Elijah).
    """
    for a in auras_que_afectan(game, inst, registrar=False):
        if a.bloquea_imbloqueables:
            return True
    return False


def obliga_atacar(game: "Game", inst: "CardInst") -> bool:
    """¿Alguna continua que alcanza a ``inst`` le obliga a atacar? PURA.

    F5 (#1060 Sanziana): «deben atacar si pueden». Se consume en
    ``Game.atacantes_obligados``; la obligacion solo muerde en el turno de su
    controlador, y alli ``atacantes_posibles`` ya filtra a quien no puede.
    """
    for a in auras_que_afectan(
            game, inst, registrar=False, permitir_fuerza=True):
        if a.debe_atacar:
            return True
    return False


# ---------------------------------------------------------------------------
# Keywords por aura (conceder / quitar)
# ---------------------------------------------------------------------------
def _bit_keyword(nombre: str) -> int:
    from . import keywords as K

    return {
        "furia": K.KW_FURIA,
        "imbloqueable": K.KW_IMBLOQUEABLE,
        "indestructible": K.KW_INDESTRUCTIBLE,
        "indesterrable": K.KW_INDESTERRABLE,
        "exhumar": K.KW_EXHUMAR,
        "ataque_al_entrar": K.KW_ATAQUE_AL_ENTRAR,
    }.get(str(nombre).strip().lower(), 0)


def keywords_con_auras(game: "Game", inst: "CardInst", *,
                       registrar: bool = True) -> int:
    """Mascara de keywords de ``inst`` incluyendo las auras.

    ``(keywords_efectivas | concedidas) & ~quitadas``. DAR 7.4: cuando dos
    continuas se contradicen "siempre tendra prioridad el efecto en negativo
    (por ejemplo entre ganar una habilidad y perder esa habilidad, el negativo
    es perderla)". Por eso lo quitado prevalece sobre lo concedido, y sobre la
    keyword impresa.
    """
    from .cards import keywords_efectivas, keywords_quitadas

    # F3 etapa 1 (DAR 7.1 / D13.3): una carta sin habilidad no tiene keywords
    # PROPIAS. Un efecto de instancia solo puede seguir presente porque esta
    # protegida («no puede perder su habilidad»), asi que se ignora. Las
    # Armas no silenciadas son fuentes externas independientes y conservan sus
    # concesiones (ARMAS-FINAL.1).
    if silenciada(game, inst):
        # DAR 7.1: una carta sin habilidad no tiene keywords PROPIAS. EXCEPCIÓN
        # #137: una conversión «cambia su habilidad por Furia» fija como nueva
        # caja de texto SOLO las keywords que ella misma concede. Esas se leen
        # de la conversión y sobreviven al silencio que la propia conversión
        # creó.
        #
        # ARMAS-FINAL.1: el silencio del PORTADOR no silencia las Armas que
        # porta. Una fuente externa no silenciada sigue concediendo sus
        # palabras clave; `auras_que_afectan` ya excluye las fuentes
        # silenciadas. Por eso aquí se suman las auras externas de Armas, pero
        # NO `keywords_efectivas(inst)`: la caja propia continúa perdida.
        # Se limita a Armas para conservar el comportamiento aceptado de las
        # auras de Aliados/Tótems sobre un objetivo silenciado.
        from .cards import (
            CardType, EFECTO_KEYWORDS, EFECTO_SILENCIO, keywords_quitadas,
        )

        extra = 0
        for e in inst.efectos_temporales:
            if (e.clave == EFECTO_KEYWORDS
                    and e.datos.get("origen") == "conversion"
                    and e.datos.get("reemplaza_texto")):
                extra |= int(e.datos.get("flags", 0) or 0)
        # Un silencio ORDINARIO (puntual, continuo o por nombre) solo priva de
        # la caja propia; las Armas externas siguen concediendo sus keywords.
        # MD-PA B07: «entra sin habilidad» tambien vacia solo la caja propia,
        # asi que las concesiones externas de Armas siguen aplicando. Solo la
        # conversion «sin habilidad» conserva el comportamiento anterior de
        # C2-D4 (su efecto temporal lleva origen="conversion").
        silencios = [
            e for e in inst.efectos_temporales if e.clave == EFECTO_SILENCIO
        ]
        if silencios and all(
            e.datos.get("origen") == "conversion" for e in silencios
        ):
            return extra & ~keywords_quitadas(inst)
        otorgadas = 0
        quitadas = 0
        for a in auras_que_afectan(game, inst, registrar=registrar):
            fuente_aura = (game._buscar_instancia(a.fuente_uid)
                           if a.fuente_uid is not None else None)
            if (fuente_aura is None
                    or game.state.tipo_efectivo(fuente_aura)
                    is not CardType.ARMA):
                continue
            for kw in a.keywords:
                otorgadas |= _bit_keyword(kw)
            for kw in a.quita_keywords:
                quitadas |= _bit_keyword(kw)
        if prohibe_ganar_habilidades(game, inst):
            # C2-59: la prohibición bloquea las keywords externas; las
            # keywords de conversión conservan el tratamiento anterior.
            return extra & ~quitadas & ~keywords_quitadas(inst)
        return ((extra | otorgadas) & ~quitadas
                & ~keywords_quitadas(inst))
    if prohibe_ganar_habilidades(game, inst):
        # C2-59: no puede incorporar keywords nuevas. Conserva las impresas
        # y sigue permitiendo que un efecto QUITE keywords (perder no es
        # ganar); las concesiones temporales quedan fuera.
        from .cards import keywords_efectivas, keywords_quitadas

        quitadas = 0
        for a in auras_que_afectan(game, inst, registrar=registrar):
            for kw in a.quita_keywords:
                quitadas |= _bit_keyword(kw)
        # Las concesiones ya incorporadas antes del bloqueo no se borran por
        # «no puede ganar»; solo se suspenden las continuas y se impiden
        # nuevas concesiones (C2-59/C2-P2). C2-D1 sigue abierto.
        base = keywords_efectivas(inst, ignorar_silencio=True)
        return base & ~quitadas & ~keywords_quitadas(inst)
    otorgadas = 0
    quitadas = 0
    for a in auras_que_afectan(game, inst, registrar=registrar):
        for kw in a.keywords:
            otorgadas |= _bit_keyword(kw)
        for kw in a.quita_keywords:
            quitadas |= _bit_keyword(kw)
    # D.KWTEMP (``quitar_keyword``): lo que un efecto de instancia quita
    # prevalece tambien sobre lo que otorgan las auras (DAR 7.4).
    return ((keywords_efectivas(inst, ignorar_silencio=True) | otorgadas)
            & ~quitadas & ~keywords_quitadas(inst))


def tiene_keyword_por_aura(game: "Game", inst: "CardInst", keyword: str,
                           *, registrar: bool = True) -> bool:
    """Si ``inst`` tiene ``keyword`` por una continua, no por su texto impreso.

    Importa distinguirlo: Libro de Enoc OTORGA Indestructible (D9.1, que
    funciona exactamente igual que la impresa), mientras que Tetramorfo la
    QUITA. Si se mezclaran las dos en un flag unico, quitar una y tener la otra
    serian la misma operacion, y no lo son.

    Una keyword quitada por otra aura (DAR 7.4) no cuenta como concedida.
    """
    if silenciada(game, inst):
        return False
    bit = _bit_keyword(keyword)
    auras = auras_que_afectan(game, inst, registrar=registrar)
    if bit and any(_bit_keyword(k) == bit for a in auras for k in a.quita_keywords):
        return False
    return any(keyword in a.keywords for a in auras)


# ---------------------------------------------------------------------------
# Contadores de la oleada 1: firma ``(game, aura, contar, inst) -> int``
# ---------------------------------------------------------------------------
def _jugador_contado(aura: Aura, contar: dict, inst: "CardInst | None" = None) -> list[int]:
    quien = str(contar.get("de", "propio"))
    if quien == "controlador_objetivo" and inst is not None and inst.controller is not None:
        return [inst.controller]
    if quien == "oponente":
        return [1 - aura.jugador]
    if quien == "ambos":
        return [0, 1]
    return [aura.jugador]


def contar_oros_en_zona(game: "Game", aura: Aura, contar: dict,
                        inst: "CardInst") -> int:
    """Oros de ``de`` (propio|oponente|ambos) en las zonas de ``zonas``.

    Gran Dragon #029: «Gana Fuerza igual a los Oros en tu Oro Pagado». Solo
    cuentan zonas de Oro dentro del juego (Reserva y Oro Pagado).
    """
    from .cards import CardType

    zonas = tuple(_zona_por_nombre(z) for z in
                  (contar.get("zonas") or ("Oro pagado",)))
    total = 0
    for j in _jugador_contado(aura, contar):
        for z in zonas:
            if z not in ZONAS_ORO_EN_JUEGO:
                continue
            total += sum(
                1 for c in game.state.jugadores[j].zona(z)
                if game.state.tipo_efectivo(c) is CardType.ORO
            )
    return total



def contar_aliados_en_juego(game: "Game", aura: Aura, contar: dict,
                            inst: "CardInst") -> int:
    """Aliados en juego de ``de``, opcionalmente filtrados (raza, coste...)."""
    total = 0
    for j in _jugador_contado(aura, contar, inst):
        for c in _aliados_en_juego(game, j):
            if contar.get("excluye_fuente") and c.uid == aura.fuente_uid:
                continue
            if contar.get("excluye_objetivo") and inst is not None and c.uid == inst.uid:
                continue
            if cumple_filtro(game, c, contar.get("filtro")):
                total += 1
    return total



def contar_cartas_en_mano(game: "Game", aura: Aura, contar: dict,
                          inst: "CardInst") -> int:
    return sum(len(game.state.jugadores[j].mano)
               for j in _jugador_contado(aura, contar))


def contar_tipos_distintos_en_zona(game: "Game", aura: Aura, contar: dict,
                                   inst: "CardInst") -> int:
    """Tipos de carta DISTINTOS entre las cartas de ``de`` en ``zonas``.

    #162 Antipas: «Gana 1 de Fuerza por cada tipo de carta en tu Destierro».
    Las zonas llegan normalizadas a ``Zone`` por
    ``_Declaracion.normalizar``. Cuenta el tipo EFECTIVO de cada copia; el Oro
    de prueba (def_id -1) cuenta como Oro. PURA.
    """
    zonas = tuple(_zona_por_nombre(z) for z in
                  (contar.get("zonas") or ("Destierro",)))
    valores: set = set()
    for j in _jugador_contado(aura, contar):
        for z in zonas:
            for c in game.state.jugadores[j].zona(z):
                valores.add(game.state.tipo_efectivo(c))
    return len(valores)


def contar_costes_distintos_aliados(game: "Game", aura: Aura, contar: dict,
                                    inst: "CardInst") -> int:
    """Costes IMPRESOS distintos entre los Aliados que controla el jugador.

    #2163 Reni: «Tus Aliados ganan uno de Fuerza por cada Aliado de coste
    distinto que controles». Solo cuentan Aliados EN JUEGO; una carta sin
    coste (o un Oro) no aporta una entrada. PURA.
    """
    costes: set[int] = set()
    for j in _jugador_contado(aura, contar):
        for c in _aliados_en_juego(game, j):
            if contar.get("excluye_fuente") and c.uid == aura.fuente_uid:
                continue
            if not cumple_filtro(game, c, contar.get("filtro")):
                continue
            d = game.state.definicion_efectiva(c)
            if type(d.coste_oro) is int:
                costes.add(d.coste_oro)
    return len(costes)


def contar_armas_en_juego(game: "Game", aura: Aura, contar: dict,
                          inst: "CardInst") -> int:
    """Armas EN JUEGO que controla el jugador (#2090 Manuel Bulnes). PURA."""
    from .cards import CardType

    total = 0
    for j in _jugador_contado(aura, contar):
        for c in cartas_en_juego_de(game, j):
            if game.state.tipo_efectivo(c) is CardType.ARMA:
                total += 1
    return total



def contar_aliados_en_destierro(game: "Game", aura: Aura, contar: dict,
                                inst: "CardInst") -> int:
    """Aliados en el Destierro de los jugadores de ``contar['de']``.

    F4 edicion 168 (#2016 Husar de las Sombras): «1 de Fuerza por cada Aliado
    en el Destierro oponente».
    """
    from .cards import CardType

    total = 0
    for j in _jugador_contado(aura, contar):
        total += sum(
            1 for c in game.state.jugadores[j].destierro
            if c.def_id >= 0
            and game.state.tipo_efectivo(c) is CardType.ALIADO
        )
    return total



def contar_coste_propio_objetivo(
    game: "Game", aura: Aura, contar: dict, inst: "CardInst",
) -> int:
    """Coste en juego de la carta alcanzada por el aura (CP-044, #2188)."""
    coste = game.coste_en_juego(inst)
    return max(0, coste) if type(coste) is int else 0


def contar_cartas_coste_0_o_ajenas(
    game: "Game", aura: Aura, contar: dict, inst: "CardInst",
) -> int:
    """Unión de cartas en juego controladas por el jugador contado cuyo
    coste efectivo es 0 (excluyendo Oros sin coste impreso) o de las que
    no es dueño (``owner != controller``). PURA."""
    total = 0
    for j in _jugador_contado(aura, contar):
        for c in cartas_en_juego_de(game, j):
            if c.def_id < 0:
                continue
            es_ajena = c.controller is not None and c.owner != c.controller
            d = game.state.definicion_efectiva(c)
            es_coste_0 = (
                d is not None
                and d.coste_oro is not None
                and game.coste_en_juego(c) == 0
            )
            if es_ajena or es_coste_0:
                total += 1
    return total


def contar_cartas_en_zona(
    game: "Game", aura: Aura, contar: dict, inst: "CardInst",
) -> int:
    """Cartas de ``de`` en ``zonas`` con filtros declarativos opcionales.

    Soporta:
      * ``zonas`` (secuencia de nombres de zona; o ``zona`` escalar);
      * ``de`` (``propio`` | ``oponente`` | ``ambos``);
      * ``excluye_fuente`` (bool): omite la propia carta fuente del aura;
      * ``mismo_nombre_fuente`` (bool): exige el mismo nombre canónico
        (``filtros.clave_nombre``) que la fuente del aura;
      * ``filtro`` (dict): evaluado vía ``cumple_filtro``.
    PURA.
    """
    from . import filtros as F

    zonas_raw = contar.get("zonas")
    if not zonas_raw and contar.get("zona"):
        zonas_raw = (contar["zona"],)
    if not zonas_raw:
        return 0
    zonas = tuple(
        z for z in (_zona_por_nombre(zn) for zn in zonas_raw)
        if isinstance(z, Zone)
    )
    if not zonas:
        return 0

    excluye_fuente = bool(contar.get("excluye_fuente", False))
    mismo_nombre = bool(contar.get("mismo_nombre_fuente", False))
    filtro = contar.get("filtro")
    clave_fuente: str | None = None
    if mismo_nombre:
        fuente = game._buscar_instancia(aura.fuente_uid)
        if fuente is None:
            return 0
        clave_fuente = F.clave_nombre(game.state.nombre_de(fuente))

    total = 0
    for j in _jugador_contado(aura, contar):
        for z in zonas:
            for c in game.state.jugadores[j].zona(z):
                if excluye_fuente and c.uid == aura.fuente_uid:
                    continue
                if mismo_nombre:
                    if c.def_id < 0:
                        continue
                    if F.clave_nombre(game.state.nombre_de(c)) != clave_fuente:
                        continue
                if filtro and not cumple_filtro(
                    game, c, filtro, fuente_uid=aura.fuente_uid,
                ):
                    continue
                total += 1
    return total


CONTADORES2: dict[str, Callable[..., int]] = {
    "cartas_en_zona": contar_cartas_en_zona,
    "cartas_coste_0_o_ajenas": contar_cartas_coste_0_o_ajenas,
    "oros_en_zona": contar_oros_en_zona,
    "aliados_en_juego": contar_aliados_en_juego,
    "cartas_en_mano": contar_cartas_en_mano,
    "tipos_distintos_en_zona": contar_tipos_distintos_en_zona,
    "costes_distintos_aliados": contar_costes_distintos_aliados,
    "armas_en_juego": contar_armas_en_juego,
    "aliados_en_destierro": contar_aliados_en_destierro,
    "coste_propio_objetivo": contar_coste_propio_objetivo,
}


# ===================================================================
# RESTRICCIONES
# ===================================================================
# Una restriccion no es un aura. Un aura OTORGA algo a alguien; una restriccion
# PROHIBE. La diferencia no es academica: un aura se busca "de quien es", y una
# restriccion se busca "a quien afecta", que puede incluir a los dos jugadores a
# la vez. El Bandido Egipcio (#127) afecta a los Oros de los dos.
#
# Que no lleve el calificador "oponentes" significa que afecta a TODOS. La
# convencion se ve en el propio pool, no es una interpretacion mia: Ragnarok
# (#198) dice "Baraja todos los Aliados en juego" a secas, y en cambio Semyazza
# (#031) escribe "Los Aliados oponentes pierden 2 de Fuerza" cuando quiere
# limitarse al rival. Si el texto no lo dice, es a todos.
#
# Y el alcance es "en juego": una carta en el Cementerio o en el Castillo no esta
# en juego, asi que no la afecta ninguna restriccion de este tipo.

@dataclass
class Restriccion:
    """Una prohibicion activa AHORA MISMO, sobre un conjunto de cartas."""

    clave: str
    fuente_uid: int
    texto: str
    #: Selector de objetivo: que cartas quedan alcanzadas.
    objetivo: str
    #: QUE se prohibe, y aqui esta el punto delicado:
    #:   "activar"  -> no pueden ACTIVAR sus habilidades
    #:   "disparar" -> no disparan sus habilidades disparadas
    #: Son cosas distintas y una carta puede Prohibition uno sin la otra. El
    #: Bandido Egipcio (#127) prohibe ACTIVAR: un Oro con "Cuando entra en juego"
    #: sigue disparando su ETB con el Bandido en la mesa. Confundir los dos
    #: silenciaba a los 14 Oros con ETB del pool, que no es lo que dice la carta.
    prohibe: str
    #: Oleada 1 (D.REST2). ``alcance`` es relativo al CONTROLADOR de la fuente:
    #: "oponente" alcanza a lo que controla el rival de la fuente,
    #: "controlador" a lo suyo y "ambos" (defecto) a todo.
    alcance: str = "ambos"
    #: Filtro declarativo de la carta alcanzada (ver ``cumple_filtro``).
    filtro: dict = field(default_factory=dict)
    #: Cantidad de las restricciones con numero (``limite_atacantes``).
    n: int | None = None
    #: Limite maximo por turno de la restriccion continua (si aplica).
    max_por_turno: int | None = None
    #: Quien controla la fuente (para resolver ``alcance``).
    fuente_controlador: int = 0
    #: Restricciones con cantidad DINAMICA: nombre del contador (p. ej. ``oro``)
    #: que se evalua en el jugador alcanzado al consultar la restriccion.
    contar: str = ""
    #: Ver ``_Declaracion.primera_jugada`` (F4 D.HIST).
    primera_jugada: dict = field(default_factory=dict)
    #: F4 #045: zonas de ORIGEN a las que se acota la restriccion y peaje
    #: "a menos que" que la levanta ({"accion", "desde", "n"}).
    zonas: tuple = ()
    #: F4 D.CONTCEM (#117): limita la restricción a efectos de ciertas fuentes.
    #: ``""`` = cualquier fuente; ``"talisman_oponente"`` = solo Talismanes
    #: controlados por el rival del alcanzado.
    fuentes_bloqueadas: str = ""
    #: F4 D.CONTCEM (#140): zona de las cartas alcanzadas cuando la restricción
    #: protege cartas fuera del juego («los Sello en tu Cementerio»).
    objetivo_zona: str = ""
    #: F5 (#1044 Prisionero de Drácula): `propio`/`rival` limita por DUEÑO de
    #: la carta alcanzada, no por controlador.
    propietario: str = ""
    #: F4 D.REST (#299): acota `prohibe: disparar` a ciertos EVENTOS,
    #: separados por `|` (p. ej. ``"etb"`` = solo "al entrar en juego").
    #: Vacio = todos los eventos.
    solo_evento: str = ""
    en_cualquier_zona: bool = False
    tipo_carta: str = ""
    escape: Any = None
    #: F4 D.CONTRA (#046 Libro de Revelaciones): «los DEMÁS Oros». Excluye a la
    #: propia fuente del conjunto alcanzado, igual que ``Aura.excluye_fuente``.
    excluye_fuente: bool = False
    excluye_portador: bool = False
    duplicar_fuerza: bool = False
    #: F4 (#221 Was): acota `ser_cancelado` a UNA habilidad concreta de la
    #: fuente (su `clave`). Vacío = todas sus habilidades.
    habilidad: str = ""
    #: F5 (#1229 Tamales): la restriccion `activar` solo prohibe si el jugador
    #: que activa controla OTRA copia (mismo nombre) de la carta. False =
    #: prohibicion incondicional.
    otra_copia: bool = False



#: Selectores de objetivo. Se nombran asi porque la mayoria son "todos los X en
#: juego", que es el texto real de las cartas, y los raros se anaden aparte.
SELECTORES: dict[str, Callable[["Game", "CardInst"], bool]] = {}


def _oro_en_juego(game: "Game", inst: "CardInst") -> bool:
    from .cards import CardType

    return (game.state.tipo_efectivo(inst) is CardType.ORO
            and inst.zona in ZONAS_EN_JUEGO_AMBOS)


def _aliado_en_juego(game: "Game", inst: "CardInst") -> bool:
    from .cards import CardType

    return (game.state.tipo_efectivo(inst) is CardType.ALIADO
            and inst.zona in ZONAS_EN_JUEGO_AMBOS)


#: Zonas dentro del juego de CUALQUIER jugador. Para las restricciones el
#: alcance no se limita al controlador: "todos los Oros" son los de los dos.
ZONAS_EN_JUEGO_AMBOS = (
    Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
    Zone.RESERVA_ORO, Zone.ORO_PAGADO,
)

def _totem_en_juego(game: "Game", inst: "CardInst") -> bool:
    """Selector de restriccion `objetivo: "totem"` (F4 D.REST, #064 El Abismo:
    ?Tus Totems no pueden perder su habilidad?)."""
    from .cards import CardType

    return (game.state.tipo_efectivo(inst) is CardType.TOTEM
            and inst.zona in ZONAS_EN_JUEGO_AMBOS)


SELECTORES["oro"] = _oro_en_juego
SELECTORES["aliado"] = _aliado_en_juego
SELECTORES["totem"] = _totem_en_juego
def _arma_en_juego(game: "Game", inst: "CardInst") -> bool:
    from .cards import CardType
    return (game.state.tipo_efectivo(inst) is CardType.ARMA
            and inst.zona in ZONAS_EN_JUEGO_AMBOS)
SELECTORES["arma"] = _arma_en_juego


def _cualquier_carta(game: "Game", inst: "CardInst") -> bool:
    """Selector ``objetivo: "carta"`` (D.CONTCEM, #140/#167).

    No limita por zona a propósito: una restricción de carta puede proteger
    una jugada EN CURSO (que todavía no está en juego), como «no puede ser
    Anulada». Las consultas que exigen estar en juego (``ser_afectado``) lo
    comprueban en su propio punto de uso.
    """
    return True


SELECTORES["carta"] = _cualquier_carta


def declaraciones_concedidas(inst: "CardInst", clave: str) -> list:
    """Declaraciones ``continuas`` o ``restricciones`` que ``inst`` tiene
    AÑADIDAS por una conversion con habilidad concedida (F3 etapa 7B, CP-075).

    Se construyen una vez por efecto y se guardan en el propio efecto, de modo
    que duran y se purgan con la conversion. Sin concesiones, lista vacia.
    """
    from .cards import conversiones_con_habilidad

    salida: list = []
    for e in conversiones_con_habilidad(inst):
        cache = e.datos.setdefault("_decls", {})
        if clave not in cache:
            from .game import _declaraciones_continuas, _declaraciones_restricciones

            if clave == "modificadores_coste":
                # D.COSTE: modificadores de coste concedidos por una conversion
                # (#084 Nimrod: "a los jugadores les cuesta un Oro adicional
                # jugar Talismanes"). Se devuelven tal cual: `modcoste._fuentes`
                # ya interpreta esa forma.
                cache[clave] = list(
                    e.datos["concedida"].get("modificadores_coste") or ())
            else:
                fab = (_declaraciones_continuas if clave == "continuas"
                       else _declaraciones_restricciones)
                cache[clave] = fab(e.datos["concedida"])
        salida.extend(cache[clave])
    return salida


def restricciones_activas(game: "Game") -> list[Restriccion]:
    """Todas las restricciones activas en la partida, de ambos jugadores.

    Se recalcula entera en cada consulta, por el mismo motivo que las auras: sin
    estado que mantener, no hay estado que se desincronice.
    """
    memo = getattr(game, "_memo_consulta", None)
    if (memo is not None
            and getattr(game, "_silencio_hipotetico", None) is None):
        cache = memo.get("restricciones_activas")
        if cache is not None:
            return list(cache)
    hip = getattr(game, "_silencio_hipotetico", None)
    clave_estado = None
    if hip is not None:
        decl_map = getattr(game, "restricciones_declaradas", None)
        clave_estado = (
            id(decl_map), getattr(decl_map, "version", 0),
            getattr(game.state, "_armas_version", 0),
            hip.uids, hip.nombres,
        )
        cache_estado = game.__dict__.get("_cache_restricciones_estado")
        if cache_estado is not None and cache_estado[0] == clave_estado:
            return list(cache_estado[1])
    decls = getattr(game, "restricciones_declaradas", None) or {}
    salida: list[Restriccion] = []
    estado_silencio = _estado_silencio(game)
    fuentes = list(cartas_en_juego_de_ambos(game))
    for j in (0, 1):
        fuentes += list(game.state.jugadores[j].zona(Zone.CEMENTERIO))
        # Restricciones que el texto declara vigentes desde el Destierro («por
        # el resto del juego»): solo si su declaración lleva `zona: destierro`.
        fuentes += [
            c for c in game.state.jugadores[j].zona(Zone.DESTIERRO)
            if any(str(getattr(d, "zona", "") or "").casefold() == "destierro"
                   for d in (decls.get(c.def_id) or ()))
        ]
    from .cards import estado_temporal

    cementerios_sin_habilidad = _permanecen_cementerios_silenciados(game)
    for inst in fuentes:
        en_cementerio = inst.zona is Zone.CEMENTERIO
        if (en_cementerio and cementerios_sin_habilidad
                and not _ajo_protege_del_silencio_global(game, inst, estado_silencio)):
            continue
        if (inst.zona.en_juego and inst.uid not in estado_silencio.uids
                and inst.efectos_temporales and estado_temporal(inst, "no_barajado")):
            salida.append(Restriccion(
                clave="estado:no_barajado", fuente_uid=inst.uid,
                texto="No puede ser Barajado.", objetivo="propia",
                prohibe="ser_barajado", fuente_controlador=inst.jugador_de_juego,
            ))
        d_inst = decls.get(inst.def_id, ())
        extra: list = []
        if inst.efectos_temporales:
            extra = declaraciones_concedidas(inst, "restricciones")
            if extra:
                d_inst = list(d_inst) + extra
        # Sin habilidad por conversion no equivale a perder la habilidad:
        # la proteccion puede evitar que se agregue EFECTO_SILENCIO pero
        # no conserva las restricciones impresas de la caja reemplazada.
        if d_inst:
            from .cards import HABILIDAD_SIN

            conv = inst.conversion
            if conv is not None and conv.habilidad == HABILIDAD_SIN:
                d_inst = extra
        if d_inst and inst.uid in estado_silencio.uids:
            from .cards import EFECTO_SILENCIO

            silencios = [
                e for e in inst.efectos_temporales if e.clave == EFECTO_SILENCIO
            ]
            solo_silencio_conv = (
                bool(extra)
                and bool(silencios)
                and all(e.datos.get("reemplaza_texto") for e in silencios)
                and game.state.nombre_de(inst) not in estado_silencio.nombres
            )
            if solo_silencio_conv:
                d_inst = extra
            else:
                continue                      # sin habilidad: sin restricciones
        for decl in d_inst:
            zona_decl = str(getattr(decl, "zona", "") or "").casefold()
            if zona_decl == "cementerio":
                if not en_cementerio:
                    continue
            elif zona_decl == "destierro":
                if inst.zona is not Zone.DESTIERRO:
                    continue
            elif en_cementerio:
                continue          # las restricciones ordinarias no rigen fuera de juego
            if getattr(decl, "requiere_tipo", "") and not tipo_requerido_cumplido(
                    game, inst, decl.requiere_tipo):
                continue          # ECL-026 P1
            if not _cumple(game, inst.jugador_de_juego, inst.uid, decl.condiciones):
                continue
            salida.append(Restriccion(
                clave=decl.clave,
                fuente_uid=inst.uid,
                texto=decl.texto,
                objetivo=str(decl.objetivo),
                prohibe=str(decl.prohibe or decl.negacion),
                alcance=str(getattr(decl, "alcance", "ambos") or "ambos"),
                filtro=dict(getattr(decl, "filtro", None) or {}),
                n=getattr(decl, "n", None),
                max_por_turno=getattr(decl, "max_por_turno", None),
                contar=str(getattr(decl, "contar", "") or ""),
                fuente_controlador=inst.jugador_de_juego,
                primera_jugada=dict(getattr(decl, "primera_jugada", None)
                                    or {}),
                zonas=tuple(getattr(decl, "zonas", ()) or ()),
                fuentes_bloqueadas=str(
                    getattr(decl, "fuentes_bloqueadas", "") or ""),
                objetivo_zona=str(
                    getattr(decl, "objetivo_zona", "") or ""),
                propietario=str(
                    getattr(decl, "propietario", "") or ""),
                solo_evento=str(
                    getattr(decl, "solo_evento", "") or ""),
                en_cualquier_zona=bool(getattr(decl, "en_cualquier_zona", False)),
                tipo_carta=str(getattr(decl, "tipo_carta", "") or ""),
                escape=dict(getattr(decl, "escape", None) or {}) or None,
                excluye_fuente=bool(
                    getattr(decl, "excluye_fuente", False)),
                habilidad=str(getattr(decl, "habilidad", "") or ""),
                otra_copia=bool(getattr(decl, "otra_copia", False)),
            ))
    if (memo is not None
            and getattr(game, "_silencio_hipotetico", None) is None):
        memo["restricciones_activas"] = list(salida)
    if clave_estado is not None:
        game.__dict__["_cache_restricciones_estado"] = (
            clave_estado, list(salida))
    return salida


def cartas_en_juego_de_ambos(game: "Game") -> list["CardInst"]:
    salida: list[CardInst] = []
    for j in (0, 1):
        salida.extend(cartas_en_juego_de(game, j))
    return salida


def _alcance_cumple(r: Restriccion, controlador_afectado: int) -> bool:
    """¿El ``alcance`` de ``r`` incluye a quien controla lo afectado?"""
    if r.alcance in ("oponente", "rival"):
        return controlador_afectado != r.fuente_controlador
    if r.alcance in ("controlador", "propio"):
        return controlador_afectado == r.fuente_controlador
    return True


def restricciones_sobre(game: "Game", inst: "CardInst", prohibe: str = "") -> list[Restriccion]:
    """Restricciones que alcanzan a una carta concreta.

    ``prohibe`` filtra por LO QUE SE PROHIBE. Es el parametro que evita el error
    que costo una reimplementacion entera: si se omitiera, una restriccion que
    prohibe ACTIVAR se aplicaria tambien a los disparos, y la comprobacion
    la razon no seria "el jugador no puede activar" sino "la carta no hace
    nada", que es una regla distinta y mucho mas fuerte.

    Ademas del selector de objetivo, se comprueban el ``alcance`` (relativo al
    controlador de la fuente) y el ``filtro`` de la declaracion (D.REST2). Los
    filtros de una restriccion pueden usar la Fuerza efectiva: no hay circulo,
    porque las restricciones no modifican la Fuerza (DAR 7.4/7.7).
    """
    return [r for r in restricciones_activas(game)
            if (not prohibe or r.prohibe == prohibe)
            and restriccion_alcanza_carta(game, r, inst)]


def restriccion_alcanza_carta(
    game: "Game", r: Restriccion, inst: "CardInst",
) -> bool:
    """¿La restricción ``r`` alcanza AHORA a la carta ``inst``? PURA.

    Resuelve zona-objetivo, selector, alcance y filtro, sin mirar la fuente del
    efecto (eso lo decide ``fuente_bloqueada``). Se usa tanto en
    ``restricciones_sobre`` como en las inmunidades continuas de jugadas y
    habilidades EN CURSO, que no están en juego.
    """
    if getattr(r, "excluye_fuente", False) and inst.uid == r.fuente_uid:
        return False        # «los DEMÁS Oros» (#046): la fuente no se alcanza
    zona_objetivo = str(getattr(r, "objetivo_zona", "") or "")
    if zona_objetivo:
        # D.CONTCEM (#140): la restricción alcanza a cartas de UNA zona
        # fuera del juego («los Sello en tu Cementerio»). Sin selector de
        # mesa: la zona y el filtro deciden. F5 (#1045): un `objetivo: propia`
        # con `objetivo_zona` sigue siendo SOLO la propia carta (mismo UID);
        # sin este guard la cláusula protegía todas las cartas del Cementerio.
        if (zona_objetivo.casefold() != "todas"
                and inst.zona.value.casefold() != zona_objetivo.casefold()):
            return False
        if r.objetivo == "propia" and inst.uid != r.fuente_uid:
            return False
    elif r.objetivo == "propia":
        # ECL-026 P2: restriccion sobre la propia carta que la declara
        # («No puede salir del juego», #151).
        if inst.uid != r.fuente_uid:
            return False
    elif r.objetivo == "portador":
        # MD-PA: «el portador» es el Aliado que porta la carta que declara la
        # restriccion. El selector no puede resolverse solo con ``inst``:
        # necesita la fuente concreta de la restriccion.
        from .cards import CardType

        fuente = game._buscar_instancia(r.fuente_uid)
        if (fuente is None
                or game.state.tipo_efectivo(fuente) is not CardType.ARMA
                or fuente.uid not in getattr(inst, "armas", ())):
            return False
    else:
        sel = SELECTORES.get(r.objetivo)
        if sel is None or not sel(game, inst):
            return False
    propietario = str(getattr(r, "propietario", "") or "").casefold()
    if propietario in ("propio", "rival"):
        ref = getattr(r, "fuente_controlador", None)
        if propietario == "propio" and inst.owner != ref:
            return False
        if propietario == "rival" and inst.owner == ref:
            return False
    if not _alcance_cumple(r, inst.jugador_de_juego):
        return False
    if r.filtro and not cumple_filtro(game, inst, r.filtro,
                                      permitir_fuerza=True,
                                      fuente_uid=r.fuente_uid):
        return False
    return True


def _controlador_de_la_fuente(game: "Game", fuente: "CardInst | None") -> "int | None":
    """Controlador del EFECTO de ``fuente``, o ``None`` si no hay carta."""
    if fuente is None:
        return None
    try:
        ctrl = game._controlador_del_efecto(fuente, "")
    except (AttributeError, TypeError):
        ctrl = None
    return fuente.jugador_de_juego if ctrl is None else ctrl


def fuente_bloqueada(
    game: "Game", r: Restriccion, fuente: "CardInst | None",
    controlador_objetivo: int, *, controlador: int | None = None,
    objetivo: "CardInst | None" = None,
) -> bool:
    """¿La ``fuentes_bloqueadas`` de ``r`` cubre a ``fuente``? PURA.

    ``""`` = cualquier fuente. ``"talisman"`` = solo Talismanes.
    ``"talisman_oponente"`` = Talismanes del rival de la carta alcanzada.
    ``"oponente"`` (F4, #167) = cualquier efecto cuyo controlador no sea el
    controlador de la carta protegida; combate o reglas sin fuente no cuentan.
    ``"oro_oponente"`` (F4 lote O, #282) = solo Oros de un jugador distinto del
    controlador de la carta protegida.
    Un modo desconocido falla cerrado (no asume protección).
    """
    modo = str(getattr(r, "fuentes_bloqueadas", "") or "")
    if not modo:
        return True
    from .cards import CardType

    if modo == "oponente":
        # Un coste oponente puede no tener carta fuente: manda el controlador
        # explicito que llega desde el punto de salida.
        ctrl = controlador
        if ctrl is None and fuente is not None:
            ctrl = _controlador_de_la_fuente(game, fuente)
        return ctrl is not None and ctrl != controlador_objetivo
    if modo == "oponente_de_la_restriccion":
        # #4261: «Tu oponente no puede […] cartas de los Cementerios»: manda
        # quién declaró la restricción, no de quién es la carta alcanzada.
        ctrl = controlador
        if ctrl is None and fuente is not None:
            ctrl = _controlador_de_la_fuente(game, fuente)
        return ctrl is not None and ctrl != getattr(
            r, "fuente_controlador", None)
    if fuente is None:
        return False

    controlador = _controlador_de_la_fuente(game, fuente)
    if modo.startswith("coste_"):
        # F5 lote 120 (#1048): «No puede ser afectado por cartas de coste N».
        # Un Oro sin coste impreso no coincide (E.COSTE0).
        try:
            valor = int(modo[len("coste_"):])
        except ValueError:
            return False
        if fuente.def_id < 0:
            return False
        definicion = game.state.definicion_efectiva(fuente)
        return definicion is not None and definicion.coste_oro == valor
    if modo == "oro_o_totem_oponente":
        return (game.state.tipo_efectivo(fuente) in (CardType.ORO, CardType.TOTEM)
                and controlador is not None
                and controlador != controlador_objetivo)
    if modo == "oro_oponente":
        return (game.state.tipo_efectivo(fuente) is CardType.ORO
                and fuente.jugador_de_juego != controlador_objetivo)
    if modo == "aliado_u_oro_oponente":
        return (game.state.tipo_efectivo(fuente) in (CardType.ALIADO, CardType.ORO)
                and controlador is not None
                and controlador != controlador_objetivo)
    if modo in ("aliado", "aliado_oponente"):
        if game.state.tipo_efectivo(fuente) is not CardType.ALIADO:
            return False
        if modo == "aliado":
            return True
        return controlador is not None and controlador != controlador_objetivo
    if modo in ("arma", "arma_oponente"):
        if game.state.tipo_efectivo(fuente) is not CardType.ARMA:
            return False
        if modo == "arma":
            return True
        return controlador is not None and controlador != controlador_objetivo
    if modo in ("talisman", "talisman_oponente"):
        if game.state.tipo_efectivo(fuente) is not CardType.TALISMAN:
            return False
        if modo == "talisman":
            return True
        return controlador is not None and controlador != controlador_objetivo
    if modo == "aliado_oponente_menor_coste_que_objetivo":
        if game.state.tipo_efectivo(fuente) is not CardType.ALIADO:
            return False
        if controlador is None or controlador == controlador_objetivo:
            return False
        if objetivo is None or fuente.def_id < 0 or objetivo.def_id < 0:
            return False
        df = game.state.definicion_efectiva(fuente)
        do = game.state.definicion_efectiva(objetivo)
        if df is None or do is None or df.coste_oro is None or do.coste_oro is None:
            return False
        return df.coste_oro < do.coste_oro
    return False


def restriccion_propia_salir_del_juego(
    game: "Game", inst: "CardInst", fuente: "CardInst | None" = None,
) -> bool:
    """¿``inst`` tiene AHORA una habilidad (impresa o concedida) «No puede
    salir del juego»? (ECL-026 P2). PURA.

    Es una restriccion ``prohibe: "salir_del_juego"`` con ``objetivo:
    "propia"``: solo mira las declaraciones de la propia carta (no recorre la
    mesa) y desaparece si la carta pierde su habilidad (silencio). El
    marcador ``no_puede_salir_hasta_turno`` es otra cosa y no pasa por aqui.

    ``fuentes_bloqueadas`` (F4, #213 Salmon del Saber) acota la proteccion a
    ciertas FUENTES del efecto: ``"talisman"`` solo bloquea si quien intenta
    sacar la carta es un Talisman, y sin fuente conocida no bloquea. Sin ese
    campo la proteccion es incondicional, como siempre.
    """
    if not esta_en_juego(inst):
        return False
    decls = (getattr(game, "restricciones_declaradas", None) or {}).get(
        inst.def_id, ())
    extra: list = []
    if inst.efectos_temporales:
        extra = declaraciones_concedidas(inst, "restricciones")
        if extra:
            decls = list(decls) + extra
    estado_sil = _estado_silencio(game)
    if inst.uid in estado_sil.uids:
        from .cards import EFECTO_SILENCIO

        silencios = [
            e for e in inst.efectos_temporales if e.clave == EFECTO_SILENCIO
        ]
        solo_silencio_conv = (
            bool(extra)
            and bool(silencios)
            and all(e.datos.get("reemplaza_texto") for e in silencios)
            and game.state.nombre_de(inst) not in estado_sil.nombres
        )
        if solo_silencio_conv:
            decls = extra
        else:
            return False
    candidatas = [d for d in decls
                  if str(getattr(d, "prohibe", "") or getattr(d, "negacion", ""))
                  == "salir_del_juego"
                  and str(getattr(d, "objetivo", "")) == "propia"]
    if not candidatas:
        return False

    def _fuente_bloqueada(d) -> bool:
        modo = str(getattr(d, "fuentes_bloqueadas", "") or "")
        if not modo:
            return True
        if modo != "talisman":
            return False          # modo desconocido: no se asume proteccion
        if fuente is None:
            return False
        from .cards import CardType

        return game.state.tipo_efectivo(fuente) is CardType.TALISMAN

    return any(
        _fuente_bloqueada(d)
        and _cumple(game, inst.jugador_de_juego, inst.uid, d.condiciones,
                    registrar=False)
        for d in candidatas
    )


def restricciones_sobre_jugador(game: "Game", jugador: int,
                                prohibe: str) -> list[Restriccion]:
    """Restricciones de objetivo ``jugador`` que alcanzan a ``jugador``."""
    return [
        r for r in restricciones_activas(game)
        if r.prohibe == prohibe and r.objetivo == "jugador"
        and _alcance_cumple(r, jugador)
    ]


def tasas_poner_oro(game: "Game", jugador: int) -> int:
    """Oro adicional que ``jugador`` debe pagar por poner un Oro en juego. PURA."""
    return sum(
        int(r.n or 0)
        for r in restricciones_sobre_jugador(game, jugador, "tasa_poner_oro")
    )


def prohibe_desterrar_del_castillo(game: "Game", dueno: int) -> bool:
    """¿El dueño del Castillo prohíbe que el OPONENTE destierre de él? PURA.

    #109 Cetro Demoniaco: «tu oponente no puede Desterrar cartas de tu
    Castillo». Es una restricción de jugador (``prohibe:
    "desterrar_del_castillo"``, ``alcance: controlador``): protege solo el
    Castillo de quien la declara. El punto de consulta es
    ``Game._estado_destierro``, que ya sabe quién controla el efecto; los
    costes propios no pasan por ahí con un controlador oponente, así que no se
    bloquean a sí mismos.
    """
    return bool(restricciones_sobre_jugador(
        game, dueno, "desterrar_del_castillo"))


def _motivo(game: "Game", r: Restriccion) -> str:
    """Motivo legible de una restriccion, para el log y para los errores.

    Se incluye la fuente porque "no puedes activar esto" sin decir por que es el
    peor diagnostico posible: hay que ir a buscar la carta inhibitriz a mano. Con
    el nombre de la fuente, el log ya dice todo.
    """
    inst = buscar_por_uid(game, r.fuente_uid)
    nombre = game.state.nombre_de(inst) if inst is not None else "?"
    return f"{r.clave} (fuente: {nombre}, uid {r.fuente_uid})"


def _controla_otra_copia(game: "Game", inst: "CardInst") -> bool:
    """¿El jugador que activa controla otra copia (mismo NOMBRE) de ``inst``?

    F5 (#1229 Tamales): «si no controla otra copia de esa carta». Las copias se
    identifican por el NOMBRE canonico (`filtros.clave_nombre`, mismo criterio
    que ``desterrar_copias``: sin tildes ni diferencias de espaciado); solo
    cuentan las que estan EN JUEGO y bajo su control. PURA.
    """
    from . import filtros as F

    if inst.def_id < 0:                 # Oro de prueba / ficha sin definicion
        return False
    jugador = inst.jugador_de_juego
    clave = F.clave_nombre(game.state.nombre_de(inst))
    for c in game.state.jugadores[jugador].todas():
        if (c is inst or c.def_id < 0
                or c.zona not in ZONAS_EN_JUEGO_AMBOS):
            continue
        if (c.jugador_de_juego == jugador
                and F.clave_nombre(game.state.nombre_de(c)) == clave):
            return True
    return False


def puede_activar_habilidades(
    game: "Game", inst: "CardInst", *, quien_activa: int | None = None,
) -> tuple[bool, str]:
    """Si ``inst`` puede ACTIVAR sus habilidades ahora mismo, y por que no.

    Es el punto de comprobacion de "Los jugadores no pueden activar habilidades de
    Oros que controlan" (Bandido Egipcio #127). El ambito es "de Oros que
    controlan": lo relevante es quien CONTROLA la carta, no quien la posee.

    Una carta que ha perdido su habilidad (F3 etapa 1; DAR 7.1: toda la caja de
    texto) tampoco puede activarla.
    """
    from .cards import estado_temporal

    if silenciada(game, inst):
        return False, _motivo_silencio(game, inst)
    # #160 Mártires: una regla global de Batalla puede prohibir ACTIVAR a los dos
    # jugadores. Va antes del estado `no_activa` porque el motivo global es el
    # que de verdad explica por qué no hay acciones en toda la mesa. #135
    # Despertar de Behemot usa la misma regla «por el resto del turno».
    motivo_global = prohibicion_global(
        game, inst.jugador_de_juego, "activar")
    if motivo_global:
        return False, motivo_global
    # #108 Lanza del Juramento (F4 batch G, D.KWTEMP): «no puede utilizar sus
    # habilidades hasta tu proximo turno» es un ESTADO temporal de la copia,
    # no un silencio: la caja sigue ahi y sus disparadas siguen disparando.
    if estado_temporal(inst, "no_activa"):
        return False, ("no puede utilizar sus habilidades (estado temporal "
                       "«no_activa»)")
    for r in restricciones_sobre(game, inst, "activar"):
        if r.otra_copia and not _controla_otra_copia(game, inst):
            continue
        return False, _motivo(game, r)
    # F4 lote O (#262 Terminal P-12, #268 Jinete del Hambre): cupos GLOBALES
    # del jugador por turno. Se consultan los dos tipos por separado porque
    # cuentan cosas distintas: el total de activaciones (`limite_habilidades`)
    # y solo las que usan cartas FUERA del juego
    # (`limite_habilidades_fuera_del_juego`).
    # Un permiso de usar una carta como si la controlaras no traspasa el
    # cupo a su dueño: consultar al mismo jugador al que se le cobra en B.
    titular = quien_activa if quien_activa is not None else game._titular_de(inst)
    if titular is not None:
        motivo_limite = _motivo_limite_habilidades(
            game, titular, "limite_habilidades", fuera_del_juego=False)
        if motivo_limite:
            return False, motivo_limite
        if not inst.zona.en_juego:
            motivo_limite = _motivo_limite_habilidades(
                game, titular, "limite_habilidades_fuera_del_juego",
                fuera_del_juego=True)
            if motivo_limite:
                return False, motivo_limite

    # #045 Libro de Enoc: los jugadores no pueden utilizar habilidades de
    # cartas que estan en su Cementerio o Destierro, a menos que Barajen una
    # carta de su mano. El "a menos que" se cobra al declarar; esta consulta
    # es pura y solo decide si existe una via legal.
    if inst.zona in (Zone.CEMENTERIO, Zone.DESTIERRO):
        # El permiso "como si la controlaras" se comprueba contra la Mano
        # del efectivo activador, que es quien pagará el Paso B.
        paga = inst.jugador_de_juego if quien_activa is None else quien_activa
        veto = game.prohibicion_activar_desde_zona(paga, inst.zona)
        if veto is not None:
            return False, veto[1]
    return True, ""


def _motivo_limite_habilidades(
    game: "Game", jugador: int, prohibe: str, *, fuera_del_juego: bool,
) -> str:
    """Motivo si ``jugador`` agoto el cupo ``prohibe`` de este turno, o ``""``.

    El cupo es el minimo entre las restricciones activas (DAR 7.4: la
    restriccion es el efecto en negativo) y se compara con el contador global
    del turno (``Game.activaciones_de_jugador``). PURA.
    """
    for r in restricciones_sobre_jugador(game, jugador, prohibe):
        n = r.n
        if type(n) is not int or n < 0:
            continue
        usadas = game.activaciones_de_jugador(
            jugador, fuera_del_juego=fuera_del_juego)
        if usadas >= n:
            return (f"el jugador ya utilizó {usadas} habilidades este turno "
                    f"(máximo {n}): {_motivo(game, r)}")
    return ""


def limite_busquedas_turno(game: "Game", jugador: int) -> int | None:
    """Máximo de cartas que ``jugador`` puede buscar por efectos este turno.

    #262 Terminal P-12: «los jugadores sólo pueden buscar hasta dos cartas por
    efectos». ``None`` = sin límite. Con varias restricciones prevalece la más
    estricta (DAR 7.4). PURA.
    """
    limite: int | None = None
    for r in restricciones_sobre_jugador(game, jugador, "limite_busquedas"):
        if type(r.n) is int and r.n >= 0 and (limite is None or r.n < limite):
            limite = r.n
    return limite


def limite_barajadas_cementerio(game: "Game", jugador: int) -> int | None:
    """Maximo de cartas que ``jugador`` puede Barajar desde Cementerios por turno.

    F5 (#1050 Lobos de los Carpatos): ?los jugadores solo pueden Barajar hasta
    tres cartas de los Cementerios por turno?. ``None`` = sin limite. Con
    varias restricciones prevalece la mas estricta (DAR 7.4). PURA.
    """
    limite: int | None = None
    for r in restricciones_sobre_jugador(
            game, jugador, "limite_barajadas_cementerio"):
        if type(r.n) is int and r.n >= 0 and (limite is None or r.n < limite):
            limite = r.n
    return limite


def fonda_protege_castillo(game: "Game", dueno: int, actor: int | None) -> bool:
    """#2250: solo efectos del oponente contra el Castillo protegido."""
    if type(actor) is not int or actor == dueno:
        return False
    return any(r.clave == "restr:fonda_protege_castillo" and r.alcance == "controlador"
               and r.n == 0 for r in restricciones_sobre_jugador(
                   game, dueno, "limite_botar_desterrar_castillo"))

def limite_botar_desterrar_castillo(game: "Game") -> int | None:
    """Maximo de cartas que pueden salir de CADA Castillo por Botar/Desterrar.

    F5 lote 124: #1099 Senal de la Bestia (10, efecto temporal del turno) y
    #1212 Pan de Muerto (15, restriccion continua mientras esta en juego).
    ``None`` = sin limite. No lleva jugador: el texto no distingue quien Bota o
    Destierra, solo el Castillo de origen. Con varias fuentes prevalece la mas
    estricta (DAR 7.4). PURA.
    """
    limite: int | None = None
    for r in restricciones_activas(game):
        if (r.prohibe != "limite_botar_desterrar_castillo"
                or r.clave == "restr:fonda_protege_castillo"):
            continue
        if type(r.n) is int and r.n >= 0 and (limite is None or r.n < limite):
            limite = r.n
    st = game.state
    for entrada in st.limites_botar_desterrar_castillo:
        if st.turno >= int(entrada.get("hasta_turno", 0)):
            continue
        n = int(entrada.get("n", 0))
        if n >= 0 and (limite is None or n < limite):
            limite = n
    return limite


def limite_jugadas_por_tipo(
    game: "Game", *, jugador: int | None = None, tipo: str | None = None,
) -> int | None:
    """Maximo de cartas jugadas del tipo indicado por turno/Vigilia. PURA.

    Admite topes globales (sin ``jugador`` ni ``tipo_carta``) y topes
    acotados por jugador, tipo de carta y/o ``duracion="esta_vigilia"``.
    Con varios topes aplicables prevalece el mas estricto (DAR 7.4).
    """
    from .timing import FASE_DE_TP

    limite: int | None = None
    st = game.state
    def _norm_t(v: str) -> str:
        return (str(v).strip().casefold()
                .replace("á", "a").replace("é", "e").replace("í", "i")
                .replace("ó", "o").replace("ú", "u"))
    tipo_norm = _norm_t(tipo) if tipo is not None else None
    for entrada in st.limites_jugadas_por_tipo:
        if entrada.get("duracion") == "esta_vigilia":
            if (st.turno != int(entrada.get("turno", -1))
                    or FASE_DE_TP.get(st.tp, "").casefold() != "vigilia"):
                continue
        elif not (int(entrada.get("desde_turno", 0)) <= st.turno
                  < int(entrada.get("hasta_turno", 0))):
            continue
        jug_e = entrada.get("jugador")
        if jug_e is not None:
            if jugador is None or jug_e != jugador:
                continue
        tipo_e = entrada.get("tipo_carta")
        if tipo_e is not None:
            if tipo_norm is None or _norm_t(tipo_e) != tipo_norm:
                continue
        n = int(entrada.get("n", 0))
        if n >= 0 and (limite is None or n < limite):
            limite = n
    if jugador is not None:
        for r in restricciones_sobre_jugador(game, jugador, "limite_jugadas_tipo"):
            r_tipo = getattr(r, "tipo_carta", "") or ""
            if r_tipo:
                if tipo_norm is None or _norm_t(r_tipo) != tipo_norm:
                    continue
            rn = getattr(r, "n", None)
            if type(rn) is int and rn >= 0 and (limite is None or rn < limite):
                limite = rn
    return limite


def peajes_jugar_por_tipo(
    game: "Game", tipo: str | None = None, *, jugador: int | None = None,
) -> list[dict]:
    """Peajes temporales para jugar cartas del ``tipo`` indicado. PURA.

    F5 lote 127 (#1201 Baobhan-Sith): cada entrada vive en el ESTADO y alcanza
    a los dos jugadores; ``tipo=None`` devuelve todos los vigentes. La vigencia
    se mide con el turno global, igual que el resto de efectos temporales.

    F4 edicion 168 (#2075 Cruzar la Cordillera): admite tambien entradas con
    ``tipo="cualquiera"`` y ``mismo_tipo_n`` (peaje si el jugador ya jugo al
    menos ``mismo_tipo_n`` cartas de ese mismo tipo en el turno) y entradas con
    ``expira_fin_turno=True`` (vigentes hasta el paso c del turno ``hasta_turno``).
    """
    st = game.state
    salida: list[dict] = []
    for entrada in st.peajes_jugar_por_tipo:
        # El peaje se atribuye al controlador cuando nació el efecto,
        # no al poseedor actual de una fuente movida o sin habilidad.
        if (jugador in (0,1) and entrada.get("controlador") == st.rival(jugador)
                and game.jugador_protegido(jugador)):
            continue
        hasta = int(entrada.get("hasta_turno", 0))
        if entrada.get("expira_fin_turno"):
            if st.turno > hasta:
                continue
        else:
            if st.turno >= hasta:
                continue
        tipo_entrada = str(entrada.get("tipo", ""))
        if tipo is not None and tipo_entrada != "cualquiera" and tipo_entrada != tipo:
            continue
        umbral = entrada.get("mismo_tipo_n")
        if umbral is not None and tipo is not None and jugador is not None:
            usadas = st.contar_historial(
                jugador, "este", "jugada", tipos=(tipo,))
            if usadas < int(umbral):
                continue
        salida.append(entrada)
    return salida


def limites_salidas_aliados_por_efecto(game: "Game") -> dict[int, int]:
    """#1089 Plaga Inmunda: tope de Aliados que pueden salir por efecto oponente.

    Devuelve ``{controlador: n}``. El controlador es el de la fuente de la
    restriccion (la Plaga), porque el texto protege «los Aliados que controles»
    frente a efectos del oponente. Con varias Plagas del mismo controlador
    prevalece el tope mas estricto. PURA.
    """
    salida: dict[int, int] = {}
    for r in restricciones_activas(game):
        if r.prohibe != "limite_salidas_aliados_por_efecto":
            continue
        n = r.n
        if type(n) is not int or n < 0:
            continue
        fuente = None
        if type(getattr(r, "fuente_uid", None)) is int:
            fuente = game._buscar_instancia(r.fuente_uid)
        if fuente is None:
            continue
        controlador = fuente.jugador_de_juego
        if controlador is None:
            controlador = fuente.owner
        if controlador is None:
            continue
        actual = salida.get(controlador)
        if actual is None or n < actual:
            salida[controlador] = n
    return salida


def _jugador_controla_aliados(game: "Game", jugador: int) -> bool:
    from .cards import CardType

    for c in cartas_en_juego_de(game, jugador):
        if game.state.tipo_efectivo(c) is CardType.ALIADO:
            return True
    return False


def permite_poner_oro_desde_cementerio(game: "Game", jugador: int) -> bool:
    """?Alguna carta en juego permite al jugador poner Oros desde su Cementerio?"""
    for aura in auras_de(game, jugador, registrar=False):
        if getattr(aura, "permite_oro_cementerio", False):
            return True
    return False


def prohibe_oros_sin_aliados(game: "Game", jugador: int) -> bool:
    """?Alguna carta en juego impone ?sus Oros no disparan si no hay Aliados??"""
    for j in game.state.jugadores:
        for aura in auras_de(game, j.indice, registrar=False):
            if getattr(aura, "prohibe_oros_sin_aliados", False):
                return not _jugador_controla_aliados(game, jugador)
    return False


def puede_disparar_habilidades(
    game: "Game", inst: "CardInst", evento: str | None = None,
) -> tuple[bool, str]:
    """Si ``inst`` puede disparar sus habilidades DISPARADAS ahora mismo.

    Deliberadamente NO consulta las restricciones que prohiben activar. Son
    cosas distintas: un Oro bajo el Bandido Egipcio no puede activar su
    "una vez en tu turno", pero su "cuando entra en juego" sigue disparando.

    Una carta SIN habilidad (F3 etapa 1) no dispara ninguna: aqui si se
    consulta ``silenciada``. Las disparadas ya capturadas al producirse el
    evento siguen resolviendose (ECL-008 D1): lo consultan los capturadores, no
    la resolucion.
    """
    if silenciada(game, inst):
        return False, _motivo_silencio(game, inst)
    # #107 Tercer Sello: «si tienen Fuerza 0 no pueden disparar sus
    # habilidades». Es una regla GLOBAL temporal, no una restriccion de una
    # carta, asi que se comprueba aqui y no en ``restricciones_sobre``. Va
    # DESPUES del silencio (sin habilidad no hay nada que disparar) y antes de
    # las restricciones, para que el motivo del log sea el mas informativo.
    motivo_fuerza = motivo_sin_disparo_por_fuerza(game, inst)
    if motivo_fuerza:
        return False, motivo_fuerza
    from .cards import CardType

    # FAQ Libertadores Hiva: "sus Oros" = Oros controlados en juego.
    # Una habilidad desde Mano/Cementerio no queda restringida por Hiva;
    # las demas restricciones de disparo se comprueban normalmente.
    if (inst.zona.en_juego
            and game.state.tipo_efectivo(inst) is CardType.ORO
            and prohibe_oros_sin_aliados(
                game, inst.controller if inst.controller is not None
                else inst.owner)):
        return False, "oro_sin_aliados_no_dispara"
    for r in restricciones_sobre(game, inst, "disparar"):
        if r.otra_copia and not _controla_otra_copia(game, inst):
            continue
        acotado = str(getattr(r, "solo_evento", "") or "")
        if acotado and (evento is None
                        or evento not in acotado.split("|")):
            continue
        return False, _motivo(game, r)
    return True, ""



def puede_declarar_ataque(game: "Game", jugador: int) -> tuple[bool, str]:
    """¿Puede ``jugador`` declarar ataque? («el oponente no puede atacar»)."""
    for r in restricciones_sobre_jugador(game, jugador, "atacar"):
        return False, _motivo(game, r)
    return True, ""


def limite_atacantes(game: "Game", jugador: int) -> int | None:
    """Maximo de Aliados con los que ``jugador`` puede declarar ataque.

    ``None`` = sin limite. Con varias restricciones prevalece la mas estricta
    (DAR 7.4: la restriccion es el efecto en negativo).
    """
    limite: int | None = None
    for r in restricciones_sobre_jugador(game, jugador, "limite_atacantes"):
        valor = r.n
        if r.contar:
            from .efectos import contar_en_juego

            valor = contar_en_juego(game, jugador, r.contar)
        if type(valor) is int and valor >= 0 and (
                limite is None or valor < limite):
            limite = valor
    return limite


def limite_agrupaciones(game: "Game", jugador: int) -> int | None:
    """Máximo de cartas que ``jugador`` puede agrupar por turno.

    ``None`` = sin límite. Con varias restricciones prevalece la más estricta.
    """
    limite: int | None = None
    for r in restricciones_sobre_jugador(game, jugador, "limite_agrupaciones"):
        valor = r.n
        if type(valor) is int and valor >= 0 and (
                limite is None or valor < limite):
            limite = valor
    return limite


def peaje_atacar_botar(game: "Game", inst: "CardInst") -> int:
    """Cartas del tope del Castillo que hay que Botar para atacar con ``inst``.

    F4 edicion 168 (#2249 Terremoto). Suma todos los peajes vigentes sobre la
    copia exacta ``(uid, identidad_copia)``. PURA.
    """
    st = game.state
    ident = st.identidad_copia(inst)
    total = 0
    for entrada in getattr(st, "peajes_atacar", ()):
        if entrada.get("uid") != inst.uid:
            continue
        if entrada.get("identidad") != ident:
            continue
        if entrada.get("accion") != "botar":
            continue
        hasta = entrada.get("hasta_turno")
        if hasta is not None and st.turno >= int(hasta):
            continue
        n = entrada.get("n", 0)
        if type(n) is int and n > 0:
            total += n
    return total



def puede_atacar_con(game: "Game", inst: "CardInst") -> tuple[bool, str]:
    """¿Puede este Aliado atacar? (restricciones ``atacar`` sobre cartas)."""
    if prohibido_atacar(game, inst):
        return False, "no puede ser declarado atacante este turno"
    st = game.state
    if getattr(st, "protecciones_linea_ataque", None):
        ctrl_atq = inst.controller if inst.controller is not None else inst.owner
        f_atq = game.fuerza_efectiva(inst)
        for _pr in st.protecciones_linea_ataque:
            if _pr.get("dueno_efecto") == ctrl_atq:
                continue
            if _pr.get("duracion") == "proximo_turno":
                if (st.turno > int(_pr.get("turno_activacion", -1))
                        and st.turno_de == _pr.get("dueno_efecto")):
                    continue
            elif st.turno > int(_pr.get("hasta_turno", -1)):
                continue
            _ref = game._buscar_instancia(_pr.get("uid"))
            if (_ref is not None and _ref.zona.en_juego
                    and _ref.identidad_copia is not None
                    and _pr.get("identidad_copia")==_ref.identidad_copia
                    and _ref.zona is not Zone.LINEA_ATAQUE
                    and f_atq > game.fuerza_efectiva(_ref)):
                return False, "no puede atacar con Aliados de mayor Fuerza que el Aliado protegido"
    for r in restricciones_sobre(game, inst, "atacar_coste_hasta_contar"):
        controlador = (inst.controller if inst.controller is not None
                       else inst.owner)
        if controlador is None:
            continue
        from .efectos import contar_en_juego

        limite = contar_en_juego(game, controlador, r.contar)
        coste = game.state.definicion_efectiva(inst).coste_oro
        if type(coste) is int and coste <= limite:
            return False, _motivo(game, r)
    for r in restricciones_sobre(game, inst, "atacar"):
        return False, _motivo(game, r)
    botar_n = peaje_atacar_botar(game, inst)
    if botar_n > 0:
        from .costes import Coste, puede_pagar_accion

        controlador = (inst.controller if inst.controller is not None
                       else inst.owner)
        ok_peaje, motivo_peaje = puede_pagar_accion(
            game, controlador, Coste(accion="botar", n=botar_n), fuente=inst)
        if not ok_peaje:
            return False, (
                f"no puedes pagar el coste de Botar ({botar_n}) para atacar "
                f"con este Aliado: {motivo_peaje}"
            )
    return True, ""


def prohibido_atacar(game: "Game", inst: "CardInst") -> bool:
    """¿Una prohibición temporal impide declarar atacante a ``inst``? PURA.

    F4 edicion 168 (#2092 Ambrosio O'Higgins). La entrada caduca cuando el
    contador de turno supera su ``hasta_turno``.
    """
    st = game.state
    for entrada in getattr(st, "prohibiciones_atacar", ()):
        if entrada.get("uid") != inst.uid:
            continue
        f_uid = entrada.get("fuente_uid")
        if f_uid is not None:
            f_inst = game._buscar_instancia(f_uid)
            if f_inst is None or not f_inst.zona.en_juego:
                continue
            if "presencia_fuente" in entrada and (
                    f_inst.orden_entrada != entrada["presencia_fuente"]
                    or inst.orden_entrada != entrada["presencia_blanco"]):
                continue
        hasta = entrada.get("hasta_turno")
        if hasta is not None and st.turno > hasta:
            continue
        return True
    return False


def no_destruido_al_bloquear(game: "Game", inst: "CardInst") -> bool:
    """¿Alguna continua impide que ``inst`` sea Destruido al bloquear? PURA.

    F4 edicion 168 (#2206 Patria Vieja). El bloqueador no se destruye por la
    comparacion de Fuerzas, pero el atacante si puede serlo con normalidad.
    """
    for a in auras_que_afectan(game, inst, registrar=False):
        if a.no_destruido_al_bloquear:
            return True
    return False


def puede_bloquear_con(game: "Game", inst: "CardInst") -> tuple[bool, str]:
    """¿Puede este Aliado bloquear? (restricciones ``bloquear``)."""
    for entrada in getattr(game.state, "prohibiciones_bloquear", ()):
        if entrada.get("uid") != inst.uid:
            continue
        f_uid = entrada.get("fuente_uid")
        if f_uid is not None:
            f_inst = game._buscar_instancia(f_uid)
            if f_inst is None or not f_inst.zona.en_juego:
                continue
            if "presencia_fuente" in entrada and (
                    f_inst.orden_entrada != entrada["presencia_fuente"]
                    or inst.orden_entrada != entrada["presencia_blanco"]):
                continue
        hasta = entrada.get("hasta_turno")
        if hasta is not None and game.state.turno > hasta:
            continue
        return False, "este Aliado no puede bloquear"
    for r in restricciones_sobre(game, inst, "bloquear"):
        return False, _motivo(game, r)
    return True, ""


def cupo_peaje_poner_aliado_destierro_castillo(game, jugador: int, n: int) -> bool:
    # Pan/Señal affect Botar AND Desterrar; Duelo Mágico solo Botar is excluded.
    if n<=0:return True
    tope=limite_botar_desterrar_castillo(game)
    return tope is None or (game.state.jugadores[jugador].botadas_desterradas_castillo_este_turno+n<=tope)

def peaje_poner_aliado_destierro_castillo(
    game: "Game", jugador: int, inst: "CardInst",
    *, conversion: dict | None = None,
) -> int:
    """Cartas del tope del Castillo a Desterrar para poner ``inst`` en juego.

    F4 edicion 168 (#2052 Pihuchen): «Para poner Aliados de coste 2 o menos en
    juego, los jugadores deben Desterrar dos cartas del tope de su Castillo».
    Acumulable por instancia en juego; evalua coste impreso <= 2 (o coste
    explicito de la conversion). Oros sin coste (=None) excluidos. PURA.
    """
    from .cards import CardType as _CT

    if inst.def_id < 0:
        return 0
    d_imp = game.db.get(inst.def_id)
    if isinstance(conversion, dict) and conversion.get("a"):
        tipo_dest = str(conversion["a"]).strip().casefold()
        if tipo_dest == "mismo_tipo":
            if game.state.tipo_efectivo(inst) is not _CT.ALIADO:
                return 0
        elif tipo_dest != "aliado":
            return 0
        c_ent = (conversion.get("coste")
                 if type(conversion.get("coste")) is int
                 else d_imp.coste_oro)
    else:
        if d_imp.tipo is not _CT.ALIADO:
            return 0
        c_ent = d_imp.coste_oro
    if type(c_ent) is not int or c_ent > 2:
        return 0
    total = 0
    for r in restricciones_sobre_jugador(
            game, jugador, "poner_aliado_coste_2_o_menos"):
        esc = getattr(r, "escape", None) or {}
        n = esc.get("n", 2)
        if type(n) is int and n > 0:
            total += n
    return total



def puede_jugar_carta(game: "Game", jugador: int,
                      inst: "CardInst", *,
                      sin_coste: bool = False) -> tuple[bool, str]:
    """¿Puede ``jugador`` jugar la carta ``inst``? (restricciones ``jugar``).

    El ``filtro`` de la restriccion describe las cartas vetadas (tipo, nombre,
    coste...). Sin filtro se veta jugar cualquier carta («no puedes jugar
    cartas»). Es una consulta pura.
    """
    # #160 Mártires: «no se pueden ... jugar cartas por el resto de la Batalla
    # Mitológica» es una prohibición global de fase, no una restricción de una
    # carta; se consulta aquí para que cubra TODAS las vías de jugar. #135 usa
    # la misma consulta con la ventana «por el resto del turno».
    motivo_global = prohibicion_global(game, jugador, "jugar", inst)
    if motivo_global:
        return False, motivo_global
    # D.REST2 (#204 Túnel de Madriguera): «Sólo puedes jugarlo si controlas
    # dos o más Aliados y/o Tótems». La condicion es de la PROPIA carta que se
    # juega, no de una fuente en juego: por eso viaja en su entrada y no como
    # restriccion (una restriccion solo rige mientras su fuente esta en juego,
    # y aqui la carta esta en la Mano). Se evalua en todas las vias de jugar.
    entrada_carta = game.habilidades.get(inst.def_id) or {}
    if entrada_carta.get("solo_desde_mano") and inst.zona is not Zone.MANO:
        return False, "esta carta solo puede ser jugada desde tu mano"
    if entrada_carta.get("solo_pagando_coste") and sin_coste:
        return False, "esta carta solo puede ser jugada pagando su coste"
    if entrada_carta.get("unica_en_juego"):
        # F4 edicion 168 (#2184/#2020/#2125): ?No puedes controlar mas copias
        # de esta carta?. Se impide JUGARLA mientras ya controles otra copia
        # (mismo def_id) en juego. Las copias creadas por efectos no pasan por
        # esta consulta; el texto se refiere a la accion de jugar.
        for otra in cartas_en_juego_de(game, jugador):
            if otra is not inst and otra.def_id == inst.def_id:
                return False, "no puedes controlar mas copias de esta carta"
    condicion_jugar = entrada_carta.get(
        "condicion_jugar")
    if condicion_jugar is not None:
        from . import condiciones as COND

        if not COND.evaluar(game, jugador, condicion_jugar, fuente=inst):
            return False, "no cumple la condicion para jugar la carta"
    for r in restricciones_sobre_jugador(game, jugador, "jugar"):
        if r.filtro and not cumple_filtro(game, inst, r.filtro):
            continue
        return False, _motivo(game, r)
    # F5 lote 126 (#1086 Hostias Consagradas): si el jugador ya jugó N cartas
    # del mismo tipo este turno, la restricción exige Barajar una carta de su
    # Mano. ``puede_jugar_carta`` sigue siendo pura: solo comprueba que el
    # escape sea pagable; el pago se hace en el Paso B.
    tipo = game.state.tipo_historial(inst)
    aplicables = []
    for r in game._restricciones_jugar_mismo_tipo(jugador, inst):
        umbral = r.n if type(r.n) is int else 1
        usadas = game.state.contar_historial(
            jugador, "este", "jugada", tipos=(tipo,))
        if usadas < umbral:
            continue
        aplicables.append(r)
    # F5 lote 127 (#1201 Baobhan-Sith): el peaje temporal del tipo nombrado se
    # valida JUNTO con los de #1086. Si se validaran por separado, dos peajes
    # que exigen cartas distintas podrian declarar legal una jugada que el
    # cobro del Paso B no puede completar (p. ej. una sola carta en la Mano).
    aplicables.extend(peajes_jugar_por_tipo(game, tipo, jugador=jugador))
    if (aplicables
            and not game._escape_jugar_disponible(jugador, inst, aplicables)):
        primero = aplicables[0]
        if isinstance(primero, dict):
            detalle = "tipo de carta nombrado"
        else:
            detalle = str(getattr(primero, "texto", "") or _motivo(
                game, primero))
        return False, (
            f"no puedes pagar el peaje para jugar esa carta: {detalle}")
    # Tope temporal de cartas jugadas por tipo (global o acotado).
    limite_tipo = limite_jugadas_por_tipo(game, jugador=jugador, tipo=tipo)
    if limite_tipo is not None:
        usadas_tipo = game.state.contar_historial(
            jugador, "este", "jugada", tipos=(tipo,))
        if usadas_tipo >= limite_tipo:
            return False, (
                f"los jugadores solo pueden jugar {limite_tipo} carta(s) de "
                f"cada tipo por turno (ya jugadas: {usadas_tipo})")
    if sin_coste:
        for _j in (0, 1):
            for _fuente in cartas_en_juego_de(game, _j):
                _ent = game.habilidades.get(_fuente.def_id) or {}
                _lim = _ent.get("limite_jugadas_sin_coste")
                if type(_lim) is int and _lim >= 1 and not silenciada(game, _fuente):
                    _usadas_sc = game.state.contar_historial(
                        jugador, "este", "jugada_sin_coste")
                    if _usadas_sc >= _lim:
                        return False, (
                            f"no se puede jugar más de {_lim} carta(s) sin "
                            f"pagar su coste por turno (ya jugadas: {_usadas_sc})")
    for _j in (0, 1):
        for _fuente in cartas_en_juego_de(game, _j):
            _ent = game.habilidades.get(_fuente.def_id) or {}
            _lim_c = _ent.get("limite_jugadas_condicion")
            if not isinstance(_lim_c, dict) or silenciada(game, _fuente):
                continue
            _alc = str(_lim_c.get("alcance", "ambos")).casefold()
            if _alc == "propio" and _j != jugador:
                continue
            if _alc == "oponente" and _j == jugador:
                continue
            _cmax = _lim_c.get("coste_max")
            _inc_sc = bool(_lim_c.get("incluye_sin_coste", False))
            _n_max = int(_lim_c.get("n", 0))
            if _n_max <= 0:
                continue
            _d_inst = game.state.definicion_efectiva(inst)
            _co_imp = _d_inst.coste_oro
            _aplica_esta = (
                (_cmax is not None and type(_co_imp) is int and _co_imp <= int(_cmax))
                or (_inc_sc and sin_coste)
            )
            if not _aplica_esta:
                continue
            _usadas_c = 0
            _st_h = game.state
            _regs = [r for r in _st_h.jugadores[jugador].historial if r.turno == _st_h.turno]
            _uids_sc = {r.uid for r in _regs if r.evento == "jugada_sin_coste"}
            for _r in _regs:
                if _r.evento == "jugada":
                    _co_r = getattr(_r, "coste", None)
                    if (_cmax is not None and type(_co_r) is int and _co_r <= int(_cmax)) or (_inc_sc and _r.uid in _uids_sc):
                        _usadas_c += 1
            if _usadas_c >= _n_max:
                return False, f"no se puede jugar más de {_n_max} carta(s) de coste <= {_cmax} o sin pagar su coste por turno"
    # D.NOMBRAR N2: «esa carta no puede ser jugada hasta tu próximo turno»
    # (#007/#048) / «tu oponente no puede jugar cartas con ese nombre durante
    # su próximo turno» (#210).
    prohibida, fuente = game.jugada_prohibida_por_nombre(jugador, inst)
    if prohibida:
        nombre = game.state.nombre_de(inst)
        de = (game.state.nombre_de(fuente)
              if fuente is not None else "?")
        return False, (
            f"carta nombrada ({nombre}): no puede jugarse hasta que caduque "
            f"el nombrado de {de}")
    # F4 edicion 168 (#2146 Huaso Bueras): «no se puede jugar cartas de ese
    # coste hasta tu próximo turno». Aplica a ambos jugadores (D15) evaluando
    # estrictamente el COSTE IMPRESO (DAR 08_glosario.md:473-474).
    if inst.def_id >= 0:
        from .cards import CardType as _CT

        if game.state.tipo_efectivo(inst) is not _CT.ORO:
            d_imp = game.db.get(inst.def_id)
            coste_imp = d_imp.coste_oro
            if type(coste_imp) is int:
                for entrada in getattr(game.state, "prohibiciones_jugar_coste", ()):
                    hasta = entrada.get("hasta_turno")
                    if hasta is not None and game.state.turno >= int(hasta):
                        continue
                    if entrada.get("coste") == coste_imp:
                        return False, (
                            f"no se puede jugar cartas de coste {coste_imp} "
                            "hasta el proximo turno"
                        )
    # F4 edicion 168 (#2052 Pihuchen): peaje de Desterrar N del tope del
    # Castillo al poner Aliados de coste impreso <= 2 en juego.
    peaje_pihuchen = peaje_poner_aliado_destierro_castillo(game, jugador, inst)
    if peaje_pihuchen > 0:
        if not cupo_peaje_poner_aliado_destierro_castillo(game,jugador,peaje_pihuchen):
            return False,"cupo de Botar/Desterrar insuficiente para pagar peaje Pihuchen"
        from .costes import Coste, puede_pagar_accion

        ok_pih, mot_pih = puede_pagar_accion(
            game, jugador,
            Coste(accion="desterrar", zona=Zone.CASTILLO, n=peaje_pihuchen),
            fuente=inst,
        )
        if not ok_pih:
            return False, (
                f"no puedes Desterrar {peaje_pihuchen} carta(s) del tope de "
                f"tu Castillo para poner ese Aliado en juego: {mot_pih}"
            )
    # F4 edicion 168 (#2237 Behemot): «Solo se puede jugar un Talisman en la
    # Vigilia» (1 por jugador en Fase de Vigilia, DAR 08:230-232/468-470).
    if tipo == "talisman":
        from .timing import TP as _TP_BEH

        if game.state.tp in (
                _TP_BEH.INICIO_DE_VIGILIA, _TP_BEH.PONER_ORO,
                _TP_BEH.VIGILIA_LIBRE):
            lim_v = [
                r for r in restricciones_sobre_jugador(
                    game, jugador, "limite_talismanes_vigilia")
            ]
            if lim_v:
                tope_v = min(
                    (r.n if type(r.n) is int and r.n >= 0 else 1)
                    for r in lim_v
                )
                usadas_v = game.state.jugadores[
                    jugador].talismanes_jugados_en_vigilia
                if usadas_v >= tope_v:
                    return False, (
                        f"solo se puede jugar {tope_v} Talisman(es) en la "
                        f"Vigilia (ya jugados: {usadas_v})"
                    )
    # F4 lote O (#282 Guerrillero Rodriguez, AMB-194): "Las cartas solo pueden
    # ser puestas en juego desde la mano de su dueno". La mitad "fuera de la
    # Mano" la cubren los vetos `jugar_desde_zona`; la mitad "de su dueno" se
    # comprueba sobre la Mano que contiene la copia, no sobre el jugador que
    # la está declarando con un permiso. FAQ Envidia: una carta anulada
    # que nunca salió de la Mano de su dueño puede volver a jugarse bajo
    # control oponente. La acción ordinaria sigue exigiendo su propia Mano.
    if (inst.zona is Zone.MANO
            and not any(c is inst for c in game.state.jugadores[inst.owner].mano)
            and restricciones_sobre_jugador(game, jugador, "jugar_desde_zona")):
        return False, ("solo puede ponerse en juego desde la Mano de su dueno "
                       "(restriccion jugar_desde_zona)")
    return True, ""


_CLAVES_NO_GANAR = ("ganar_habilidad", "ganar_habilidades",
                    "no_puede_ganar_habilidades")


def _hay_fuentes_no_ganar(game: "Game") -> bool:
    """Filtro de rendimiento: alguna carta activa declara no-ganar."""
    version = getattr(game.state, "_armas_version", 0)
    declaradas = getattr(game, "restricciones_declaradas", None) or {}
    clave_cache = (
        version, id(declaradas), len(declaradas),
        sum(len(v) for v in declaradas.values()
            if isinstance(v, (list, tuple))),
    )
    cache = game.__dict__.get("_cache_fuentes_no_ganar")
    if cache is not None and cache[0] == clave_cache:
        return cache[1]
    fuentes = list(cartas_en_juego_de_ambos(game))
    for jugador in game.state.jugadores:
        fuentes += list(jugador.zona(Zone.CEMENTERIO))
    hay = False
    for inst in fuentes:
        decls = declaradas.get(inst.def_id, ())
        if inst.efectos_temporales:
            extra = declaraciones_concedidas(inst, "restricciones")
            if extra:
                decls = list(decls) + extra
        for decl in decls:
            if str(getattr(decl, "prohibe", "") or "") in _CLAVES_NO_GANAR:
                hay = True
                break
        if hay:
            break
    game._cache_fuentes_no_ganar = (clave_cache, hay)
    return hay


def prohibe_ganar_habilidades(game: "Game", inst: "CardInst") -> bool:
    """¿Tiene ``inst`` una restricción activa «no puede ganar habilidades»?

    Es una operación distinta de «no puede perder». Bloquea concesiones
    nuevas (keywords o habilidades) pero no borra las impresas ni impide portar.
    """
    if not esta_en_juego(inst) or not _hay_fuentes_no_ganar(game):
        return False
    for clave in _CLAVES_NO_GANAR:
        if restricciones_sobre(game, inst, clave):
            return True
        if game.restricciones_que_afectan_a_si_misma(inst, clave):
            return True
    return False


def prohibido_por_verbo(game: "Game", inst: "CardInst",
                        prohibe: str, *,
                        fuente: "CardInst | None" = None,
                        controlador: int | None = None) -> bool:
    """Inmunidad por verbo declarada («no puede ser Desterrado/Destruido»).

    Solo protege cartas EN JUEGO: una continua normal no funciona fuera de la
    mesa (DAR 7.2/7.3). La excepción textual de D.CONTCEM (#140: «los Sello en
    tu Cementerio no pueden ser Desterrados») es una restricción con
    ``objetivo_zona`` explícita, que sí alcanza cartas fuera del juego.

    ``fuente``/``controlador`` permiten aplicar ``fuentes_bloqueadas`` cuando
    la restricción protege una carta fuera del juego y solo frente a ciertas
    fuentes (p. ej. «tu oponente no puede Desterrar Aliados con Exhumar de tu
    Cementerio», #1014). Sin esos datos, una restricción con
    ``fuentes_bloqueadas`` no protege: no se asume la fuente.
    ``prohibe`` es ``ser_desterrado``, ``ser_destruido``, ``ser_barajado``
    o ``ser_subido``.
    """
    if not esta_en_juego(inst):
        for r in restricciones_sobre(game, inst, prohibe):
            if not getattr(r, "objetivo_zona", ""):
                continue
            if (getattr(r, "fuentes_bloqueadas", "")
                    and not fuente_bloqueada(
                        game, r, fuente, inst.jugador_de_juego,
                        controlador=controlador)):
                continue
            return True
        from .zones import Zone as _Z
        from .cards import CardType as _CT
        if (prohibe == "ser_desterrado"
                and inst.zona is _Z.CEMENTERIO
                and game.state.tipo_efectivo(inst) is _CT.ALIADO
                and controlador is not None
                and controlador != inst.owner
                and game.state.permiso_liberar_esclavos(
                    inst.owner, game.state.cementerio_aliados_inmune_desterrar_rival_hasta_turno)):
            return True
        return False
    return bool(restricciones_sobre(game, inst, prohibe))


def es_inmune_fuera_del_juego(game: "Game", inst: "CardInst") -> bool:
    """D7.4: no puede ser afectado por habilidades de cartas fuera del juego.

    "Fuera del juego" es el Castillo (Mazo Castillo), el Cementerio, el Destierro
    y la Mano: zonas que no estan en juego (02_zonas.md:12). Y segun el default
    de D7.2, solo mientras ataca.
    """
    if silenciada(game, inst):
        return False
    for a in auras_que_afectan(game, inst):
        if not a.inmune_fuera_juego:
            continue
        if a.inmune_solo_atacando and not _atacando(game, inst):
            continue
        return True
    return False


def _atacando(game: "Game", inst: "CardInst") -> bool:
    """"mientras atacan" = la carta esta en la Linea de Ataque.

    No se usa un flag ``atacando`` en la carta porque el motor ya tiene el
    estado: declarar el ataque mueve la carta a LINEA_ATAQUE y guarda su uid en
    ``st.atacantes``. Un flag paralelo seria una segunda fuente de verdad sobre
    lo mismo, y las dos se separarian en cuanto un Aliado se moviera de linea a
    mitad de una resolucion.
    """
    from .zones import Zone

    return inst.zona is Zone.LINEA_ATAQUE


# ===================================================================
# PERDER LA HABILIDAD (F3 etapas 1 y 2; ECL-008; DAR 7.1, 7.4 y 7.7)
# ===================================================================
# «Perder la habilidad» se refiere a TODA la caja de texto (DAR 7.1): continuas,
# activadas, disparadas, keywords y habilidades concedidas. Es un estado
# DERIVADO que se recalcula entero en cada consulta (igual que las auras): no
# hay registro de cartas silenciadas que se pueda desincronizar.
#
# Fuentes de silencio:
#
# 1. Efecto de INSTANCIA con duracion (``EFECTO_SILENCIO``): el verbo
#    ``perder_habilidad`` (Tetramorfo, Azrael, Intervencion Divina) o «entra sin
#    habilidad» (Expulsar del Eden). Se purga al salir del juego (D13.4).
# 2. Nombre silenciado (``EFECTO_SILENCIO_NOMBRE``, Alicia #234): «en todas las
#    Zonas mientras este Aliado este en juego». Es un efecto de ETB con
#    duracion: sigue vigente aunque su fuente pierda la habilidad (ECL-008 §B).
# 3. Declaraciones CONTINUAS ``{"tipo": "silencia"}`` (Xanadu #202, Malleus
#    #191, el ejemplo de DAR 7.7). Solo actuan mientras su fuente tenga
#    habilidad, de modo que pueden formar un circulo; DAR 7.7 lo corta (abajo).
#
# «No puede perder su habilidad» (``{"tipo": "no_pierde_habilidad"}``, #046 en
# la Reserva) prevalece sobre las tres: DAR 7.4, entre ganar/perder y no poder
# perder, el negativo manda (interpretacion de ECL-008, confianza media).

@dataclass(frozen=True)
class _EstadoSilencio:
    """Cartas sin habilidad: UIDs de las que estan EN JUEGO y nombres silenciados."""

    uids: frozenset
    nombres: frozenset


def _motivo_silencio(game: "Game", inst: "CardInst") -> str:
    return f"{game.state.nombre_de(inst)} pierde su habilidad"


def _orden_entrada(game: "Game", uid: int) -> tuple:
    """Orden de entrada en juego (contador propio, ECL-013 Q2; el mas alto, el ultimo)."""
    inst = buscar_por_uid(game, uid)
    orden = inst.orden_entrada if inst is not None else None
    return (orden if orden is not None else 0, uid)


def _fuentes_silencio(game: "Game", en_juego: list) -> list:
    """``(carta, declaracion)`` de cada declaracion continua que silencia."""
    declaraciones = getattr(game, "continuas_declaradas", None) or {}
    salida = []
    for inst in en_juego:
        for decl in declaraciones.get(inst.def_id, ()):
            if getattr(decl, "silencia", False):
                salida.append((inst, decl))
    return salida


_NEGACION_TERMINAL = "restr:terminal_no_pierde_habilidad"


def _identidad_fuente_silencio(inst: "CardInst") -> tuple:
    # El orden de entrada se conserva si la fuente cambia entre líneas; no
    # se conserva si realmente sale del juego y vuelve como una nueva entrada.
    return inst.uid, inst.orden_entrada, inst.jugador_de_juego


def _aura_continua_silencio(inst: "CardInst", decl) -> Aura:
    return Aura(
        clave=decl.clave, fuente_uid=inst.uid,
        jugador=inst.jugador_de_juego, texto=decl.texto,
        ambito=decl.ambito, excluye_fuente=bool(decl.excluye_fuente),
        filtro=dict(decl.filtro or {}),
        zonas=tuple(getattr(decl, "zonas_alcance", ()) or ()),
    )


def silenciadores_terminal_en_pagado(game: "Game", inst: "CardInst") -> frozenset:
    """Fuentes continuas rivales que ya silencian a Terminal antes de agrupar.

    La negación no se estrena de nuevo por pasar de Pagado a Reserva. Esto
    no inventa un silencio de toda zona ni apaga la Terminal si deja de
    alcanzarla el efecto anterior. Una entrada desde fuera del juego no
    pasa por aquí y conserva su precedencia normal (FAQ Titanes, p. 5).
    """
    declaraciones = game.restricciones_declaradas.get(inst.def_id, ())
    if (inst.zona is not Zone.ORO_PAGADO
            or not any(d.clave == _NEGACION_TERMINAL for d in declaraciones)):
        return frozenset()
    estado = _estado_silencio(game)
    if inst.uid not in estado.uids:
        return frozenset()
    en_juego = cartas_en_juego_de_ambos(game)
    previo = game._silencio_hipotetico
    game._silencio_hipotetico = estado
    try:
        fuentes = set()
        for f, decl in _fuentes_silencio(game, en_juego):
            if (f.jugador_de_juego == inst.jugador_de_juego
                    or f.uid in estado.uids):
                continue
            zona_decl = str(getattr(decl, "zona", "") or "").casefold()
            if (zona_decl in ("reserva_oro", "reserva") and f.zona is not Zone.RESERVA_ORO
                    or zona_decl == "cementerio" and f.zona is not Zone.CEMENTERIO
                    or decl.ambito == "nombrada"):
                continue
            if not _cumple(game, f.jugador_de_juego, f.uid, decl.condiciones,
                           registrar=False):
                continue
            if (alcanza_aura(game, _aura_continua_silencio(f, decl), inst,
                             permitir_fuerza=True)
                    and inst.uid not in _protegidas(game, en_juego, estado,
                                                     fuente=f)):
                fuentes.add(_identidad_fuente_silencio(f))
        return frozenset(fuentes)
    finally:
        game._silencio_hipotetico = previo


def _defs_protegen_portador(game: "Game") -> frozenset:
    """``def_id`` con una continua ``no_pierde_habilidad`` de ambito portador.

    MD-PA C01/C02/C05. Se cachea por version del mapa: en una partida sin esas
    declaraciones el calculo de silencio no recorre todas las fuentes.
    """
    decl_map = getattr(game, "continuas_declaradas", None) or {}
    version = getattr(decl_map, "version", None)
    cache = game.__dict__.get("_cache_defs_prot_portador")
    if cache is not None and cache[0] is decl_map and cache[1] == version:
        return cache[2]
    defs = frozenset(
        def_id for def_id, decls in decl_map.items()
        for d in decls
        if getattr(d, "protege_habilidad", False)
        and getattr(d, "ambito", "") == "portador"
    )
    game._cache_defs_prot_portador = (decl_map, version, defs)
    return defs


def _protegidas(game: "Game", en_juego: list, estado=None,
                fuente: "CardInst | None" = None, *,
                controlador_fuente: int | None = None) -> frozenset:
    """UIDs que no pueden perder su habilidad ahora mismo.

    Reune las DOS formas generales de proteccion:
    * continuas con efecto `no_pierde_habilidad` (proteccion propia);
    * restricciones `prohibe: "perder_habilidad"` (tus Aliados no pueden
      perder su habilidad), con su zona, alcance, filtro y condiciones.

    `estado` es la hipotesis de silencio en curso: una fuente que ya no tiene
    habilidad no protege. PURA.
    """
    declaraciones = getattr(game, "continuas_declaradas", None) or {}
    from .cards import EFECTO_SILENCIO

    # MD-PA C01/C02/C05: una continua «el portador no puede perder su
    # habilidad» protege al Aliado que porta la fuente. Se precalcula una sola
    # vez por consulta para no convertir el calculo de silencio en O(n^2).
    protegidos_por_portador: set[int] = set()
    defs_portador = _defs_protegen_portador(game)
    for fuente_inst in (en_juego if defs_portador else ()):
        if fuente_inst.def_id not in defs_portador:
            continue
        if estado is not None:
            if fuente_inst.uid in estado.uids:
                continue
            if (estado.nombres
                    and game.state.nombre_de(fuente_inst) in estado.nombres):
                continue
        for decl in declaraciones.get(fuente_inst.def_id, ()):
            if (not getattr(decl, "protege_habilidad", False)
                    or getattr(decl, "ambito", "") != "portador"):
                continue
            if not _cumple(
                game, fuente_inst.jugador_de_juego, fuente_inst.uid,
                decl.condiciones, registrar=False,
            ):
                continue
            for objetivo in en_juego:
                if fuente_inst.uid in getattr(objetivo, "armas", ()):
                    protegidos_por_portador.add(objetivo.uid)

    uids = set()
    for inst in en_juego:
        # MD-PA F07: una conversion «sin habilidad» no es una perdida que la
        # proteccion pueda impedir; la caja queda vacia y la carta no debe
        # seguir presentando continuas. Se excluye de la proteccion.
        if any(
            e.clave == EFECTO_SILENCIO and e.datos.get("origen") == "conversion"
            for e in getattr(inst, "efectos_temporales", ())
        ):
            continue
        if inst.uid in protegidos_por_portador:
            uids.add(inst.uid)
            continue
        if estado is not None:
            if inst.uid in estado.uids:
                continue
            if estado.nombres and game.state.nombre_de(inst) in estado.nombres:
                continue
        for decl in (*declaraciones.get(inst.def_id, ()),
                     *declaraciones_concedidas(inst, "continuas")):
            if (getattr(decl, "protege_habilidad", False)
                    and getattr(decl, "ambito", "") != "portador"
                    and _cumple(
                        game, inst.jugador_de_juego, inst.uid,
                        decl.condiciones, registrar=False,
                    )):
                uids.add(inst.uid)
                break
        # Una restriccion con ``fuentes_bloqueadas`` solo protege frente a
        # las fuentes que cubre. Sin fuente conocida (estado derivado) no se
        # asume proteccion: ``fuente_bloqueada`` falla cerrado.
        for r in restricciones_sobre(game, inst, "perder_habilidad"):
            if (fuente is not None and r.clave == _NEGACION_TERMINAL
                    and r.fuente_uid == inst.uid
                    and _identidad_fuente_silencio(fuente) in
                        game.state._silenciadores_terminal_agrupada.get(inst.uid, ())):
                # Solo su propia negación contra una continua que ya sufría
                # en Pagado. Otras Terminal y otras protecciones se evalúan.
                continue
            if fuente is None and controlador_fuente is None:
                if str(getattr(r, "fuentes_bloqueadas", "") or ""):
                    continue
                uids.add(inst.uid)
                break
            controlador = inst.jugador_de_juego
            if controlador is None:
                controlador = inst.owner
            if fuente_bloqueada(game, r, fuente, controlador,
                                controlador=controlador_fuente):
                uids.add(inst.uid)
                break
    # Autoproteccion "en cualquier Zona": las continuas `no_pierde_habilidad`
    # con ambito de la propia fuente valen fuera del juego (#089 Abraham).
    for jugador in game.state.jugadores:
        for inst in jugador.todas():
            if inst.uid in uids:
                continue
            for decl in declaraciones.get(inst.def_id, ()):
                if (not getattr(decl, "protege_habilidad", False)
                        or decl.ambito not in ("fuente", "solo_fuente")):
                    continue
                if _cumple(game, inst.jugador_de_juego, inst.uid,
                           decl.condiciones, registrar=False):
                    uids.add(inst.uid)
                    break
    return frozenset(uids)


def unidades_oro(
    game: "Game", inst: "CardInst", *,
    filtro_oro: str = "", coste_impreso: int | None = None,
    accion_oro: str = "jugar_carta",
) -> int:
    """Cuántas unidades de Oro aporta ``inst`` al pagar un coste (PURA).

    F4 D.COSTE (#025/#065 Trono del Cielo): «cuenta como dos Oros para pagar el
    coste de una carta». No es un Oro VIRTUAL ni una copia de la carta: es la
    MISMA carta física aportando dos unidades al paquete de pago, así que el
    movimiento a Oro Pagado sigue siendo uno solo.

    F4 edicion 168 (#2082 Monitor Araucano): ``oro_como_dos`` admite filtros
    opcionales de contexto (``accion``, ``tipo_carta``, ``coste_min``) para
    restringir el Oro adicional a jugadas concretas (p. ej. Armas de coste 2+).

    Solo se consulta en la Reserva: es la única zona de la que se paga. La
    declaración es continua y condicional (``oro_como_dos``), de modo que se
    recalcula en cada consulta y desaparece al salir de la Reserva o al perder
    la habilidad. Sin declaración, un Oro vale 1.
    """
    if inst.zona is not Zone.RESERVA_ORO or inst.def_id < 0:
        return 1
    declaraciones = getattr(game, "continuas_declaradas", None) or {}
    total = 1
    for decl in declaraciones.get(inst.def_id, ()):
        for ef in getattr(decl, "efectos", ()):
            if not isinstance(ef, dict) or ef.get("tipo") != "oro_como_dos":
                continue
            valor = ef.get("valor", ef.get("n", 1))
            if type(valor) is not int or valor < 1:
                continue
            ef_accion = ef.get("accion")
            if ef_accion is not None and accion_oro != ef_accion:
                continue
            ef_tipo = ef.get("tipo_carta")
            if ef_tipo is not None and filtro_oro != ef_tipo:
                continue
            ef_coste_min = ef.get("coste_min")
            if ef_coste_min is not None and (
                    type(coste_impreso) is not int
                    or coste_impreso < ef_coste_min):
                continue
            if silenciada(game, inst):
                return 1
            if _cumple(game, inst.jugador_de_juego, inst.uid,
                       decl.condiciones, registrar=False):
                total += valor
    return total



def _nombre_elegido(inst: "CardInst") -> str | None:
    from .cards import EFECTO_NOMBRE_ELEGIDO

    nombre = None
    for e in inst.efectos_temporales:
        if e.clave == EFECTO_NOMBRE_ELEGIDO:
            nombre = e.datos.get("nombre", nombre)
    return nombre


def _cerrar(game: "Game", uids: set, nombres: set, en_juego: list,
            protegidas: frozenset, nombres_juego: frozenset = frozenset()
            ) -> _EstadoSilencio:
    """Anade las cartas en juego cuyo nombre esta silenciado y quita las protegidas.

    ``nombres`` (Alicia) alcanza a todas las Zonas; ``nombres_juego`` (la
    continua de Malleus, ECL-013 Q5) solo a las cartas en juego.
    """
    if nombres or nombres_juego:
        for c in en_juego:
            n = game.state.nombre_de(c)
            if n in nombres or n in nombres_juego:
                uids.add(c.uid)
    return _EstadoSilencio(frozenset(uids - protegidas), frozenset(nombres))


def _paso_continuo(game: "Game", fuentes: list, ignoradas: set,
                   estado: _EstadoSilencio, base_uids: set, base_nombres: set,
                   en_juego: list):
    """Un paso de la iteracion: silencio que producen las fuentes ACTIVAS.

    Una fuente esta activa si ella misma conserva su habilidad en ``estado`` y
    su condicion se cumple. Devuelve ``(nuevo_estado, activas)``; ``game`` ya
    tiene fijado ``estado`` como hipotesis, de modo que los filtros que miran
    la Fuerza efectiva consultan ese silencio y no recursan.
    """
    uids = set(base_uids)
    nombres = set(base_nombres)
    nombres_juego: set = set()
    activas = set()
    silenciadas_antes_de_agrupar = set()
    protegidas_por_fuente: dict[int, frozenset] = {}
    for inst, decl in fuentes:
        if (inst.uid, decl.clave) in ignoradas or inst.uid in estado.uids:
            continue
        if not _cumple(game, inst.jugador_de_juego, inst.uid, decl.condiciones,
                       registrar=False):
            continue
        activas.add((inst.uid, decl.clave))
        if decl.ambito == "nombrada":
            nombre = _nombre_elegido(inst)
            if nombre:
                nombres_juego.add(nombre)
            continue
        aura = _aura_continua_silencio(inst, decl)
        candidatas = en_juego
        if getattr(decl, "zonas_alcance", ()):
            candidatas = [c for jugador in game.state.jugadores
                          for c in jugador.todas()]
        protegidas_fuente = protegidas_por_fuente.get(inst.uid)
        if protegidas_fuente is None:
            protegidas_fuente = protegidas_por_fuente[inst.uid] = _protegidas(
                game, en_juego, estado, fuente=inst)
        for c in candidatas:
            if c.uid in protegidas_fuente:
                continue
            if alcanza_aura(game, aura, c, permitir_fuerza=True):
                uids.add(c.uid)
                if (_identidad_fuente_silencio(inst) in
                        game.state._silenciadores_terminal_agrupada.get(c.uid, ())):
                    silenciadas_antes_de_agrupar.add(c.uid)
    # La protección sin filtro de fuente, a diferencia de la de Vigilantes,
    # también aparece en el cierre global del silencio. No puede reactivar
    # su propia Terminal contra la misma continua ya resuelta en Pagado.
    # Las protecciones de otras cartas ya se evaluaron por fuente arriba.
    protegidas = (_protegidas(game, en_juego, estado) -
                 silenciadas_antes_de_agrupar)
    return (_cerrar(game, uids, nombres, en_juego, protegidas,
                    frozenset(nombres_juego)), activas)


_VACIO = _EstadoSilencio(frozenset(), frozenset())


class MapaDeclaraciones(dict):
    """``def_id -> [declaraciones]`` con un contador de version.

    Cualquier asignacion o borrado incrementa ``version``; la consulta de
    silencio lo usa para cachear que cartas declaran silencio o proteccion sin
    desincronizarse cuando un test (o una carta) cambia las declaraciones.
    """

    version = 0

    def _bump(self):
        self.version += 1

    def __setitem__(self, k, v):
        super().__setitem__(k, v)
        self._bump()

    def __delitem__(self, k):
        super().__delitem__(k)
        self._bump()

    def pop(self, *a):
        self._bump()
        return super().pop(*a)

    def popitem(self):
        self._bump()
        return super().popitem()

    def clear(self):
        super().clear()
        self._bump()

    def update(self, *a, **kw):
        super().update(*a, **kw)
        self._bump()

    def setdefault(self, k, d=None):
        self._bump()
        return super().setdefault(k, d)


def _defs_con_silencio(game: "Game") -> frozenset:
    """``def_id`` cuyas declaraciones continuas silencian o protegen la habilidad."""
    decl_map = getattr(game, "continuas_declaradas", None) or {}
    version = getattr(decl_map, "version", None)
    if version is not None:
        cache = game.__dict__.get("_cache_defs_silencio")
        if cache is not None and cache[0] is decl_map and cache[1] == version:
            return cache[2]
    defs = frozenset(
        def_id for def_id, decls in decl_map.items()
        if any(getattr(d, "silencia", False)
               or getattr(d, "protege_habilidad", False) for d in decls))
    if version is not None:
        game._cache_defs_silencio = (decl_map, version, defs)
    return defs


def _slug_tipo(tipo) -> str:
    """Tipo de carta comparable: minusculas y sin acentos."""
    import unicodedata

    plano = unicodedata.normalize("NFKD", str(getattr(tipo, "value", tipo)))
    return "".join(c for c in plano if not unicodedata.combining(c)).casefold()


def _estado_silencio(game: "Game") -> _EstadoSilencio:
    """Cartas sin habilidad ahora mismo.

    Sin cache persistente. Solo durante una consulta pura de nivel superior
    (``Game.acciones_legales``) el resultado se memoriza en
    ``game._memo_consulta``, que el propio ``acciones_legales`` crea al entrar
    y destruye al salir: dentro no se muta el estado, asi que no puede quedar
    obsoleto.
    """
    hip = getattr(game, "_silencio_hipotetico", None)
    if hip is not None:
        return hip
    memo = game.__dict__.get("_memo_consulta")
    if memo is None:
        return _estado_silencio_calc(game)
    r = memo.get("silencio")
    if r is None:
        r = memo["silencio"] = _estado_silencio_calc(game)
    return r


def activar_silencios_nombrados_en_agrupacion(game: "Game") -> None:
    """Aplica nombres resueltos ANTES de pasar Oros Pagados a Reserva."""
    st = game.state
    for regla in st.nombres_sin_habilidad:
        if (regla.get("desde_turno") != st.turno
                or "aplicadas" in regla):
            continue
        fuente = game._buscar_instancia(regla["fuente"])
        # No reevalúes las mismas cartas tras agrupar. P-12 no hace
        # recuperar una habilidad perdida en el Paso A (FAQ 01-05-2026).
        regla["aplicadas"] = {
            c.uid: not protegida(game, c, fuente,
                                 controlador_fuente=regla["jugador"])
            for j in st.jugadores for c in j.todas()
            if c.def_id >= 0 and st.nombre_de(c) == regla["nombre"]
        }
        # No se registran UID ni zonas de cartas privadas en el log.
        st.log.add("nombre_aplicado_agrupacion", regla["jugador"],
                   nombre=regla["nombre"], fuente=regla["fuente"])


def _estado_silencio_calc(game: "Game") -> _EstadoSilencio:
    """Recalcula entero el silencio (sin cache)."""
    from .cards import EFECTO_SILENCIO, EFECTO_SILENCIO_NOMBRE

    # La cache de restricciones por hipotesis solo vale dentro de ESTE
    # calculo; al empezar uno nuevo se descarta la de la consulta anterior.
    game.__dict__.pop("_cache_restricciones_estado", None)

    defs_sil = _defs_con_silencio(game)
    if (not defs_sil and not game.state._silencio_posible
            and not getattr(game.state, "nombres_sin_habilidad", ())):
        return _VACIO                      # camino rapido: nadie puede estar silenciado
    en_juego = cartas_en_juego_de_ambos(game)
    base_uids: set = set()
    base_nombres: set = set()
    fuentes: list = []
    declaraciones = getattr(game, "continuas_declaradas", None) or {}
    relevantes_l: list = []
    for c in en_juego:
        for e in c.efectos_temporales:
            if e.clave == EFECTO_SILENCIO:
                base_uids.add(c.uid)
            elif e.clave == EFECTO_SILENCIO_NOMBRE:
                hasta_nom = e.datos.get("hasta_turno")
                if type(hasta_nom) is int and game.state.turno >= hasta_nom:
                    continue
                nombre = e.datos.get("nombre")
                if nombre:
                    base_nombres.add(nombre)
        decls = declaraciones.get(c.def_id)
        # Las continuas ganadas por copia («gana la habilidad de…») silencian
        # igual que las impresas.
        extra = declaraciones_concedidas(c, "continuas")
        if decls or extra:
            relevantes_l.append(c.uid)
            if c.def_id in defs_sil or extra:
                for d in (*(decls or ()), *extra):
                    if not getattr(d, "silencia", False):
                        continue
                    zona_decl = str(getattr(d, "zona", "") or "").casefold()
                    if (zona_decl in ("reserva_oro", "reserva")
                            and c.zona.value != "Reserva de Oro"):
                        continue
                    if (zona_decl == "cementerio"
                            and c.zona is not Zone.CEMENTERIO):
                        continue
                    fuentes.append((c, d))
    # ECL-029 P7 (#300): un silencio de instancia puesto sobre una carta del
    # Cementerio (cualquiera de los dos) vale mientras siga allí.
    # Silencio de INSTANCIA aplicado a una carta fuera del juego: vale en
    # cualquier zona (Mano, Cementerio, Destierro, Castillo, Reserva...). La
    # proteccion general de Aliados en juego no lo alcanza; la autoproteccion
    # "en cualquier Zona" si.
    for j in game.state.jugadores:
        for c in j.todas():
            if c.efectos_temporales and any(
                    e.clave == EFECTO_SILENCIO for e in c.efectos_temporales):
                base_uids.add(c.uid)
    nuevos_nombrados: list = []
    # Silencio por nombre persistente: sobrevive a que la fuente salga del
    # juego y caduca al alcanzarse ``hasta_turno``.
    for entrada in getattr(game.state, "nombres_sin_habilidad", ()):
        hasta_nom = entrada.get("hasta_turno")
        if hasta_nom is not None:
            try:
                if game.state.turno >= int(hasta_nom):
                    continue
            except (TypeError, ValueError):
                continue
        nom_sil = entrada.get("nombre")
        if not nom_sil:
            continue
        if "desde_turno" not in entrada:
            base_nombres.add(nom_sil)
            continue
        aplicadas = entrada.get("aplicadas")
        if aplicadas is None:
            continue                    # todavía no llegó a Agrupación A
        for j in game.state.jugadores:
            for c in j.todas():
                if c.def_id < 0 or game.state.nombre_de(c) != nom_sil:
                    continue
                if c.uid in aplicadas:
                    if aplicadas[c.uid]:
                        base_uids.add(c.uid)
                else:
                    # Copia creada/convertida durante el turno. Su nueva
                    # coincidencia no existía cuando se aplicó el nombre.
                    nuevos_nombrados.append((entrada, c))
    # F4 edicion 168 (#2072 Animas de Cucao): tipos nombrados cuyas cartas
    # en juego pierden su habilidad hasta el turno limite.
    for entrada in getattr(game.state, "tipos_sin_habilidad", ()):
        try:
            hasta = int(entrada.get("hasta_turno", 0))
        except (TypeError, ValueError):
            continue
        if game.state.turno >= hasta:
            continue
        objetivo = str(entrada.get("tipo", ""))
        for c in en_juego:
            if _slug_tipo(game.state.tipo_efectivo(c)) == objetivo:
                base_uids.add(c.uid)
    if not base_uids and not base_nombres and not fuentes and not nuevos_nombrados:
        return _VACIO
    # Mientras se calcula, cualquier consulta anidada ve solo el silencio base.
    inicial = _EstadoSilencio(frozenset(base_uids), frozenset(base_nombres))
    game._silencio_hipotetico = inicial
    try:
        if nuevos_nombrados:
            for regla, c in nuevos_nombrados:
                if not protegida(game, c, game._buscar_instancia(regla["fuente"]),
                                 controlador_fuente=regla["jugador"]):
                    base_uids.add(c.uid)
            inicial = _EstadoSilencio(frozenset(base_uids), frozenset(base_nombres))
            game._silencio_hipotetico = inicial
        estado = _cerrar(game, set(base_uids), set(base_nombres), en_juego,
                         _protegidas(game, en_juego, inicial))
        if not fuentes:
            return estado
        ignoradas: set = set()
        resultado = estado
        # Solo las cartas con declaraciones continuas pueden cambiar el
        # resultado de una segunda pasada (son fuentes o dan auras de Fuerza).
        relevantes = frozenset(relevantes_l)
        # Cada vuelta exterior descarta al menos una fuente del circulo, asi
        # que termina en a lo sumo ``len(fuentes)`` vueltas.
        for _ in range(len(fuentes) + 1):
            estable, resultado, culpables = _iterar(
                game, fuentes, ignoradas, estado, base_uids, base_nombres,
                en_juego, relevantes)
            if estable or not culpables:
                return resultado
            # DAR 7.7: la ULTIMA carta en entrar al bucle no cambia el estado
            # con la habilidad que lo genera (sus otras habilidades siguen).
            ultima = max({uid for uid, _clave in culpables},
                         key=lambda uid: _orden_entrada(game, uid))
            ignoradas |= {k for k in culpables if k[0] == ultima}
        return resultado
    finally:
        game._silencio_hipotetico = None


def _iterar(game, fuentes, ignoradas, estado0, base_uids, base_nombres,
            en_juego, relevantes=frozenset()):
    """Itera ``estado -> estado'`` hasta un punto fijo o detecta un ciclo.

    Devuelve ``(estable, estado, culpables)``: si hay ciclo, ``culpables`` son
    las declaraciones que actuaron en algun estado del ciclo.
    """
    vistos = [estado0]
    disparos: list = []
    estado = estado0
    for _ in range(2 * len(fuentes) + 4):
        game._silencio_hipotetico = estado
        nuevo, activas = _paso_continuo(
            game, fuentes, ignoradas, estado, base_uids, base_nombres,
            en_juego)
        disparos.append(activas)
        if nuevo == estado:
            return True, nuevo, set()
        if not ((nuevo.uids ^ estado.uids) & relevantes):
            # Los cambios no tocan a ninguna carta con continuas: una segunda
            # pasada (con ``nuevo`` como hipotesis) daria el mismo resultado.
            return True, nuevo, set()
        if nuevo in vistos:
            ciclo = disparos[vistos.index(nuevo):]
            return False, nuevo, set().union(*ciclo)
        vistos.append(nuevo)
        estado = nuevo
    return False, estado, set().union(*disparos)


def _protegida_fuera_de_juego(game: "Game", inst: "CardInst") -> bool:
    """«No puede perder su habilidad en ninguna Zona» (#089; ECL-029 P7): una
    declaracion SIN condiciones protege a la carta tambien fuera del juego."""
    declaraciones = getattr(game, "continuas_declaradas", None) or {}
    if any(getattr(d, "protege_habilidad", False)
           and not d.condiciones
           for d in declaraciones.get(inst.def_id, ())):
        return True
    # F5 (#1087 Ajo Protector): una restriccion activa de OTRA carta con
    # `prohibe: "perder_habilidad"` y `objetivo_zona` puede proteger cartas del
    # Cementerio/Destierro.
    for r in restricciones_activas(game):
        if (r.prohibe == "perder_habilidad"
                and restriccion_alcanza_carta(game, r, inst)):
            return True
    return False


def protegida(game: "Game", inst: "CardInst",
              fuente: "CardInst | None" = None, *,
              controlador_fuente: int | None = None) -> bool:
    """¿«No puede perder su habilidad» protege a ``inst`` ahora mismo? (pura)

    ``fuente`` es la carta que intenta quitar la habilidad. Las restricciones
    con ``fuentes_bloqueadas`` solo cuentan si esa fuente entra en su cobertura.
    """
    if not inst.zona.en_juego:
        return _protegida_fuera_de_juego(game, inst)
    # La proteccion de una fuente silenciada no cuenta: se usa el estado real
    # (o la hipotesis en curso, si ya se esta calculando el silencio).
    if inst.zona is Zone.CEMENTERIO and getattr(game.state, "cementerios_silenciados_hasta_turno", -1) >= game.state.turno:
        return True
    estado = _estado_silencio(game)
    previo = getattr(game, "_silencio_hipotetico", None)
    game._silencio_hipotetico = estado
    try:
        return inst.uid in _protegidas(
            game, cartas_en_juego_de_ambos(game), estado, fuente=fuente,
            controlador_fuente=controlador_fuente)
    finally:
        game._silencio_hipotetico = previo


def _ajo_protege_del_silencio_global(game: "Game", inst: "CardInst", estado) -> bool:
    """Solo #1087 frente al silencio temporal de ambos Cementerios.
    No consulta restricciones_activas ni silenciada: esa consulta nos llama.
    Se usa la condicion registrada de Ajo sobre la mesa, sin efectos nuevos.
    """
    if inst.zona is not Zone.CEMENTERIO:
        return False
    from .cards import HABILIDAD_SIN
    decls = getattr(game, "restricciones_declaradas", None) or {}
    for fuente in cartas_en_juego_de(game, inst.owner):
        if fuente.def_id < 0 or fuente.uid in estado.uids:
            continue
        conv = fuente.conversion
        if conv is not None and conv.habilidad == HABILIDAD_SIN:
            continue
        d = game.db.get(fuente.def_id)
        if (str(d.numero).lstrip("0") != "1087"
                or game.db.ediciones.get(d.edicion_id, {}).get("slug") != "dracula"):
            continue
        for decl in decls.get(fuente.def_id, ()):
            if (decl.clave == "restr:ajo_cementerio_no_pierde_habilidad"
                    and (decl.prohibe or decl.negacion) == "perder_habilidad"
                    and decl.objetivo == "carta"
                    and decl.objetivo_zona == "cementerio"
                    and decl.propietario == "propio"
                    and _cumple(game, fuente.jugador_de_juego, fuente.uid,
                                decl.condiciones, registrar=False)):
                return True
    return False

def _permanecen_cementerios_silenciados(game: "Game") -> bool:
    # Asimilar Materia: la falta de habilidad afecta las dos zonas este turno.
    return getattr(game.state, "cementerios_silenciados_hasta_turno", -1) >= game.state.turno


def silenciada(game: "Game", inst: "CardInst") -> bool:
    """¿``inst`` ha perdido su habilidad ahora mismo?

    Consulta PURA (no toca el estado, el log ni el RNG). Cuenta los efectos de
    instancia, los nombres silenciados y las continuas que silencian (con el
    control anti-bucle de DAR 7.7), y respeta «no puede perder su habilidad».
    Una carta fuera del juego solo puede estar silenciada por nombre.
    """
    estado = _estado_silencio(game)
    # MD-PA F07: una conversion «sin habilidad» es una caracteristica, no una
    # perdida; la proteccion no la impide. La carta no tiene caja propia aunque
    # no exista un EFECTO_SILENCIO. Se alinea con definicion_efectiva.
    from .cards import HABILIDAD_SIN
    conv = getattr(inst, "conversion", None)
    if conv is not None and getattr(conv, "habilidad", "") == HABILIDAD_SIN:
        return True
    if inst.uid in estado.uids:
        return True
    if (estado.nombres and not inst.zona.en_juego
            and game.state.nombre_de(inst) in estado.nombres):
        return True
    # Un nombre no afectado sigue sometido a otras restricciones vigentes.
    # F4 D.KWTEMP (#070 Danel): regla TEMPORAL "los <tipo> puestos en el
    # Cementerio este turno no tienen habilidad". Vale solo en su turno y solo
    # para las copias que estan en el Cementerio.
    if (inst.zona is Zone.CEMENTERIO and _permanecen_cementerios_silenciados(game)
            and not _ajo_protege_del_silencio_global(game, inst, estado)):
        return True
    regla = getattr(game.state, "cementerio_sin_habilidad", None)
    if regla and inst.zona is Zone.CEMENTERIO:
        hasta = regla.get("hasta_turno")
        vigente = (game.state.turno < hasta if type(hasta) is int
                   else regla.get("turno") == game.state.turno)
        if vigente:
            nombre_filtro = regla.get("filtro")
            if not nombre_filtro:
                return True
            from . import filtros as F

            try:
                predicado = F.filtro_por_nombre(str(nombre_filtro))
            except KeyError:
                return True          # falla cerrado: mejor silenciada que muda
            return bool(predicado(game.state.definicion_efectiva(inst),
                                  F.Contexto(game=game, instancia=inst)))
    return False

def activadas_concedidas_por_auras(game: "Game", inst: "CardInst") -> list[dict]:
    """Habilidades activadas concedidas a ``inst`` por continuas activas en juego
    (#2053 Amaru: «Tus Aliados de coste 3 o más ganan la habilidad...»). PURA.
    """
    from .cards import CardType

    if not inst.zona.en_juego or inst.def_id < 0:
        return []
    if prohibe_ganar_habilidades(game, inst):
        return []
    declaraciones = getattr(game, "continuas_declaradas", None) or {}
    if not declaraciones:
        return []
    estado_sil = _estado_silencio(game)
    salida: list[dict] = []
    vistas: set[str] = set()
    for fuente in cartas_en_juego_de_ambos(game):
        if fuente.uid in estado_sil.uids:
            continue
        for decl in declaraciones.get(fuente.def_id, ()):
            efs = [
                ef for ef in getattr(decl, "efectos", ())
                if isinstance(ef, dict) and ef.get("tipo") == "conceder_activada"
                and isinstance(ef.get("activada"), dict)
            ]
            if not efs:
                continue
            if getattr(decl, "requiere_tipo", "") and not tipo_requerido_cumplido(
                    game, fuente, decl.requiere_tipo):
                continue
            if not _cumple(game, fuente.jugador_de_juego, fuente.uid,
                           decl.condiciones, registrar=False):
                continue
            ambito = str(getattr(decl, "ambito", "") or "")
            if ambito == "aliados_propios":
                if (game.state.tipo_efectivo(inst) is not CardType.ALIADO
                        or inst.controller != fuente.jugador_de_juego):
                    continue
            elif ambito == "aliados_todos":
                if game.state.tipo_efectivo(inst) is not CardType.ALIADO:
                    continue
            elif ambito in ("fuente", "solo_fuente"):
                if inst.uid != fuente.uid:
                    continue
            else:
                continue
            if getattr(decl, "filtro", None) and not cumple_filtro(
                    game, inst, decl.filtro):
                continue
            for ef in efs:
                act = ef["activada"]
                clave = str(act.get("clave") or "")
                if clave and clave in vistas:
                    continue
                if clave:
                    vistas.add(clave)
                salida.append(act)
    return salida
