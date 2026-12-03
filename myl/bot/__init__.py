"""Bot trivial: elige la PRIMERA accion legal que le ofrecen.

Sirve comoREFERENCE de la interfaz Bot y como red de seguridad: si el motor
no ofrece ninguna accion, hay un bug. Tambien es el punto de partida para
medir cuanto mejora el MCTS.
"""

from __future__ import annotations

from ..engine.actions import Action
from ..engine.state import GameState


def bot_primera(st: GameState, acciones: list[Action]) -> Action:
    return acciones[0]


def bot_aleatorio(st: GameState, acciones: list[Action]) -> Action:
    import random

    return random.choice(acciones)


def bot_random(st: GameState, acciones: list[Action]) -> Action:
    """Alias de bot_aleatorio."""
    return bot_aleatorio(st, acciones)
