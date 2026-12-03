"""Puntos de temporizacion del turno (DAR oficial abril 2026, Seccion 5).

La fase NO es una lista plana de 4 fases: es una lista ordenada de
TimingPoint. Cada carta declara en que puntos puede disparar su habilidad,
de modo que textos como "Al comienzo de la Asignacion de dano" o "una vez en
tu turno" se resuelven sin logica por carta.
"""

from __future__ import annotations

from enum import IntEnum


class TP(IntEnum):
    """Punto de temporizacion. El orden del enum ES el orden del turno."""

    # --- A. Agrupacion ---
    INICIO_DE_TURNO = 0
    AGRUPACION = 1

    # --- B. Vigilia ---
    INICIO_DE_VIGILIA = 2
    PONER_ORO = 3
    VIGILIA_LIBRE = 4

    # --- C. Batalla Mitologica (opcional) ---
    INICIO_BATALLA = 5
    INICIO_ATAQUE = 6
    DECLARAR_ATAQUE = 7
    REACT_ATAQUE = 8
    INICIO_BLOQUEO = 9
    DECLARAR_BLOQUEO = 10
    REACT_BLOQUEO = 11
    INICIO_GUERRA_TALISMANES = 12
    GUERRA_TALISMANES = 13
    INICIO_ASIGNACION_DANO = 14
    ASIGNACION_DANO = 15
    REACT_DANO = 16

    # --- D. Fase Final ---
    INICIO_FASE_FINAL = 17
    #: Paso b de la Fase Final (DAR 5.D.b): jugar cartas / usar habilidades
    #: «En la Fase Final». Punto de decision CONDICIONAL (solo si hay ofertas).
    FASE_FINAL_LIBRE = 18
    FIN_DE_TURNO = 19
    ROBAR_Y_LIMITE = 20
    DESCARTE_POR_LIMITE = 21


#: Fase mayor a la que pertenece cada punto.
FASE_DE_TP: dict[TP, str] = {
    TP.INICIO_DE_TURNO: "AGRUPACION",
    TP.AGRUPACION: "AGRUPACION",
    TP.INICIO_DE_VIGILIA: "VIGILIA",
    TP.PONER_ORO: "VIGILIA",
    TP.VIGILIA_LIBRE: "VIGILIA",
    TP.INICIO_BATALLA: "BATALLA",
    TP.INICIO_ATAQUE: "BATALLA",
    TP.DECLARAR_ATAQUE: "BATALLA",
    TP.REACT_ATAQUE: "BATALLA",
    TP.INICIO_BLOQUEO: "BATALLA",
    TP.DECLARAR_BLOQUEO: "BATALLA",
    TP.REACT_BLOQUEO: "BATALLA",
    TP.INICIO_GUERRA_TALISMANES: "BATALLA",
    TP.GUERRA_TALISMANES: "BATALLA",
    TP.INICIO_ASIGNACION_DANO: "BATALLA",
    TP.ASIGNACION_DANO: "BATALLA",
    TP.REACT_DANO: "BATALLA",
    TP.INICIO_FASE_FINAL: "FASE_FINAL",
    TP.FIN_DE_TURNO: "FASE_FINAL",
    TP.ROBAR_Y_LIMITE: "FASE_FINAL",
    TP.DESCARTE_POR_LIMITE: "FASE_FINAL",
    TP.FASE_FINAL_LIBRE: "FASE_FINAL",
}

#: Puntos donde el jugador activo decide entre actuar o pasar. La IA elige
#: exclusivamente entre las acciones de estos puntos.
PUNTOS_DE_DECISION_ACTIVO: frozenset[TP] = frozenset(
    {
        TP.PONER_ORO,
        TP.VIGILIA_LIBRE,
        TP.DECLARAR_ATAQUE,
        TP.GUERRA_TALISMANES,
    }
)

#: Puntos donde el jugador inactivo puede actuar (responder).
PUNTOS_DE_DECISION_INACTIVO: frozenset[TP] = frozenset(
    {
        TP.DECLARAR_BLOQUEO,
        TP.GUERRA_TALISMANES,
    }
)

#: Orden de la secuencia automatica al inicio de cada turno.
#: El primer turno de la partida salta la Fase de Agrupacion (DAR Seccion 4.3).
ORDEN_INICIO_DE_TURNO: tuple[TP, ...] = (
    TP.INICIO_DE_TURNO,
    TP.AGRUPACION,
    TP.INICIO_DE_VIGILIA,
)


def es_batalla(tp: TP) -> bool:
    return FASE_DE_TP[tp] == "BATALLA"
