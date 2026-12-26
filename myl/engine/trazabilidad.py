"""Resúmenes internos de criterios provisionales y estadísticas de simulación.

La cobertura se marca parcial de forma deliberada: ningún reporte interpreta
la ausencia de eventos como prueba de que no se aplicó una interpretación.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from typing import Any, Iterable


VERSION_COBERTURA_CRITERIOS = "TRAZABILIDAD-2"
ESTADO_COBERTURA_CRITERIOS = "parcial"


def huella_mazo(deck_ids: Iterable[int]) -> str:
    """Huella estable del multiconjunto de cartas del mazo principal."""
    composicion = sorted(Counter(deck_ids).items())
    payload = json.dumps(composicion, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(payload.encode("ascii")).hexdigest()


def resumen_partida_desde_game(game) -> dict[str, Any]:
    """Captura resultado y referencias de eventos sin retener el estado mutable."""
    log = game.state.log
    aplicaciones = []
    for evento in log.events:
        if evento.tipo != "criterio_provisional_aplicado":
            continue
        interno = dict(evento.auditoria_interna)
        ref_evento = interno.get(
            "referencia_evento", f"{game.partida_id}:evento:{evento.tick}"
        )
        aplicaciones.append({
            "criterio": str(evento.datos.get("criterio", "")),
            "version_documental": str(
                evento.datos.get("version_documental", "")
            ),
            "escenario": str(evento.datos.get("escenario", "")),
            "referencia_evento": ref_evento,
            "referencia_resolucion": interno.get(
                "referencia_resolucion", ref_evento
            ),
            "referencia_resolucion_padre": interno.get(
                "referencia_resolucion_padre"
            ),
            "referencia_accion": interno.get("referencia_accion"),
            "referencia_accion_iniciadora": interno.get(
                "referencia_accion_iniciadora"
            ),
            "referencia_accion_actual": interno.get(
                "referencia_accion_actual", interno.get("referencia_accion")
            ),
            "turno": interno.get("turno", evento.datos.get("turno")),
            "tp": interno.get("tp", evento.datos.get("tp")),
            "tick_evento": evento.tick,
            "jugador_aplicacion": interno.get("jugador_aplicacion"),
            "solo_auditoria": evento.datos.get("solo_auditoria") is True,
        })

    conteos: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for aplicacion in aplicaciones:
        conteos[(aplicacion["criterio"], aplicacion["version_documental"])].append(
            aplicacion
        )
    criterios = []
    for (criterio, version), ocurrencias in sorted(conteos.items()):
        criterios.append({
            "criterio": criterio,
            "version_documental": version,
            "ocurrencias": len(ocurrencias),
            "referencias_evento": [
                aplicacion["referencia_evento"] for aplicacion in ocurrencias
            ],
            "referencias_resolucion": sorted({
                aplicacion["referencia_resolucion"]
                for aplicacion in ocurrencias
            }),
            "jugadores_aplicacion": sorted({
                aplicacion["jugador_aplicacion"]
                for aplicacion in ocurrencias
                if type(aplicacion["jugador_aplicacion"]) is int
            }),
        })

    ganador = game.state.ganador
    perdedor = None if ganador is None else game.rival(ganador)
    mazos = []
    for jugador in game.state.jugadores:
        mazos.append({
            "jugador": jugador.indice,
            "huella": huella_mazo(jugador.deck_ids),
            "cartas_principales": len(jugador.deck_ids),
        })
    return {
        "esquema": "resumen-trazabilidad-criterios-v2",
        "partida_id": game.partida_id,
        "resultado": {
            "finalizada": game.terminada,
            **({"duelo_nulo": True} if game.state.duelo_nulo else {}),
            "ganador": ganador,
            "perdedor": perdedor,
        },
        "turno_final": game.state.turno,
        "mazos": mazos,
        "cobertura": {
            "version": VERSION_COBERTURA_CRITERIOS,
            "estado": ESTADO_COBERTURA_CRITERIOS,
            "ausencia_garantizada": False,
            "sin_eventos_texto": (
                None if aplicaciones
                else "sin aplicaciones interpretativas registradas"
            ),
        },
        "cantidad_aplicaciones": len(aplicaciones),
        "criterios": criterios,
        "aplicaciones": aplicaciones,
    }


def agregar_simulaciones(
    reportes: Iterable[dict[str, Any]],
) -> dict[str, Any]:
    """Agrega presencia por partida y aplicaciones por jugador, sin inferir causa.

    Presencia cuenta toda partida en que apareció la versión del criterio para
    cada huella participante. Aplicación cuenta solo eventos cuyo jugador
    aplicador usó ese mazo. El total global cuenta cada evento una vez. Las
    victorias/derrotas asociadas a un mazo son resultados por participación;
    partidas_con_* son partidas únicas, también en espejos.
    """
    por_partida: dict[str, dict[str, Any]] = {}
    for reporte in reportes:
        partida_id = reporte.get("partida_id")
        if type(partida_id) is not str or not partida_id:
            raise ValueError("cada reporte requiere partida_id estable")
        if partida_id in por_partida:
            raise ValueError(f"partida duplicada en agregado: {partida_id}")
        por_partida[partida_id] = reporte

    hay_aplicaciones_registradas = any(
        bool(reporte.get("aplicaciones"))
        for reporte in por_partida.values()
    )

    resumen_mazos: dict[str, dict[str, Any]] = {}
    resumen_presencia: dict[tuple[str, str, str], dict[str, Any]] = {}
    resumen_aplicacion: dict[tuple[str, str, str], dict[str, Any]] = {}
    resumen_global: dict[tuple[str, str], dict[str, Any]] = {}
    ocurrencias_sin_mazo: dict[tuple[str, str], int] = Counter()

    for partida_id, reporte in por_partida.items():
        resultado = reporte.get("resultado") or {}
        jugadores_por_huella: dict[str, set[int]] = defaultdict(set)
        for mazo in reporte.get("mazos", ()):
            huella = mazo.get("huella")
            jugador = mazo.get("jugador")
            if type(huella) is not str or type(jugador) is not int:
                continue
            jugadores_por_huella[huella].add(jugador)

        for huella, jugadores in jugadores_por_huella.items():
            fila = resumen_mazos.setdefault(huella, {
                "huella_mazo": huella,
                "partidas_jugadas": 0,
                "apariciones": 0,
                "victorias": 0,
                "derrotas": 0,
                "partidas_no_finalizadas": 0,
            })
            fila["partidas_jugadas"] += 1
            fila["apariciones"] += len(jugadores)
            if resultado.get("finalizada"):
                fila["victorias"] += sum(
                    jugador == resultado.get("ganador")
                    for jugador in jugadores
                )
                fila["derrotas"] += sum(
                    jugador == resultado.get("perdedor")
                    for jugador in jugadores
                )
            else:
                fila["partidas_no_finalizadas"] += 1

        apps_por_clave: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for aplicacion in reporte.get("aplicaciones", ()):
            apps_por_clave[(
                str(aplicacion.get("criterio", "")),
                str(aplicacion.get("version_documental", "")),
            )].append(aplicacion)

        for (criterio, version), aplicaciones in apps_por_clave.items():
            ref_eventos = [
                {
                    "referencia_evento": app.get("referencia_evento"),
                    "referencia_resolucion": app.get("referencia_resolucion"),
                    "referencia_resolucion_padre": app.get(
                        "referencia_resolucion_padre"
                    ),
                    "jugador_aplicacion": app.get("jugador_aplicacion"),
                }
                for app in aplicaciones
            ]

            global_key = (criterio, version)
            fila_global = resumen_global.setdefault(global_key, {
                "criterio": criterio,
                "version_documental": version,
                "partidas_con_presencia": 0,
                "ocurrencias_globales": 0,
                "referencias": [],
            })
            fila_global["partidas_con_presencia"] += 1
            fila_global["ocurrencias_globales"] += len(aplicaciones)
            fila_global["referencias"].append({
                "partida_id": partida_id,
                "eventos": ref_eventos,
            })

            # La presencia se asocia a todos los mazos participantes, no solo
            # al mazo del jugador que ejecutó la rama interpretativa.
            for huella, jugadores in jugadores_por_huella.items():
                key = (huella, criterio, version)
                fila = resumen_presencia.setdefault(key, {
                    "huella_mazo": huella,
                    "criterio": criterio,
                    "version_documental": version,
                    "partidas_con_presencia": 0,
                    "participaciones_con_presencia": 0,
                    "victorias_con_presencia": 0,
                    "derrotas_con_presencia": 0,
                    "partidas_no_finalizadas_con_presencia": 0,
                    "ocurrencias_en_partidas": 0,
                    "referencias": [],
                })
                fila["partidas_con_presencia"] += 1
                fila["participaciones_con_presencia"] += len(jugadores)
                fila["ocurrencias_en_partidas"] += len(aplicaciones)
                if resultado.get("finalizada"):
                    fila["victorias_con_presencia"] += sum(
                        jugador == resultado.get("ganador")
                        for jugador in jugadores
                    )
                    fila["derrotas_con_presencia"] += sum(
                        jugador == resultado.get("perdedor")
                        for jugador in jugadores
                    )
                else:
                    fila["partidas_no_finalizadas_con_presencia"] += 1
                fila["referencias"].append({
                    "partida_id": partida_id,
                    "jugadores": sorted(jugadores),
                    "resultado": dict(resultado),
                    "eventos": ref_eventos,
                })

            # Esta segunda vista atribuye aplicaciones exclusivamente al mazo
            # de cada jugador_aplicacion; nunca copia una aplicación del rival.
            eventos_sin_mazo = []
            aplicaciones_por_huella: dict[str, list[dict[str, Any]]] = defaultdict(list)
            for app in aplicaciones:
                jugador_app = app.get("jugador_aplicacion")
                huella_app = next((h for h, js in jugadores_por_huella.items()
                                   if jugador_app in js), None)
                if huella_app is None:
                    eventos_sin_mazo.append(app)
                else:
                    aplicaciones_por_huella[huella_app].append(app)
            ocurrencias_sin_mazo[global_key] += len(eventos_sin_mazo)

            for huella, eventos_app in aplicaciones_por_huella.items():
                key = (huella, criterio, version)
                fila = resumen_aplicacion.setdefault(key, {
                    "huella_mazo": huella,
                    "criterio": criterio,
                    "version_documental": version,
                    "partidas_con_aplicaciones": 0,
                    "participaciones_aplicadoras": 0,
                    "victorias_del_aplicador": 0,
                    "derrotas_del_aplicador": 0,
                    "partidas_no_finalizadas_con_aplicacion": 0,
                    "ocurrencias_aplicadas": 0,
                    "referencias": [],
                })
                fila["partidas_con_aplicaciones"] += 1
                jugadores_app = {
                    app.get("jugador_aplicacion") for app in eventos_app
                    if type(app.get("jugador_aplicacion")) is int
                }
                fila["participaciones_aplicadoras"] += len(jugadores_app)
                fila["ocurrencias_aplicadas"] += len(eventos_app)
                if resultado.get("finalizada"):
                    fila["victorias_del_aplicador"] += sum(
                        jugador == resultado.get("ganador")
                        for jugador in jugadores_app
                    )
                    fila["derrotas_del_aplicador"] += sum(
                        jugador == resultado.get("perdedor")
                        for jugador in jugadores_app
                    )
                else:
                    fila["partidas_no_finalizadas_con_aplicacion"] += 1
                fila["referencias"].append({
                    "partida_id": partida_id,
                    "jugadores_aplicadores": sorted(jugadores_app),
                    "resultado": dict(resultado),
                    "eventos": [
                        {
                            "referencia_evento": app.get("referencia_evento"),
                            "referencia_resolucion": app.get(
                                "referencia_resolucion"
                            ),
                            "jugador_aplicacion": app.get(
                                "jugador_aplicacion"
                            ),
                        }
                        for app in eventos_app
                    ],
                })

    return {
        "esquema": "agregado-simulaciones-criterios-v2",
        "cobertura": {
            "version": VERSION_COBERTURA_CRITERIOS,
            "estado": ESTADO_COBERTURA_CRITERIOS,
            "ausencia_garantizada": False,
            "sin_eventos_texto": (
                None if hay_aplicaciones_registradas
                else "sin aplicaciones interpretativas registradas"
            ),
        },
        "partidas_unicas": len(por_partida),
        "mazos": sorted(resumen_mazos.values(), key=lambda f: f["huella_mazo"]),
        "criterios_globales": sorted(
            resumen_global.values(),
            key=lambda f: (f["criterio"], f["version_documental"]),
        ),
        "presencia_por_mazo_y_criterio": sorted(
            resumen_presencia.values(),
            key=lambda f: (f["huella_mazo"], f["criterio"], f["version_documental"]),
        ),
        "aplicacion_por_mazo_y_criterio": sorted(
            resumen_aplicacion.values(),
            key=lambda f: (f["huella_mazo"], f["criterio"], f["version_documental"]),
        ),
        "ocurrencias_sin_mazo_asociable": [
            {"criterio": c, "version_documental": v,
             "ocurrencias": n}
            for (c, v), n in sorted(ocurrencias_sin_mazo.items())
        ],
        "nota": "Correlación descriptiva; no demuestra causalidad ni exploit.",
    }


class AcumuladorSimulacionesCriterios:
    """Acumula resúmenes compactos, no los EventLog completos de cada partida."""

    def __init__(self) -> None:
        self._reportes: dict[str, dict[str, Any]] = {}

    def agregar_game(self, game) -> dict[str, Any]:
        reporte = resumen_partida_desde_game(game)
        self.agregar_reporte(reporte)
        return reporte

    def agregar_reporte(self, reporte: dict[str, Any]) -> None:
        partida_id = reporte.get("partida_id")
        if type(partida_id) is not str or not partida_id:
            raise ValueError("cada reporte requiere partida_id estable")
        if partida_id in self._reportes:
            raise ValueError(f"partida duplicada en agregado: {partida_id}")
        self._reportes[partida_id] = json.loads(json.dumps(reporte))

    def resultado(self) -> dict[str, Any]:
        return agregar_simulaciones(self._reportes.values())

