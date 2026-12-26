"""Condiciones declarativas compartidas (F4 oleada 1, D.COND).

Una condicion es un diccionario ``{"tipo": ..., ...}`` (en el constructor ``si``
de los programas la clave del tipo es ``t``; aqui se aceptan las dos). El mismo
registro sirve a CUATRO sitios, para que una condicion no signifique cosas
distintas segun donde se escriba:

* las ``condiciones`` de las continuas y las restricciones (``continuas._cumple``);
* las ``condiciones`` de las habilidades activadas (``Game._evaluar_activacion``);
* las ``condiciones`` de los disparadores (``Game._tarea_disparador_legal`` y
  ``Game._validar_metadata_disparador``);
* el constructor ``si`` (``efectos._evaluar_condicion``), como respaldo de sus
  condiciones historicas.

Todas las evaluaciones son PURAS: no escriben en el log ni consumen RNG. Una
condicion mal formada o de un tipo desconocido NO se cumple (falla cerrado).

Tipos:

* ``controlas_al_menos`` {de, n=1, raza?, filtro?}: el jugador controla al menos
  ``n`` cartas en juego de ese tipo (``aliado``/``totem``/``arma``/``oro``) que
  ademas pasen ``raza`` (Raza actual, incluida la impresa) y ``filtro``
  (``continuas.cumple_filtro``). ``de`` vacio cuenta cualquier carta de mesa.
* ``controlas_exactos`` {de, n, raza?, filtro?}.
* ``controlas_como_maximo`` {de, n, raza?, filtro?}: «no controlas más de N»;
  con cero SÍ se cumple (a diferencia de ``solo_controlas_aliados``). #033.
* ``controlas_otro`` {de, n=1, raza?, filtro?}: como ``controlas_al_menos`` pero
  EXCLUYENDO a la carta fuente («Si controlas OTRO Jinete», #268; ECL-010
  E.ADAN1 / ECL-024): la propia carta no cuenta aunque cumpla el filtro. Sin
  fuente conocida no se cumple (falla cerrado).
* ``no_controlas`` {de, raza?, filtro?}: no controla ninguna.
* ``solo_controlas_aliados`` {raza? | filtro?}: TODOS los Aliados que controla
  pasan el filtro. Conservador: con cero Aliados NO se cumple (la clausula
  «si solo controlas Sombras» presupone controlar alguno). Duda registrada en
  ``F4_oleada1_continuas.md``.
* ``aliados_misma_raza`` {n=1, jugador="propio"|"rival"}: TODOS los Aliados que
  controla comparten al menos una Raza. La Raza se lee de la copia efectiva
  (``filtros.razas_de``: impresa y adquirida); una carta con varias Razas vale
  si su interseccion con las demas no es vacia. Conservador y coherente con
  ``solo_controlas_aliados``: con menos de ``n`` Aliados (por defecto 1) NO se
  cumple; #198 Ragnarok, AMB-125.
* ``cartas_en_mano`` {n, cmp=">=", de="propio"|"oponente"}: tamano de la Mano.
* ``fuente_entro_desde`` {zonas, negar=False}: la copia fuente entro en juego
  desde una de esas zonas (``mano``, ``cementerio``, ``destierro``,
  ``castillo``); ``negar`` lo invierte («si no lo jugaste desde tu mano»).
* ``fuente_en_zona`` {zonas, negar=False}: la copia fuente esta AHORA en una de
  esas zonas (``reserva_oro``, ``oro_pagado``, ``linea_defensa``,
  ``linea_ataque``, ``linea_apoyo``, ``mano``, ``cementerio``, ``destierro``,
  ``castillo``): «si esta en tu Reserva» (#214 Carro de Sol; F4 D.KWTEMP).
* ``oro_agrupable`` {}: hay un Oro en el Oro Pagado de cualquiera de los dos
  jugadores que cambiaria de zona al agruparse y que ningun efecto bloquea ni
  protege de la fuente (F3 etapa 3; ECL-014 Q1: propio o rival).
* ``hay_oro_en_juego`` {}: hay algun Oro en juego, de cualquiera (#144).
* ``carta_en_zona`` {zona, de, n=1}: el jugador tiene al menos ``n`` cartas
  de ese tipo (``aliado``/``totem``/``arma``/``oro``/``talisman``) en su
  ``mano``, ``cementerio``, ``destierro``, ``reserva_oro``, ``oro_pagado`` o
  ``castillo`` (F3 etapa 4, #190; #115 exige un Oro en el Oro Pagado rival).
* ``ataco_turno_anterior`` {}: el jugador declaro al menos un Aliado atacante
  en su turno propio anterior («si atacaste en tu anterior turno», #136;
  F3 etapa 8C-2; ``PlayerState.ataco_turno_anterior``). En el turno del rival
  (#136 jugado como defensor) lee el ultimo turno propio ya terminado
  (``GameState.ataco_en_turno_propio_anterior``; ECL-025).
* ``historial`` {turno, evento, tipo_carta?, coste_min?, coste_max?, filtro?,
  nombre?, jugador="propio", fuente=False, min?, max?} (F4 oleada 3, D.HIST):
  cuenta los registros del historial del turno (``PlayerState.historial``) y los
  compara con ``min`` / ``max``. ``turno``: ``este`` | ``anterior_propio``
  (el turno anterior del jugador evaluado). ``evento``: ``jugada``,
  ``entrada``, ``ataque``, ``dano_hecho``, ``dano_recibido``, ``barajo``;
  ``tipo_carta``: un tipo o una lista (``aliado``, ``totem``, ``arma``,
  ``oro``, ``talisman``); ``coste_min`` / ``coste_max`` miden el coste B1 de
  la jugada; ``filtro`` es un filtro registrado sobre la definicion de la
  carta registrada; ``nombre`` es un NOMBRE propio exacto (#109: «jugaste este
  turno … a Lucifer»); ``jugador``: ``propio`` (el que evalua), ``rival`` o
  ``que_juega`` (el jugador al que se le calcula un coste; en el resto de
  sitios es el propio); ``fuente: true`` cuenta solo los registros de la copia
  fuente (mismo UID y misma entrada en juego). Sin ``min`` ni ``max`` basta
  con uno; solo con ``max`` el minimo es 0 («si no pusiste Oros» =
  ``{"max": 0}``). Pura.
* ``controlas_tipos`` {tipos, n=1, raza?, filtro?}: suma de las cartas en juego
  de VARIOS tipos («dos o mas Armas y/o Tótem», #230). Pura.
* ``oros_mas_que`` {jugador="propio"|"rival", n=1}: el jugador indicado
  controla al menos ``n`` Oros EN JUEGO mas que el otro. Cuenta Oros por
  CONTROL y tipo EFECTIVO (un Talismán convertido en Oro cuenta; un Oro virtual
  no es carta y no cuenta). #115 Libro de las Obras: «si tu oponente controla
  dos o mas Oros que tú». Pura.
* ``tipos_distintos_en_zona`` {zonas, de="propio", n=1, cmp=">=", filtro?}:
  cuenta los TIPOS DE CARTA distintos (Aliado, Arma, Tótem, Talismán, Oro)
  entre las cartas de ``de`` en las ``zonas`` dadas («si tienes cinco tipos de
  cartas en tu Destierro», #162 Antipas). Pura; un Oro de prueba cuenta como
  Oro. El ``filtro`` (nombre registrado) acota las cartas antes de contar.
* ``turno_propio`` {}: es el turno del jugador que evalua («si es tu turno»).
* ``todas`` {condiciones: [..]}: se cumplen todas («si es tu turno y no has
  puesto Oros»). Pura.
* ``alguna`` {condiciones: [..]}: se cumple AL MENOS UNA («si controlas o
  jugaste este turno Armas o a Lucifer», #109 Cetro Demoniaco). Es el dual de
  ``todas`` y falla cerrada si la lista no tiene al menos dos entradas. Pura.
* ``resultado_paso`` {clave, medida="cartas"|"coste"|"coste_impreso", cmp=">=", n=1} (F4
  D.CTORTAL): lo que movió el paso registrado con ``op: registro_pasos``
  (cartas o coste impreso sumado; un Oro vale 0). Falla cerrada sin registro
  o sin ninguna carta movida (no hay carta con la que comparar). Pura.
* ``hecho_previo`` {verbo, n=1}: el paso anterior del programa produjo al menos
  ``n`` resultados del ``verbo``. Solo en el constructor ``si``; si el programa
  se reanudo tras una eleccion, el resultado previo se perdio y falla cerrado.
* ``dados_paridad`` {paridad="par"|"impar"}: el resultado del ultimo
  ``tirar_dados`` de la misma resolucion tiene esa paridad (con varios dados,
  todos). #1202 Linaje Maldito. Pura; sin tirada previa falla cerrada.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Callable

if TYPE_CHECKING:  # pragma: no cover
    from .cards import CardInst
    from .game import Game


_COMPARADORES: dict[str, Callable[[int, int], bool]] = {
    ">=": lambda a, b: a >= b,
    ">": lambda a, b: a > b,
    "<=": lambda a, b: a <= b,
    "<": lambda a, b: a < b,
    "==": lambda a, b: a == b,
}

_TIPOS_DE_CARTA = ("aliado", "totem", "arma", "oro", "")
_TIPOS_CARTA_EN_ZONA = ("aliado", "totem", "arma", "oro", "talisman",
                        "cualquiera")
#: F4 (#083 Canaán): el Castillo entra como zona consultable por la condicion
#: «busca un Arma en tu Castillo»: la clausula solo se ofrece si hay una.
_ZONAS_CARTA_EN_ZONA = ("mano", "cementerio", "destierro", "reserva_oro",
                        "oro_pagado", "castillo")
_ZONAS_ENTRADA = ("mano", "cementerio", "destierro", "castillo")
#: ``fuente_en_zona``: nombre declarativo -> valor de ``Zone``.
_ZONAS_FUENTE = {
    "reserva_oro": "Reserva de Oro", "oro_pagado": "Oro Pagado",
    "linea_defensa": "Línea de Defensa", "linea_ataque": "Línea de Ataque",
    "linea_apoyo": "Línea de Apoyo", "mano": "Mano",
    "cementerio": "Cementerio", "destierro": "Destierro", "castillo": "Castillo",
}


def tipo_de(cond: dict) -> str | None:
    t = cond.get("tipo", cond.get("t"))
    return t if isinstance(t, str) else None


def es_tipo_soportado(cond: Any) -> bool:
    return isinstance(cond, dict) and tipo_de(cond) in _EVALUADORES


def _entero(valor: Any, *, minimo: int = 0) -> bool:
    return type(valor) is int and valor >= minimo


def validar(cond: Any) -> None:
    """Valida la FORMA de una condicion; lanza ``ValueError`` si no vale."""
    if not isinstance(cond, dict):
        raise ValueError("condición no válida")
    t = tipo_de(cond)
    if t not in _EVALUADORES:
        raise ValueError(f"condición no implementada: {t!r}")
    if t in ("controlas_al_menos", "controlas_exactos", "controlas_como_maximo",
             "no_controlas", "controlas_otro"):
        if cond.get("de", "") not in _TIPOS_DE_CARTA:
            raise ValueError("tipo de carta no válido en condición")
        if t != "no_controlas" and not _entero(cond.get("n", 1)):
            raise ValueError("cantidad de condición debe ser entero no negativo")
        if "filtro" in cond and not isinstance(cond["filtro"], (dict, str)):
            raise ValueError("filtro de condición debe ser un objeto o un nombre")
        if cond.get("jugador", "propio") not in ("propio", "rival"):
            raise ValueError("jugador de condición debe ser propio o rival")
    elif t == "mano_rival_elegible":
        if cond.get("tipo_carta") not in (None, "talisman"):
            raise ValueError("tipo_carta no soportado para mano_rival_elegible")
    elif t == "activaciones_rival_mas_de":
        if not _entero(cond.get("n", 1), minimo=0):
            raise ValueError(
                "cantidad de activaciones_rival_mas_de debe ser entero no "
                "negativo")
    elif t == "solo_controlas_aliados":
        if "filtro" in cond and not isinstance(cond["filtro"], dict):
            raise ValueError("filtro de condición debe ser un objeto")
        if "raza" not in cond and not cond.get("filtro"):
            raise ValueError("solo_controlas_aliados requiere raza o filtro")
    elif t == "aliados_misma_raza":
        if not _entero(cond.get("n", 1), minimo=1):
            raise ValueError(
                "cantidad de aliados_misma_raza debe ser un entero >= 1")
        if cond.get("jugador", "propio") not in ("propio", "rival"):
            raise ValueError(
                "jugador de aliados_misma_raza debe ser propio o rival")
    elif t == "cartas_en_mano":
        if not _entero(cond.get("n")):
            raise ValueError("cantidad de cartas_en_mano debe ser entero")
        if cond.get("cmp", ">=") not in _COMPARADORES:
            raise ValueError("comparador de cartas_en_mano no válido")
        if cond.get("de", "propio") not in ("propio", "oponente"):
            raise ValueError("jugador de cartas_en_mano no válido")
        tc = cond.get("tipo_carta")
        if tc is not None and (
                not isinstance(tc, str)
                or tc.strip().casefold() not in (
                    "aliado", "arma", "totem", "talisman", "oro")):
            raise ValueError("tipo_carta de cartas_en_mano no válido")
    elif t == "busco_en_castillo_rival_reciente":
        # F4 edicion 168 (#2111 Chon Chon): ?si buscaste en el Castillo
        # oponente este turno o en tu turno anterior?. Sin campos.
        pass
    elif t == "kwanyip_viable":
        # F4 edicion 168 (#2212 Kwanyip): exige >=1 portador propio libre y
        # >=1 Aliado sin limite o Totem C<=3, distinto del unico portador.
        pass
    elif t == "mano_menos_que_rival":
        # F4 edicion 168 (#2087 Alicanto): ?si tienes menos cartas en la Mano
        # que tu oponente?. Sin campos.
        pass
    elif t == "carta_cumple":
        if not isinstance(cond.get("carta"), (dict, int, str)):
            raise ValueError("carta_cumple requiere una referencia en 'carta'")
        if not isinstance(cond.get("filtro"), str) or not cond["filtro"]:
            raise ValueError("carta_cumple requiere un 'filtro' nombrado")
    elif t == "carta_capturada_cumple":
        # F4 #096: la carta capturada en el Paso A puede haber dejado de ser
        # «vigente» porque el propio efecto la anuló; su definición sigue
        # siendo consultable por la misma copia. Solo lectura.
        if (not isinstance(cond.get("carta"), dict)
                or "ref" not in cond["carta"]):
            raise ValueError(
                "carta_capturada_cumple requiere {'ref': clave} en 'carta'")
        if not isinstance(cond.get("filtro"), str) or not cond["filtro"]:
            raise ValueError(
                "carta_capturada_cumple requiere un 'filtro' nombrado")
    elif t == "fuente_entro_desde":
        zonas = cond.get("zonas")
        if (not isinstance(zonas, (list, tuple)) or not zonas
                or any(z not in _ZONAS_ENTRADA for z in zonas)):
            raise ValueError("zonas de fuente_entro_desde no válidas")
    elif t == "fuente_en_zona":
        zonas = cond.get("zonas")
        if (not isinstance(zonas, (list, tuple)) or not zonas
                or any(z not in _ZONAS_FUENTE
                       and getattr(z, "value", None) not in _ZONAS_FUENTE.values()
                       for z in zonas)):
            raise ValueError("zonas de fuente_en_zona no válidas")
    elif t == "puede_recuperar_fuente_publica":
        if set(cond) - {"tipo", "t"}:
            raise ValueError("puede_recuperar_fuente_publica no admite parámetros")
    elif t == "carta_en_zona":
        if cond.get("zona") not in _ZONAS_CARTA_EN_ZONA:
            raise ValueError("zona de carta_en_zona no válida")
        if cond.get("de") not in _TIPOS_CARTA_EN_ZONA:
            raise ValueError("tipo de carta_en_zona no válido")
        if not _entero(cond.get("n", 1), minimo=1):
            raise ValueError("cantidad de carta_en_zona no válida")
        if cond.get("jugador", "propio") not in ("propio", "rival"):
            raise ValueError("jugador de carta_en_zona debe ser propio o rival")
        if cond.get("filtro") and not isinstance(cond["filtro"], dict):
            # F4 D.BUSCAR: «un Talismán de coste 3 o menos» en el Castillo.
            raise ValueError("filtro de carta_en_zona debe ser un objeto")
        if "negar" in cond and type(cond["negar"]) is not bool:
            raise ValueError("negar de carta_en_zona debe ser booleano")
        if "excluir_fuente" in cond and type(cond["excluir_fuente"]) is not bool:
            raise ValueError("excluir_fuente de carta_en_zona debe ser booleano")
    elif t == "portador_cumple":
        if cond.get("filtro") is not None and not isinstance(cond["filtro"], dict):
            raise ValueError("filtro de portador_cumple debe ser un objeto")
    elif t == "portador_afectado":
        # F5 lote 132 (#1104 Pedrenyal): sin parametros; el estado se consulta
        # al evaluar (portador de la fuente y acciones previstas del efecto).
        pass
    elif t == "hay_portador_alternativo":
        # F5 lote 132 (#1104 Pedrenyal): sin parametros; mira los portadores
        # legales actuales de la Arma fuente.
        pass
    elif t == "busqueda_en":
        # F5 lote 130 (#1230 Ofrenda a los Abuelos): la busqueda en curso se
        # hizo en el Castillo del controlador («propio») o en el de quien
        # busca («buscador», con ``n`` = numero de busqueda en el turno).
        if str(cond.get("castillo", "propio")).strip().casefold() not in (
                "propio", "buscador", "suyo", "propio_del_buscador",
                "rival", "oponente"):
            raise ValueError("castillo de busqueda_en no válido")
        if not _entero(cond.get("n", 1), minimo=1):
            raise ValueError("n de busqueda_en debe ser un entero >= 1")
    elif t == "fuente_pago_coste":
        pass
    elif t == "aliado_anulado_o_cancelado_turno_anterior":
        pass
    elif t == "opcion_elegida":
        # F5 (#1189 Vukodlak): «un efecto que no hayas elegido en el turno
        # anterior». La memoria vive en la fuente (copia); ``turno`` distingue
        # el turno ordinal anterior del actual.
        if not isinstance(cond.get("registro"), str) or not cond["registro"]:
            raise ValueError("registro de opcion_elegida debe ser texto")
        if not isinstance(cond.get("opcion"), str) or not cond["opcion"]:
            raise ValueError("opcion de opcion_elegida debe ser texto")
        if cond.get("turno", "anterior") not in ("anterior", "actual"):
            raise ValueError(
                "turno de opcion_elegida debe ser 'anterior' o 'actual'")
        if "negar" in cond and type(cond["negar"]) is not bool:
            raise ValueError("negar de opcion_elegida debe ser booleano")
    elif t == "dados_con_valor":
        if not _entero(cond.get("valor"), minimo=1):
            raise ValueError("valor de dados_con_valor debe ser un entero >= 1")
        if not _entero(cond.get("n", 1), minimo=1):
            raise ValueError("n de dados_con_valor debe ser un entero >= 1")
    elif t == "dados_paridad":
        if cond.get("paridad") not in ("par", "impar"):
            raise ValueError("paridad de dados_paridad debe ser 'par' o 'impar'")
    elif t == "aliados_no_mas_que":
        pass
    elif t == "oros_mas_que":
        if cond.get("jugador", "propio") not in ("propio", "rival"):
            raise ValueError("jugador de oros_mas_que debe ser propio o rival")
        if not _entero(cond.get("n", 1), minimo=1):
            raise ValueError("cantidad de oros_mas_que debe ser un entero >= 1")
    elif t == "oros_no_mas_que":
        pass
    elif t == "historial":
        _validar_historial(cond)
    elif t == "pago_hasta_realizado":
        if not _entero(cond.get("min", 1), minimo=1):
            raise ValueError("min de pago_hasta_realizado debe ser entero >= 1")
    elif t == "pago_coste_min":
        if not _entero(cond.get("n", 1), minimo=1):
            raise ValueError("n de pago_coste_min debe ser entero >= 1")
    elif t == "mano_tipo_compara":
        if cond.get("de", "rival") not in ("propio", "rival"):
            raise ValueError("de de mano_tipo_compara debe ser propio o rival")
        if str(cond.get("tipo_carta", "")).strip().casefold() not in (
                "aliado", "arma", "totem", "talisman", "oro"):
            raise ValueError("tipo_carta de mano_tipo_compara no válido")
        if cond.get("cmp", ">") not in (">", ">=", "<", "<=", "==", "!="):
            raise ValueError("cmp de mano_tipo_compara no válido")
    elif t == "controlas_tipos":
        tipos = cond.get("tipos")
        if (not isinstance(tipos, (list, tuple)) or not tipos
                or any(x not in ("aliado", "totem", "arma", "oro")
                       for x in tipos)):
            raise ValueError("tipos de controlas_tipos no válidos")
        if not _entero(cond.get("n", 1)):
            raise ValueError("cantidad de condición debe ser entero no negativo")
        if "filtro" in cond and not isinstance(cond["filtro"], dict):
            raise ValueError("filtro de condición debe ser un objeto")
    elif t == "tipos_distintos_en_zona":
        # F4 (#162 Antipas): «si tienes cinco tipos de cartas en tu
        # Destierro». Las zonas pueden venir ya normalizadas a ``Zone`` por
        # ``continuas._Declaracion.normalizar`` o como nombre declarativo.
        zonas = cond.get("zonas")
        validas = set(_ZONAS_FUENTE.values()) | set(_ZONAS_FUENTE)
        if (not isinstance(zonas, (list, tuple)) or not zonas
                or any(z not in validas
                       and getattr(z, "value", None) not in validas
                       for z in zonas)):
            raise ValueError("zonas de tipos_distintos_en_zona no válidas")
        if cond.get("de", "propio") not in ("propio", "rival", "ambos"):
            raise ValueError(
                "de tipos_distintos_en_zona debe ser propio, rival o ambos")
        if not _entero(cond.get("n", 1), minimo=1):
            raise ValueError(
                "cantidad de tipos_distintos_en_zona debe ser entero >= 1")
        if cond.get("cmp", ">=") not in _COMPARADORES:
            raise ValueError("comparador de tipos_distintos_en_zona no válido")
        if cond.get("filtro") is not None:
            from . import filtros as F

            if not isinstance(cond["filtro"], str):
                raise ValueError(
                    "filtro de tipos_distintos_en_zona debe ser un nombre")
            try:
                F.filtro_por_nombre(cond["filtro"])
            except (KeyError, ValueError):
                raise ValueError(
                    "filtro de tipos_distintos_en_zona desconocido") from None
    elif t in ("turno_propio", "cementerio_minimo"):
        pass
    elif t == "todas":
        subs = cond.get("condiciones")
        if not isinstance(subs, (list, tuple)) or len(subs) < 2:
            raise ValueError("todas requiere al menos dos condiciones")
        for sub in subs:
            validar(sub)
    elif t == "alguna":
        subs = cond.get("condiciones")
        if not isinstance(subs, (list, tuple)) or len(subs) < 2:
            raise ValueError("alguna requiere al menos dos condiciones")
        for sub in subs:
            validar(sub)
    elif t == "resultado_paso":
        if not isinstance(cond.get("clave"), str) or not cond["clave"]:
            raise ValueError("resultado_paso requiere clave")
        if cond.get("medida", "cartas") not in (
                "cartas", "coste", "coste_impreso"):
            raise ValueError("medida de resultado_paso no válida")
        if cond.get("cmp", ">=") not in _COMPARADORES:
            raise ValueError("comparador de resultado_paso no válido")
        if not _entero(cond.get("n", 1)):
            raise ValueError("cantidad de resultado_paso no válida")
        if "sin_movimientos" in cond and not _entero(
                cond["sin_movimientos"]):
            raise ValueError(
                "sin_movimientos de resultado_paso debe ser entero no negativo")
        if cond.get("filtro") is not None:
            from . import filtros as F

            if not isinstance(cond["filtro"], str):
                raise ValueError("filtro de resultado_paso debe ser texto")
            F.filtro_por_nombre(cond["filtro"])
    elif t == "mostradas_cumplen":
        if not _entero(cond.get("n", 1), minimo=1):
            raise ValueError("cantidad de mostradas_cumplen no valida")
        if cond.get("filtro") is not None and not isinstance(cond["filtro"], str):
            raise ValueError("filtro de mostradas_cumplen debe ser texto")
        if cond.get("distinto") not in (None, "coste", "nombre"):
            raise ValueError("distinto de mostradas_cumplen no valido")
    elif t == "fuente_entro_este_turno":
        if "negar" in cond and type(cond["negar"]) is not bool:
            raise ValueError("negar de fuente_entro_este_turno debe ser booleano")
    elif t == "descarto_por_prevencion_dano":
        if "negar" in cond and type(cond["negar"]) is not bool:
            raise ValueError("negar de descarto_por_prevencion_dano debe ser booleano")
        if "jugador" in cond and cond["jugador"] not in ("propio", "rival"):
            raise ValueError("jugador de descarto_por_prevencion_dano debe ser propio o rival")
    elif t == "carta_en_mano_jugable":
        if not isinstance(cond.get("filtro"), str) or not cond["filtro"]:
            raise ValueError("carta_en_mano_jugable necesita filtro")
        if "sin_coste" in cond and type(cond["sin_coste"]) is not bool:
            raise ValueError("sin_coste debe ser booleano")
    elif t == "puede_jugar_fuente":
        # F4 (#177 Lahmu Inmortal): «puedes jugarlo ... sin pagar su coste».
        if "sin_coste" in cond and type(cond["sin_coste"]) is not bool:
            raise ValueError("sin_coste de puede_jugar_fuente debe ser booleano")
    elif t == "hecho_previo":
        if not isinstance(cond.get("verbo"), str) or not cond["verbo"]:
            raise ValueError("hecho_previo requiere verbo")
        if not _entero(cond.get("n", 1)):
            raise ValueError("cantidad de hecho_previo no válida")
        if "negar" in cond and type(cond["negar"]) is not bool:
            raise ValueError("negar de hecho_previo debe ser booleano")
    elif t == "barajadas_cada_jugador":
        if cond.get("de", "propio") not in ("propio", "rival"):
            raise ValueError("barajadas_cada_jugador: `de` propio o rival")
        for clave in ("min", "max"):
            if clave in cond and not _entero(cond[clave]):
                raise ValueError(
                    f"barajadas_cada_jugador: `{clave}` debe ser entero")
    elif t == "puede_pagar_coste_de":
        # F4 (#244 Altar de Moloch, E.ALTAR): «puedes pagar el coste de una
        # carta oponente de la que seas dueño».
        if cond.get("de", "cualquiera") not in ("propio", "rival",
                                                "cualquiera"):
            raise ValueError("puede_pagar_coste_de: `de` no válido")
        if cond.get("propietario") not in (None, "propio", "rival"):
            raise ValueError("puede_pagar_coste_de: `propietario` no válido")
        if not _entero(cond.get("n", 1), minimo=1):
            raise ValueError("puede_pagar_coste_de: `n` debe ser entero >= 1")
        if cond.get("filtro") is not None:
            from . import filtros as F

            if not isinstance(cond["filtro"], str):
                raise ValueError("puede_pagar_coste_de: filtro debe ser nombre")
            try:
                F.filtro_por_nombre(cond["filtro"])
            except (KeyError, ValueError):
                raise ValueError(
                    "puede_pagar_coste_de: filtro desconocido") from None
        if cond.get("coste", "en_juego") not in ("impreso", "en_juego"):
            raise ValueError(
                "puede_pagar_coste_de: `coste` debe ser impreso o en_juego")


def _validar_historial(cond: dict) -> None:
    from .zones import EVENTOS_HISTORIAL, TIPOS_HISTORIAL

    if cond.get("turno") not in ("este", "anterior_propio", "anterior"):
        raise ValueError("turno de historial no válido")
    eventos = cond.get("evento")
    lista_eventos = [eventos] if isinstance(eventos, str) else eventos
    if (not isinstance(lista_eventos, (list, tuple)) or not lista_eventos
            or any(ev not in EVENTOS_HISTORIAL for ev in lista_eventos)):
        raise ValueError("evento de historial no válido")
    tipos = cond.get("tipo_carta")
    if tipos is not None:
        lista = [tipos] if isinstance(tipos, str) else tipos
        if (not isinstance(lista, (list, tuple)) or not lista
                or any(x not in TIPOS_HISTORIAL for x in lista)):
            raise ValueError("tipo_carta de historial no válido")
    for clave in ("coste_min", "coste_max", "min", "max"):
        if clave in cond and not _entero(cond[clave]):
            raise ValueError(f"{clave} de historial debe ser entero no negativo")
    if cond.get("jugador", "propio") not in ("propio", "rival", "que_juega"):
        raise ValueError("jugador de historial no válido")
    if type(cond.get("fuente", False)) is not bool:
        raise ValueError("fuente de historial debe ser booleano")
    if "filtro" in cond:
        from . import filtros as F

        try:
            F.filtro_por_nombre(str(cond["filtro"]))
        except (KeyError, ValueError):
            raise ValueError("filtro de historial desconocido") from None
    if "nombre" in cond:
        if not isinstance(cond["nombre"], str) or not cond["nombre"].strip():
            raise ValueError("nombre de historial debe ser texto no vacío")


def evaluar(game: "Game", jugador: int, cond: dict, *,
            fuente: "CardInst | None" = None,
            contexto: dict | None = None) -> bool:
    """Evalua ``cond`` para ``jugador`` (controlador de la habilidad). Puro."""
    try:
        validar(cond)
    except ValueError:
        return False
    return bool(_EVALUADORES[tipo_de(cond)](game, jugador, cond, fuente,
                                            contexto or {}))


# ---------------------------------------------------------------------------
# Evaluadores
# ---------------------------------------------------------------------------
def _filtro_de(cond: dict) -> dict:
    crudo = cond.get("filtro") or {}
    # Un nombre suelto equivale a ``{"tipo": nombre}`` (#266: ``jinete``).
    filtro = {"tipo": crudo} if isinstance(crudo, str) else dict(crudo)
    if "raza" in cond:
        filtro["raza"] = cond["raza"]
    return filtro


def contar_controladas(game: "Game", jugador: int, de: str,
                       filtro: dict | None = None, *,
                       excluir_uid: int | None = None) -> int:
    """Cartas EN JUEGO que ``jugador`` controla, por tipo y filtro (sin contar
    la carta ``excluir_uid``, para «otro»)."""
    from . import continuas as C
    from .cards import CardType

    tipo = {
        "aliado": CardType.ALIADO, "totem": CardType.TOTEM,
        "arma": CardType.ARMA, "oro": CardType.ORO,
    }.get(de)
    total = 0
    for c in C.cartas_en_juego_de(game, jugador):
        if excluir_uid is not None and c.uid == excluir_uid:
            continue
        if c.def_id < 0:
            # Oro de prueba (def_id -1, sin definicion): solo cuenta como Oro
            # sin filtro; no tiene nombre, raza ni coste que evaluar.
            if (tipo is None or tipo is CardType.ORO) and not filtro:
                total += 1
            continue
        if tipo is not None and game.state.tipo_efectivo(c) is not tipo:
            continue
        if filtro and not C.cumple_filtro(game, c, filtro):
            continue
        total += 1
    return total


def _quien_controla(game, jugador: int, cond: dict) -> int:
    """Sujeto de una condicion ``controlas_*``: el propio jugador (defecto) o
    su rival («si tu oponente controla tres o mas Aliados», F4 #083)."""
    return (game.state.rival(jugador)
            if str(cond.get("jugador", "propio")).strip().casefold() == "rival"
            else jugador)


def _controlas_al_menos(game, jugador, cond, fuente, contexto) -> bool:
    return contar_controladas(
        game, _quien_controla(game, jugador, cond), cond.get("de", ""),
        _filtro_de(cond),
    ) >= cond.get("n", 1)


def _controlas_otro(game, jugador, cond, fuente, contexto) -> bool:
    if fuente is None:
        fuente = contexto.get("fuente")
    uid = getattr(fuente, "uid", None)
    if type(uid) is not int:
        return False
    return contar_controladas(
        game, _quien_controla(game, jugador, cond), cond.get("de", ""),
        _filtro_de(cond),
        excluir_uid=uid,
    ) >= cond.get("n", 1)


def _controlas_exactos(game, jugador, cond, fuente, contexto) -> bool:
    return contar_controladas(
        game, _quien_controla(game, jugador, cond), cond.get("de", ""),
        _filtro_de(cond),
    ) == cond.get("n", 1)


def _controlas_como_maximo(game, jugador, cond, fuente, contexto) -> bool:
    """«No controlas más de N»: cuenta <= N. Con cero SÍ se cumple."""
    return contar_controladas(
        game, _quien_controla(game, jugador, cond), cond.get("de", ""),
        _filtro_de(cond),
    ) <= cond.get("n", 1)


def _no_controlas(game, jugador, cond, fuente, contexto) -> bool:
    return contar_controladas(
        game, _quien_controla(game, jugador, cond), cond.get("de", ""),
        _filtro_de(cond),
    ) == 0


def _solo_controlas_aliados(game, jugador, cond, fuente, contexto) -> bool:
    from . import continuas as C

    filtro = _filtro_de(cond)
    aliados = C._aliados_en_juego(game, jugador)
    return bool(aliados) and all(
        C.cumple_filtro(game, c, filtro) for c in aliados
    )


def _aliados_fuerzas_distintas(game, jugador, cond, fuente, contexto) -> bool:
    """?Tres o m?s Aliados con distinta Fuerza? (F5 #1001/#1020 El Lobo).

    Cuenta las Fuerzas EFECTIVAS distintas entre los Aliados que controla el
    sujeto; un Aliado sin Fuerza no cuenta.
    """
    from . import continuas as C

    sujeto = _quien_controla(game, jugador, cond)
    fuerzas = {
        game.fuerza_efectiva(c)
        for c in C._aliados_en_juego(game, sujeto)
        if c.def_id >= 0
    }
    return len(fuerzas) >= cond.get("n", 3)


def _aliados_misma_raza(game, jugador, cond, fuente, contexto) -> bool:
    """«Si todos los Aliados que controlas son de la misma Raza» (#198).

    Conservador: con menos de ``n`` Aliados (1 por defecto) NO se cumple, igual
    que ``solo_controlas_aliados``. Una carta con varias Razas (Custodios:
    Caballero/Guerrero/Heroe) comparte Raza con otra si la interseccion de sus
    conjuntos no es vacia; una carta sin Raza rompe la condicion. Se usa la
    copia EFECTIVA para respetar conversiones de Raza (CP-074/CP-077).
    """
    from . import continuas as C
    from . import filtros as F

    sujeto = _quien_controla(game, jugador, cond)
    aliados = C._aliados_en_juego(game, sujeto)
    if len(aliados) < cond.get("n", 1):
        return False
    comunes: set[str] | None = None
    for c in aliados:
        razas = set(F.razas_de(game.state.definicion_efectiva(c)))
        comunes = razas if comunes is None else (comunes & razas)
        if not comunes:
            return False
    return bool(comunes)


def _cartas_en_mano(game, jugador, cond, fuente, contexto) -> bool:
    quien = jugador if cond.get("de", "propio") == "propio" else 1 - jugador
    tc = cond.get("tipo_carta")
    if tc is not None:
        tipo = str(tc).strip().casefold()
        n = sum(
            1 for c in game.state.jugadores[quien].mano
            if c.def_id >= 0
            and game.state.tipo_efectivo(c).name.casefold() == tipo
        )
    else:
        n = len(game.state.jugadores[quien].mano)
    return _COMPARADORES[cond.get("cmp", ">=")](n, cond["n"])


def _mano_tipo_compara(game, jugador, cond, fuente, contexto) -> bool:
    """¿El jugador ``de`` tiene más/menos cartas de un TIPO en la Mano que el otro?

    PURA. ``de``: ``propio``/``rival``; ``tipo_carta``: aliado, arma, totem,
    talisman u oro; ``cmp``: comparador. Cuenta copias por tipo EFECTIVO.
    """
    de = cond.get("de", "rival")
    quien = jugador if de == "propio" else 1 - jugador
    otro = 1 - quien
    tipo = str(cond.get("tipo_carta", "")).strip().casefold()

    def cuenta(j: int) -> int:
        total = 0
        for c in game.state.jugadores[j].mano:
            if c.def_id < 0:
                continue
            if game.state.tipo_efectivo(c).name.casefold() == tipo:
                total += 1
        return total

    return _COMPARADORES[cond.get("cmp", ">")](cuenta(quien), cuenta(otro))


def _fuente_entro_desde(game, jugador, cond, fuente, contexto) -> bool:
    if fuente is None:
        fuente = contexto.get("fuente")
    origen = getattr(fuente, "origen_entrada", None)
    if origen is None:
        return False
    nombre = {
        "Mano": "mano", "Cementerio": "cementerio", "Destierro": "destierro",
        "Castillo": "castillo",
    }.get(origen.value)
    resultado = nombre in cond["zonas"]
    return (not resultado) if cond.get("negar") else resultado


def _puede_recuperar_fuente_publica(
    game, jugador, cond, fuente, contexto,
) -> bool:
    """Poner la copia concreta en la mano de quien usa la habilidad.

    Una carta en Castillo ya no es rastreable (DAR 2.1 y glosario «Copia»).
    Aquí no se busca por nombre ni se persigue una nueva copia del mismo UID.
    """
    from .zones import Zone

    identidad = contexto.get("identidad_copia_fuente")
    return (
        fuente is not None
        and type(identidad) is int
        and fuente.identidad_copia == identidad
        and fuente.owner == jugador
        and fuente.zona in (Zone.CEMENTERIO, Zone.DESTIERRO)
        and game._estado_subir(fuente, fuente, permitir_destierro=True)[0]
    )


def _fuente_en_zona(game, jugador, cond, fuente, contexto) -> bool:
    """La copia fuente está AHORA en una de las zonas declaradas.

    Acepta nombres (`"reserva_oro"`) y valores de ``Zone`` ya normalizados:
    las continuas y restricciones pasan sus condiciones por
    ``_Declaracion.normalizar`` (que traduce los nombres), mientras que las
    activadas conservan el JSON tal cual. Sin esta tolerancia la misma
    condición funcionaba en una ruta y no en la otra.
    """
    if fuente is None:
        fuente = contexto.get("fuente")
    if fuente is None:
        return False
    valores = {
        _ZONAS_FUENTE[z] if z in _ZONAS_FUENTE else getattr(z, "value", None)
        for z in cond["zonas"]
    }
    resultado = fuente.zona.value in valores
    return (not resultado) if cond.get("negar") else resultado


def cantidad_de_resultado(valor: Any) -> int:
    """Cuantos resultados contiene el ``hecho`` de un verbo."""
    if type(valor) is int:
        return valor
    if isinstance(valor, (list, tuple, set)):
        return len(valor)
    if isinstance(valor, dict):
        for clave in ("movidas", "descartadas", "cartas", "uids", "hechas"):
            sub = valor.get(clave)
            if isinstance(sub, (list, tuple, set)):
                return len(sub)
        return 1 if valor else 0
    return 1 if valor else 0


def _aliado_anulado_o_cancelado_turno_anterior(
    game, jugador, cond, fuente, contexto,
) -> bool:
    """¿En el turno propio anterior un Aliado fue Anulado o cancelada su
    habilidad? Lee el registro público de eventos; PURA."""
    from .cards import CardType

    eventos_turno = (
        "turno_iniciado", "fase_agrupacion", "robo_turno",
        "turno_extra_comienza", "fase_vigilia",
    )
    objetivo = None
    for ev in reversed(game.state.log.events):
        if ev.jugador != jugador or ev.tipo not in eventos_turno:
            continue
        t_ev = (ev.datos or {}).get("turno")
        if type(t_ev) is int and t_ev < game.state.turno:
            objetivo = t_ev
            break
    if objetivo is None:
        objetivo = (game.state.turno - 1
                    if game.state.turno_de != jugador
                    else game.state.turno - 2)
    if objetivo < 1:
        return False
    for ev in game.state.log.events:
        datos = ev.datos or {}
        if datos.get("turno") != objetivo:
            continue
        if (ev.tipo == "jugada_anulada"
                and datos.get("tipo_carta") == CardType.ALIADO.value):
            return True
        if ev.tipo == "habilidad_cancelada":
            # ONY #3361/TIT #4237: snapshot al ocurrir, incluso si la carta
            # fuente cambia de tipo, copia o zona después. La traza antigua
            # puede proporcionar tipo_carta explícito; no inventarlo leyendo
            # la instancia actual cuando el historial no lo conservó.
            tipo = ev.auditoria_interna.get(
                "biblioteca_tipo_fuente_al_cancelar", datos.get("tipo_carta"))
            if tipo == CardType.ALIADO.value:
                return True
    return False


def _fuente_pago_coste(game, jugador, cond, fuente, contexto) -> bool:
    """?La copia fuente se jug? este turno pagando su coste? (PURA)

    F5 (#1095 Valerious): ?si pagaste su coste?. Se apoya en el evento
    ``coste_pagado`` de ESTA copia en el turno actual, que se registra antes
    de la entrada en juego y, por tanto, ya existe cuando se resuelve el ETB.
    Una entrada directa por efecto no paga coste y no tiene ese evento. La
    marca ``jugada_sin_coste_impreso`` descarta las jugadas gratuitas.
    """
    if fuente is None:
        fuente = contexto.get("fuente")
    uid = getattr(fuente, "uid", None)
    if type(uid) is not int:
        return False
    if bool(getattr(fuente, "jugada_sin_coste_impreso", False)):
        return False
    for ev in reversed(game.state.log.events):
        if ev.tipo != "coste_pagado":
            continue
        datos = ev.datos or {}
        if datos.get("carta") != uid:
            continue
        if datos.get("turno") != game.state.turno:
            continue
        return True
    return False


def _dados_con_valor(game, jugador, cond, fuente, contexto) -> bool:
    """?El ultimo ``tirar_dados`` obtuvo al menos ``n`` dados con ``valor``?

    F5 (#1101 Hiemal): ?si el resultado de uno o mas dados es 1?. PURA.
    """
    valor = cond.get("valor")
    if type(valor) is not int:
        return False
    dados = tuple(getattr(game, "_dados_ultimo", ()) or ())
    return sum(1 for d in dados if d == valor) >= cond.get("n", 1)


def _dados_paridad(game, jugador, cond, fuente, contexto) -> bool:
    """?El ultimo ``tirar_dados`` salio todo par o todo impar? (F5 #1202)

    «Lanza un dado de seis caras. Si sale par... si sale impar...». Se lee el
    resultado guardado por ``tirar_dados`` en la misma resolucion. Con varios
    dados, la condicion exige que TODOS compartan la paridad pedida (el texto
    de #1202 lanza uno solo). PURA.
    """
    dados = tuple(getattr(game, "_dados_ultimo", ()) or ())
    if not dados:
        return False
    impar = cond.get("paridad") == "impar"
    return all((d % 2 == 1) is impar for d in dados)


def _barajadas_cada_jugador(game, jugador, cond, fuente, contexto) -> bool:
    """D.ELIGERIVAL N2 (#104): cartas que barajo cada jugador en la ultima
    resolucion de `elegir_cada_jugador` (contra `min`/`max`). PURA."""
    datos = getattr(game, "_cada_jugador_barajadas", None) or {}
    quien = jugador if cond.get("de", "propio") == "propio" else game.state.rival(jugador)
    n = datos.get(quien, 0)
    if "min" in cond and n < cond["min"]:
        return False
    if "max" in cond and n > cond["max"]:
        return False
    return True


def _descarto_por_prevencion_dano(game, jugador, cond, fuente, contexto) -> bool:
    st = game.state
    quien = cond.get("jugador", "propio")
    idx = st.rival(jugador) if quien == "rival" else jugador
    resultado = st.jugadores[idx].descartes_prevencion_dano_este_turno > 0
    return (not resultado) if cond.get("negar") else resultado


def _fuente_entro_este_turno(game, jugador, cond, fuente, contexto) -> bool:
    """La fuente (esta copia) entro en juego en el turno en curso. PURA."""
    if fuente is None:
        fuente = contexto.get("fuente")
    turno = getattr(fuente, "turno_entrada_juego", None)
    entro = type(turno) is int and turno == game.state.turno
    return (not entro) if cond.get("negar") else entro


def _carta_cumple(game, jugador, cond, fuente, contexto) -> bool:
    """#110: la carta referida (p. ej. la buscada) cumple un filtro nombrado.

    ``carta`` admite las referencias de ``_carta_de_referencia``, incluida
    ``{"paso": clave, "a_zona": ...}`` (primera carta que movi? un paso previo
    registrado con ``registro_pasos``). PURA.
    """
    from .efectos import _carta_de_referencia
    from . import filtros as F

    contexto = dict(contexto or {})
    if fuente is not None and "fuente" not in contexto:
        contexto["fuente"] = fuente
        contexto.setdefault("carta_fuente", getattr(fuente, "uid", None))
    inst = _carta_de_referencia(
        game, jugador, cond.get("carta"), contexto, "condicion")
    if inst is None:
        return False
    d = game.state.definicion_efectiva(inst)
    ctx = F.Contexto(game=game, instancia=inst)
    nombre = str(cond.get("filtro", ""))
    try:
        return bool(F.filtro_por_nombre(nombre)(d, ctx))
    except KeyError:
        # Grupos de cartas (Monte, Sello...) construidos de forma perezosa.
        F.construir_grupos(game.db)
        return bool(F.filtro_por_nombre(nombre)(d, ctx))


def _carta_capturada_cumple(game, jugador, cond, fuente, contexto) -> bool:
    """La carta CAPTURADA en el Paso A cumple un filtro, aunque ya no sea vigente.

    F4 #096: «Si tenía coste 2 o menos…» se evalúa después de Anular la carta, y
    ``objetivo_vigente`` la rechaza con ``ya_anulada``. Esta consulta, en cambio,
    solo exige que siga existiendo la MISMA copia capturada
    (``identidad_copia``); no permite sustituirla ni moverla. PURA.
    """
    from . import filtros as F

    ref = cond.get("carta")
    if not isinstance(ref, dict):
        return False
    capturas = ref.get("_objetivos")
    if capturas is None and "_decl" in ref:
        capturas = list(game._objetivos_decl.get(
            ref["_decl"], {}).get(ref["ref"], []))
    if not capturas:
        return False
    inst = game._buscar_instancia(capturas[0].get("uid"))
    if inst is None:
        return False
    if getattr(inst, "identidad_copia", None) != capturas[0].get(
            "identidad_copia"):
        return False
    d = game.state.definicion_efectiva(inst)
    ctx = F.Contexto(game=game, instancia=inst)
    nombre = str(cond.get("filtro", ""))
    try:
        return bool(F.filtro_por_nombre(nombre)(d, ctx))
    except KeyError:
        F.construir_grupos(game.db)
        return bool(F.filtro_por_nombre(nombre)(d, ctx))


def _hecho_previo(game, jugador, cond, fuente, contexto) -> bool:
    hecho = getattr(game, "_hecho_en_curso", None) or {}
    cumple = cantidad_de_resultado(hecho.get(cond["verbo"])) >= cond.get("n", 1)
    # D.ELIGERIVAL N3 (#020): «si no Destierra ninguna, busca…».
    return (not cumple) if cond.get("negar") else cumple


def _es_oro(game: "Game", c: "CardInst") -> bool:
    from .cards import CardType

    return c.def_id < 0 or game.state.tipo_efectivo(c) is CardType.ORO


def _oro_agrupable(game, jugador, cond, fuente, contexto) -> bool:
    """Hay un Oro en el Oro Pagado de cualquiera de los dos jugadores que puede
    agruparse por efecto (F3 etapa 3, ECL-008 D11: «agrupar un Oro» exige un
    Oro que cambie de zona; ECL-014 Q1: propio o rival, respetando inmunidades).
    Pura."""
    from .cards import Zone

    return any(
        _es_oro(game, c) and game.state.puede_agruparse(c, por_efecto=True)[0]
        and game.puede_ser_afectado(c, fuente, registrar=False)[0]
        for j in game.state.jugadores
        for c in j.zona(Zone.ORO_PAGADO)
    )


def _hay_oro_en_juego(game, jugador, cond, fuente, contexto) -> bool:
    """Hay algun Oro en juego (de cualquiera) que elegir (#144 Magog)."""
    return any(
        _es_oro(game, c)
        for j in game.state.jugadores
        for c in j.todas() if c.zona.en_juego
    )


def _busqueda_en(game, jugador, cond, fuente, contexto) -> bool:
    """La busqueda en curso se hizo en el Castillo indicado (#1230). PURA.

    Lee el registro del turno (``GameState.busquedas_este_turno``), cuya ultima
    entrada es la busqueda que acaba de disparar el observador (se anota ANTES
    del despacho).

    * ``castillo: "propio"``: el Castillo es el del CONTROLADOR del efecto
      («tu oponente fuera a buscar cartas en TU Castillo»).
    * ``castillo: "buscador"``: el Castillo es el de quien busca («en SU
      Castillo»); ``n`` exige que esa busqueda sea al menos la N-esima de ese
      jugador en ese Castillo en el turno (``n: 2`` = «por segunda vez»).

    Sin registro, o con una busqueda sin Castillo unico, falla cerrado.
    """
    registro = getattr(game.state, "busquedas_este_turno", None) or []
    if not registro:
        return False
    ultima = registro[-1]
    buscador = ultima.get("jugador")
    propietario = ultima.get("castillo")
    if type(buscador) is not int or type(propietario) is not int:
        return False
    modo = str(cond.get("castillo", "propio")).strip().casefold()
    if modo == "propio":
        esperado = jugador
    elif modo in ("buscador", "suyo", "propio_del_buscador"):
        esperado = buscador
    elif modo in ("rival", "oponente"):
        esperado = game.state.rival(buscador)
    else:
        raise ValueError(f"castillo de busqueda_en no válido: {modo!r}")
    if propietario != esperado:
        return False
    return int(ultima.get("numero", 0)) >= int(cond.get("n", 1))


def _portador_cumple(game, jugador, cond, fuente, contexto) -> bool:
    """El PORTADOR de la fuente cumple un filtro declarativo. PURA.

    «Cuando el portador ataque, si es de coste 1 o más…»: el portador es el
    Aliado que lleva el Arma que declara la habilidad. Sin portador no se
    cumple. El filtro reutiliza ``continuas.cumple_filtro`` (coste, Fuerza…).
    """
    if fuente is None:
        fuente = contexto.get("fuente")
    uid = game._portador_de_arma(fuente)
    inst = game._buscar_instancia(uid) if type(uid) is int else None
    if inst is None:
        return False
    filtro = cond.get("filtro")
    if not filtro:
        return True
    from .continuas import cumple_filtro

    return cumple_filtro(game, inst, filtro, permitir_fuerza=True)


def _portador_afectado(game, jugador, cond, fuente, contexto) -> bool:
    """El PORTADOR de la fuente está entre los objetos que el efecto en curso
    va a afectar (#1104 Pedrenyal). PURA.

    Recorre los marcos abiertos del más interior al más exterior y se queda con
    el primero que NO sea el de la propia fuente: el efecto OPONENTE en curso
    (``marco.controlador != jugador``) debe prever una acción ``afectar_carta``
    sobre el Aliado que porta la fuente. Falla cerrado si el efecto es propio,
    si no hay portador o si no hay acciones previstas.
    """
    if fuente is None:
        return False
    portador_uid = game._portador_de_arma(fuente)
    if type(portador_uid) is not int:
        return False
    from .marcos import MarcoHabilidad

    for marco in reversed(game.en_curso):
        if (isinstance(marco, MarcoHabilidad)
                and getattr(marco, "fuente", None) == fuente.uid):
            continue
        if getattr(marco, "controlador", None) == jugador:
            return False
        try:
            previstas = game.acciones_previstas(marco)
        except Exception:  # noqa: BLE001 - una declaración no evaluable falla cerrado
            return False
        for accion in previstas:
            if accion.get("evento") != "afectar_carta":
                continue
            for inst in accion.get("objetos") or ():
                if getattr(inst, "uid", None) == portador_uid:
                    return True
        return False
    return False


def _hay_portador_alternativo(game, jugador, cond, fuente, contexto) -> bool:
    """Existe otro Aliado legal para portar la Arma fuente (#1104). PURA.

    «Cambia esta Arma de portador» exige un portador distinto del actual entre
    los Aliados controlados por el controlador de la Arma. Sin alternativa, la
    activación no se ofrece: se evitaría pagar el Descarte para no poder
    cumplir el efecto.
    """
    return bool(game._destinos_cambio_portador(jugador, fuente))


def _carta_en_zona(game, jugador, cond, fuente, contexto) -> bool:
    """Cartas propias de ese tipo en una zona fuera de juego (puro)."""
    from .cards import CardType, Zone
    from .continuas import cumple_filtro

    tipo = {"aliado": CardType.ALIADO, "totem": CardType.TOTEM,
            "arma": CardType.ARMA, "oro": CardType.ORO,
            "talisman": CardType.TALISMAN,
            # F5 lote 129 (#1076 Tripulacion Maldita): «si hay siete o mas
            # cartas en el Cementerio oponente» cuenta CUALQUIER carta, sin
            # filtrar por tipo.
            "cualquiera": None}[cond["de"]]
    zona = {"mano": Zone.MANO, "cementerio": Zone.CEMENTERIO,
            "destierro": Zone.DESTIERRO,
            "reserva_oro": Zone.RESERVA_ORO,
            "oro_pagado": Zone.ORO_PAGADO,
            "castillo": Zone.CASTILLO}[cond["zona"]]
    # ``jugador`` (F4 D.COSTE, #216): "un Oro OPONENTE en su Reserva" necesita
    # mirar la zona del rival. Por defecto sigue siendo el controlador.
    sujeto = (game.state.rival(jugador)
              if str(cond.get("jugador", "propio")).strip().casefold() == "rival"
              else jugador)
    # ``filtro`` opcional (F4 D.BUSCAR, #105): acota la condición con la misma
    # gramática declarativa de las continuas («de coste 3 o menos»).
    filtro = cond.get("filtro")
    uid_fuente = getattr(fuente, "uid", None)
    excluir_fuente = bool(cond.get("excluir_fuente"))
    total = sum(
        1 for c in game.state.jugadores[sujeto].zona(zona)
        if c.def_id >= 0 and (tipo is None
                              or game.state.tipo_efectivo(c) is tipo)
        and not (excluir_fuente and c.uid == uid_fuente)
        and (not filtro or cumple_filtro(game, c, filtro))
    )
    resultado = total >= cond.get("n", 1)
    return (not resultado) if cond.get("negar") else resultado


def _ataca_solo(game, jugador, cond, fuente, contexto) -> bool:
    """?Cuando ataque solo?: la fuente es el UNICO Aliado atacante ahora."""
    if fuente is None:
        return False
    atacantes = getattr(game, "atacantes", ())
    return (len(atacantes) == 1
            and atacantes[0] == getattr(fuente, "uid", None))


def _ataco_turno_anterior(game, jugador, cond, fuente, contexto) -> bool:
    return game.state.ataco_en_turno_propio_anterior(jugador)


def _activaciones_rival_mas_de(game, jugador, cond, fuente, contexto) -> bool:
    """?Si tu oponente utilizo mas de N habilidades este turno? (#2202)."""
    return (game.activaciones_de_jugador(game.state.rival(jugador))
            > cond.get("n", 1))


def _pago_hasta_realizado(game, jugador, cond, fuente, contexto) -> bool:
    """¿Se pagó con `pagar_hasta` al menos ``min`` Oros por esta fuente hoy?

    PURA. Lee el último evento ``pagar_hasta`` atribuido a la fuente en el
    turno actual; un pago de 0 cartas (el jugador eligió no pagar) no cumple.
    """
    minimo = cond.get("min", 1)
    uid = getattr(fuente, "uid", None)
    pagos = [
        e for e in game.state.log.events
        if e.tipo == "pagar_hasta"
        and e.datos.get("fuente") == uid
        and e.datos.get("turno") == game.state.turno
    ]
    if not pagos:
        return False
    return len(pagos[-1].datos.get("cartas") or ()) >= minimo


def _pago_coste_min(game, jugador, cond, fuente, contexto) -> bool:
    """¿Se pagaron al menos ``n`` Oros por JUGAR esta fuente? PURA.

    Lee el último evento ``coste_pagado`` de la carta (físico + virtual).
    """
    n = cond.get("n", 1)
    uid = getattr(fuente, "uid", None)
    pagos = [
        e for e in game.state.log.events
        if e.tipo == "coste_pagado" and e.datos.get("carta") == uid
    ]
    if not pagos:
        return False
    datos = pagos[-1].datos
    total = len(datos.get("oros") or ()) + int(datos.get("virtual") or 0)
    return total >= n


def contar_historial(game: "Game", jugador: int, cond: dict, *,
                     fuente: "CardInst | None" = None) -> int:
    """Cuantos hechos del historial cumplen ``cond`` (los mismos campos que la
    condicion ``historial``; la comparacion con min / max NO se aplica). PURA.
    Lo usan la condicion, los costes y la cantidad dinamica ``historial``."""
    _validar_historial(cond)
    quien = jugador
    if cond.get("jugador", "propio") == "rival":
        quien = game.state.rival(jugador)
    tipos = cond.get("tipo_carta")
    if isinstance(tipos, str):
        tipos = [tipos]
    def_ok = None
    predicados = []
    if "filtro" in cond:
        from . import filtros as F

        predicado = F.filtro_por_nombre(str(cond["filtro"]))
        ctx = F.Contexto(nombre_referencia="", game=game)

        def por_filtro(def_id, _p=predicado, _c=ctx):
            return def_id >= 0 and bool(_p(game.db.get(def_id), _c))

        predicados.append(por_filtro)
    if "nombre" in cond:
        # F4 batch G (#109): NOMBRE propio exacto, no arquetipo. Se combina
        # con `filtro` si el programa declara las dos cosas.
        from .filtros import clave_nombre

        objetivo = clave_nombre(str(cond["nombre"]))

        def por_nombre(def_id, _o=objetivo):
            return (def_id >= 0
                    and clave_nombre(game.db.get(def_id).nombre) == _o)

        predicados.append(por_nombre)
    if predicados:
        def _def_ok(def_id, _ps=tuple(predicados)):
            return all(p(def_id) for p in _ps)

        def_ok = _def_ok

    uid = token = None
    if cond.get("fuente"):
        if fuente is None:
            return 0
        uid, token = fuente.uid, fuente.orden_entrada
    return game.state.contar_historial(
        quien, cond["turno"], cond["evento"],
        tipos=tuple(tipos) if tipos is not None else None,
        coste_min=cond.get("coste_min"), coste_max=cond.get("coste_max"),
        def_ok=def_ok, uid=uid, token=token,
    )


def _opcion_elegida(game, jugador, cond, fuente, contexto) -> bool:
    """¿La fuente recuerda haber elegido ``opcion`` en el turno indicado? PURA.

    F5 (#1189 Vukodlak). La memoria la escribe ``elegir_entre`` con
    ``registrar`` en ``fuente.efectos_temporales``; se purga al salir de
    juego, de modo que una copia nueva no recuerda nada. ``turno`` =
    ``"anterior"`` compara con ``st.turno - 1`` (turno ordinal) y ``"actual"``
    con el turno en curso.
    """
    from .cards import EFECTO_OPCION_ELEGIDA

    if fuente is None:
        fuente = contexto.get("fuente")
    if fuente is None:
        return False
    buscado = (game.state.turno - 1
               if cond.get("turno", "anterior") == "anterior"
               else game.state.turno)
    for e in getattr(fuente, "efectos_temporales", ()):
        if (getattr(e, "clave", "") == EFECTO_OPCION_ELEGIDA
                and e.datos.get("registro") == cond["registro"]):
            cumple = (e.datos.get("opcion") == cond["opcion"]
                      and e.datos.get("turno") == buscado)
            return (not cumple) if cond.get("negar") else cumple
    return bool(cond.get("negar"))


def _historial(game, jugador, cond, fuente, contexto) -> bool:
    if fuente is None:
        fuente = contexto.get("fuente")
    n = contar_historial(game, jugador, cond, fuente=fuente)
    minimo = cond.get("min", 0 if "max" in cond else 1)
    maximo = cond.get("max")
    return n >= minimo and (maximo is None or n <= maximo)


def _controlas_tipos(game, jugador, cond, fuente, contexto) -> bool:
    filtro = _filtro_de(cond)
    return sum(
        contar_controladas(game, jugador, t, filtro) for t in cond["tipos"]
    ) >= cond.get("n", 1)


def _tipos_distintos_en_zona(game, jugador, cond, fuente, contexto) -> bool:
    """Tipos de carta DISTINTOS entre las cartas de ``de`` en esas zonas.

    #162 Antipas: «Gana 1 de Fuerza por cada tipo de carta en tu Destierro» y
    «si tienes cinco tipos de cartas en tu Destierro». Cuenta el TIPO EFECTIVO
    de cada copia (un Talismán convertido en Oro fuera del juego no aplica: las
    conversiones solo viven en juego). PURA.
    """
    from . import filtros as F
    from .cards import Zone

    def _zona(valor):
        if isinstance(valor, Zone):
            return valor
        nombre = _ZONAS_FUENTE.get(str(valor))
        return Zone(nombre) if nombre else None

    zonas = tuple(z for z in (_zona(v) for v in cond["zonas"]) if z is not None)
    if not zonas:
        return False
    de = cond.get("de", "propio")
    if de == "propio":
        jugadores = (jugador,)
    elif de == "rival":
        jugadores = (game.state.rival(jugador),)
    else:
        jugadores = (jugador, game.state.rival(jugador))
    predicado = None
    if cond.get("filtro"):
        try:
            predicado = F.filtro_por_nombre(str(cond["filtro"]))
        except (KeyError, ValueError):
            return False
    tipos: set = set()
    for dueno in jugadores:
        for zona in zonas:
            for inst in list(game.state.jugadores[dueno].zona(zona)):
                if (predicado is not None
                        and inst.def_id >= 0
                        and not game.pasa_filtro_coste(
                            predicado, inst, F.Contexto(game=game,
                                                        instancia=inst))):
                    continue
                tipos.add(game.state.tipo_efectivo(inst))
    return _COMPARADORES[cond.get("cmp", ">=")](
        len(tipos), cond.get("n", 1))


def _oros_mas_que(game, jugador, cond, fuente, contexto) -> bool:
    """El jugador indicado controla ``n`` Oros EN JUEGO mas que el otro (PURA).

    #115 Libro de las Obras: «si tu oponente controla dos o mas Oros que tú».
    Se cuentan cartas EN JUEGO por CONTROL y tipo EFECTIVO: un Talisman
    convertido en Oro cuenta como Oro y un Oro virtual no es carta. Los Oros
    en Cementerio, Destierro, Mano o Castillo no estan en juego.
    """
    from .cards import CardType
    from .continuas import cartas_en_juego_de

    sujeto = (game.state.rival(jugador)
              if str(cond.get("jugador", "propio")).strip().casefold() == "rival"
              else jugador)
    otro = game.state.rival(sujeto)

    def oros(quien: int) -> int:
        return sum(
            1 for c in cartas_en_juego_de(game, quien)
            if game.state.tipo_efectivo(c) is CardType.ORO
        )

    return oros(sujeto) - oros(otro) >= cond.get("n", 1)


def _oros_no_mas_que(game, jugador, cond, fuente, contexto) -> bool:
    """El jugador no controla más Oros EN JUEGO que el rival. PURA."""
    from .cards import CardType
    from .continuas import cartas_en_juego_de

    def oros(quien: int) -> int:
        return sum(
            1 for c in cartas_en_juego_de(game, quien)
            if game.state.tipo_efectivo(c) is CardType.ORO
        )

    return oros(jugador) <= oros(game.state.rival(jugador))


def _resultado_paso(game, jugador, cond, fuente, contexto) -> bool:
    """Lo movido por un paso registrado (``op: registro_pasos``), medido en
    cartas o en coste impreso (un Oro vale 0) y comparado con ``n``. Sin
    registro, o sin ninguna carta movida, NO se cumple: ``si`` y su rama
    ``si_no`` presuponen una carta con la que comparar (ECL-010 E.JUGAR2: si no
    se desterró nada, ninguna rama se aplica; se anida un ``si`` de existencia
    con ``medida: cartas``). Pura."""
    from . import efectos as E

    ctx = dict(contexto)
    if fuente is not None:
        ctx.setdefault("fuente", fuente)
    expresion = {"clave": cond["clave"]}
    if cond.get("filtro") is not None:
        expresion["filtro"] = cond["filtro"]
    if cond.get("a_zona") is not None:
        expresion["a_zona"] = cond["a_zona"]
    if cond.get("de_zona") is not None:
        expresion["de_zona"] = cond["de_zona"]
    if cond.get("dueno") is not None:
        expresion["dueno"] = cond["dueno"]
    # Existing record fields: controller immediately before moving, and exact verb.
    if cond.get("controlador") is not None:
        expresion["controlador"] = cond["controlador"]
    if cond.get("razon") is not None:
        expresion["razon"] = cond["razon"]
    movs = E._movimientos_de_registro(game, expresion, ctx, jugador)
    if not movs:
        # #1218: ?si Bota menos de diez cartas? tambien se cumple con cero.
        if "sin_movimientos" not in cond:
            return False
        valor = cond["sin_movimientos"]
        return _COMPARADORES[cond.get("cmp", ">=")](valor, cond.get("n", 1))
    medida = cond.get("medida", "cartas")
    if medida == "cartas":
        valor = len(movs)
    elif medida == "coste_impreso":
        valor = 0
        for mov in movs:
            coste = game.db.get(mov["def_id"]).coste_oro
            valor += coste if type(coste) is int else 0
    else:
        valor = 0
        for mov in movs:
            coste = game.db.get(mov["def_id"]).coste_oro
            inst = E._buscar_uid(game, mov["uid"])
            if inst is not None and game.state.tipo_efectivo(inst).name == "ORO":
                coste = None
            valor += coste if type(coste) is int else 0
    return _COMPARADORES[cond.get("cmp", ">=")](valor, cond.get("n", 1))


def _puede_pagar_coste_de(game, jugador, cond, fuente, contexto) -> bool:
    """«Puedes pagar el coste de una carta …»: existe al menos ``n`` candidata(s)
    cuyo coste EN JUEGO es pagable ahora (F4 #244 Altar de Moloch, E.ALTAR).

    Separar CONTROLADOR (``de``) y PROPIETARIO (``propietario``) es lo que
    expresa «una carta oponente de la que seas dueño». El coste se lee con
    ``modcoste.coste_en_juego`` (impreso + modificadores continuos; ``None``
    para un Oro, que no tiene coste, E.COSTE0). Es una consulta PURA: no cobra,
    no mueve y no escribe log. Sin candidatas pagables la activada no se
    ofrece (AGENTS §2.2: validar antes de cobrar)."""

    from . import filtros as F
    from .cards import CardType, Zone
    from .costes import Coste, puede_pagar_accion
    from .modcoste import coste_en_juego

    filtro = cond.get("filtro")
    predicado = F.filtro_por_nombre(filtro) if filtro else None
    de = cond.get("de", "cualquiera")
    propietario = cond.get("propietario")
    modo_coste = cond.get("coste", "en_juego")
    if modo_coste not in ("impreso", "en_juego"):
        return False
    ctx = F.Contexto()
    total = 0
    for sujeto in game.state.jugadores:
        for zona in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE,
                     Zone.LINEA_APOYO, Zone.RESERVA_ORO, Zone.ORO_PAGADO):
            for inst in list(sujeto.zona(zona)):
                if not inst.zona.en_juego or not inst.puede_interactuar():
                    continue
                if de == "propio" and inst.controller != jugador:
                    continue
                if de == "rival" and inst.controller == jugador:
                    continue
                if propietario == "propio" and inst.owner != jugador:
                    continue
                if propietario == "rival" and inst.owner == jugador:
                    continue
                if (predicado is not None
                        and not game.pasa_filtro_coste(predicado, inst, ctx)):
                    continue
                if game.state.tipo_efectivo(inst) is CardType.ORO:
                    continue        # E.COSTE0: un Oro no tiene coste
                coste = (game.db.get(inst.def_id).coste_oro
                         if modo_coste == "impreso"
                         else coste_en_juego(game, inst))
                if type(coste) is not int:
                    continue
                if puede_pagar_accion(game, jugador, Coste(oro=coste))[0]:
                    total += 1
    return total >= cond.get("n", 1)


def _carta_en_mano_jugable(game, jugador, cond, fuente, contexto) -> bool:
    """Existe jugada aplicable: consulta pura sin nombrar ni elegir de la Mano."""
    from . import filtros as F

    try:
        filtro = F.filtro_por_nombre(cond["filtro"])
    except KeyError:
        return False
    return bool(game.jugables_por_efecto(
        jugador, "mano", filtro=filtro, fuente=fuente,
        sin_coste=cond.get("sin_coste", False)))


def _puede_jugar_fuente(game, jugador, cond, fuente, contexto) -> bool:
    """La fuente se puede jugar AHORA por un efecto (pago y vetos incluidos).

    Necesaria para activadas cuyo efecto es "jugar la propia carta desde el
    Cementerio pagando su coste" (#147 Marchosias): sin esta condicion la
    activada se ofrecia, cobraba su coste de accion y luego no hacia nada
    porque la carta impresa no era pagable (AGENTS.md 2.2: validar antes de
    cobrar). ``sin_coste`` (F4 #177 Lahmu Inmortal) comprueba la misma ruta
    cuando la instruccion ordena jugarla sin pagar su coste impreso. PURA."""
    if fuente is None:
        fuente = contexto.get("fuente")
    if fuente is None:
        return False
    return bool(game.puede_jugar_por_efecto(
        jugador, fuente,
        sin_pagar_coste_impreso=bool(cond.get("sin_coste", False)))[0])


def _turno_propio(game, jugador, cond, fuente, contexto) -> bool:
    return game.state.turno_de == jugador


def _turno_oponente(game, jugador, cond, fuente, contexto) -> bool:
    """«Si sale del juego en el turno oponente» / «en el turno rival»."""
    return game.state.turno_de != jugador


def _todas(game, jugador, cond, fuente, contexto) -> bool:
    return all(evaluar(game, jugador, sub, fuente=fuente, contexto=contexto)
               for sub in cond["condiciones"])


def _alguna(game, jugador, cond, fuente, contexto) -> bool:
    return any(evaluar(game, jugador, sub, fuente=fuente, contexto=contexto)
               for sub in cond["condiciones"])


def _aliados_no_mas_que(game, jugador, cond, fuente, contexto) -> bool:
    """?El jugador NO controla m?s Aliados que su oponente? PURA.

    #1236 Frederick Ransom: ?si no controlas mas Aliados que tu oponente?. Se
    comparan Aliados EN JUEGO por control, igual que las demas condiciones
    ``controlas_*``. Con cero Aliados en ambos lados se cumple.
    """
    from .continuas import cartas_en_juego_de
    from .cards import CardType

    propios = sum(
        1 for c in cartas_en_juego_de(game, jugador)
        if game.state.tipo_efectivo(c) is CardType.ALIADO
    )
    rivales = sum(
        1 for c in cartas_en_juego_de(game, game.state.rival(jugador))
        if game.state.tipo_efectivo(c) is CardType.ALIADO
    )
    return propios <= rivales


def _mostradas_cumplen(game, jugador, cond, fuente, contexto) -> bool:
    """El conjunto de cartas mostradas cumple filtro, cantidad y atributo distinto.

    Pensada para efectos que solo siguen si `mostrar` encontro un grupo
    (p. ej. #1079: dos Aliados de distinto coste). Lee
    `game._referencia_mostradas`, que deja `mostrar(deja_referencia_conjunto)`.
    """
    from . import filtros as F
    from .cards import CardType

    ref = getattr(game, "_referencia_mostradas", ()) or ()
    instancias = []
    for uid in ref:
        inst = game.state.buscar_por_uid(uid) if hasattr(
            game.state, "buscar_por_uid") else None
        if inst is None:
            from .efectos import _buscar_uid
            inst = _buscar_uid(game, uid)
        if inst is not None:
            instancias.append(inst)
    filtro_nombre = cond.get("filtro")
    if filtro_nombre:
        pred = F.filtro_por_nombre(str(filtro_nombre))
        ctx = F.Contexto(game=game)
        instancias = [c for c in instancias
                      if pred(game.state.definicion_efectiva(c), ctx)]
    if len(instancias) < cond.get("n", 1):
        return False
    distinto = cond.get("distinto")
    if distinto == "coste":
        valores = [game.state.definicion_efectiva(c).coste_oro
                   for c in instancias]
        return len(set(valores)) >= 2
    if distinto == "nombre":
        return len({game.state.nombre_de(c).casefold()
                    for c in instancias}) >= 2
    return True


def _busco_en_castillo_rival_reciente(game, jugador, cond, fuente, contexto) -> bool:
    """?Busc? el jugador en el Castillo rival este turno o en su turno anterior?"""
    st = game.state
    turno = st.turno
    # Si es su turno, el anterior propio es turno-2; si no, turno-1.
    anterior_propio = turno - (2 if st.turno_de == jugador else 1)
    rival = st.rival(jugador)
    for entrada in getattr(st, "busquedas_historial", ()):
        if (entrada.get("jugador") == jugador
                and entrada.get("castillo") == rival
                and int(entrada.get("turno", -1)) in (turno, anterior_propio)):
            return True
    return False


def _mano_menos_que_rival(game, jugador, cond, fuente, contexto) -> bool:
    """?El jugador tiene menos cartas en la Mano que su oponente? PURA."""
    st = game.state
    return (len(st.jugadores[jugador].mano)
            < len(st.jugadores[st.rival(jugador)].mano))


def _oros_no_mas_que(game, jugador, cond, fuente, contexto) -> bool:
    """El jugador indicado NO controla mas Oros en juego que el otro (PURA).

    F4 edicion 168 (#2014/#2180 Escarapela Nacional): «si no controlas mas
    Oros que el».
    """
    from .cards import CardType
    from .continuas import cartas_en_juego_de

    sujeto = (game.state.rival(jugador)
              if str(cond.get("jugador", "propio")).strip().casefold() == "rival"
              else jugador)
    otro = game.state.rival(sujeto)

    def oros(quien: int) -> int:
        return sum(
            1 for c in cartas_en_juego_de(game, quien)
            if game.state.tipo_efectivo(c) is CardType.ORO
        )

    return oros(sujeto) <= oros(otro)


def _busco_en_castillo_rival_turno_anterior(
    game, jugador, cond, fuente, contexto,
) -> bool:
    """Busco en el Castillo rival exactamente en su turno anterior (PURA)."""
    st = game.state
    turno = st.turno
    anterior = turno - (2 if st.turno_de == jugador else 1)
    rival = st.rival(jugador)
    for entrada in getattr(st, "busquedas_historial", ()):
        if (entrada.get("jugador") == jugador
                and entrada.get("castillo") == rival
                and int(entrada.get("turno", -1)) == anterior):
            return True
    return False


def _en_ventana(game, jugador, cond, fuente, contexto) -> bool:
    """¿La partida está ahora en la ventana/fase indicada (p. ej. 'guerra', 'batalla')?"""
    from .timing import TP, es_batalla

    ventana = str(cond.get("ventana") or "").strip().casefold()
    tp = game.state.tp
    if ventana == "batalla":
        return es_batalla(tp)
    if ventana == "guerra":
        return tp is TP.GUERRA_TALISMANES
    if ventana == "bloqueo":
        return tp is TP.DECLARACION_BLOQUEO
    if ventana == "ataque":
        return tp in (TP.INICIO_BATALLA, TP.DECLARACION_ATAQUE)
    if ventana == "vigilia":
        return tp in (TP.INICIO_DE_VIGILIA, TP.PONER_ORO, TP.VIGILIA_LIBRE)
    if ventana == "fase_final":
        return tp in (TP.FASE_FINAL_DISPAROS, TP.FASE_FINAL_ROBO, TP.FIN_DE_TURNO)
    return False


def _kwanyip_viable(game, jugador, cond, fuente, contexto) -> bool:
    """¿Hay portador propio libre y un Aliado o Tótem C<=3 elegible? PURA."""
    from .cards import CardType, puede_interactuar
    from .zones import Zone

    st = game.state
    portadores = []
    for z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE):
        for c in st.jugadores[jugador].zona(z):
            if (c.controller != jugador
                    or st.tipo_efectivo(c) is not CardType.ALIADO
                    or not puede_interactuar(c)):
                continue
            if game._prohibicion_portar_arma(c) is not None:
                continue
            cap = game.capacidad_armas(c)
            peso = sum(game.peso_arma(game._buscar_instancia(u)) for u in c.armas)
            if peso + 1 <= cap:
                portadores.append(c.uid)
    if not portadores:
        return False
    unico = portadores[0] if len(portadores) == 1 else None
    for j in (0, 1):
        for z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO):
            for c in st.jugadores[j].zona(z):
                if not puede_interactuar(c):
                    continue
                t = st.tipo_efectivo(c)
                if t not in (CardType.ALIADO, CardType.TOTEM):
                    continue
                if t is CardType.TOTEM:
                    coste = game.coste_en_juego(c)
                    if coste is None or coste > 3:
                        continue
                if t is CardType.ALIADO and unico is not None and c.uid == unico:
                    continue
                return True
    return False


def _castillo_buscable(game, jugador, cond, fuente, contexto) -> bool:
    from . import continuas as C

    # Solo vetos públicos; jamás mira si existen cartas del tipo pedido.
    if cond.get("con_cupo",False):
        from .efectos import busqueda_repartida_viable
        return busqueda_repartida_viable(game,jugador)
    return (not game.prohibe_buscar_mirar_mostrar("castillo")
            and game.prohibicion_buscar(jugador) is None
            and not C.restricciones_sobre_jugador(
                game, jugador, "buscar_en_castillos"))


def _castillo_mirable(game, jugador, cond, fuente, contexto) -> bool:
    """Consulta solo la prohibición pública de mirar el Castillo declarado."""
    lado = cond.get("de")
    if lado not in ("propio", "rival"):
        return False
    dueno = jugador if lado == "propio" else game.state.rival(jugador)
    return (not game.prohibe_buscar_mirar_mostrar("castillo")
            and game.prohibicion_mirar(jugador, dueno, "castillo") is None)


def _mano_rival_elegible(game, jugador, cond, fuente, contexto) -> bool:
    # No ofrecemos según los tipos en una Mano aún privada: eso revelaría
    # información aun sin mostrar nombres. Una Mano ya pública sí es filtrable.
    from .cards import CardType

    rival = game.state.rival(jugador)
    mano = game.state.jugadores[rival].mano
    if not mano:
        return False
    if game.mano_publica_de(rival):
        tipo = cond.get("tipo_carta")
        return any(c.def_id >= 0 and c.puede_interactuar()
                   and (tipo is None or game.db.get(c.def_id).tipo is CardType.TALISMAN)
                   for c in mano)
    return game.prohibicion_mirar(jugador, rival, "mano") is None


def _aliado_anulado_este_turno(game, jugador, cond, fuente, contexto):
    """True si algún Aliado fue Anulado en el turno actual."""
    from .cards import CardType as _CT
    turno_actual = game.state.turno
    for ev in game.state.log.events:
        datos = ev.datos or {}
        if datos.get("turno") != turno_actual:
            continue
        if ev.tipo == "jugada_anulada" and datos.get("tipo_carta") == _CT.ALIADO.value:
            return True
    return False


def _suma_coste_en_juego(game, jugador, cond, fuente, contexto):
    """Evalúa si la suma de costes efectivos en juego de cartas que cumplen
    `filtro` (del sujeto `de`: propio|rival|ambos) cumple `max`/`min`."""
    from . import continuas as C
    from . import modcoste as MC
    from .cards import CardType as _CT

    de = str(cond.get("de", "rival")).strip().casefold()
    filtro = cond.get("filtro")
    sujetos = (
        [jugador] if de in ("propio", "controlador", "tu")
        else ([game.state.rival(jugador)] if de in ("rival", "oponente")
              else [0, 1])
    )
    total = 0
    for j in sujetos:
        for inst in C.cartas_en_juego_de(game, j):
            if game.state.tipo_efectivo(inst) is _CT.ORO:
                continue
            if filtro and not C.cumple_filtro(game, inst, {"filtro_nombre": filtro} if isinstance(filtro, str) else filtro):
                continue
            c = MC.coste_en_juego(game, inst)
            if type(c) is int:
                total += c
    max_v = cond.get("max")
    min_v = cond.get("min")
    if max_v is not None and total > int(max_v):
        return False
    if min_v is not None and total < int(min_v):
        return False
    return True


def _controlador_aliado_mayor_fuerza(game, jugador, cond, fuente, contexto):
    """True si ``quien`` (propio|rival) controla exclusivamente al Aliado de mayor Fuerza."""
    from .cards import CardType as _CT
    from .zones import Zone as _Z
    quien = str(cond.get("quien", "propio")).strip().casefold()
    max_f = None
    ctrl_max: set[int] = set()
    for j_id, jug in enumerate(game.state.jugadores):
        for z in (_Z.LINEA_DEFENSA, _Z.LINEA_ATAQUE, _Z.LINEA_APOYO):
            for c in jug.zona(z):
                if game.state.tipo_efectivo(c) is not _CT.ALIADO:
                    continue
                f = game.fuerza_efectiva(c)
                if max_f is None or f > max_f:
                    max_f = f
                    ctrl_max = {j_id}
                elif f == max_f:
                    ctrl_max.add(j_id)
    if len(ctrl_max) != 1:
        return False
    unico = next(iter(ctrl_max))
    if quien in ("propio", "controlador", "tu"):
        return unico == jugador
    if quien in ("rival", "oponente"):
        return unico == game.state.rival(jugador)
    return False


_EVALUADORES: dict[str, Callable[..., bool]] = {
    "castillo_buscable": _castillo_buscable,
    "poner_oro_autorizado_propio": lambda g,j,cond,fuente,contexto: not g.prohibe_poner_oro(j),
    "castillo_mirable": _castillo_mirable,
    "mano_rival_elegible": _mano_rival_elegible,
    "kwanyip_viable": _kwanyip_viable,
    "en_ventana": _en_ventana,
    "busco_en_castillo_rival_reciente": _busco_en_castillo_rival_reciente,
    "busco_en_castillo_rival_turno_anterior": _busco_en_castillo_rival_turno_anterior,
    "oros_no_mas_que": _oros_no_mas_que,
    "mano_menos_que_rival": _mano_menos_que_rival,
    "turno_propio": _turno_propio,
    "turno_oponente": _turno_oponente,
    "todas": _todas,
    "alguna": _alguna,
    "resultado_paso": _resultado_paso,
    "historial": _historial,
    "pago_hasta_realizado": _pago_hasta_realizado,
    "pago_coste_min": _pago_coste_min,
    "mano_tipo_compara": _mano_tipo_compara,
    "controlas_tipos": _controlas_tipos,
    "oros_mas_que": _oros_mas_que,
    "oros_no_mas_que": _oros_no_mas_que,
    "aliados_no_mas_que": _aliados_no_mas_que,
    "mostradas_cumplen": _mostradas_cumplen,
    "tipos_distintos_en_zona": _tipos_distintos_en_zona,
    "ataca_solo": _ataca_solo,
    "ataco_turno_anterior": _ataco_turno_anterior,
    "tipos_en_destierro": lambda g, j, c, f, ctx: len({g.state.tipo_efectivo(x) for x in g.state.jugadores[j if c.get("de", "propio") == "propio" else g.state.rival(j)].destierro}) >= c.get("n", 1),
    "jugaste_tipo_turno_anterior": lambda g, j, c, f, ctx: g.state.jugo_tipo_en_turno_propio_anterior(j, c["tipo_carta"]),
    "activaciones_rival_mas_de": _activaciones_rival_mas_de,
    "carta_en_zona": _carta_en_zona,
    "busqueda_en": _busqueda_en,
    "portador_cumple": _portador_cumple,
    "portador_afectado": _portador_afectado,
    "hay_portador_alternativo": _hay_portador_alternativo,
    "oro_agrupable": _oro_agrupable,
    "hay_oro_en_juego": _hay_oro_en_juego,
    "controlas_al_menos": _controlas_al_menos,
    "controlas_exactos": _controlas_exactos,
    "controlas_como_maximo": _controlas_como_maximo,
    "controlas_otro": _controlas_otro,
    "no_controlas": _no_controlas,
    "solo_controlas_aliados": _solo_controlas_aliados,
    "aliados_misma_raza": _aliados_misma_raza,
    "aliados_fuerzas_distintas": _aliados_fuerzas_distintas,
    "cartas_en_mano": _cartas_en_mano,
    "fuente_entro_desde": _fuente_entro_desde,
    "fuente_en_zona": _fuente_en_zona,
    "puede_recuperar_fuente_publica": _puede_recuperar_fuente_publica,
    "fuente_pago_coste": _fuente_pago_coste,
    "pago_oros": lambda g, j, cond, fuente, contexto: (
        __import__("myl.engine.efectos", fromlist=["oros_pagados_por"]).oros_pagados_por(
            g, fuente.uid if fuente is not None else contexto.get("carta_fuente", -1)
        ) >= int(cond.get("n", 1))
    ),
    "aliado_anulado_o_cancelado_turno_anterior":
        _aliado_anulado_o_cancelado_turno_anterior,
    "dados_con_valor": _dados_con_valor,
    "dados_paridad": _dados_paridad,
    "hecho_previo": _hecho_previo,
    "carta_cumple": _carta_cumple,
    "carta_capturada_cumple": _carta_capturada_cumple,
    "fuente_entro_este_turno": _fuente_entro_este_turno,
    "descarto_por_prevencion_dano": _descarto_por_prevencion_dano,
    "barajadas_cada_jugador": _barajadas_cada_jugador,
    "carta_en_mano_jugable": _carta_en_mano_jugable,
    "puede_jugar_fuente": _puede_jugar_fuente,
    "puede_pagar_coste_de": _puede_pagar_coste_de,
    "opcion_elegida": _opcion_elegida,
    "controlador_aliado_mayor_fuerza": _controlador_aliado_mayor_fuerza,
    "suma_coste_en_juego": _suma_coste_en_juego,
    "aliado_anulado_este_turno": _aliado_anulado_este_turno,
}


def _eval_cementerio_minimo(game, jugador, cond, fuente=None, *_):
    from . import filtros as _F
    p = game.state.jugadores[jugador]
    n_req = int(cond.get("n", 1))
    filtro = cond.get("filtro")
    f_obj = _F.filtro_por_nombre(filtro) if isinstance(filtro, str) else None
    cnt = sum(1 for c in p.cementerio if f_obj is None or f_obj(game.db.get(c.def_id), _F.Contexto(game=game, instancia=c)))
    return cnt >= n_req

_EVALUADORES["cementerio_minimo"] = _eval_cementerio_minimo
