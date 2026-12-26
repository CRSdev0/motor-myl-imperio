"""Modelo y contrato de restricciones para los créditos de Oro virtual.

Los créditos son recursos abstractos: no son ``CardInst`` y no pertenecen a
ninguna zona. Cada generación produce un lote independiente para que su
restricción y vencimiento no se mezclen con los de generaciones anteriores.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import islice
from typing import Any


TIPOS_PARA_JUGAR = frozenset({
    "Aliados", "Armas", "Tótems", "Talismanes", "Oros",
})
DURACION_FIN_TURNO = "fin_turno"
DURACION_COMIENZO_PROXIMO_TURNO = "comienzo_proximo_turno"
RAZAS_PARA_JUGAR = {
    "Bestia": "bestia",
    "Caballero": "caballero",
    "Dragón": "dragon",
    "Eterno": "eterno",
    "Faerie": "faerie",
    "Guerrero": "guerrero",
    "Héroe": "heroe",
    "Sacerdote": "sacerdote",
    "Sombra": "sombra",
}
_NOMBRES_RAZA_POR_SLUG = {slug: raza for raza, slug in RAZAS_PARA_JUGAR.items()}


def normalizar_razas_contexto(razas_carta: Any) -> tuple[str, ...]:
    """Valida razas impresas ya normalizadas por ``filtros.razas_de``."""
    if razas_carta is None:
        return ()
    if type(razas_carta) not in (tuple, list):
        raise ValueError("razas_carta debe ser una lista o tupla de slugs")
    if any(type(raza) is not str or raza not in _NOMBRES_RAZA_POR_SLUG
           for raza in razas_carta):
        raise ValueError("razas_carta contiene una raza no soportada")
    if len(set(razas_carta)) != len(razas_carta):
        raise ValueError("razas_carta no puede repetir razas")
    return tuple(sorted(razas_carta))


@dataclass(frozen=True)
class RestriccionOroVirtual:
    """Restricción de uso ya validada y normalizada.

    ``accion is None`` representa Oro libre. Las demás restricciones solo
    califican pagos por jugar una carta. Si hay varios campos, se combinan con
    AND.
    """

    accion: str | None = None
    tipos: tuple[str, ...] = ()
    coste_impreso_min: int | None = None
    coste_impreso_max: int | None = None
    #: Alternativas OR de un tipo (`("tipo", "Armas")`) o una raza
    #: impresa (`("raza", "caballero")`). Los límites de coste siguen
    #: aplicándose con AND a cualquiera de esas alternativas.
    alternativas: tuple[tuple[str, str], ...] = ()
    una_identidad: bool = False

    def __post_init__(self) -> None:
        """Evita que la representación tipada permita saltarse el esquema."""
        if (type(self.una_identidad) is not bool
                or self.una_identidad and self.accion != "jugar_carta"):
            raise ValueError("una_identidad requiere un booleano y accion=jugar_carta")
        if self.accion is None:
            if (type(self.tipos) is not tuple or self.tipos
                    or self.coste_impreso_min is not None
                    or self.coste_impreso_max is not None
                    or type(self.alternativas) is not tuple
                    or self.alternativas):
                raise ValueError("Oro libre no admite condiciones adicionales")
            return
        if self.accion not in ("jugar_carta", "jugar_o_activar"):
            raise ValueError(f"acción de restricción desconocida: {self.accion!r}")
        if (type(self.tipos) is not tuple
                or any(not isinstance(tipo, str) or tipo not in TIPOS_PARA_JUGAR
                       for tipo in self.tipos)
                or len(set(self.tipos)) != len(self.tipos)):
            raise ValueError("tipos inválidos en restricción normalizada de Oro")
        if type(self.alternativas) is not tuple:
            raise ValueError("alternativas inválidas en restricción normalizada de Oro")
        alternativas: list[tuple[str, str]] = []
        for alternativa in self.alternativas:
            if (type(alternativa) is not tuple or len(alternativa) != 2
                    or type(alternativa[0]) is not str
                    or type(alternativa[1]) is not str):
                raise ValueError("cada alternativa debe ser (tipo|raza, valor)")
            clase, valor = alternativa
            if (clase == "tipo" and valor in TIPOS_PARA_JUGAR
                    or clase == "raza" and valor in _NOMBRES_RAZA_POR_SLUG):
                alternativas.append((clase, valor))
            else:
                raise ValueError(
                    f"alternativa de uso desconocida en restricción de Oro: "
                    f"{alternativa!r}"
                )
        if len(set(alternativas)) != len(alternativas):
            raise ValueError("alternativas no puede contener duplicados")
        if self.tipos and alternativas:
            raise ValueError("declara tipos o alternativas, no ambos")
        # Un conjunto OR compuesto solo por tipos tiene la misma semántica y
        # firma que la forma histórica `tipos`, sin crear ambigüedad artificial.
        if alternativas and all(clase == "tipo" for clase, _ in alternativas):
            object.__setattr__(
                self, "tipos", tuple(sorted(valor for _, valor in alternativas)),
            )
            alternativas = []
        object.__setattr__(self, "alternativas", tuple(sorted(alternativas)))
        coste_min = (
            _validar_limite_coste(self.coste_impreso_min, "coste_impreso_min")
            if self.coste_impreso_min is not None else None
        )
        coste_max = (
            _validar_limite_coste(self.coste_impreso_max, "coste_impreso_max")
            if self.coste_impreso_max is not None else None
        )
        if (not self.tipos and not self.alternativas
                and coste_min is None and coste_max is None):
            raise ValueError(
                "la restricción de jugar requiere tipo o coste impreso"
            )
        if coste_min is not None and coste_max is not None and coste_min > coste_max:
            raise ValueError("los límites de coste impreso son contradictorios")
        # Los tipos son alternativas OR; declarar la lista en otro orden no
        # representa una elección estratégica distinta al consumir créditos.
        object.__setattr__(self, "tipos", tuple(sorted(self.tipos)))

    @property
    def libre(self) -> bool:
        return self.accion is None

    def compatible(self, tipo_carta: str = "",
                   coste_impreso: int | None = None, *,
                   razas_carta: tuple[str, ...] | list[str] | None = None,
                   accion: str = "jugar_carta") -> bool:
        razas = normalizar_razas_contexto(razas_carta)
        if self.libre:
            return True
        if self.accion == "jugar_carta" and accion != "jugar_carta":
            return False
        if (self.accion == "jugar_o_activar"
                and accion not in ("jugar_carta", "activar")):
            return False
        if not tipo_carta:
            return False
        if self.alternativas:
            coincide = any(
                tipo_carta == valor if clase == "tipo" else valor in razas
                for clase, valor in self.alternativas
            )
            if not coincide:
                return False
        elif self.tipos and tipo_carta not in self.tipos:
            return False
        if self.coste_impreso_min is not None:
            if (type(coste_impreso) is not int
                    or coste_impreso < self.coste_impreso_min):
                return False
        if self.coste_impreso_max is not None:
            if (type(coste_impreso) is not int
                    or coste_impreso > self.coste_impreso_max):
                return False
        return True

    def firma_estrategica(self) -> tuple[Any, ...]:
        return (
            self.accion, self.tipos, self.alternativas,
            self.coste_impreso_min, self.coste_impreso_max,
        )


@dataclass
class CreditoOroVirtual:
    """Lote virtual identificable, con cantidad y expiración propias."""

    identificador: int
    cantidad: int
    restriccion: RestriccionOroVirtual
    duracion: str
    turno_generacion: int
    jugador_generacion: int
    #: Índice del siguiente inicio de turno del beneficiario que lo expira.
    #: Solo se usa con ``comienzo_proximo_turno``.
    inicio_turno_vencimiento: int | None = None
    #: F4 edicion 168 (#2201 Morro de Arica, #2049 Casimiro Marco del Pont):
    #: metadato opcional del efecto causal ligado al consumo de este crédito.
    efecto_al_usar: dict | None = None
    #: La pareja privada (UID, encarnación) se fija al gastar, no al ofrecer.
    carta_vinculada: tuple[int, int] | None = None

    def __post_init__(self) -> None:
        v = self.carta_vinculada
        if v is not None and (not self.restriccion.una_identidad
                or type(v) is not tuple or len(v) != 2
                or any(type(i) is not int for i in v) or v[0] < 0 or v[1] < 1):
            raise ValueError("identidad inválida para el lote de Oro virtual")
        if type(self.duracion) is not str or self.duracion not in (
            DURACION_FIN_TURNO, DURACION_COMIENZO_PROXIMO_TURNO,
        ):
            raise ValueError(f"duración de crédito desconocida: {self.duracion!r}")
        if self.duracion == DURACION_COMIENZO_PROXIMO_TURNO:
            if (type(self.inicio_turno_vencimiento) is not int
                    or self.inicio_turno_vencimiento <= 0):
                raise ValueError(
                    "comienzo_proximo_turno requiere un inicio de turno de "
                    "vencimiento estricto positivo"
                )
        elif self.inicio_turno_vencimiento is not None:
            raise ValueError(
                "fin_turno no admite un vencimiento por inicio de turno"
            )

    def admite_carta(self, carta_jugada: tuple[int, int] | None, accion: str) -> bool:
        return (not self.restriccion.una_identidad
                or (accion == "jugar_carta" and carta_jugada is not None
                    and (self.carta_vinculada is None
                         or self.carta_vinculada == carta_jugada)))

    def vencimiento_estrategico(self) -> tuple[str, int]:
        """Marca temporal efectiva; omite metadatos irrelevantes de generación."""
        if self.duracion == DURACION_FIN_TURNO:
            return (DURACION_FIN_TURNO, self.turno_generacion)
        if self.duracion == DURACION_COMIENZO_PROXIMO_TURNO:
            if (type(self.inicio_turno_vencimiento) is not int
                    or self.inicio_turno_vencimiento < 1):
                raise ValueError(
                    "el crédito carece de un inicio de turno de vencimiento válido"
                )
            return (DURACION_COMIENZO_PROXIMO_TURNO,
                    self.inicio_turno_vencimiento)
        raise ValueError(f"duración de crédito desconocida: {self.duracion!r}")


@dataclass(frozen=True)
class PlanConsumoOroVirtual:
    """Plan puro de débito por identificador de crédito."""

    asignaciones: tuple[tuple[int, int], ...]
    disponible: int
    motivo: str = ""
    requiere_eleccion: bool = False

    @property
    def consumible(self) -> bool:
        return not self.motivo


def _validar_limite_coste(valor: Any, clave: str) -> int:
    if type(valor) is not int or valor < 0:
        raise ValueError(
            f"{clave} debe ser un entero estricto no negativo: {valor!r}"
        )
    return valor


def normalizar_asignacion_oro_virtual(valor: Any) -> tuple[tuple[int, int], ...]:
    """Valida el formato `(ID de crédito, cantidad)` sin coerciones.

    Los identificadores son locales a la colección del pagador; esta función
    solo valida tipos y forma. La pertenencia y saldo se comprueban al crear el
    plan contra los créditos de ese pagador.
    """
    if not isinstance(valor, (tuple, list)):
        raise ValueError(
            "la asignación de Oro virtual debe ser una lista o tupla de pares"
        )
    salida: list[tuple[int, int]] = []
    vistos: set[int] = set()
    for indice, par in enumerate(valor):
        if not isinstance(par, (tuple, list)) or len(par) != 2:
            raise ValueError(
                f"la asignación de Oro virtual en la posición {indice} "
                "debe ser (ID, cantidad)"
            )
        identificador, cantidad = par
        if type(identificador) is not int or identificador <= 0:
            raise ValueError(
                f"ID de crédito virtual inválido: {identificador!r}"
            )
        if identificador in vistos:
            raise ValueError(
                f"la asignación de Oro virtual repite el ID {identificador}"
            )
        if type(cantidad) is not int or cantidad <= 0:
            raise ValueError(
                f"la cantidad asignada al crédito {identificador} debe ser "
                f"un entero estricto positivo: {cantidad!r}"
            )
        vistos.add(identificador)
        salida.append((identificador, cantidad))
    return tuple(salida)


def codificar_asignacion_oro_virtual(
    asignaciones: tuple[tuple[int, int], ...],
) -> str:
    """Etiqueta estable para reutilizar `EleccionPendiente` de tipo OPCION."""
    return ",".join(f"{identificador}:{cantidad}"
                    for identificador, cantidad in asignaciones)


def decodificar_asignacion_oro_virtual(valor: Any) -> tuple[tuple[int, int], ...]:
    """Decodifica solo etiquetas internas de la elección completa de Oro."""
    if not isinstance(valor, str) or not valor:
        raise ValueError("etiqueta de asignación de Oro virtual inválida")
    pares: list[tuple[int, int]] = []
    for parte in valor.split(","):
        campos = parte.split(":")
        if (len(campos) != 2
                or any(not campo.isascii() or not campo.isdecimal()
                       for campo in campos)):
            raise ValueError("etiqueta de asignación de Oro virtual inválida")
        pares.append((int(campos[0]), int(campos[1])))
    return normalizar_asignacion_oro_virtual(pares)


def _grupos_estrategicos(creditos: list[CreditoOroVirtual]) -> list[list[CreditoOroVirtual]]:
    import json

    grupos: dict[tuple[Any, ...], list[CreditoOroVirtual]] = {}
    for credito in creditos:
        ef_firma = (
            json.dumps(credito.efecto_al_usar, sort_keys=True, ensure_ascii=False)
            if credito.efecto_al_usar is not None else None
        )
        alcance = None
        if credito.restriccion.una_identidad:
            alcance = (("vinculado", credito.carta_vinculada)
                       if credito.carta_vinculada is not None
                       else ("sin_vinculo", credito.identificador))
        clave = (
            credito.restriccion.firma_estrategica(),
            credito.vencimiento_estrategico(),
            ef_firma, alcance,
        )
        grupos.setdefault(clave, []).append(credito)
    return list(grupos.values())


def enumerar_asignaciones_oro_virtual(
    creditos: list[CreditoOroVirtual], cantidad: int, *,
    tipo_carta: str = "", coste_impreso: int | None = None,
    razas_carta: tuple[str, ...] | list[str] | None = None,
    accion: str = "jugar_carta",
    carta_jugada: tuple[int, int] | None = None,
) -> tuple[tuple[tuple[int, int], ...], ...]:
    """Enumera asignaciones estratégicas completas, sin elegir entre lotes equivalentes.

    Los créditos equivalentes se consumen por ID ascendente como la
    autoselección determinista vigente. Las alternativas enumeradas difieren en
    restricción o vencimiento, que sí requieren una decisión del jugador.
    """
    return tuple(iterar_asignaciones_oro_virtual(
        creditos, cantidad, tipo_carta=tipo_carta,
        coste_impreso=coste_impreso, razas_carta=razas_carta,
        accion=accion, carta_jugada=carta_jugada,
    ))


def _primeras_asignaciones_oro_virtual(
    creditos: list[CreditoOroVirtual], cantidad: int, *,
    tipo_carta: str = "", coste_impreso: int | None = None,
    razas_carta: tuple[str, ...] | list[str] | None = None,
    limite: int = 2, accion: str = "jugar_carta",
    carta_jugada: tuple[int, int] | None = None,
) -> tuple[tuple[tuple[int, int], ...], ...]:
    """Busca solo hasta `limite` resultados para detectar unicidad/ambigüedad."""
    if type(limite) is not int or limite <= 0:
        raise ValueError("limite de asignaciones debe ser entero positivo")
    return tuple(islice(iterar_asignaciones_oro_virtual(
        creditos, cantidad, tipo_carta=tipo_carta,
        coste_impreso=coste_impreso, razas_carta=razas_carta,
        accion=accion, carta_jugada=carta_jugada,
    ), limite))


def iterar_asignaciones_oro_virtual(
    creditos: list[CreditoOroVirtual], cantidad: int, *,
    tipo_carta: str = "", coste_impreso: int | None = None,
    razas_carta: tuple[str, ...] | list[str] | None = None,
    accion: str = "jugar_carta",
    carta_jugada: tuple[int, int] | None = None,
):
    """Itera asignaciones completas; permite detenerse tras detectar ambigüedad."""
    if type(cantidad) is not int or cantidad < 0:
        raise ValueError("el importe de pago debe ser entero estricto no negativo")
    razas = normalizar_razas_contexto(razas_carta)
    elegibles = [
        credito for credito in creditos
        if credito.cantidad > 0 and credito.admite_carta(carta_jugada, accion)
        and credito.restriccion.compatible(
            tipo_carta, coste_impreso, razas_carta=razas, accion=accion,
        )
    ]
    disponible = sum(c.cantidad for c in elegibles)
    requerido = min(cantidad, disponible)
    if requerido == 0:
        yield ()
        return

    grupos = _grupos_estrategicos(elegibles)
    grupos.sort(key=lambda grupo: min(c.identificador for c in grupo))

    def distribuir_credito(grupo: list[CreditoOroVirtual], monto: int):
        restantes = monto
        pares: list[tuple[int, int]] = []
        for credito in sorted(grupo, key=lambda c: c.identificador):
            tomar = min(restantes, credito.cantidad)
            if tomar:
                pares.append((credito.identificador, tomar))
                restantes -= tomar
            if restantes == 0:
                break
        if restantes:
            raise AssertionError("asignación estratégica excedió el lote")
        return pares

    capacidades = [sum(c.cantidad for c in grupo) for grupo in grupos]
    capacidad_sufijo = [0] * (len(grupos) + 1)
    for indice in range(len(grupos) - 1, -1, -1):
        capacidad_sufijo[indice] = (
            capacidad_sufijo[indice + 1] + capacidades[indice]
        )

    def recorrer(indice: int, restante: int, asignacion: list[tuple[int, int]]):
        if indice == len(grupos):
            if restante == 0:
                yield tuple(asignacion)
            return
        minimo = max(0, restante - capacidad_sufijo[indice + 1])
        maximo = min(restante, capacidades[indice])
        for tomar in range(minimo, maximo + 1):
            yield from recorrer(
                indice + 1, restante - tomar,
                asignacion + distribuir_credito(grupos[indice], tomar),
            )

    yield from recorrer(0, requerido, [])


def normalizar_restriccion_oro(
    filtro: Any = "", *, restriccion: Any = None,
) -> RestriccionOroVirtual:
    """Valida toda la restricción y adapta las etiquetas históricas.

    Compatibilidad histórica: ``"Aliados"``, ``"Armas"``, ``"Tótems"``,
    ``"Talismanes"`` y ``"Oros"`` significan Oro para jugar ese tipo.
    ``""`` y ``"libre"`` significan Oro libre.

    Gramática nueva: diccionario con ``accion: "jugar_carta"`` y al menos
    una condición entre ``tipo``/``tipos``, ``cualquiera_de`` (alternativas
    OR explícitas entre tipo o raza), o límites de coste impreso. Los límites
    se combinan con AND con el conjunto de alternativas.
    """
    if restriccion is not None:
        if filtro not in (None, ""):
            raise ValueError("declara filtro histórico o restricción, no ambos")
        valor = restriccion
    else:
        valor = filtro

    if isinstance(valor, RestriccionOroVirtual):
        return valor

    if valor is None or valor == "" or valor == "libre":
        return RestriccionOroVirtual()

    if isinstance(valor, str):
        if valor not in TIPOS_PARA_JUGAR:
            raise ValueError(f"etiqueta histórica de Oro desconocida: {valor!r}")
        return RestriccionOroVirtual(
            accion="jugar_carta", tipos=(valor,),
        )

    if not isinstance(valor, dict):
        raise TypeError(
            "la restricción de Oro debe ser una etiqueta histórica o un diccionario"
        )

    claves_admitidas = {
        "accion", "tipo", "tipos", "cualquiera_de",
        "coste_impreso_min", "coste_impreso_max", "una_identidad",
    }
    desconocidas = set(valor) - claves_admitidas
    if desconocidas:
        raise ValueError(
            "claves desconocidas en restricción de Oro: "
            f"{sorted(desconocidas, key=repr)}"
        )
    if valor.get("accion") not in ("jugar_carta", "jugar_o_activar"):
        raise ValueError(
            "la restricción de diccionario requiere accion='jugar_carta' o "
            "'jugar_o_activar'")
    if sum(clave in valor for clave in ("tipo", "tipos", "cualquiera_de")) > 1:
        raise ValueError("declara tipo, tipos o cualquiera_de, no más de uno")

    tipos: tuple[str, ...] = ()
    alternativas: tuple[tuple[str, str], ...] = ()
    if "tipo" in valor:
        tipo = valor["tipo"]
        if not isinstance(tipo, str) or tipo not in TIPOS_PARA_JUGAR:
            raise ValueError(f"tipo de carta inválido en restricción de Oro: {tipo!r}")
        tipos = (tipo,)
    elif "tipos" in valor:
        valores_tipos = valor["tipos"]
        if (not isinstance(valores_tipos, (list, tuple))
                or not valores_tipos):
            raise ValueError("tipos debe ser una lista no vacía de tipos admitidos")
        if any(not isinstance(tipo, str) or tipo not in TIPOS_PARA_JUGAR
               for tipo in valores_tipos):
            raise ValueError("tipos contiene un tipo de carta desconocido")
        if len(set(valores_tipos)) != len(valores_tipos):
            raise ValueError("tipos no puede contener duplicados")
        tipos = tuple(valores_tipos)
    elif "cualquiera_de" in valor:
        elementos = valor["cualquiera_de"]
        if not isinstance(elementos, (list, tuple)) or not elementos:
            raise ValueError("cualquiera_de debe ser una lista no vacía")
        alternativas_lista: list[tuple[str, str]] = []
        for indice, elemento in enumerate(elementos):
            if (not isinstance(elemento, dict) or len(elemento) != 1
                    or set(elemento) not in ({"tipo"}, {"raza"})):
                raise ValueError(
                    f"cualquiera_de[{indice}] debe declarar solo tipo o raza"
                )
            clase = next(iter(elemento))
            dato = elemento[clase]
            if type(dato) is not str:
                raise ValueError(
                    f"cualquiera_de[{indice}].{clase} debe ser texto"
                )
            if clase == "tipo":
                if dato not in TIPOS_PARA_JUGAR:
                    raise ValueError(
                        f"tipo desconocido en cualquiera_de[{indice}]: {dato!r}"
                    )
                alternativas_lista.append(("tipo", dato))
            else:
                try:
                    raza = RAZAS_PARA_JUGAR[dato]
                except KeyError as exc:
                    raise ValueError(
                        f"raza desconocida en cualquiera_de[{indice}]: {dato!r}"
                    ) from exc
                alternativas_lista.append(("raza", raza))
        if len(set(alternativas_lista)) != len(alternativas_lista):
            raise ValueError("cualquiera_de no puede repetir alternativas")
        if all(clase == "tipo" for clase, _ in alternativas_lista):
            tipos = tuple(valor for _clase, valor in alternativas_lista)
        else:
            alternativas = tuple(alternativas_lista)

    coste_min = (
        _validar_limite_coste(valor["coste_impreso_min"], "coste_impreso_min")
        if "coste_impreso_min" in valor else None
    )
    coste_max = (
        _validar_limite_coste(valor["coste_impreso_max"], "coste_impreso_max")
        if "coste_impreso_max" in valor else None
    )
    if coste_min is None and coste_max is None and not tipos and not alternativas:
        raise ValueError("la restricción de jugar requiere tipo o coste impreso")
    if coste_min is not None and coste_max is not None and coste_min > coste_max:
        raise ValueError("los límites de coste impreso son contradictorios")

    return RestriccionOroVirtual(
        accion=valor["accion"], tipos=tipos,
        coste_impreso_min=coste_min, coste_impreso_max=coste_max,
        alternativas=alternativas, una_identidad=valor.get("una_identidad", False),
    )


def validar_duracion_oro(duracion: Any) -> str:
    """Normaliza únicamente las dos duraciones conectadas por el motor."""
    if type(duracion) is not str:
        raise ValueError(
            f"la duración de Oro virtual debe ser una etiqueta canónica: {duracion!r}"
        )
    if duracion == DURACION_FIN_TURNO:
        return DURACION_FIN_TURNO
    if duracion == DURACION_COMIENZO_PROXIMO_TURNO:
        return DURACION_COMIENZO_PROXIMO_TURNO
    raise ValueError(f"duración de Oro virtual no soportada: {duracion!r}")


def validar_generacion_oro(
    jugador: Any, cantidad: Any, numero_jugadores: int, filtro: Any = "", *,
    restriccion: Any = None, duracion: Any = DURACION_FIN_TURNO,
) -> tuple[RestriccionOroVirtual, str]:
    """Valida la declaración completa antes de prohibiciones o mutaciones."""
    if (type(jugador) is not int
            or not 0 <= jugador < numero_jugadores):
        raise ValueError(f"jugador inválido para Generar Oro: {jugador!r}")
    if type(cantidad) is not int or cantidad < 0:
        raise ValueError(
            f"n debe ser un entero estricto no negativo: {cantidad!r}"
        )
    regla = normalizar_restriccion_oro(filtro, restriccion=restriccion)
    vence = validar_duracion_oro(duracion)
    return regla, vence


def planificar_consumo_oro_virtual(
    creditos: list[CreditoOroVirtual], cantidad: int, *,
    tipo_carta: str = "", coste_impreso: int | None = None,
    razas_carta: tuple[str, ...] | list[str] | None = None,
    seleccion: Any = None, accion: str = "jugar_carta",
    carta_jugada: tuple[int, int] | None = None,
) -> PlanConsumoOroVirtual:
    """Valida o prepara una asignación sin modificar lotes."""
    if type(cantidad) is not int or cantidad < 0:
        raise ValueError("el importe de pago debe ser entero estricto no negativo")
    razas = normalizar_razas_contexto(razas_carta)
    elegibles = [
        credito for credito in creditos
        if credito.cantidad > 0 and credito.admite_carta(carta_jugada, accion)
        and credito.restriccion.compatible(
            tipo_carta, coste_impreso, razas_carta=razas, accion=accion,
        )
    ]
    disponible = sum(credito.cantidad for credito in elegibles)
    requerido = min(cantidad, disponible)

    if seleccion is not None:
        try:
            asignaciones = normalizar_asignacion_oro_virtual(seleccion)
        except (TypeError, ValueError) as exc:
            return PlanConsumoOroVirtual((), disponible, str(exc))
        if sum(monto for _id, monto in asignaciones) != requerido:
            return PlanConsumoOroVirtual(
                (), disponible,
                f"la selección de Oro virtual debe asignar exactamente "
                f"{requerido} crédito(s), recibió "
                f"{sum(monto for _id, monto in asignaciones)}",
            )
        por_id = {credito.identificador: credito for credito in creditos}
        por_id_elegible = {credito.identificador: credito for credito in elegibles}
        for identificador, monto in asignaciones:
            credito = por_id.get(identificador)
            if credito is None:
                return PlanConsumoOroVirtual(
                    (), disponible,
                    f"el crédito virtual {identificador} no pertenece al pagador",
                )
            if identificador not in por_id_elegible:
                return PlanConsumoOroVirtual(
                    (), disponible,
                    f"el crédito virtual {identificador} no es compatible con el pago",
                )
            if monto > credito.cantidad:
                return PlanConsumoOroVirtual(
                    (), disponible,
                    f"el crédito virtual {identificador} solo tiene "
                    f"{credito.cantidad} Oro disponible",
                )
        return PlanConsumoOroVirtual(asignaciones, disponible)

    if requerido == 0:
        return PlanConsumoOroVirtual((), disponible)

    opciones = _primeras_asignaciones_oro_virtual(
        creditos, cantidad, tipo_carta=tipo_carta,
        coste_impreso=coste_impreso, razas_carta=razas, limite=2,
        accion=accion, carta_jugada=carta_jugada,
    )
    if len(opciones) > 1:
        return PlanConsumoOroVirtual(
            (), disponible,
            "el pago requiere elegir entre créditos virtuales mediante una "
            "asignación completa porque tienen restricciones o vencimientos "
            "distintos",
            requiere_eleccion=True,
        )
    return PlanConsumoOroVirtual(opciones[0], disponible)


def restriccion_historica(restriccion: RestriccionOroVirtual) -> str | None:
    """Vista para clientes históricos; ``None`` si el lote es compuesto."""
    if restriccion.libre:
        return ""
    if (restriccion.accion == "jugar_carta" and not restriccion.una_identidad
            and len(restriccion.tipos) == 1 and restriccion.coste_impreso_min is None
            and restriccion.coste_impreso_max is None):
        return restriccion.tipos[0]
    return None


def serializar_restriccion_oro(
    restriccion: RestriccionOroVirtual,
) -> dict[str, Any]:
    """Representación estable para eventos y auditoría."""
    if restriccion.libre:
        return {"accion": "libre"}
    datos: dict[str, Any] = {"accion": restriccion.accion}
    if restriccion.una_identidad:
        datos["una_identidad"] = True
    if restriccion.tipos:
        datos["tipos"] = list(restriccion.tipos)
    if restriccion.alternativas:
        datos["cualquiera_de"] = [
            ({"tipo": valor} if clase == "tipo" else {
                "raza": _NOMBRES_RAZA_POR_SLUG[valor]
            })
            for clase, valor in restriccion.alternativas
        ]
    if restriccion.coste_impreso_min is not None:
        datos["coste_impreso_min"] = restriccion.coste_impreso_min
    if restriccion.coste_impreso_max is not None:
        datos["coste_impreso_max"] = restriccion.coste_impreso_max
    return datos
