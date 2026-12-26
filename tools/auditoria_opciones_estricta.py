"""Comparador de superficie LAB, solo host. No consulta, muta ni valida Game."""
from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping

from myl.engine.actions import Action, ActionType

ALCANCES = frozenset({
    "no_proyectada", "paso_d_impresiones_auditadas",
    "combate_sugerencias_no_exhaustivas", "laboratorio_disparo_opcional",
    "laboratorio_mostradas_adivina", "laboratorio_mostradas_liberona",
    "laboratorio_busqueda_propia", "laboratorio_doble_superficie_parcial",
    "laboratorio_estricto", "laboratorio_estricto_preparacion",
})
ESTADOS_CONSULTA = frozenset({"aceptada", "rechazada", "no_ejecutada"})
TIPOS = frozenset(a.value for a in ActionType)


def _agrupar(acciones: Iterable[Action]):
    """No serializar key(): contiene UIDs, modos propios y selecciones de pago."""
    grupos = defaultdict(Counter)
    for a in acciones:
        if not isinstance(a, Action) or not isinstance(a.tipo, ActionType):
            raise TypeError("se esperaban acciones autoritativas de Game en el host")
        grupos[a.tipo.value][a.key()] += 1
    return grupos


def _fija_familia(v):
    nombre = v.value if isinstance(v, ActionType) else v
    if type(nombre) is not str or nombre not in TIPOS:
        raise ValueError("familia de acción no reconocida")
    return nombre


def _consultas(datos):
    """Contadores de preflight ya ejecutado, nunca resultados/razones crudos."""
    salida = {}
    if datos is None:
        return salida
    if not isinstance(datos, Mapping):
        raise TypeError("se esperaba un mapa de contadores verificados")
    for familia, cuenta in datos.items():
        f = _fija_familia(familia)
        if (not isinstance(cuenta, Mapping) or set(cuenta) - ESTADOS_CONSULTA
                or any(type(n) is not int or n < 0 for n in cuenta.values())):
            raise ValueError("consulta sintáctica inválida")
        salida[f] = {k: cuenta.get(k, 0) for k in sorted(ESTADOS_CONSULTA)}
    return salida


def auditar_acciones(legales: Iterable[Action], representadas: Iterable[Action], *,
                     alcance: str, familias_compuestas: Iterable[ActionType | str] = (),
                     consultas_sintacticas=None) -> dict:
    """Compara instantáneas de UNA decisión, solo por conjuntos de acciones.

    'legales' es la enumeración concreta de Game, no toda la legalidad DAR.
    'representadas' debe contener las acciones vinculadas a IDs realmente
    enviados, después de filtros/recortes; no usar todos los IDs del host.
    Las propuestas exactas válidas no enumeradas se cuentan en el preflight
    separado. Las familias compuestas no se clasifican por la sola diferencia.
    """
    base = _agrupar(legales)
    ids = _agrupar(representadas)
    compuestas = {_fija_familia(x) for x in familias_compuestas}
    sint = _consultas(consultas_sintacticas)
    filas = {}
    for f in sorted(base.keys() | ids.keys() | compuestas | sint.keys()):
        ga, gv = base.get(f, Counter()), ids.get(f, Counter())
        ambas = ga.keys() & gv.keys()
        sin_id = ga.keys() - gv.keys()
        fuera = gv.keys() - ga.keys()
        fila = {
            "enumeradas_unicas": len(ga),
            "representadas_unicas": len(gv),
            "coincidentes": len(ambas),
            "enumeradas_sin_id": len(sin_id),
            "ids_fuera_de_enumeracion": len(fuera),
            "duplicadas_game": ga.total() - len(ga),
            "duplicadas_ids": gv.total() - len(gv),
            "comparacion": ("muestra_compuesta" if f in compuestas
                            else "oferta_enumerada"),
        }
        if f in sint:
            fila["consulta_sintactica"] = sint[f]
        filas[f] = fila
    campos = ("enumeradas_unicas", "representadas_unicas", "coincidentes",
              "enumeradas_sin_id", "ids_fuera_de_enumeracion",
              "duplicadas_game", "duplicadas_ids")
    totales = {k: sum(f[k] for f in filas.values()) for k in campos}
    return {
        "alcance": alcance if type(alcance) is str and alcance in ALCANCES else "otro",
        "familias": filas,
        "totales": totales,
        "coincide_oferta_enumerada": not (totales["enumeradas_sin_id"]
                                         or totales["ids_fuera_de_enumeracion"]),
        "todas_las_opciones_reglamentarias_verificadas": False,
    }
