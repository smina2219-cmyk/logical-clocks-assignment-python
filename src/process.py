from __future__ import annotations

from dataclasses import dataclass

from .event import Event, EventType
from .lamport_clock import LamportClock
from .vector_clock import VectorClock


@dataclass(frozen=True)
class Message:
    sender: str
    receiver: str
    text: str
    lamport_timestamp: int
    vector_clock: tuple[int, ...]


class SimulatedProcess:
    def __init__(self, process_id: str, index: int, process_count: int) -> None:
        self.process_id = process_id
        self.index = index
        self.lamport = LamportClock()
        self.vector = VectorClock(process_count)
        self.events: list[Event] = []

    def _record(self, event_type: EventType, *, peer: str | None = None,
                message: str | None = None) -> Event:
        event = Event(
            event_id=0,
            process_id=self.process_id,
            event_type=event_type,
            lamport_timestamp=self.lamport.value,
            vector_clock=self.vector.snapshot(),
            peer=peer,
            message=message,
        )
        self.events.append(event)
        return event

    def internal(self, message: str) -> Event:
        self.lamport.increment()
        self.vector.increment(self.index)
        return self._record(EventType.INTERNAL, message=message)

    def send(self, receiver: str, message: str) -> Message:
        self.lamport.increment()
        self.vector.increment(self.index)
        self._record(EventType.SEND, peer=receiver, message=message)
        return Message(self.process_id, receiver, message, self.lamport.value, self.vector.snapshot())

    def receive(self, message: Message) -> Event:
        self.lamport.update(message.lamport_timestamp)
        self.vector.update(message.vector_clock)
        self.vector.increment(self.index)
        return self._record(EventType.RECEIVE, peer=message.sender, message=message.text)
