from src.lamport_clock import LamportClock
from src.vector_clock import VectorClock


def test_lamport_increment_and_update():
    clock = LamportClock()
    assert clock.increment() == 1
    assert clock.update(5) == 6
    assert clock.value == 6


def test_vector_increment_update_and_copy():
    clock = VectorClock(3)
    clock.increment(1)
    assert clock.values == [0, 1, 0]
    copy = clock.copy()
    copy.update([2, 0, 4])
    assert clock.values == [0, 1, 0]
    assert copy.values == [2, 1, 4]


def test_happens_before_and_concurrency():
    assert VectorClock.happens_before([1, 0, 0], [1, 2, 0])
    assert not VectorClock.happens_before([1, 2, 0], [1, 0, 0])
    assert VectorClock.concurrent([1, 0, 0], [0, 1, 0])
