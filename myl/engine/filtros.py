"""Filtros de busqueda: el mini-lenguaje de "busca una carta que...".

Por que un lenguaje y no texto
------------------------------
Porque el motor no puede decidir "de coste 2 o menos" con una regex sin que
acertemos por casualidad: "de coste 2" y "de coste 2 o menos" son cartas
distintas (Cain busca de coste 2, El Dragón Emerge de 3 o más) y una regex
torpe las trataria igual. Ademas hay filtros que dependen del CONTEXTO
("una carta del mismo tipo" que la carta Grimorio pide), y eso no cabe en un
patron de texto.

Que soporta, medido sobre las 55 cartas de la edicion que usan "busca":

  tipo            un Aliado, un Arma, un Tótem, un Oro, un Talismán
  tipo_union      un Aliado o Arma, un Arma o Tótem, un Aliado y un Oro
  no_tipo         que no sea Oro, que no sea Aliado ni Talismán
  coste_exacto    de coste 1, de coste 3
  coste_max       de coste 2 o menos
  coste_min       de coste 3 o más
  no_nombre       que no sea Beleth, que no sea Ezequiel
  grupo           un Sello, un Tótem Monte, Aliados Paladín
  misma_clase     del mismo tipo que <otra carta>   (Grimorio)
  mismo_nombre    del mismo nombre que <otra carta> (Dos de cada uno)
  distinto_entre  de distinto nombre entre las elegidas (Legión Demoniaca)

Lo que NO soporta, y esta bien que no lo soporte
------------------------------------------------
No es un traductor de lenguaje natural. Si un filtro no se puede expresar, la
carta no se implementa y se reporta. Un traductor "casi completo" que adivina
cuando no sabe es peor que no tener ninguno: produce cartas que casi hacen lo
correcto y fallan en el caso raro, que es justo el que se mide como bug raro.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field, replace

from .cards import CardDef, CardType
from .keywords import KW_AZI, KW_BANDIDO, KW_TITAN  # noqa: F401

#: RAZAS ADQUIRIDAS: RETIRADAS.
#:
#: Existia una tabla `RAZA_ADQUIRIDA` con Azi, Bandido y Titan, alimentada por la
#: clausula "Se considera X en todas las Zonas". **Esa clausula no existe en
#: ninguna de las 302 cartas**: era una invencion de la API de la que se copio la
#: base, y el dictamen 03 (D21.1) la revoco expresamente.
#:
#: Azi, Bandido y Titan no son razas adquiridas: son ARQUETIPOS, es decir
#: raices lexicas del nombre. El caso de Dagon es el que lo demuestra: la base
#: decía "Dagon se considera Azi" y por eso el motor lo buscaba por raza; la
#: carta real dice "busca una carta DE NOMBRE Azi", que es un filtro lexico. Se
#: ven en `myl/engine/arquetipos.py`.

# ---------------------------------------------------------------------------
# GRUPOS: conjuntos de cartas que el texto nombra como una unidad.
# "Busca un Sello" no es un tipo: son SIETE cartas concretas. Modelar eso como
# un grupo es lo que evita tener que escribir siete filtros.
# ---------------------------------------------------------------------------

def _nombres_de(db, prefijo: str) -> frozenset[str]:
    """Los nombres de las cartas cuyo nombre empieza por ``prefijo``.

    Acepta un ``CardDb`` o cualquier iterable de ``CardDef``, para no atar el
    modulo a un tipo concreto: asi los tests pueden pasar una lista de cartas
    falsas y comprobar el filtro sin cargar la base entera.
    """
    cartas = db.all() if hasattr(db, "all") else db
    return frozenset(
        d.nombre for d in cartas
        if d.nombre.lower().startswith(prefijo.lower())
    )


def grupo_por_nombre(db, *prefijos: str) -> frozenset[str]:
    """Conjunto de nombres que empiezan por alguno de los prefijos dados."""
    out: set[str] = set()
    for p in prefijos:
        out |= _nombres_de(db, p)
    return frozenset(out)


#: Se rellena al construir el lenguaje con la DB real. Se hace como funcion
#: (``construir_grupos``) en vez de como constante porque depende de los nombres
#: reales de las cartas, y si el scraper cambiara un nombre, el grupo se
#: actualiza solo en vez de quedarse obsoleto en silencio.
_GRUPOS: dict[str, frozenset[str]] = {}
_PREFIJOS_GRUPO = {
    "Sello": ("primer sello", "segundo sello", "tercer sello", "cuarto sello",
              "quinto sello", "sexto sello", "septimo sello"),
    "Monte": ("monte herm", "monte meguido"),
    "Palad": ("palad",),
}


def construir_grupos(db) -> None:
    """Rellena los grupos de cartas a partir de la DB real."""
    _GRUPOS.clear()
    _GRUPOS["Sello"] = grupo_por_nombre(
        db, "Primer Sello", "Segundo Sello", "Tercer Sello", "Cuarto Sello",
        "Quinto Sello", "Sexto Sello", "Septimo Sello",
    )
    # "un Tótem Monte": Monte Hermón y Monte Meguido. Se busca por el nombre
    # SIN la palabra clave del tipo, porque el texto los llama "Monte".
    _GRUPOS["Monte"] = grupo_por_nombre(db, "Monte Herm", "Monte Meguido")
    _GRUPOS["Palad"] = grupo_por_nombre(db, "Palad")


def grupo(nombre: str) -> frozenset[str]:
    if nombre not in _GRUPOS:
        raise KeyError(
            f"grupo de cartas desconocido: {nombre!r}. "
            f"Construidos: {sorted(_GRUPOS)}"
        )
    return _GRUPOS[nombre]


# ---------------------------------------------------------------------------
# El predicado
# ---------------------------------------------------------------------------

@dataclass
class Contexto:
    """Lo que un filtro puede necesitar saber ademas de la carta.

    Se pasa a los filtros que dependen de la partida y no solo del texto
    impreso: "una carta del mismo tipo que la que ya elegiste" necesita saber
    cual se eligio antes.
    """

    #: Las cartas YA elegidas en esta busqueda, como CardDef. Se guardan
    #: definiciones y no uids a proposito: los filtros de "distinto nombre" y
    #: "mismo nombre entre si" necesitan el NOMBRE y el TIPO, que son
    #: propiedades de la definicion. Con uids habria que volver a la base de
    #: datos dentro del predicado, y el filtro se volveria inseparable del
    #: motor.
    elegidas: list[CardDef] = field(default_factory=list)
    #: CardDef de la carta de referencia, para "del mismo tipo que X".
    referencia: CardDef | None = None
    #: uid de la carta de referencia, para poder compararla.
    referencia_uid: int | None = None
    #: Para "que no sea Beleth": la carta que se esta buscando no puede ser
    #: la MISMA carta que esta usando la habilidad. Sin esto, Ezequiel podria
    #: buscarse a si mismo y, con Exhumar, invocarse en bucle.
    #:
    #: Se guarda el NOMBRE y no el uid a proposito. Un filtro recibe un
    #: CardDef, no la instancia, asi que no puede comparar el uid de la carta
    #: candidata. Y ademas el DAR dice que dos cartas del mismo nombre son
    #: copias: la exclusion correcta es por nombre, que de paso cubre todas
    #: las copias impresas de la carta.
    nombre_referencia: str = ""
    #: Modo de "mismo nombre": True = la primera carta elegida define el
    #: nombre y las siguientes deben coincidir con el ("Busca dos cartas del
    #: mismo nombre", #102).
    primero_define_nombre: bool = False
    #: Instancia y partida de la candidata, para predicados que dependen del
    #: estado efectivo (por ejemplo, silencio continuo o por nombre).
    game: object | None = None
    instancia: object | None = None
    #: F3 etapa 8C-2 (#278/#295, CP-087): parametros YA normalizados de
    #: ``efectos._params_conversion`` con los que Buscar convierte cada carta
    #: que pone en el Oro Pagado («ponlo en tu Oro Pagado como un Oro sin
    #: habilidad»). Viaja con el contexto por todas las continuaciones.
    convertir_al_entrar: dict | None = None
    #: F3 etapa 8C-2 (#192): «ponlo en la mano… de su dueño»; Buscar pone la
    #: carta en la Mano de su DUEÑO aunque no sea la del buscador.
    mano_de_su_dueno: bool = False
    #: ECL-029 P8a (#071 Camael): ``(cantidad, minimo)`` ya normalizado con el
    #: que Buscar JUEGA la carta buscada («reduciendo su coste en un Oro, hasta
    #: un minimo de 0»): reduccion B1 (ECL-026 P3), no «sin pagar su coste».
    reduccion_coste_jugar: tuple | None = None
    #: Controlador con el que entra en juego la carta jugada por Buscar cuando
    #: difiere del pagador («bajo el control de tu oponente»).
    controlador_entrada_jugar: int | None = None
    #: F4 oleada 3 (D.KWTEMP, #095): Buscar JUEGA la carta buscada con
    #: «no puede ser Anulada» (inmunidad fijada en el Paso A) y/o «entra en
    #: juego con [keywords]» (bitmask de ``keywords.KW_*``).
    jugar_no_anulable: bool = False
    jugar_no_cancelable: bool = False
    jugar_keywords_entrada: int = 0
    jugar_barajar_fase_final: bool = False
    #: F4 (#182 Príncipe Ur Nammu): uids de las primeras N cartas del Castillo
    #: que autoriza un Buscar con ``tope``. Viaja con el contexto para que una
    #: reentrada (coste adicional, disparador pendiente) no amplíe la búsqueda
    #: al resto del Castillo.
    tope_castillo: tuple | None = None
    #: Fuente causal de Misiles para comprobar inmunidad antes de mover un Oro
    #: desde Castillo a Reserva; nunca forma parte de la vista del agente.
    fuente_buscar_a_reserva: object | None = None
    # Fuente efectiva capturada si Buscar destierra por habilidad de Aliado.
    fuente_buscar_a_destierro: object | None = None
    # #1029: esta busqueda destierra desde Castillo y consume cupo real.
    hijos_destierra_castillo: bool = False
    fuente_ignis_para_jugar: object | None = None

    def para_carta(self, game, instancia) -> "Contexto":
        """Copia el contexto asociado a una candidata concreta."""
        return replace(self, game=game, instancia=instancia)


#: Un filtro es una funcion que decide si un CardDef cumple. Recibe el contexto
#: porque algunos filtros lo necesitan; los que no, lo ignoran.
Filtro = Callable[[CardDef, Contexto], bool]


def _deja_pasar(_d: CardDef, _c: Contexto) -> bool:
    return True


# ---------------------------------------------------------------------------
# Primitivas
# ---------------------------------------------------------------------------

_TIPOS: dict[str, CardType] = {
    "aliado": CardType.ALIADO,
    "arma": CardType.ARMA,
    "tótem": CardType.TOTEM,
    "totem": CardType.TOTEM,
    "oro": CardType.ORO,
    "talismán": CardType.TALISMAN,
    "talisman": CardType.TALISMAN,
}


def tipo(*nombres: str) -> Filtro:
    """Filtra por tipo de carta: ``tipo("Aliado")``, ``tipo("Aliado", "Arma")``.

    Varios nombres es una union, que es lo que el texto quiere decir con
    "un Aliado o Arma". No se distingue "o" de "y" a proposito: en una busqueda
    la diferencia es invisible, porque en ambos casos el conjunto de cartas
    validas es el mismo. El "y" solo importa cuando hay que devolver VARIAS
    cartas de clases distintas, y eso lo lleva el programa de la carta, no el
    filtro.
    """
    tipos = set()
    for n in nombres:
        clave = n.strip().lower()
        if clave not in _TIPOS:
            raise KeyError(f"tipo de carta desconocido: {n!r}. Conocidos: {sorted(_TIPOS)}")
        tipos.add(_TIPOS[clave])
    return lambda d, _c: d.tipo in tipos


def coste_exacto(n: int) -> Filtro:
    """``de coste 1`` -> solo las que cuestan EXACTAMENTE 1.

    Ojo: un Oro sin coste impreso tiene ``coste_oro is None``. "De coste 1" no
    incluye a los Oros sin coste, porque no cuestan 1: cuestan 0 o nada. Por eso
    el filtro descarta los None en vez de convertirlos en 0.
    """
    return lambda d, _c: d.coste_oro is not None and d.coste_oro == n


def coste_max(n: int) -> Filtro:
    """``de coste 2 o menos``."""
    return lambda d, _c: d.coste_oro is not None and d.coste_oro <= n


def coste_min(n: int) -> Filtro:
    """``de coste 3 o más``."""
    return lambda d, _c: d.coste_oro is not None and d.coste_oro >= n


def coste_0_o_sin_pagar(d, c) -> bool:
    """``de coste 0 o jugada sin pagar su coste este turno`` (Sacrificio Solar).

    El texto une dos supuestos con un "o": la carta impresa cuesta 0, **o** la
    copia concreta se jugó sin pagar su coste impreso
    (``CardInst.jugada_sin_coste_impreso``, CP-066). Hace falta mirar la
    instancia y no solo la definición: dos copias del mismo nombre pueden
    haberse jugado de forma distinta. Sin ``instancia`` (búsquedas que filtran
    solo definiciones) se cumple únicamente por el coste impreso.
    """
    if d.coste_oro == 0:
        return True
    inst = getattr(c, "instancia", None)
    g = getattr(c, "game", None)
    return (g is not None and inst is not None
            and inst.jugada_sin_coste_impreso
            and inst.turno_jugada_sin_coste_impreso == g.state.turno)


def no_tipo(*nombres: str) -> Filtro:
    """``que no sea Oro``, ``que no sea Aliado ni Talismán``."""
    excluye = tipo(*nombres)
    return lambda d, c: not excluye(d, c)


def no_nombre(*nombres: str) -> Filtro:
    """``que no sea Beleth`` / ``que no sea Ezequiel``.

    Sin argumentos significa "una carta que no sea ESTA MISMA carta", que es
    el caso de Ezequiel ("busca un Aliado que no sea Ezequiel") y de Beleth
    ("dos Aliados de coste 1 que no sean Beleth"). La autorreferencia se
    resuelve por NOMBRE, no por uid, porque un filtro ve un CardDef y no la
    instancia; ademas asi se excluyen tambien las otras copias impresas, que
    el DAR considera la misma carta.
    """
    objetivo = {n.strip().lower() for n in nombres}

    def f(d: CardDef, c: Contexto) -> bool:
        nombre = d.nombre.strip().lower()
        if nombre in objetivo:
            return False
        ref = c.nombre_referencia.strip().lower()
        if ref and nombre == ref:
            return False
        return True

    return f


def con_nombre(*nombres: str) -> Filtro:
    """``una copia de Arakiel``: la carta se llama (exactamente) así.

    ECL-029 P3: «jugarlo» desde un Castillo barajado es jugar UNA COPIA de la
    carta (08:102-105), así que se busca por nombre y no por UID."""
    objetivo = {n.strip().lower() for n in nombres}

    def f(d: CardDef, _c: Contexto) -> bool:
        return d.nombre.strip().lower() in objetivo

    return f


def del_grupo(nombre_grupo: str) -> Filtro:
    """``un Sello``, ``un Tótem Monte``, ``Aliados Paladín``.

    El grupo se resuelve en el MOMENTO de filtrar, no al registrar el filtro.
    Si se resolviera al registrarlo, este modulo no podria importarse sin una
    DB cargada, y ademas un grupo que se actualiza con un nombre nuevo
   habria que reconstruir todos los filtros a mano.
    """
    def f(d: CardDef, _c: Contexto) -> bool:
        # La definición que se filtra ya pertenece a la partida. No depender
        # del último catálogo usado en el proceso (p. ej. inspector de edición
        # monocollección ejecutado mientras se juega una partida mixta).
        prefijos = _PREFIJOS_GRUPO.get(nombre_grupo)
        return (d.nombre.lower().startswith(prefijos) if prefijos is not None
                else d.nombre in grupo(nombre_grupo))
    return f


def razas_de(d: CardDef) -> list[str]:
    """TODAS las razas de una carta, impresa y adquiridas.

    Existe para que la definicion de "que es Azi" este en UN solo sitio. Antes
    de tenerla, cada consumidor se escribia su propia version mirando
    ``raza_slug`` y ``texto_flags`` por su cuenta, que es exactamente como una
    capa de reglas acaba teniendo dos verdades que se contradicen en silencio.

    ``de_raza`` se implementa EN TORNADO de esta funcion, asi que un filtro y una
    continua no pueden discrepar sobre si Dagon es Azi.

    Devuelve la raza impresa (si la tiene) mas todas laskeywords de raza
    adquirida. Una carta puede tener varias: "Se considera Azi y Bandido en
    todas las Zonas" la hace las dos cosas a la vez.
    """
    salida: list[str] = []
    if d.raza_slug:
        # Una carta puede tener VARIAS raza impresas: Custodios (#245) es
        # "Caballero/Guerrero/Héroe" en la base. Hay que partirlas, porque si no
        # la carta no coincide con NINGUN filtro de raza: se contaria en un
        # grupo llamado literalmente "caballero/guerrero/heroe" que ya no existe
        # en ninguna carta suelta.
        #
        # El dictamen 03 (D20.1) confirma que una carta de tres raza pertenece a
        # los tres conjuntos a la vez, y D20.2 que el orden no importa.
        salida.extend(p.strip() for p in d.raza_slug.split('/') if p.strip())
    return salida


def de_nombre(raiz: str) -> Filtro:
    """``una carta Azi``, ``un Oro de nombre Azi``, ``Tus Aliados Bandido``.

    Concordancia de nombre del DAR Furia Extendido 4.9. NO es una raza: Azi,
    Bandido, Titán y Sello son raices del nombre de la carta.

    La pertenencia se decide con la lista de `myl.engine.arquetipos`, no con una
    regex sobre el nombre, porque la regla lexical no reproduce la clasificacion
    real: "Nephilim Titánico" y "Los Siete Sellos" son miembros aunque no
    contengan el token exacto, y "Angel Raziel" y "Aniquilar Titanes" no lo son
    aunque lo contengan. Ver el modulo de arquetipos para el detalle.

    Ademas cubre el caso dinamico del dictamen 03 (D17.3): Valefor (#075) se
    renombra a "Azi" a nivel de instancia cuando se convierte, y entonces esta
    funcionando aunque su numero no este en la lista. Para eso hace falta un
    predicado que mire tambien el nombre de la INSTANCIA, no solo el del
    catalogo, y por eso el filtro recibe un ``Contexto`` con la instancia.
    """
    from . import arquetipos as AQ

    clave = AQ.normalizar(raiz)
    grupo = AQ.ARQUETIPOS.get(clave, frozenset())

    import re as _re
    _pat = _re.compile(rf"\b{_re.escape(clave)}\b") if clave else None

    def f(d: CardDef, c: Contexto) -> bool:
        numero = getattr(d, 'id', None)
        if grupo and numero is not None and d.numero.lstrip('0') in {str(n) for n in grupo}:
            return True
        if not grupo and _pat is not None and getattr(d, 'nombre', None):
            if _pat.search(AQ.normalizar(d.nombre)):
                return True
        # Renombre en instancia (Valefor -> "Azi").
        inst = getattr(c, 'instancia', None)
        if inst is not None and getattr(inst, 'nombre_efectivo', None):
            from .arquetipos import normalizar as _norm
            return _norm(inst.nombre_efectivo) == clave
        return False

    return f


def de_raza(slug: str) -> Filtro:
    """``una carta Azi`` (Dagon #073), ``una carta Titán``.

    OJO, y es la parte que no es obvia: Azi, Bandido y Titán NO son Razas
    IMPRESAS, son Razas ADQUIRIDAS. Dagon, por ejemplo, tiene ``raza_slug ==
    "dragon"`` en la base y su texto dice "Se considera Azi en todas las
    Zonas". Si este filtro mirara solo la raza impresa, "busca una carta Azi"
    no encontraria NADA, que es exactamente lo que pasaba.

    Por eso mira las dos: la raza impresa Y las keywords de raza adquirida que
    el parser ya extrae del texto. No es una red de seguridad, es la
    definicion de la regla: la carta ES Azi, lo diga donde lo diga.
    """
    objetivo = slug.strip().lower()
    alias = {"titán": "titan", "titan": "titan"}.get(objetivo, objetivo)
    objetivo = alias

    def f(d: CardDef, _c: Contexto) -> bool:
        return objetivo in razas_de(d)

    return f


def clave_nombre(texto: str) -> str:
    """Clave comparativa de un NOMBRE propio: sin tildes, minusculas y espacios.

    No aplica los alias de arquetipo de ``arquetipos.normalizar``: «Sello» y
    «Sellos» aqui son nombres distintos. La usan ``de_nombre_exacto`` y la
    condicion ``historial`` con ``nombre``.
    """
    import unicodedata

    plano = "".join(c for c in unicodedata.normalize("NFD", texto or "")
                    if unicodedata.category(c) != "Mn")
    return " ".join(plano.strip().lower().split())


def de_nombre_exacto(nombre: str) -> Filtro:
    """``una carta llamada X``: NOMBRE propio exacto, no arquetipo.

    F4 batch G (#109 Cetro Demoniaco): «si controlas o jugaste este turno …
    a Lucifer» nombra una carta concreta, no la raiz lexica «Lucifer» (que no
    existe como arquetipo). Se lee el nombre EFECTIVO de la instancia para que
    un renombre por efecto tambien cuente.
    """
    objetivo = clave_nombre(nombre)

    def f(d: CardDef, c: Contexto) -> bool:
        inst = getattr(c, "instancia", None)
        actual = getattr(inst, "nombre_efectivo", None) or d.nombre
        return clave_nombre(actual) == objetivo

    return f


def misma_clase_que(referencia: CardDef | None = None) -> Filtro:
    """``una carta del mismo tipo`` (Grimorio).

    La referencia puede fijarse al construir el filtro (util si el programa la
    conoce de antemano) o al buscar, via el contexto.
    """
    ref = referencia

    def f(d: CardDef, c: Contexto) -> bool:
        base = ref if ref is not None else c.referencia
        if base is None:
            return _deja_pasar(d, c)
        return d.tipo is base.tipo

    return f


def mismo_nombre_que(referencia: CardDef | None = None) -> Filtro:
    """``una carta del mismo nombre`` (Dos de cada uno)."""
    ref = referencia

    def f(d: CardDef, c: Contexto) -> bool:
        base = ref if ref is not None else c.referencia
        if base is None:
            return _deja_pasar(d, c)
        return d.nombre == base.nombre

    return f


def mismo_nombre_entre_ellas() -> Filtro:
    """"Busca dos cartas **del mismo nombre**" (#102 Dos de cada uno).

    No hay referencia externa: la condicion es que las cartas elegidas
    compartan nombre ENTRE SI. Semantica secuencial confirmada por el
    especialista: "la primera carta define el nombre obligatorio que debe tener
    la segunda".

    Es el espejo exacto de ``distinto_de_las_elegidas``: uno exige nombres
    diferentes y el otro exige iguales. Tener los dos explicitos y
    simetricos evita tener un filtro "mismo nombre" que en realidad significara
    "distinto", que es el error clasico al traducir estas cartas.
    """
    def f(d: CardDef, c: Contexto) -> bool:
        if not c.elegidas:
            return True  # la primera carta define el nombre
        return d.nombre == c.elegidas[0].nombre
    f._relacion_buscar = "mismo_nombre"  # type: ignore[attr-defined]
    return f


def mismo_tipo_entre_ellas() -> Filtro:
    """"hasta dos cartas de coste 1 o menos **de un mismo tipo**" (#102, parte
    de prevencion).

    Tambien entre si, no respecto a una referencia. El especialista lo
    confirmó: al dispararse la prevención desde la mano, el efecto de búsqueda
    del Talismán no se está ejecutando, asi que "un mismo tipo" califica solo a
    las cartas protegidas.
    """
    def f(d: CardDef, c: Contexto) -> bool:
        if not c.elegidas:
            return True
        return d.tipo is c.elegidas[0].tipo
    f._relacion_buscar = "mismo_tipo"  # type: ignore[attr-defined]
    return f


def distinto_de_las_elegidas() -> Filtro:
    """"Busca tres cartas de **distinto nombre**" (#099 Legión Demoniaca).

    Semantica secuencial confirmada: "al elegir la carta 1, las cartas 2 y 3 no
    pueden coincidir en nombre con las ya seleccionadas". El DAR lo
    respalda con su ejemplo de "Hasta" (Glosario "Hasta": "tres cartas de
    distinto tipo"), donde el predicado califica al conjunto elegido.

    OJO: esto NO es lo mismo que "no sea la misma carta". Dos COPIAS de Cain
    tienen el mismo nombre y quedan excluidas, aunque sean instancias
    distintas.
    """
    def f(d: CardDef, c: Contexto) -> bool:
        return all(d.nombre != e.nombre for e in c.elegidas)
    f._relacion_buscar = "distinto_nombre"  # type: ignore[attr-defined]
    return f


def ataco_este_turno() -> Filtro:
    """«un Aliado que haya atacado este turno» (F4 lote O, #297).

    El unico rastro de un ataque ya resuelto es el historial del turno
    (``evento: ataque``, F4 D.HIST): los atacantes de ``Game.atacantes`` solo
    existen mientras dura el combate. Se busca por UID **y** token de la copia
    (``orden_entrada``), igual que el resto del historial, para no confundir
    una reentrada con el ataque anterior. PURA.
    """
    def f(d: CardDef, c: Contexto) -> bool:
        inst = getattr(c, "instancia", None)
        game = getattr(c, "game", None)
        if inst is None or game is None or type(getattr(inst, "uid", None)) is not int:
            return False
        state = getattr(game, "state", None)
        if state is None:
            return False
        token = getattr(inst, "orden_entrada", None)
        for jugador in (0, 1):
            if state.contar_historial(
                    jugador, "este", "ataque",
                    uid=inst.uid, token=token):
                return True
        return False
    return f


def atacando_ahora() -> Filtro:
    """«Aliados atacantes» durante el combate en curso (no los que atacaron
    antes en el turno). Se apoya en ``Game.atacantes``, que solo existe
    mientras dura la batalla. PURA."""
    def f(d: CardDef, c: Contexto) -> bool:
        inst = getattr(c, "instancia", None)
        game = getattr(c, "game", None)
        if inst is None or game is None:
            return False
        return inst.uid in getattr(game, "atacantes", ())
    return f


def _aliado_en_linea_ataque(d: CardDef, c: Contexto) -> bool:
    """«Aliado en su Línea de Ataque»: tipo Aliado y zona exacta. PURA.

    No depende de la fase de Batalla (a diferencia de ``atacando_ahora``): el
    texto puede contar los Aliados que estan en la Linea de Ataque ahora.
    """
    from .cards import Zone

    inst = getattr(c, "instancia", None)
    return (d.tipo is CardType.ALIADO and inst is not None
            and inst.zona is Zone.LINEA_ATAQUE)


def _aliado_puede_declarar_ataque(d: CardDef, c: Contexto) -> bool:
    """«Aliado que pueda declarar ataque» (en Defensa, sin mareo ni veto). PURA."""
    from .cards import Zone, puede_interactuar

    inst = getattr(c, "instancia", None)
    game = getattr(c, "game", None)
    if d.tipo is not CardType.ALIADO or inst is None or game is None:
        return False
    if inst.zona is not Zone.LINEA_DEFENSA or not puede_interactuar(inst):
        return False
    if (inst.turno_entrada_juego >= game.state.turno
            and not (game.es_con_furia(inst)
                     or game.es_ataque_al_entrar(inst))):
        return False
    if game.es_no_atacable(inst):
        return False
    return bool(game.puede_atacar_aliado(inst)[0])


def distinto_tipo_de_las_elegidas() -> Filtro:
    """"tres cartas de distinto tipo" (el ejemplo del DAR, Glosario "Hasta")."""
    def f(d: CardDef, c: Contexto) -> bool:
        return all(d.tipo is not e.tipo for e in c.elegidas)
    f._relacion_buscar = "distinto_tipo"  # type: ignore[attr-defined]
    return f


def tipos_distintos_entre_ellas(*nombres: str) -> Filtro:
    """«un Aliado y un Arma» en UNA sola busqueda (#072 Remiel, ECL-012 Q6).

    Solo pasan cartas de esos tipos y cada tipo puede aparecer una vez entre las
    elegidas: con ``n`` = numero de tipos, el conjunto es un representante de
    cada tipo (en la medida de lo posible). Es ``distinto_tipo_entre_ellas``
    acotado a los tipos dados.
    """
    permitidos = tipo(*nombres)

    def f(d: CardDef, c: Contexto) -> bool:
        return permitidos(d, c) and all(d.tipo is not e.tipo for e in c.elegidas)
    f._relacion_buscar = "distinto_tipo"  # type: ignore[attr-defined]
    return f


# ---------------------------------------------------------------------------
# Combinadores
# ---------------------------------------------------------------------------

def y(*filtros: Filtro) -> Filtro:
    """Conjuncion: la carta debe cumplir TODOS."""
    def f(d: CardDef, c: Contexto) -> bool:
        return all(x(d, c) for x in filtros)
    return f


def o(*filtros: Filtro) -> Filtro:
    """Disyuncion: basta con cumplir uno."""
    def f(d: CardDef, c: Contexto) -> bool:
        return any(x(d, c) for x in filtros)
    return f


def no(filtro: Filtro) -> Filtro:
    """Negacion."""
    return lambda d, c: not filtro(d, c)


TODO: Filtro = _deja_pasar


# ---------------------------------------------------------------------------
# Filtros sin clase: acceso por nombre, para los programas de las cartas.
# Se registran con registrar_filtro para poder referirse "tipo:Aliado".
# ---------------------------------------------------------------------------

_REGISTRO: dict[str, Filtro] = {}


def registrar_filtro(nombre: str, f: Filtro) -> None:
    _REGISTRO[nombre] = f


def filtro_por_nombre(nombre: str) -> Filtro:
    # #2062: un coste publico, fijado por la rama de origen antes de D.
    if isinstance(nombre,str) and nombre.startswith("calfucura_2062_igual:"):
        try: coste=int(nombre.split(":",1)[1])
        except ValueError: raise KeyError("coste Calfucura invalido")
        if coste<0:raise KeyError("coste Calfucura invalido")
        return y(tipo("Aliado"),coste_exacto(coste))
    # Desafiar #2042: referencia publica congelada antes de Barajar.
    # El formato escalar permite reanudar Buscar tras Ofrenda sin retener la copia.
    if isinstance(nombre, str) and nombre.startswith("desafiar_2042:"):
        try:
            _, coste_s, nombre_hex = nombre.split(":")
            coste = int(coste_s)
            clave = bytes.fromhex(nombre_hex).decode("utf-8")
        except (ValueError, UnicodeDecodeError):
            raise KeyError("referencia Desafiar no valida")
        if coste < 0 or not clave or clave != clave_nombre(clave):
            raise KeyError("referencia Desafiar no valida")
        def _f_desafiar(d: CardDef, c: Contexto) -> bool:
            return (d.tipo is CardType.ALIADO and d.coste_oro == coste
                    and clave_nombre(d.nombre) != clave)
        return _f_desafiar
    if nombre not in _REGISTRO:
        if isinstance(nombre, str) and nombre.startswith("nombre_") and len(nombre) > 7:
            return de_nombre(nombre[7:])
        if isinstance(nombre, str) and nombre.startswith("aliado_razas_") and len(nombre) > 13:
            import unicodedata as _ud
            def _norm_r(s: str) -> str:
                return "".join(
                    ch for ch in _ud.normalize("NFD", s.casefold())
                    if _ud.category(ch) != "Mn"
                ).strip()
            objetivos = {_norm_r(p) for p in nombre[13:].split("_") if p}
            def _f_razas(d: CardDef, c: Contexto) -> bool:
                if d.tipo is not CardType.ALIADO:
                    return False
                return any(_norm_r(r) in objetivos for r in razas_de(d))
            return _f_razas
        raise KeyError(
            f"filtro desconocido: {nombre!r}. Registrados: {sorted(_REGISTRO)}"
        )
    return _REGISTRO[nombre]


# cobertura de las 55 cartas, por nombre de filtro. Se registra al importar
registrar_filtro("todo", TODO)
registrar_filtro("aliado_en_linea_ataque", _aliado_en_linea_ataque)
registrar_filtro("aliado_puede_declarar_ataque", _aliado_puede_declarar_ataque)
registrar_filtro("aliado", tipo("Aliado"))
registrar_filtro("arma", tipo("Arma"))
registrar_filtro("totem", tipo("Tótem"))
# F5 lote 129 (#1059 Valva Albe): «Totems de coste 1 o mas» para el coste
# de destruirlos al jugarla.
def _totem_coste_1_o_mas(d: CardDef, c: Contexto) -> bool:
    return (d.tipo is CardType.TOTEM
            and type(d.coste_oro) is int and d.coste_oro >= 1)

registrar_filtro("totem_coste_1_o_mas", _totem_coste_1_o_mas)


# F5 lote 129 (#1076 Tripulacion Maldita): «si es esa carta», esto es, la
# carta revelada coincide con el NOMBRE que el mismo efecto acaba de elegir
# con `nombrar`. Se compara por nombre propio normalizado (copias incluidas).
def _nombre_nombrado(d: CardDef, c: Contexto) -> bool:
    game = getattr(c, "game", None)
    if game is None:
        return False
    nombres = game.nombres_ultima_resolucion()
    if not nombres:
        return False
    objetivo = clave_nombre(d.nombre)
    return any(clave_nombre(str(n)) == objetivo for n in nombres)


registrar_filtro("nombre_nombrado", _nombre_nombrado)
registrar_filtro("oro", tipo("Oro"))
# F5 lote 128 (#1112 Valva Bailor): «cartas de coste 2 o menos y/o cartas de
# los Cementerios». La primera rama se mide con el coste IMPRESO; la segunda
# por la zona fisica de la copia (cualquier coste).
def _coste_2_o_menos_o_cementerio(d: CardDef, c: Contexto) -> bool:
    inst = getattr(c, "instancia", None)
    if (inst is not None
            and getattr(inst, "zona", None) is not None
            and inst.zona.value.casefold() == "cementerio"):
        return True
    return type(d.coste_oro) is int and d.coste_oro <= 2


registrar_filtro("coste_2_o_menos_o_cementerio",
                 _coste_2_o_menos_o_cementerio)
# F5 (#1234 Niebla de Muerte): filtro comodin para reglas que alcanzan
# cualquier carta (?las cartas puestas en el Cementerio este turno?).
registrar_filtro("cualquier_carta", lambda d, c: True)
registrar_filtro("talisman", tipo("Talismán"))
registrar_filtro("permanente", tipo("Aliado", "Arma", "Tótem"))
registrar_filtro("aliado_o_arma", tipo("Aliado", "Arma"))
registrar_filtro("aliado_u_oro", tipo("Aliado", "Oro"))
registrar_filtro("oro_o_arma", tipo("Oro", "Arma"))


def _arma_o_aliado_caballero(d: CardDef, c: Contexto) -> bool:
    """«un Arma o Aliado Caballero» (#2002/#2168 Bernardo O'Higgins)."""
    if d.tipo is CardType.ARMA:
        return True
    return d.tipo is CardType.ALIADO and "caballero" in razas_de(d)


registrar_filtro("arma_o_aliado_caballero", _arma_o_aliado_caballero)


def _caballero_guerrero_o_heroe(d: CardDef, c: Contexto) -> bool:
    """«Aliados Caballero, Guerrero o Héroe» (#2077 Macuñ)."""
    if d.tipo is not CardType.ALIADO:
        return False
    razas = razas_de(d)
    return any(r in razas for r in ("caballero", "guerrero", "heroe"))


registrar_filtro("caballero_guerrero_o_heroe", _caballero_guerrero_o_heroe)


def _guerrero_con_coste_maximo(n: int) -> Filtro:
    """«un Aliado Guerrero de coste N o menos» (raza impresa)."""
    maximo = coste_max(n)

    def _f(d: CardDef, c: Contexto) -> bool:
        return (d.tipo is CardType.ALIADO and "guerrero" in razas_de(d)
                and maximo(d, c))

    return _f


registrar_filtro("guerrero_coste_1_o_menos", _guerrero_con_coste_maximo(1))
registrar_filtro("guerrero_coste_2_o_menos", _guerrero_con_coste_maximo(2))
registrar_filtro("aliado_o_totem_coste_1_o_menos",
                 y(tipo("Aliado", "Tótem"), coste_max(1)))
registrar_filtro("oro_o_talisman", tipo("Oro", "Talismán"))
# F5 (#1040 Cochero de Sombras): ?un Aliado o Arma de coste 1?.
registrar_filtro(
    "aliado_o_arma_coste_1",
    y(tipo("Aliado", "Arma"), coste_exacto(1)))
# F5 lote 119 (#1214 Aubrey): «un Aliado o Arma de coste 2 o menos».
registrar_filtro(
    "aliado_o_arma_coste_2_o_menos",
    y(tipo("Aliado", "Arma"), coste_max(2)))
registrar_filtro("aliado_o_totem", tipo("Aliado", "Tótem"))
# F4 D.RESP (#018/#036 Guerra Celestial): «un Aliado o Tótem de coste 3 o
# menos» como objeto de la respuesta.
registrar_filtro("aliado_o_totem_coste_3_o_menos",
                 y(tipo("Aliado", "Tótem"), coste_max(3)))
def _aliado_coste_3_o_menos_o_totem(d: CardDef, c: Contexto) -> bool:
    """«un Aliado de coste 3 o menos o un Totem» (#2028)."""
    if d.tipo is CardType.ALIADO:
        return type(d.coste_oro) is int and d.coste_oro <= 3
    return d.tipo is CardType.TOTEM


registrar_filtro("aliado_coste_3_o_menos_o_totem",
                 _aliado_coste_3_o_menos_o_totem)
registrar_filtro("arma_o_totem", tipo("Arma", "Tótem"))
registrar_filtro("talisman_coste_1_o_menos",
                 y(tipo("Talismán"), coste_max(1)))
registrar_filtro("arma_o_totem_coste_2_o_menos",
                 y(tipo("Arma", "Tótem"), coste_max(2)))
registrar_filtro("arma_o_totem_coste_3_o_menos",
                 y(tipo("Arma", "Tótem"), coste_max(3)))
registrar_filtro("arma_o_totem_coste_2_o_mas",
                 y(tipo("Arma", "Tótem"), coste_min(2)))
# F5 (#1227 Muñeco Vudú): «Elige un Talismán o Tótem de ahí y Barájalo».
registrar_filtro("talisman_o_totem", tipo("Talismán", "Tótem"))
registrar_filtro("aliado_o_talisman", tipo("Aliado", "Talismán"))
registrar_filtro("totem_o_talisman_coste_3_o_menos",
                 y(tipo("Tótem", "Talismán"), coste_max(3)))
registrar_filtro("no_oro", no_tipo("Oro"))
registrar_filtro("no_talisman", no_tipo("Talismán"))
registrar_filtro("no_aliado_ni_talisman", no_tipo("Aliado", "Talismán"))
registrar_filtro("no_aliado", no_tipo("Aliado"))
registrar_filtro("coste_0", coste_exacto(0))
registrar_filtro("coste_0_o_sin_pagar", coste_0_o_sin_pagar)
# F4 lote K (AMB-171): «una carta de coste 1» y la union «coste 1 o 2» de la
# ranura opcional del Cementerio de #019/#038 El Gran Descenso.
registrar_filtro("coste_1", coste_exacto(1))
registrar_filtro("coste_1_o_2", o(coste_exacto(1), coste_exacto(2)))
registrar_filtro("coste_2", coste_exacto(2))
registrar_filtro("coste_3", coste_exacto(3))
registrar_filtro("coste_2_o_menos", coste_max(2))
# F4 D.RESP (#199 Voces de Hielo): "un Totem de coste 2 o menos".
registrar_filtro("totem_coste_2_o_menos", y(tipo("Tótem"), coste_max(2)))
# F5 (#1125 Ama del Tyn): "un Totem de coste 3 o menos".
registrar_filtro("totem_coste_3_o_menos", y(tipo("Tótem"), coste_max(3)))
registrar_filtro("coste_2_o_mas", coste_min(2))
registrar_filtro("coste_1_o_menos", coste_max(1))
registrar_filtro("coste_3_o_menos", coste_max(3))
registrar_filtro("aliado_dragon", y(tipo("Aliado"), de_raza("dragon")))
registrar_filtro("aliado_dragon_coste_3_o_mas",
                 y(tipo("Aliado"), de_raza("dragon"), coste_min(3)))


def _no_aliado_nombre_en_cementerio_o_destierro(d: CardDef,
                                                c: Contexto) -> bool:
    """Carta BLOQUEADA por «no jugar el nombre que ya está en tus zonas».

    Devuelve ``True`` cuando la candidata debe quedar prohibida: no es Aliado
    y su nombre ya está en el Cementerio o Destierro de su dueño. PURA.
    """
    if d.tipo is CardType.ALIADO:
        return False
    game = getattr(c, "game", None)
    inst = getattr(c, "instancia", None)
    if game is None or inst is None:
        return False
    dueno = inst.controller if inst.controller is not None else inst.owner
    if dueno is None:
        return False
    from .cards import Zone

    nombre = game.state.nombre_de(inst)
    for zona in (Zone.CEMENTERIO, Zone.DESTIERRO):
        for carta in game.state.jugadores[dueno].zona(zona):
            if game.state.nombre_de(carta) == nombre:
                return True
    return False


registrar_filtro("no_aliado_nombre_en_cementerio_o_destierro",
                 _no_aliado_nombre_en_cementerio_o_destierro)
registrar_filtro("coste_4_o_menos", coste_max(4))
registrar_filtro("coste_1_o_mas", coste_min(1))      # ECL-027 P4 (#005)
registrar_filtro("coste_3_o_mas", coste_min(3))
registrar_filtro("coste_4_o_mas", coste_min(4))
registrar_filtro("sello", del_grupo("Sello"))
registrar_filtro("copia_de_arakiel", con_nombre("Arakiel"))     # ECL-029 P3
# F4 edicion 168: «Cuando sea Barajado desde tu mano ... puedes jugarlo»
# (#2059 Kanillu, #2141 Tres Pascualas). El disparador `movida` reencuentra la
# copia en el Castillo por su nombre, como Arakiel (#126).
registrar_filtro("copia_de_kanillu", con_nombre("Kanillu"))
registrar_filtro("copia_de_tres_pascualas", con_nombre("Tres Pascualas"))
registrar_filtro("copia_de_animas_de_cucao", con_nombre("Ánimas de Cucao"))
registrar_filtro("copia_de_tue_tue", con_nombre("Tue Tue"))
# F4 edicion 168 (#2101 Laftrache): «Baraja los Aliados oponentes de Fuerza
# menor a este Aliado». Necesita la instancia y la FUENTE en juego, asi que el
# verbo `barajar` entrega `game` y `referencia_uid` en el Contexto.
registrar_filtro("copia_de_laftrache", con_nombre("Laftrache"))
registrar_filtro("copia_de_pincoy", con_nombre("Pincoy"))
registrar_filtro("copia_de_escudo_nacional", con_nombre("Escudo Nacional"))
registrar_filtro("copia_de_fuerte_de_niebla", con_nombre("Fuerte de Niebla"))
registrar_filtro(
    "oro_no_tukuturi",
    lambda d, c: d.tipo is CardType.ORO and d.nombre != "Tukuturi",
)


def _aliado_fuerza_menor_que_fuente(d: CardDef, c: Contexto) -> bool:
    if d.tipo is not CardType.ALIADO:
        return False
    if c.game is None or c.instancia is None or c.referencia_uid is None:
        return False
    fuente = None
    for jugador in c.game.state.jugadores:
        for inst in jugador.todas():
            if inst.uid == c.referencia_uid:
                fuente = inst
                break
        if fuente is not None:
            break
    if fuente is None:
        return False
    return c.game.fuerza_efectiva(c.instancia) < c.game.fuerza_efectiva(fuente)


registrar_filtro("aliado_fuerza_menor_que_fuente",
                 _aliado_fuerza_menor_que_fuente)


def _aliado_fuerza_menor_o_igual_que_fuente(d: CardDef, c: Contexto) -> bool:
    if d.tipo is not CardType.ALIADO:
        return False
    if c.game is None or c.instancia is None or c.referencia_uid is None:
        return False
    fuente = None
    for jugador in c.game.state.jugadores:
        for inst in jugador.todas():
            if inst.uid == c.referencia_uid:
                fuente = inst
                break
        if fuente is not None:
            break
    if fuente is None:
        return False
    if fuente.zona.en_juego:
        f_fuente = c.game.fuerza_efectiva(fuente)
    else:
        lki = getattr(c.game, "_datos_origen_salida", {}).get(fuente.uid) or {}
        if "fuerza_efectiva" in lki and lki["fuerza_efectiva"] is not None:
            f_fuente = int(lki["fuerza_efectiva"])
        else:
            f_fuente = c.game.db.get(fuente.def_id).fuerza or 0
    return c.game.fuerza_efectiva(c.instancia) <= f_fuente


registrar_filtro("aliado_fuerza_menor_o_igual_que_fuente",
                 _aliado_fuerza_menor_o_igual_que_fuente)
def _coste_hasta_uno_mas_que_fuente(d: CardDef, c: Contexto) -> bool:
    """Carta de coste <= coste de la fuente + 1 (#2197 Arturo Prat)."""
    if c.game is None or c.referencia_uid is None:
        return False
    fuente = None
    for jugador in c.game.state.jugadores:
        for inst in jugador.todas():
            if inst.uid == c.referencia_uid:
                fuente = inst
                break
        if fuente is not None:
            break
    if fuente is None:
        return False
    coste_fuente = c.game.state.definicion_efectiva(fuente).coste_oro
    if type(coste_fuente) is not int or type(d.coste_oro) is not int:
        return False
    return d.coste_oro <= coste_fuente + 1


registrar_filtro("coste_hasta_uno_mas_que_fuente",
                 _coste_hasta_uno_mas_que_fuente)
# F5 (#1061 Reina Ana): «Cuando sea Barajado de tu mano, puedes jugarlo...».
registrar_filtro("copia_de_reina_ana", con_nombre("Reina Ana"))
# F5 (#1015 Mordida de Vampiro): «por cada otra Mordida de Vampiro en tu
# Destierro». Copia por NOMBRE (Glosario «Copia», AMB-060).
registrar_filtro("copia_de_mordida_de_vampiro",
                 con_nombre("Mordida de Vampiro"))
registrar_filtro("totem_monte", y(tipo("Tótem"), del_grupo("Monte")))
registrar_filtro("sombra", de_raza("sombra"))
registrar_filtro("bestia", de_raza("bestia"))
# «Un Aliado Bestia» (#069 Mammon): raza impresa o adquirida y tipo Aliado.
registrar_filtro("aliado_bestia", y(tipo("Aliado"), de_raza("bestia")))
registrar_filtro("eterno", de_raza("eterno"))
registrar_filtro("jinete",
    lambda d, _c: d.tipo is CardType.ALIADO
    and d.nombre.casefold().startswith("jinete "),
)
# F4 lote O (#297 Cambiar de Tamaño): «un Aliado que haya atacado este turno».
registrar_filtro("ataco_este_turno", ataco_este_turno())
registrar_filtro("faerie", de_raza("faerie"))
registrar_filtro("aliado_faerie", y(tipo("Aliado"), de_raza("faerie")))
registrar_filtro("hero", de_raza("heroe"))
registrar_filtro("aliado_heroe", y(tipo("Aliado"), de_raza("heroe")))
registrar_filtro("ony_3272_heroe_no_odiseo", y(tipo("Aliado"), de_raza("heroe"), no_nombre("Odiseo")))
registrar_filtro("guerrero", de_raza("guerrero"))
registrar_filtro("sacerdote", de_raza("sacerdote"))
# F4 edicion 168 (#2066 Huenchur): «un Aliado Sacerdote de tu mano».
registrar_filtro("aliado_sacerdote",
                 y(tipo("Aliado"), de_raza("sacerdote")))
registrar_filtro("caballero", de_raza("caballero"))
registrar_filtro("dragon", de_raza("dragon"))
# Arquetipos por concordancia de nombre. NO son razas: son raices lexicas
# (DAR Furia Extendido 4.9). Se registran con prefijo "nombre_" para que
# nadie los confunda con un filtro de raza al leer un programa de carta.
registrar_filtro("nombre_azi", de_nombre("azi"))
# F4 edicion 168 (#2086 Princesa Tamaya): «si buscaste un Dinosaurio». La
# edicion no contiene ninguna carta con esa raza, pero el filtro debe existir
# para que la clausula condicional quede conectada y falle cerrada.
registrar_filtro("dinosaurio", de_raza("dinosaurio"))
# F4 edicion 168 (#2147 Ignacio de la Carrera): «Si buscaste un Carrera».
# No es una Raza impresa: es la familia de nombres «Carrera».
registrar_filtro(
    "nombre_carrera",
    lambda d, c: "carrera" in str(d.nombre).casefold(),
)
registrar_filtro(
    "nombre_eva",
    lambda d, c: str(d.nombre).strip().casefold() == "eva",
)
# F4 lote C (#271 Eva): «busca a Adan» es una busqueda por nombre exacto; el
# nombre impreso lleva tilde, asi que se compara con la forma canonica.
registrar_filtro("nombre_adan", con_nombre("Ad\u00e1n"))
# F5 Dracula (#1071 Las Novias / #1072 Renfield): «una carta Dracula» es una
# carta cuyo NOMBRE contiene la raiz «Dracula» (El Conde, Castillo, Prisionero,
# Las Novias). No es una raza ni un arquetipo del catalogo de AyD.
def _nombre_contiene(raiz: str) -> Filtro:
    """Nombre impreso que contiene ``raiz``, sin distinguir tildes."""
    import unicodedata

    def plano(texto: str) -> str:
        return "".join(
            ch for ch in unicodedata.normalize("NFKD", str(texto))
            if not unicodedata.combining(ch)).strip().casefold()

    objetivo = plano(raiz)

    def f(d: CardDef, _c: Contexto) -> bool:
        return objetivo in plano(d.nombre)

    return f


registrar_filtro("nombre_dracula", _nombre_contiene("Dr\u00e1cula"))
registrar_filtro("nombre_las_novias", con_nombre("Las Novias de Dr\u00e1cula"))
registrar_filtro("oro_o_azi", o(tipo("Oro"), de_nombre("azi")))
registrar_filtro("nombre_titan", de_nombre("titan"))
# «Aliados Titán»: el nombre solo no basta, hay Armas y Tótems Titán.
registrar_filtro("aliado_titan", y(tipo("Aliado"), de_nombre("titan")))
registrar_filtro("aliado_o_sello", o(tipo("Aliado"), de_nombre("sello")))
registrar_filtro("nombre_tenshi", de_nombre("tenshi"))
registrar_filtro("nombre_ignis", de_nombre("ignis"))
# FAQ Imperio Titanes, Ignis Desatado: puede buscar Aniquilar Titanes.
# Sólo la búsqueda de Ignis; no añadirlo globalmente al arquetipo Titán.
registrar_filtro("carta_ignis_o_titan",
                 o(de_nombre("ignis"), de_nombre("titan"), de_nombre_exacto("Aniquilar Titanes")))
registrar_filtro("aliado_titan_o_ignis", y(tipo("Aliado"), o(de_nombre("titan"), de_nombre("ignis"))))
registrar_filtro("talisman_coste_2_o_mas", y(tipo("Talismán"), coste_min(2)))
def _fuera_del_juego(d: CardDef, c: Contexto) -> bool:
    inst = getattr(c, "instancia", None)
    return inst is not None and not inst.zona.en_juego
registrar_filtro("fuera_del_juego", _fuera_del_juego)
registrar_filtro("oro_o_coste_0", o(tipo("Oro"), coste_exacto(0)))
registrar_filtro("oro_o_coste_1_o_menos", o(tipo("Oro"), coste_max(1)))
def _no_oro_no_dueno(d: CardDef, c: Contexto) -> bool:
    if d.tipo is CardType.ORO:
        return False
    inst = getattr(c, "instancia", None)
    return (inst is not None and inst.zona.en_juego
            and inst.controller is not None and inst.controller != inst.owner)
registrar_filtro("no_oro_no_dueno", _no_oro_no_dueno)
registrar_filtro("nombre_bandido", de_nombre("bandido"))

# Interpretacion local Imperio: Neira (LTD 055-157 R) concuerda por nombre
# para el aura de Szgany #1094. No amplia el arquetipo para otros efectos.
_bandido_previo_aura_szgany = filtro_por_nombre("nombre_bandido")
_nombre_neira_aura_szgany = de_nombre_exacto("Bandido Neira")


def _bandido_aura_szgany(d: CardDef, c: Contexto) -> bool:
    if _bandido_previo_aura_szgany(d, c):
        return True
    edicion = c.game.db.ediciones.get(d.edicion_id, {}) if c.game is not None else {}
    return (
        d.tipo is CardType.ALIADO
        and c.instancia is not None
        and c.instancia.zona.en_juego
        and str(d.numero).lstrip("0") == "2061"
        and edicion.get("slug") == "libertadores"
        and _nombre_neira_aura_szgany(d, c)
    )


registrar_filtro("bandido_aura_szgany", _bandido_aura_szgany)

# F4 edicion 168 (#2102 Rosa Pincheira): «busca un Pincheira».
registrar_filtro("nombre_pincheira", _nombre_contiene("Pincheira"))
registrar_filtro("nombre_dinosaurio", _nombre_contiene("Dinosaurio"))
registrar_filtro("aliado_holmes", y(tipo("Aliado"), _nombre_contiene("Holmes")))
registrar_filtro("aliado_sherlock_holmes_exacto", y(tipo("Aliado"), de_nombre_exacto("Sherlock Holmes")))
registrar_filtro("atacando_ahora", atacando_ahora())

def _atacante_cancelable(d: CardDef, c: Contexto) -> bool:
    """El ataque existe ahora y no hay prohibición de cancelarlo. PURA."""
    from . import continuas as C
    from .cards import estado_temporal
    inst,game=getattr(c,"instancia",None),getattr(c,"game",None)
    if inst is None or game is None or inst.uid not in game.atacantes:
        return False
    return not (C.prohibido_por_verbo(game,inst,"cancelar_ataque")
                or estado_temporal(inst,"no_cancelar_ataque")
                or C.no_cancelar_ataque(game,inst))

registrar_filtro("atacante_cancelable", _atacante_cancelable)
registrar_filtro("aliado_no_dinosaurio",
                 y(tipo("Aliado"), no(_nombre_contiene("Dinosaurio"))))
registrar_filtro("aliado_pincheira",
                 y(tipo("Aliado"), _nombre_contiene("Pincheira")))
registrar_filtro("aliado_no_pincheira",
                 y(tipo("Aliado"), no(_nombre_contiene("Pincheira"))))
registrar_filtro("nombre_sello", de_nombre("sello"))
registrar_filtro("nombre_angel", de_nombre("angel"))
# F4 edicion 168 (#2098 Angel del Desierto): «busca un Angel» por NOMBRE
# IMPRESO. El unico Angel de la edicion es la propia carta; el filtro queda
# conectado y encontraria otra copia si estuviera en el Castillo.
registrar_filtro("nombre_angel_impreso", _nombre_contiene("Angel"))
registrar_filtro("nombre_el_trauco", _nombre_contiene("El Trauco"))
registrar_filtro("nombre_bandido_impreso", _nombre_contiene("Bandido"))


def mismo_coste_distinto_nombre_que_referencia() -> Filtro:
    """«de coste igual y distinto nombre» que la carta de referencia.

    F4 edicion 168 (#2042 Desafiar la Autoridad). La referencia viaja en
    ``Contexto.referencia`` (la fija el verbo ``buscar_segun_aliado``).
    """
    def f(d: CardDef, c: Contexto) -> bool:
        base = c.referencia
        if base is None:
            return False
        return (d.tipo is CardType.ALIADO and d.coste_oro == base.coste_oro
                and clave_nombre(d.nombre) != clave_nombre(base.nombre))

    return f


registrar_filtro("mismo_coste_distinto_nombre",
                 mismo_coste_distinto_nombre_que_referencia())
# F4 oleada 3 / D.HIST (#176 Tesoro de Bandido): «un Aliado o Bandido» = un
# Aliado, o una carta Bandido de cualquier tipo (DUDA 5 de F4_oleada3_hist.md).
registrar_filtro("aliado_o_bandido",
                 o(tipo("Aliado"), de_nombre("bandido")))

registrar_filtro("mismo_tipo", misma_clase_que())
registrar_filtro("mismo_nombre", mismo_nombre_que())
registrar_filtro("otro_aliado", no_nombre())
registrar_filtro("distinto_nombre_entre_ellas", distinto_de_las_elegidas())


def _fuerza_efectiva_de(c, pred):
    """Aplica ``pred(fuerza)`` a la Fuerza EFECTIVA de la instancia (D.FILTRO)."""
    from . import continuas as C  # noqa: F401  (asegura el paquete)
    from .cards import CardType

    inst = getattr(c, "instancia", None)
    game = getattr(c, "game", None)
    if inst is None or game is None:
        return False
    if game.state.tipo_efectivo(inst) is not CardType.ALIADO:
        return False
    return pred(game.fuerza_efectiva(inst))


def portando_arma(d, c) -> bool:
    """``tus Aliados que portan un Arma`` / ``un Aliado con Arma``.

    F4 D.FILTRO (#070 Danel, #141 Armadura Celestial). Necesita la INSTANCIA:
    "portar" es una relacion viva (``CardInst.armas``), no una propiedad del
    texto impreso. Sin instancia (busquedas que filtran definiciones) no se
    cumple.
    """
    inst = getattr(c, "instancia", None)
    return bool(inst is not None and getattr(inst, "armas", None))


_EVALUANDO_CON_FURIA: set[int] = set()


def _con_furia(d, c):
    from . import continuas as C
    from .keywords import KW_FURIA

    inst = getattr(c, "instancia", None)
    game = getattr(c, "game", None)
    if inst is None or game is None:
        return False
    clave = id(game)
    if clave in _EVALUANDO_CON_FURIA:
        # Reentrada: una aura cuyo filtro/condicion pregunta por Furia provoca
        # que ``keywords_con_auras`` vuelva a evaluar auras (y en condiciones
        # como ``controlas_otro`` iteraria sobre otras UID generando O(N!)).
        # Se responde con las keywords de la copia (impresas y concedidas) sin
        # reabrir auras.
        from .cards import keywords_efectivas

        return bool(keywords_efectivas(inst) & KW_FURIA)
    _EVALUANDO_CON_FURIA.add(clave)
    try:
        return bool(C.keywords_con_auras(game, inst) & KW_FURIA)
    finally:
        _EVALUANDO_CON_FURIA.discard(clave)


# F4 oleada 3 / D.FILTRO. La Fuerza se lee EFECTIVA (auras y efectos incluidos);
# sin instancia/partida falla cerrado.
registrar_filtro("fuerza_0", lambda d, c: _fuerza_efectiva_de(c, lambda f: f == 0))
registrar_filtro("fuerza_0_o_menos",
                 lambda d, c: _fuerza_efectiva_de(c, lambda f: f <= 0))
# F5 Dracula: umbrales de Fuerza sobre Aliados. La Fuerza se lee EFECTIVA
# (auras y efectos incluidos); sin instancia/partida falla cerrado.
registrar_filtro("aliado_fuerza_1_o_menos",
                 lambda d, c: _fuerza_efectiva_de(c, lambda f: f <= 1))
registrar_filtro("aliado_fuerza_2_o_menos",
                 lambda d, c: _fuerza_efectiva_de(c, lambda f: f <= 2))
registrar_filtro("aliado_fuerza_3_o_menos",
                 lambda d, c: _fuerza_efectiva_de(c, lambda f: f <= 3))
registrar_filtro("aliado_fuerza_4_o_menos",
                 lambda d, c: _fuerza_efectiva_de(c, lambda f: f <= 4))
registrar_filtro("aliado_fuerza_5_o_menos",
                 lambda d, c: _fuerza_efectiva_de(c, lambda f: f <= 5))
registrar_filtro("aliado_fuerza_3_o_mas",
                 lambda d, c: _fuerza_efectiva_de(c, lambda f: f >= 3))
registrar_filtro("aliado_fuerza_4_o_mas",
                 lambda d, c: _fuerza_efectiva_de(c, lambda f: f >= 4))
registrar_filtro("aliado_fuerza_5_o_mas",
                 lambda d, c: _fuerza_efectiva_de(c, lambda f: f >= 5))
registrar_filtro("con_furia", _con_furia)
_EVALUANDO_CON_IMBLOQUEABLE: set[int] = set()


def _con_imbloqueable(d, c):
    from . import continuas as C
    from .keywords import KW_IMBLOQUEABLE

    inst = getattr(c, "instancia", None)
    game = getattr(c, "game", None)
    if inst is None or game is None:
        return bool(getattr(d, "texto_flags", 0) & KW_IMBLOQUEABLE)
    clave = id(game)
    if clave in _EVALUANDO_CON_IMBLOQUEABLE:
        from .cards import keywords_efectivas

        return bool(keywords_efectivas(inst) & KW_IMBLOQUEABLE)
    _EVALUANDO_CON_IMBLOQUEABLE.add(clave)
    try:
        return bool(C.keywords_con_auras(game, inst) & KW_IMBLOQUEABLE)
    finally:
        _EVALUANDO_CON_IMBLOQUEABLE.discard(clave)


# F5 (#1231 Guadaña de Santa Muerte): «Aliados con Furia o Imbloqueable».
registrar_filtro("con_furia_o_imbloqueable",
                 lambda d, c: _con_furia(d, c) or _con_imbloqueable(d, c))
_EVALUANDO_CON_EXHUMAR: set[int] = set()


def _con_exhumar(d, c):
    from . import continuas as C
    from .keywords import KW_EXHUMAR

    inst = getattr(c, "instancia", None)
    game = getattr(c, "game", None)
    if inst is None or game is None:
        return False
    clave = id(game)
    if clave in _EVALUANDO_CON_EXHUMAR:
        from .cards import keywords_efectivas

        return bool(keywords_efectivas(inst) & KW_EXHUMAR)
    _EVALUANDO_CON_EXHUMAR.add(clave)
    try:
        return bool(C.keywords_con_auras(game, inst) & KW_EXHUMAR)
    finally:
        _EVALUANDO_CON_EXHUMAR.discard(clave)


registrar_filtro("con_exhumar", _con_exhumar)
registrar_filtro("aliado_con_exhumar", y(tipo("Aliado"), _con_exhumar))
registrar_filtro(
    "aliado_coste_2_o_menos_con_exhumar",
    y(tipo("Aliado"), coste_max(2), _con_exhumar),
)
registrar_filtro(
    "aliado_coste_2_o_menos_sin_exhumar",
    y(tipo("Aliado"), coste_max(2), no(_con_exhumar)),
)

_EVALUANDO_CON_INDESTRUCTIBLE: set[int] = set()


def _con_indestructible(d, c):
    from . import continuas as C
    from .keywords import KW_INDESTRUCTIBLE

    inst = getattr(c, "instancia", None)
    game = getattr(c, "game", None)
    if inst is None or game is None:
        return False
    clave = id(game)
    if clave in _EVALUANDO_CON_INDESTRUCTIBLE:
        from .cards import keywords_efectivas

        return bool(keywords_efectivas(inst) & KW_INDESTRUCTIBLE)
    _EVALUANDO_CON_INDESTRUCTIBLE.add(clave)
    try:
        return bool(C.keywords_con_auras(game, inst) & KW_INDESTRUCTIBLE)
    finally:
        _EVALUANDO_CON_INDESTRUCTIBLE.discard(clave)


def _con_furia_o_exhumar_o_indestructible(d, c):
    return (_con_furia(d, c) or _con_exhumar(d, c)
            or _con_indestructible(d, c))


# #2156 Vuelo del Raiquen: «Aliado con Furia, Exhumar o
# Indestructible de coste 2 o menos».
registrar_filtro("con_indestructible", _con_indestructible)
registrar_filtro(
    "con_furia_o_exhumar_o_indestructible",
    _con_furia_o_exhumar_o_indestructible,
)
registrar_filtro(
    "aliado_coste_2_o_menos_con_furia_o_exhumar_o_indestructible",
    y(tipo("Aliado"), coste_max(2), _con_furia_o_exhumar_o_indestructible),
)


def _aliado_en_linea_defensa(d, c):
    """Aliado que esta AHORA en la Linea de Defensa (#1115 Ileana)."""
    from .cards import CardType
    from .zones import Zone

    inst = getattr(c, "instancia", None)
    return (inst is not None and inst.zona is Zone.LINEA_DEFENSA
            and d.tipo is CardType.ALIADO)


registrar_filtro("aliado_en_linea_defensa", _aliado_en_linea_defensa)
# F5 Dracula (#1017 Cementerio Maldito): «cartas de ese tipo de coste 1 o mas».
registrar_filtro("aliado_coste_1_o_mas", y(tipo("Aliado"), coste_min(1)))
registrar_filtro("arma_coste_1_o_mas", y(tipo("Arma"), coste_min(1)))
registrar_filtro("totem_coste_1_o_mas", y(tipo("Tótem"), coste_min(1)))
# F4 D.CONTROL/D.COMBATE (#052 Beleth): «Aliados de coste 1 que no sean Beleth».
registrar_filtro(
    "aliado_coste_1_no_beleth",
    lambda d, _c: (d.tipo is CardType.ALIADO and d.coste_oro == 1
                   and d.nombre.casefold() != "beleth"),
)
registrar_filtro("distinto_tipo_entre_ellas", distinto_tipo_de_las_elegidas())
registrar_filtro("aliado_y_arma_distintos", tipos_distintos_entre_ellas("Aliado", "Arma"))
registrar_filtro("aliado_y_totem_distintos", tipos_distintos_entre_ellas("Aliado", "Tótem"))

def _aliado_y_talisman_coste_2_distintos(d, c):
    return (d.coste_oro is not None and d.coste_oro >= 2
            and _killbird_tipos(d, c))

_killbird_tipos = tipos_distintos_entre_ellas("Aliado", "Talismán")
_aliado_y_talisman_coste_2_distintos._relacion_buscar = "distinto_tipo"
registrar_filtro("aliado_y_talisman_coste_2_distintos", _aliado_y_talisman_coste_2_distintos)

registrar_filtro("mismo_nombre_entre_ellas", mismo_nombre_entre_ellas())
registrar_filtro("mismo_tipo_entre_ellas", mismo_tipo_entre_ellas())


def no_talisman_del_mismo_tipo_entre_ellas() -> Filtro:
    """"Busca dos cartas **del mismo tipo que no sea Talismán**" (#102, F3
    etapa 8C-3): ninguna es Talismán y todas comparten tipo ENTRE SÍ. No lleva
    ``_relacion_buscar`` a propósito: la ruta rápida por grupos de tipo no
    conoce la exclusión del Talismán, así que el máximo legal se calcula con
    la exploración genérica del contexto (exacta y acotada)."""
    def f(d: CardDef, c: Contexto) -> bool:
        if d.tipo is CardType.TALISMAN:
            return False
        return not c.elegidas or d.tipo is c.elegidas[0].tipo
    return f


registrar_filtro("no_talisman_mismo_tipo_entre_ellas",
                 no_talisman_del_mismo_tipo_entre_ellas())
# F3 etapa 6 / ECL-022: el texto vacío puede venir de la impresión, la
# conversión, el silencio de instancia, una continua o un nombre silenciado.
# ``continuas.silenciada`` resuelve los dos últimos casos y aplica la
# protección. Durante su propio cálculo usa un estado hipotético ya fijado,
# por lo que esta llamada no crea un ciclo entre el filtro y las continuas.
def _sin_habilidad_ahora(d: CardDef, contexto: Contexto) -> bool:
    if not d.habilidad.strip():
        return True
    game = getattr(contexto, "game", None)
    inst = getattr(contexto, "instancia", None)
    if game is None or inst is None:
        return False
    from . import continuas as C

    return C.silenciada(game, inst)


def _convertida_no_oro(d: CardDef, contexto: Contexto) -> bool:
    """F3 etapa 8C-2 (#136): carta EN JUEGO con una conversion vigente (en su
    mismo u otro tipo) que no es un Oro ahora. Necesita la instancia."""
    game = getattr(contexto, "game", None)
    inst = getattr(contexto, "instancia", None)
    if game is None or inst is None or inst.conversion is None:
        return False
    return game.state.tipo_efectivo(inst) is not CardType.ORO


registrar_filtro("convertida_no_oro", _convertida_no_oro)
registrar_filtro("sin_habilidad", _sin_habilidad_ahora)
registrar_filtro("sin_habilidad_no_oro",
                 y(_sin_habilidad_ahora, no_tipo("Oro")))
registrar_filtro("oro_sin_habilidad",
                 lambda d, c: d.tipo is CardType.ORO and _sin_habilidad_ahora(d, c))
# F5 (#1122 Legua Muerta): ?Oro con habilidad? = Oro con caja de texto impresa.
registrar_filtro("oro_con_habilidad",
                 lambda d, c: d.tipo is CardType.ORO
                 and bool((d.habilidad or "").strip()))
# F4 D.CONVERTIR (#063 Trompeta del Apocalipsis): «Aliados sin habilidad» =
# Aliados EN JUEGO cuya caja de texto efectiva esta vacia (impresa vacia,
# conversion con sin_habilidad o silencio vigente). Lo usa el conteo dinamico
# del Botar posterior a la puesta en juego del rival.
registrar_filtro("aliado_sin_habilidad",
                 y(tipo("Aliado"), _sin_habilidad_ahora))
registrar_filtro(
    "no_jinete_ni_oro",
    lambda d, c: d.tipo is not CardType.ORO
    and not de_nombre("jinete")(d, c),
)
registrar_filtro("oro_o_coste_2_o_menos", o(tipo("Oro"), coste_max(2)))
# F5 (#1229 Tamales): «las habilidades de Oros y cartas de coste 2 o mas».
registrar_filtro("oro_o_coste_2_o_mas", o(tipo("Oro"), coste_min(2)))
# F4 oleada 3 (#277/#293 Acabar la esperanza): «Convierte un Oro o carta de
# coste 3 o menos». Filtro genérico de tipo/coste, reutilizable.
registrar_filtro("oro_o_coste_3_o_menos", o(tipo("Oro"), coste_max(3)))
registrar_filtro("aliado_coste_2_o_menos", y(tipo("Aliado"), coste_max(2)))
registrar_filtro("aliado_coste_1_o_menos", y(tipo("Aliado"), coste_max(1)))
registrar_filtro("no_aliado_coste_2_o_menos",
                  y(no_tipo("Aliado"), coste_max(2)))
registrar_filtro("aliado_coste_3_o_menos", y(tipo("Aliado"), coste_max(3)))
registrar_filtro("aliado_coste_4_o_menos", y(tipo("Aliado"), coste_max(4)))
# F4 edicion 168 (#2182 Los Pincheira): «un Aliado de coste 1 o menos o de
# Fuerza 2 o menos».
registrar_filtro(
    "aliado_coste_1_o_menos_o_fuerza_2_o_menos",
    lambda d, c: (d.tipo is CardType.ALIADO
                  and ((type(d.coste_oro) is int and d.coste_oro <= 1)
                       or (type(d.fuerza) is int and d.fuerza <= 2))),
)


def _aliado_distinto_coste_entre_ellas(d: CardDef, c: Contexto) -> bool:
    """#2062 Calfucura: «dos Aliados de distinto coste» en la misma busqueda."""
    if d.tipo is not CardType.ALIADO:
        return False
    return all(e.coste_oro != d.coste_oro for e in c.elegidas)


_aliado_distinto_coste_entre_ellas._relacion_buscar = "distinto_coste"  # type: ignore[attr-defined]
registrar_filtro("aliado_distinto_coste_entre_ellas",
                 _aliado_distinto_coste_entre_ellas)


def _oro_no_aurora_de_chile(d: CardDef, c: Contexto) -> bool:
    """#2036 Aurora de Chile: «dos Oros que no sean Aurora de Chile»."""
    return d.tipo is CardType.ORO and d.nombre != "Aurora de Chile"


registrar_filtro("oro_no_aurora_de_chile", _oro_no_aurora_de_chile)

# F4 edicion 168 (#2251/#2254 Empanada, Pebre, Anticucho, Terremoto): busquedas
# por NOMBRE impreso exacto dentro de la familia gastronomica.
registrar_filtro("nombre_pebre", _nombre_contiene("Pebre"))
registrar_filtro("nombre_plaga_ratas_exacto", de_nombre_exacto("Plaga de Ratas"))
registrar_filtro("nombre_chinivilu", _nombre_contiene("Chinivilu"))
registrar_filtro(
    "nombre_terremoto_o_pie_de_cueca",
    lambda d, c: ("terremoto" in str(d.nombre).casefold()
                  or "pie de cueca" in str(d.nombre).casefold()),
)
registrar_filtro("nombre_empanada", _nombre_contiene("Empanada"))
registrar_filtro(
    "nombre_anticucho_o_terremoto",
    lambda d, c: ("anticucho" in str(d.nombre).casefold()
                  or "terremoto" in str(d.nombre).casefold()),
)

# F4 edicion 168 (#2054 Viracocha): «un Aliado o Totem de coste 1».
registrar_filtro("aliado_o_totem_coste_1",
                 y(tipo("Aliado", "Tótem"), coste_exacto(1)))

# F4 edicion 168 (#2084 Rey de los Pajaros): un Aliado de coste 1 que no sea
# la propia carta.
def _aliado_coste_1_no_rey_de_los_pajaros(
        d: CardDef, c: Contexto) -> bool:
    return (d.tipo is CardType.ALIADO and d.coste_oro == 1
            and d.nombre != "Rey de los Pájaros")


registrar_filtro("aliado_coste_1_no_rey_de_los_pajaros",
                 _aliado_coste_1_no_rey_de_los_pajaros)
registrar_filtro("aliado_coste_3", y(tipo("Aliado"), coste_exacto(3)))
registrar_filtro("aliado_coste_2", y(tipo("Aliado"), coste_exacto(2)))
registrar_filtro("aliado_coste_1", y(tipo("Aliado"), coste_exacto(1)))
registrar_filtro("aliado_coste_b1_1_dracula_reimp", y(tipo("Aliado"), coste_exacto(1)))
registrar_filtro("arma_coste_2_o_menos", y(tipo("Arma"), coste_max(2)))
registrar_filtro("arma_coste_1", y(tipo("Arma"), coste_exacto(1)))
registrar_filtro("aliado_o_totem_coste_3_o_mas", y(tipo("Aliado", "Tótem"), coste_min(3)))
registrar_filtro("totem_coste_2_o_mas", y(tipo("Tótem"), coste_min(2)))
# F4 oleada 3 / D.TRIGMOV (#004/#054 Uriel, #156 Yomiel)
registrar_filtro("aliado_coste_2_o_mas", y(tipo("Aliado"), coste_min(2)))
registrar_filtro("aliado_coste_3_o_mas", y(tipo("Aliado"), coste_min(3)))
registrar_filtro("talisman_coste_1_o_mas", y(tipo("Talismán"), coste_min(1)))
# F1 etapa 5 (objetivos `jugada_en_curso`): «Anula un Talismán / un Tótem de
# coste 2 o menos» (#041, #199). Extensión de la gramática, no del catálogo.
registrar_filtro("talisman_coste_2_o_menos", y(tipo("Talismán"), coste_max(2)))
# F4 D.BUSCAR (#105 Conocimiento Prohibido): «un Talismán ... de coste 3 o
# menos». Filtro generico de tipo+coste, reutilizable por cualquier carta.
registrar_filtro("talisman_coste_3_o_menos", y(tipo("Talismán"), coste_max(3)))
registrar_filtro("talisman_coste_1",
                 y(tipo("Talismán"), coste_exacto(1)))
registrar_filtro("totem_coste_2_o_menos", y(tipo("Tótem"), coste_max(2)))


def _totem_coste_2_o_menos_con_etb(d: CardDef, c: Contexto) -> bool:
    """Tótem de coste 2 o menos con un ETB propio reutilizable (#1069).

    «Utiliza la habilidad de un Tótem ... como si estuviera entrando en juego»
    solo tiene efecto si el Tótem EN JUEGO tiene un disparador ``etb`` y puede
    dispararlo ahora (silencio, Fuerza 0 o restricciones ``disparar``). Se
    excluye en la propia ranura para no gastar la elección en un Tótem que no
    haría nada; la habilidad utilizable es el ETB PROPIO, no los observadores
    ``entrada``. Sin contexto de partida (filtros de definición) se deja pasar:
    el motor real siempre consulta con ``game``/``instancia``. PURA.
    """
    if d.tipo is not CardType.TOTEM or d.coste_oro is None or d.coste_oro > 2:
        return False
    game = getattr(c, "game", None)
    inst = getattr(c, "instancia", None)
    if game is None or inst is None:
        return True
    if not any(getattr(x, "evento", None) == "etb"
               for x in game.registro.de(inst.uid)):
        return False
    from . import continuas as C

    return bool(C.puede_disparar_habilidades(game, inst, "etb")[0])


registrar_filtro("totem_coste_2_o_menos_con_etb",
                 _totem_coste_2_o_menos_con_etb)
# F4 D.MOSTRAR (#203 Arco del Triunfo): "hasta mostrar un Aliado o Tótem
# de coste 2".
registrar_filtro("aliado_o_totem_coste_2",
                 y(tipo("Aliado", "Tótem"), coste_exacto(2)))
# F4 (#246 Arcanistas): «un Talismán o Tótem de coste 2 o menos». Filtro
# genérico por unión de tipos y coste impreso, como los dos anteriores.
registrar_filtro("talisman_o_totem_coste_2_o_menos",
                 y(tipo("Talismán", "Tótem"), coste_max(2)))
registrar_filtro("portando_arma", portando_arma)
# F5 lote 124 (#1212 Pan de Muerto): ?un Talisman o Totem de coste 2 o mas?.
registrar_filtro("talisman_o_totem_coste_2_o_mas",
                 y(tipo("talisman", "totem"), coste_min(2)))


# F5 lote 121 (#1075 Comer Insectos): «cartas con habilidad de coste 1 o mas».
registrar_filtro("con_habilidad",
                 lambda d, c: bool((d.habilidad or "").strip()))
# F4 edicion 168 (#2042 Desafiar la Autoridad): «un Aliado con habilidad».
registrar_filtro("aliado_con_habilidad",
                 y(tipo("Aliado"),
                   lambda d, c: bool((d.habilidad or "").strip())))
registrar_filtro("con_habilidad_coste_1_o_mas",
                 y(lambda d, c: bool((d.habilidad or "").strip()),
                   coste_min(1)))


def _fuera_del_juego_o_coste_0(d, c) -> bool:
    """«cartas fuera del juego o de coste 0» (#1003/#1022 Balaur).

    Necesita la INSTANCIA para saber la zona: fuera del juego = no en juego
    (Mano, Castillo, Cementerio o Destierro). Sin instancia (búsquedas que
    filtran definiciones) solo vale el coste impreso 0.
    """
    inst = getattr(c, "instancia", None)
    if inst is not None and not inst.zona.en_juego:
        return True
    return d.coste_oro == 0


registrar_filtro("fuera_del_juego_o_coste_0", _fuera_del_juego_o_coste_0)
# F4 edicion 168 (#2253 Pie de Cueca / #2249 Terremoto): busqueda por nombre.
registrar_filtro("nombre_pie_de_cueca", con_nombre("Pie de Cueca"))
registrar_filtro("nombre_fonda", con_nombre("Fonda"))


def _porta_anticucho(d, c) -> bool:
    """«Si ese Aliado porta Anticucho» (#2249 Terremoto). PURA."""
    inst = getattr(c, "instancia", None)
    game = getattr(c, "game", None)
    if inst is None or game is None or not inst.zona.en_juego:
        return False
    pred = con_nombre("Anticucho")
    for uid_arma in getattr(inst, "armas", ()):
        arma = game._buscar_instancia(uid_arma)
        if arma is None or not arma.zona.en_juego:
            continue
        if pred(game.state.definicion_efectiva(arma),
                Contexto(game=game, instancia=arma)):
            return True
    return False


registrar_filtro("porta_anticucho", _porta_anticucho)
# F4 edicion 168 (#2201 Morro de Arica, #2049 Casimiro, #2210 Arpon Sagrado)
registrar_filtro("arma_coste_2", y(tipo("Arma"), coste_exacto(2)))
registrar_filtro("arma_coste_2_o_mas", y(tipo("Arma"), coste_min(2)))
registrar_filtro("no_oro_coste_2_o_menos",
                 y(no(tipo("Oro")), coste_max(2)))
registrar_filtro("no_oro_coste_3_o_menos",
                 y(no(tipo("Oro")), coste_max(3)))


def _aliado_portador_libre(d: CardDef, c: Contexto) -> bool:
    """Aliado en juego legal y con cupo libre para portar un Arma (#2210). PURA."""
    from .cards import Zone

    if d.tipo is not CardType.ALIADO:
        return False
    game = getattr(c, "game", None)
    inst = getattr(c, "instancia", None)
    if game is None or inst is None:
        return True
    if inst.zona not in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE):
        return False
    if game._prohibicion_portar_arma(inst) is not None:
        return False
    capacidad = game.capacidad_armas(inst)
    peso_actual = sum(
        game.peso_arma(game._buscar_instancia(u))
        for u in inst.armas
    )
    return peso_actual + 1 <= capacidad


registrar_filtro("aliado_portador_libre", _aliado_portador_libre)


def _aliado_caballero_portador_libre(d: CardDef, c: Contexto) -> bool:
    """Aliado Caballero en juego con cupo libre para portar un Arma. PURA."""
    return de_raza("caballero")(d, c) and _aliado_portador_libre(d, c)


registrar_filtro("aliado_caballero_portador_libre",
                 _aliado_caballero_portador_libre)


def _con_exhumar_o_sin_habilidad(d: CardDef, c: Contexto) -> bool:
    """Carta con Exhumar o sin habilidad vigente. PURA."""
    return _con_exhumar(d, c) or _sin_habilidad_ahora(d, c)


registrar_filtro("con_exhumar_o_sin_habilidad", _con_exhumar_o_sin_habilidad)


def _arma_distinto_nombre_entre_ellas(d: CardDef, c: Contexto) -> bool:
    """Armas de distinto nombre entre sí en la misma búsqueda. PURA."""
    if d.tipo is not CardType.ARMA:
        return False
    return all(d.nombre != e.nombre for e in c.elegidas)


_arma_distinto_nombre_entre_ellas._relacion_buscar = "distinto_nombre"  # type: ignore[attr-defined]
registrar_filtro("arma_distinto_nombre_entre_ellas",
                 _arma_distinto_nombre_entre_ellas)


def _aliado_imbloqueable_o_caballero_o_arma_coste_2_o_menos(
    d: CardDef, c: Contexto,
) -> bool:
    """Aliado Imbloqueable o de raza Caballero, o Arma de coste <= 2. PURA."""
    if d.tipo is CardType.ALIADO:
        return _con_imbloqueable(d, c) or de_raza("caballero")(d, c)
    if d.tipo is CardType.ARMA:
        return d.coste_oro is not None and d.coste_oro <= 2
    return False


registrar_filtro(
    "aliado_imbloqueable_o_caballero_o_arma_coste_2_o_menos",
    _aliado_imbloqueable_o_caballero_o_arma_coste_2_o_menos,
)


def _arma_con_portador_alternativo(d: CardDef, c: Contexto) -> bool:
    """Arma en juego con al menos un portador propio legal distinto del actual. PURA."""
    if d.tipo is not CardType.ARMA:
        return False
    game = getattr(c, "game", None)
    inst = getattr(c, "instancia", None)
    if game is None or inst is None:
        return True
    if not inst.zona.en_juego:
        return False
    controlador = inst.controller if inst.controller is not None else inst.owner
    actual = game._portador_de_arma(inst)
    for candidato in game._portadores_legales_arma(
            controlador, inst, portadores="propios"):
        if candidato.uid != actual:
            return True
    return False


registrar_filtro("arma_con_portador_alternativo",
                 _arma_con_portador_alternativo)


def _no_dueno(d: CardDef, c: Contexto) -> bool:
    """Carta en juego controlada por un jugador que no es su dueño. PURA."""
    inst = getattr(c, "instancia", None)
    if inst is None or not inst.zona.en_juego:
        return False
    return inst.controller is not None and inst.owner != inst.controller


registrar_filtro("no_dueno", _no_dueno)


def _aliado_o_totem_no_dueno(d: CardDef, c: Contexto) -> bool:
    """Aliado o Tótem en juego controlado por un jugador que no es su dueño. PURA."""
    if d.tipo not in (CardType.ALIADO, CardType.TOTEM):
        return False
    return _no_dueno(d, c)


registrar_filtro("aliado_o_totem_no_dueno", _aliado_o_totem_no_dueno)


# ---------------------------------------------------------------------------
# Aplicacion del filtro sobre una zona
# ---------------------------------------------------------------------------

def cartas_validas(db, filas: Iterable, filtro: Filtro, ctx: Contexto | None = None) -> list:
    """Filtra ``filas`` (CardInst) y devuelve los que cumplen, EN ORDEN.

    El orden se respeta porque el jugador elige, no el azar: devolver una lista
    desordenada haria que la eleccion fuera incoherente entre invocaciones de la
    misma funcion con la misma semilla.
    """
    c = ctx or Contexto()
    return [
        f for f in filas
        if filtro(db.get(f.def_id),
                  c.para_carta(c.game, f) if c.game is not None else c)
    ]

def _coste_o_fuerza_0(d: CardDef, c: Contexto) -> bool:
    if type(d.coste_oro) is int and d.coste_oro == 0:
        return True
    if c.game is not None and c.instancia is not None:
        return c.game.fuerza_efectiva(c.instancia) == 0
    return type(d.fuerza) is int and d.fuerza == 0

registrar_filtro("coste_o_fuerza_0", _coste_o_fuerza_0)

def _aliado_coste_0_o_sin_pagar(d: CardDef, c: Contexto) -> bool:
    if d.tipo is not CardType.ALIADO:
        return False
    if type(d.coste_oro) is int and d.coste_oro == 0:
        return True
    if c.game is not None:
        for m in getattr(c.game, "en_curso", ()):
            if getattr(m, "sin_pagar_coste", False):
                if c.instancia is None or getattr(m, "uid", None) == c.instancia.uid:
                    return True
    return False

registrar_filtro("aliado_coste_0_o_sin_pagar", _aliado_coste_0_o_sin_pagar)

registrar_filtro("aliado_o_totem_coste_2_o_mas", y(tipo("Aliado", "Tótem"), coste_min(2)))

registrar_filtro("fuera_del_juego_o_oro", o(filtro_por_nombre("fuera_del_juego"), tipo("Oro")))

registrar_filtro("aliado_alfa", lambda d, c: d.tipo is CardType.ALIADO and "alfa" in (d.nombre or "").casefold())
registrar_filtro("aliado_o_arma_coste_2_o_menos", lambda d, c: d.tipo in (CardType.ALIADO, CardType.ARMA) and (d.coste_oro if d.coste_oro is not None else 0) <= 2)
registrar_filtro("dueno_propio", lambda d, c: c.instancia is not None and c.instancia.owner == (c.jugador if getattr(c, "jugador", None) is not None else 0))

registrar_filtro("ignis_o_titan", lambda d, c: d.tipo is CardType.ALIADO and ("ignis" in (d.nombre or "").casefold() or "titán" in (d.nombre or "").casefold() or "titan" in (d.nombre or "").casefold()))
registrar_filtro("angel_eterno_o_totem_coste_3_o_menos", lambda d, c: (d.coste_oro if d.coste_oro is not None else 0) <= 3 and (d.tipo is CardType.TOTEM or (d.tipo is CardType.ALIADO and any(r in (d.raza or "").casefold() for r in ("ángel", "angel", "eterno")))))

registrar_filtro("leyaden", lambda d, c: (d.nombre or "").strip().casefold() == "leyaden")
registrar_filtro("arma_o_caballero", lambda d, c: d.tipo is CardType.ARMA or (d.tipo is CardType.ALIADO and "caballero" in (d.raza or "").casefold()))
