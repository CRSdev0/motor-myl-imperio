"""Generador pseudoaleatorio con semilla.

Requisito para playtest/balance: la misma semilla + la misma secuencia de
acciones debe producir siempre la misma partida. Envolvemos ``random.Random``
en vez de usar el modulo global para que el estado sea reproducible y
serializable.
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from typing import TypeVar

T = TypeVar("T")


class Rng:
    """RNG determinista. No usar ``random`` global en ninguna parte del motor."""

    __slots__ = ("_draws", "_r", "seed")

    def __init__(self, seed: int | None = None) -> None:
        self.seed = seed
        self._r = random.Random(seed)
        self._draws = 0

    # -- primitivas ---------------------------------------------------
    def random(self) -> float:
        return self._r.random()

    def randint(self, a: int, b: int) -> int:
        """Entero en [a, b] inclusive."""
        return self._r.randint(a, b)

    def choice(self, seq: Sequence[T]) -> T:
        if not seq:
            raise IndexError("choice() sobre secuencia vacia")
        return seq[self._r.randrange(len(seq))]

    def coin(self) -> bool:
        return self._r.random() < 0.5

    def shuffle(self, items: list[T]) -> None:
        """Fisher-Yates in-place."""
        self._r.shuffle(items)

    def sample(self, seq: Sequence[T], k: int) -> list[T]:
        k = max(0, min(k, len(seq)))
        return self._r.sample(list(seq), k)

    # -- utilidades ---------------------------------------------------
    def dice(self, sides: int = 6) -> int:
        return self.randint(1, sides)

    @property
    def draws(self) -> int:
        """Cuantas operaciones aleatorias se han consumido. Util para debug."""
        return self._draws

    def fork(self, salt: int) -> Rng:
        """Rng hijo determinista, derivado de esta semilla. Para bots con sampling."""
        return Rng((self.seed or 0) * 1_000_003 + salt)

    def getstate(self) -> dict:
        return {"seed": self.seed, "state": self._r.getstate()}

    def setstate(self, s: dict) -> None:
        self.seed = s["seed"]
        self._r.setstate(s["state"])
