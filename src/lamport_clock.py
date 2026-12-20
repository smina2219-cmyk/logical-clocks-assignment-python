from __future__ import annotations


class LamportClock:
    def __init__(self, value: int = 0) -> None:
        self.value = value

    def increment(self) -> int:
        self.value += 1
        return self.value

    def update(self, received_timestamp: int) -> int:
        self.value = max(self.value, received_timestamp) + 1
        return self.value

    def __repr__(self) -> str:
        return f"LamportClock({self.value})"
