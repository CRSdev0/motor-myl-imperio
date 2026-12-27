"""D.TRIGMOV: filtros declarativos de los disparadores de jugada y movimiento.

Una disparada de los eventos ``jugada``, ``salida``, ``entrada``, ``movida`` y
``talisman_resuelto`` puede llevar en su paso una clave ``cuando``: un objeto
con los filtros del hecho que la dispara. Este modulo es PURO (no toca estado,
log ni RNG): valida el formato al cargar y decide si un hecho ya descrito
(``hecho``) cumple el filtro. El motor (``Game``) construye el ``hecho`` en el
punto donde ocurre el suceso.

Formato (todas las claves son opcionales y se combinan con Y; ``alternativas``
es una lista de objetos cuyos campos se combinan con Y y de los que basta uno):

``jugada``  (observador de "cuando juegues X")
    ``jugador``: ``propio`` (defecto) | ``rival`` | ``cualquiera``, relativo al
    controlador de la fuente; ``tipos``: lista de ``aliado`` | ``totem`` |
    ``arma`` | ``oro`` | ``talisman``; ``coste_min`` / ``coste_max``: coste B1
    de la jugada (DAR 6.16-18).

``salida`` (la propia carta sale del juego) y ``movida`` (la propia carta cambia
de zona estando FUERA del juego)
    ``causa``: ``destruida`` | ``desterrada`` | ``barajada`` | ``botada`` (una o
    una lista; se deduce de la razon del movimiento); ``a``: zona(s) de destino
    (``Cementerio``, ``Destierro``, ``Castillo``, ``Mano``); ``fuente_tipo``:
    tipo(s) de la carta que causa el movimiento ("Desterrado por un Aliado");
    ``causante``: ``propio`` | ``rival`` (quien controla el efecto, relativo al
    dueno de la carta que se mueve); ``zona_de``: ``controlador_previo`` (la
    zona de destino es la del jugador que la controlaba, #235). Solo ``movida``:
    ``de``: zona(s) de origen (obligatorio); ``por_dano``: la causa es dano
    (Botar de un efecto o dano de combate); ``posicion``: ``tope`` (la carta
    salio del tope del Castillo); ``interrumpe``: la carta detiene el resto del
    Botar o Desterrar en curso (Abraham #089).

``entrada`` (observador de cartas que entran en juego; amplia ``tipos_entrada``)
    ``jugador``: ``propio`` | ``rival`` | ``cualquiera`` (defecto): quien pasa a
    controlar la carta que entra, relativo al controlador de la fuente;
    ``origen``: zona(s) de la que viene; ``alternativas`` con ``tipos`` y/o
    ``origen`` por alternativa ("un Oro o una carta de un Cementerio").

``talisman_resuelto`` (observador de "cuando se resuelva el efecto de uno de
tus Talismanes X")
    ``jugador``: ``propio`` (defecto) | ``rival`` | ``cualquiera``; ``filtro``:
    nombre de un filtro registrado sobre la carta resuelta.
"""
from __future__ import annotations

from typing import Any, Mapping

EVENTOS_CON_CUANDO = (
    "jugada", "salida", "salida_aliado",
    "oro_movido_a_pagado", "entrada", "movida",
    "talisman_resuelto", "buscar", "ataque_declarado", "dano_aliado",
    "control_ganado", "gana_fuerza", "afectado", "pago_oro",
    "jugada_anulada", "habilidad_usada",
    "carta_a_cementerio", "carta_a_destierro", "robo", "mano_por_oro",
    "mano_por_efecto", "carta_mostrada",
    "antes_mover_cementerio",
)

CAUSAS = ("destruida", "desterrada", "barajada", "botada")
ZONAS_FUERA = ("Castillo", "Mano", "Cementerio", "Destierro")
ZONAS_TODAS = ZONAS_FUERA + (
    "Reserva de Oro", "Oro Pagado", "Línea de Defensa", "Línea de Ataque",
    "Línea de Apoyo",
)
TIPOS = ("aliado", "totem", "arma", "oro", "talisman")
RELATIVOS = ("propio", "rival", "cualquiera")

_COMUNES_MOVIMIENTO = {
    "causa", "a", "fuente_tipo", "fuente_raza", "causante", "zona_de",
    "alternativas", "solo_efecto",
}
CLAVES_CUANDO: dict[str, frozenset] = {
    "jugada": frozenset({"jugador", "tipos", "coste_min", "coste_max"}),
    "salida": frozenset(_COMUNES_MOVIMIENTO | {"por_dano", "controlaba_solo_raza"}),
    "movida": frozenset(_COMUNES_MOVIMIENTO | {
        "de", "por_dano", "posicion", "interrumpe", "tipos", "jugador",
        # F4 edicion 168 (#2059/#2141): «Cuando SEA Barajado» mira SOLO la
        # propia carta; sin `propia` el disparador tambien observa la movida
        # de otras cartas (#2140 Sumpall: «cuando UN Aliado sea Barajado»).
        "propia"}),
    "entrada": frozenset({"jugador", "origen", "alternativas", "filtro",
                          "portador", "excluir_fuente"}),
    "talisman_resuelto": frozenset({"jugador", "filtro"}),
    # F4 lote 105 (#1063 Amo de las Cadenas): «cuando busques un Aliado».
    "buscar": frozenset({"jugador", "tipos", "dueno_castillo"}),
    # F5 lote 130 (#1064 Urias): «cuando uno de tus Aliados haga dano». El
    # hecho lleva el tipo de la carta que hizo el dano (siempre Aliado en este
    # evento) y el jugador que la controla (``jugador`` relativo al observador).
    "dano_aliado": frozenset({"jugador", "tipos"}),
    # «Cuando un Aliado que controles gane Fuerza»: el hecho identifica al
    # Aliado que gano la Fuerza y a su controlador (relativo al observador).
    "gana_fuerza": frozenset({"jugador", "tipos", "fuente_nombre_no"}),
    # «Cuando tu oponente afecte a Aliados que controlas»: el hecho identifica
    # la carta afectada, su tipo y su controlador (relativo al observador).
    "afectado": frozenset({"jugador", "tipos"}),
    # «Cuando pagues este Oro para jugar un Aliado»: el hecho identifica la
    # carta jugada (tipo, controlador y coste impreso).
    "pago_oro": frozenset({"jugador", "tipos", "coste_min", "coste_max"}),
    # «Cuando una de tus cartas que no sea Talismán sea Anulada»: el hecho
    # identifica la carta anulada por su tipo y al jugador que la jugó.
    "jugada_anulada": frozenset({"jugador", "tipos", "coste_min", "coste_max"}),
    # «Cuando tu oponente … utilice su habilidad»: tipo de la carta activada y
    # controlador que la usó (relativo al observador).
    "habilidad_usada": frozenset({"jugador", "tipos"}),
    "carta_a_cementerio": frozenset({
        "dueno", "tipos", "causa", "propia", "causante", "solo_efecto",
    }),
    "carta_a_destierro": frozenset({
        "dueno", "tipos", "causa", "propia", "causante", "solo_efecto",
        "fuente_tipo",
    }),
    "robo": frozenset({"jugador", "fuente_tipo"}),
    "mano_por_oro": frozenset({"jugador", "fuente_tipo"}),
    "mano_por_efecto": frozenset({"jugador"}),
    # F5 lote 117 (#1007 Lady Mina Harker): «cuando ataques con un solo
    # Aliado». Observador de la DECLARACION de ataque.
    "ataque_declarado": frozenset({"jugador", "n_atacantes"}),
    # F5 (#1006/#1062/#1114): observador de la salida de OTRO Aliado.
    "oro_movido_a_pagado": frozenset({"jugador"}),
    "salida_aliado": frozenset({"jugador", "tipos", "excluir_fuente", "fuente_tipo", "en_asignacion_dano",
                                "causa"}),
    "control_ganado": frozenset({"jugador"}),
    "carta_mostrada": frozenset({"tipo_fuente", "fuente_tipo", "raza_fuente", "jugador"}),
    "antes_mover_cementerio": frozenset({"jugador", "causa"}),
}
_CLAVES_ALTERNATIVA: dict[str, frozenset] = {
    "salida": frozenset((_COMUNES_MOVIMIENTO - {"alternativas"})
                        | {"por_dano"}),
    "movida": frozenset((_COMUNES_MOVIMIENTO - {"alternativas"})
                        | {"de", "por_dano", "posicion", "tipos",
                           "jugador"}),
    "entrada": frozenset({"jugador", "origen", "tipos", "portador"}),
}


def causa_de_razon(razon: str | None) -> str | None:
    """Causa canonica de un movimiento a partir de su razon (``mover``).

    ``destruida``: Destruir (efecto, coste o combate); ``desterrada``;
    ``barajada`` (efecto o coste de Barajar); ``botada`` (Botar de un efecto,
    dano de combate o coste de Botar). Las razones de reglas
    (``arma_sin_portador``, ``portador_a_cementerio``,
    ``portador_sale_de_juego``) y cualquier otra no tienen causa: "Destruida"
    no se dispara por un Arma sin portador (ECL-026 P6, decision 7 del
    usuario).
    """
    r = (razon or "").strip().lower()
    if not r:
        return None
    if r.startswith("destruid") or r == "coste_destruir":
        return "destruida"
    if r.startswith("desterrad") or r == "coste_desterrar":
        return "desterrada"
    if (r.startswith("barajad") or r == "coste_barajar"
            or r.startswith("barajar_") or r == "elegida_por_jugador"):
        return "barajada"
    if r in ("dano", "coste_botar"):
        return "botada"
    return None


def _lista(valor: Any) -> tuple:
    if isinstance(valor, (list, tuple, frozenset, set)):
        return tuple(valor)
    return (valor,)


def _validar_valores(clave: str, valor: Any, permitidos: tuple, error) -> None:
    if (isinstance(valor, (list, tuple)) and not valor) or any(
            type(v) is not str or v not in permitidos for v in _lista(valor)):
        raise error(
            f"cuando.{clave} debe ser uno de {permitidos} (o una lista no "
            f"vacia de ellos), no {valor!r}")


def _validar_campos(evento: str, cuando: Mapping, error, *, alt: bool) -> None:
    permitidas = (_CLAVES_ALTERNATIVA[evento] if alt
                  else CLAVES_CUANDO[evento])
    extra = set(cuando) - permitidas
    if extra:
        raise error(
            f"cuando de {evento!r}{' (alternativa)' if alt else ''} no "
            f"admite {sorted(extra)}; admite {sorted(permitidas)}")
    for clave in ("jugador", "causante", "dueno_castillo"):
        if clave in cuando and cuando[clave] not in RELATIVOS:
            raise error(f"cuando.{clave} debe ser uno de {RELATIVOS}")
    if "dueno" in cuando and cuando["dueno"] not in RELATIVOS:
        raise error(f"cuando.dueno debe ser uno de {RELATIVOS}")
    if "causa" in cuando:
        _validar_valores("causa", cuando["causa"], CAUSAS, error)
    for clave in ("a", "de", "origen"):
        if clave in cuando:
            _validar_valores(clave, cuando[clave], ZONAS_TODAS, error)
    if "tipos" in cuando:
        _validar_valores("tipos", cuando["tipos"], TIPOS, error)
    if "fuente_tipo" in cuando:
        _validar_valores("fuente_tipo", cuando["fuente_tipo"], TIPOS, error)
    if "tipo_fuente" in cuando:
        _validar_valores("tipo_fuente", cuando["tipo_fuente"], TIPOS, error)
    for clave_raza in ("fuente_raza", "raza_fuente"):
        if clave_raza in cuando:
            vals_r = _lista(cuando[clave_raza])
            if not vals_r or any(type(v) is not str or not v.strip() for v in vals_r):
                raise error(f"cuando.{clave_raza} debe ser texto no vacío o lista de textos")
    if "zona_de" in cuando and cuando["zona_de"] != "controlador_previo":
        raise error("cuando.zona_de solo admite controlador_previo")
    if "posicion" in cuando and cuando["posicion"] != "tope":
        raise error("cuando.posicion solo admite tope")
    for clave in ("por_dano", "interrumpe", "portador", "excluir_fuente", "en_asignacion_dano",
                  "propia", "solo_efecto"):
        if clave in cuando and type(cuando[clave]) is not bool:
            raise error(f"cuando.{clave} debe ser booleano estricto")
    for clave in ("coste_min", "coste_max"):
        if clave in cuando and (type(cuando[clave]) is not int
                                or cuando[clave] < 0):
            raise error(f"cuando.{clave} debe ser un entero no negativo")
    if "n_atacantes" in cuando and (type(cuando["n_atacantes"]) is not int
                                    or cuando["n_atacantes"] < 0):
        raise error("cuando.n_atacantes debe ser un entero no negativo")
    if "filtro" in cuando and (type(cuando["filtro"]) is not str
                               or not cuando["filtro"].strip()):
        raise error("cuando.filtro debe ser el nombre de un filtro")


def validar_cuando(evento: str, cuando: Any, error=ValueError) -> dict:
    """Valida el ``cuando`` de un paso del evento ``evento``; lo devuelve."""
    if cuando is None:
        if evento == "movida":
            raise error("un disparador `movida` exige `cuando` con `de`")
        return {}
    if evento not in EVENTOS_CON_CUANDO:
        raise error(f"el evento {evento!r} no admite `cuando`")
    if not isinstance(cuando, Mapping):
        raise error("cuando debe ser un objeto")
    _validar_campos(evento, cuando, error, alt=False)
    if evento == "movida":
        if "de" not in cuando:
            raise error("un disparador `movida` exige `cuando.de` "
                        "(zona de origen fuera del juego)")
        for z in _lista(cuando["de"]):
            if z not in ZONAS_FUERA:
                raise error(
                    f"cuando.de de `movida` es una zona fuera del juego "
                    f"{ZONAS_FUERA}, no {z!r} (desde el juego se usa "
                    f"`salida`)")
    raza_previa = cuando.get("controlaba_solo_raza")
    if "controlaba_solo_raza" in cuando and (
            not isinstance(raza_previa, str) or not raza_previa.strip()):
        raise error("cuando.controlaba_solo_raza requiere un nombre de raza")
    alternativas = cuando.get("alternativas")
    if alternativas is not None:
        if (evento not in _CLAVES_ALTERNATIVA
                or not isinstance(alternativas, (list, tuple))
                or not alternativas):
            raise error("cuando.alternativas debe ser una lista no vacia")
        for alt in alternativas:
            if not isinstance(alt, Mapping) or not alt:
                raise error("cada alternativa de cuando debe ser un objeto "
                            "no vacio")
            _validar_campos(evento, alt, error, alt=True)
    return dict(cuando)


def _incluye(valor: Any, hecho: Any) -> bool:
    return hecho is not None and hecho in _lista(valor)


def _coincide_campos(cuando: Mapping, hecho: Mapping) -> bool:
    """Y de los campos de ``cuando`` (sin ``alternativas``) contra ``hecho``."""
    if ("controlaba_solo_raza" in cuando
            and cuando["controlaba_solo_raza"].strip().casefold()
            not in hecho.get("solo_razas_aliados_controlados", ())):
        return False
    if cuando.get("solo_efecto") and not hecho.get("es_efecto"):
        return False
    if "en_asignacion_dano" in cuando and bool(hecho.get("en_asignacion_dano")) is not bool(cuando["en_asignacion_dano"]):
        return False
    if "causa" in cuando and not _incluye(cuando["causa"], hecho.get("causa")):
        return False
    if "a" in cuando and not _incluye(cuando["a"], hecho.get("destino")):
        return False
    if "de" in cuando and not _incluye(cuando["de"], hecho.get("origen")):
        return False
    if "dueno_castillo" in cuando and not _incluye(cuando["dueno_castillo"], hecho.get("dueno_castillo")):
        return False
    if "origen" in cuando and not _incluye(cuando["origen"],
                                           hecho.get("origen")):
        return False
    if "fuente_tipo" in cuando and not _incluye(
            cuando["fuente_tipo"], hecho.get("fuente_tipo")):
        return False
    if "fuente_raza" in cuando:
        razas_hecho = {str(r).strip().casefold()
                       for r in (hecho.get("fuente_razas") or ())}
        requeridas = {str(r).strip().casefold()
                      for r in _lista(cuando["fuente_raza"])}
        if not (razas_hecho & requeridas):
            return False
    if "tipos" in cuando and not _incluye(cuando["tipos"], hecho.get("tipo")):
        return False
    if "fuente_nombre_no" in cuando:
        nombre = str(hecho.get("fuente_nombre") or "").strip().casefold()
        excluidos = {str(x).strip().casefold()
                     for x in _lista(cuando["fuente_nombre_no"])}
        if nombre and nombre in excluidos:
            return False
    if "causante" in cuando and cuando["causante"] != "cualquiera":
        if hecho.get("causante") != cuando["causante"]:
            return False
    if "jugador" in cuando and cuando["jugador"] != "cualquiera":
        if hecho.get("jugador") != cuando["jugador"]:
            return False
    if cuando.get("zona_de") == "controlador_previo":
        if not hecho.get("zona_de_controlador_previo"):
            return False
    if "por_dano" in cuando and bool(cuando["por_dano"]) != bool(
            hecho.get("por_dano")):
        return False
    if cuando.get("posicion") == "tope" and not hecho.get("desde_tope"):
        return False
    if cuando.get("portador") and not hecho.get("es_portador"):
        return False
    if "n_atacantes" in cuando:
        if hecho.get("n_atacantes") != cuando["n_atacantes"]:
            return False
    return True


def coincide(cuando: Mapping | None, hecho: Mapping) -> bool:
    """Cumple ``hecho`` el filtro ``cuando``? PURA.

    ``hecho`` es el diccionario que arma el motor: ``causa``, ``origen``,
    ``destino``, ``fuente_tipo`` (tipo de la carta que causa el movimiento),
    ``causante`` y ``jugador`` (``propio`` / ``rival`` / ``None`` relativos al
    observador), ``tipo`` (de la carta jugada o que entra), ``coste``,
    ``por_dano``, ``desde_tope`` y ``zona_de_controlador_previo``.
    """
    if not cuando:
        return True
    if not _coincide_campos(cuando, hecho):
        return False
    coste = hecho.get("coste")
    if "coste_min" in cuando and (coste is None or coste < cuando["coste_min"]):
        return False
    if "coste_max" in cuando and (coste is None or coste > cuando["coste_max"]):
        return False
    alternativas = cuando.get("alternativas")
    if alternativas is not None:
        return any(_coincide_campos(alt, hecho) for alt in alternativas)
    return True
