from __future__ import annotations

from dataclasses import dataclass, asdict
from enum import Enum
from typing import Any


class EventType(str, Enum):
    INTERNAL = "INTERNAL"
    SEND = "SEND"
    RECEIVE = "RECEIVE"


@dataclass(frozen=True)
class Event:
    event_id: int
    process_id: str
    event_type: EventType
    lamport_timestamp: int
    vector_clock: tuple[int, ...]
    peer: str | None = None
    message: str | None = None
    key: str | None = None
    value: Any = None

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["event_type"] = self.event_type.value
        data["vector_clock"] = list(self.vector_clock)
        return data
