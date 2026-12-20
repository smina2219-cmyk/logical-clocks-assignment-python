from __future__ import annotations

from dataclasses import dataclass
from time import monotonic_ns
from typing import Any

from .vector_clock import VectorClock


@dataclass(frozen=True)
class Version:
    key: str
    value: Any
    vector_clock: tuple[int, ...]
    physical_time_ns: int


@dataclass(frozen=True)
class Conflict:
    key: str
    current: Version
    incoming: Version
    lww_value: Any
    merge_value: Any


class VersionedKV:
    def __init__(self, process_count: int, merge_strategy: str = "sum") -> None:
        self.process_count = process_count
        self.merge_strategy = merge_strategy
        self._data: dict[str, Version] = {}
        self.conflicts: list[Conflict] = []

    def seed(self, key: str, value: Any) -> Version:
        version = Version(key, value, (0,) * self.process_count, monotonic_ns())
        self._data[key] = version
        return version

    def get(self, key: str) -> Version | None:
        return self._data.get(key)

    def put(self, key: str, value: Any, vector_clock: list[int] | tuple[int, ...],
            physical_time_ns: int | None = None) -> Version:
        incoming = Version(key, value, tuple(vector_clock), physical_time_ns or monotonic_ns())
        current = self._data.get(key)
        if current is None or VectorClock.happens_before(current.vector_clock, incoming.vector_clock):
            self._data[key] = incoming
            return incoming
        if VectorClock.happens_before(incoming.vector_clock, current.vector_clock):
            return current
        if incoming.vector_clock == current.vector_clock:
            self._data[key] = incoming
            return incoming

        lww = incoming if incoming.physical_time_ns >= current.physical_time_ns else current
        merged_value = self._merge(current.value, incoming.value)
        merged = Version(key, merged_value,
                         tuple(max(a, b) for a, b in zip(current.vector_clock, incoming.vector_clock)),
                         max(current.physical_time_ns, incoming.physical_time_ns))
        self.conflicts.append(Conflict(key, current, incoming, lww.value, merged.value))
        self._data[key] = lww if self.merge_strategy == "lww" else merged
        return self._data[key]

    def _merge(self, first: Any, second: Any) -> Any:
        if isinstance(first, (int, float)) and isinstance(second, (int, float)):
            return first + second
        return f"{first}|{second}"
