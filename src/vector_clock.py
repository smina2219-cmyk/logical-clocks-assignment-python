from __future__ import annotations

from collections.abc import Iterable


class VectorClock:
    def __init__(self, size: int, values: Iterable[int] | None = None) -> None:
        values = list(values) if values is not None else [0] * size
        if len(values) != size or any(value < 0 for value in values):
            raise ValueError("Vector clock must contain one non-negative value per process")
        self.values = values

    def increment(self, process_id: int) -> list[int]:
        if not 0 <= process_id < len(self.values):
            raise IndexError(process_id)
        self.values[process_id] += 1
        return self.values.copy()

    def update(self, received_vector: Iterable[int]) -> list[int]:
        received = list(received_vector)
        if len(received) != len(self.values):
            raise ValueError("Vector sizes must match")
        self.values = [max(local, remote) for local, remote in zip(self.values, received)]
        return self.values.copy()

    def copy(self) -> "VectorClock":
        return VectorClock(len(self.values), self.values)

    def snapshot(self) -> tuple[int, ...]:
        return tuple(self.values)

    @staticmethod
    def happens_before(first: Iterable[int], second: Iterable[int]) -> bool:
        a, b = list(first), list(second)
        if len(a) != len(b):
            raise ValueError("Vector sizes must match")
        return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))

    @staticmethod
    def concurrent(first: Iterable[int], second: Iterable[int]) -> bool:
        return not VectorClock.happens_before(first, second) and not VectorClock.happens_before(second, first)

    def __repr__(self) -> str:
        return f"VectorClock({self.values!r})"
