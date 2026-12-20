from src.simulation import causal_pairs, conflict_experiment, run_event_simulation


def test_simulation_has_three_processes_and_messages():
    events = run_event_simulation()
    assert {event.process_id for event in events} == {"P1", "P2", "P3"}
    assert sum(event.event_type.value == "SEND" for event in events) == 5
    assert sum(event.event_type.value == "RECEIVE" for event in events) == 5
    assert all(len(event.vector_clock) == 3 for event in events)


def test_causal_statistics_are_consistent():
    events = run_event_simulation()
    pairs = causal_pairs(events)
    assert len(pairs) == len(events) * (len(events) - 1) // 2
    assert sum(pair["relation"] == "concurrent" for pair in pairs) > 0
    assert sum(pair["relation"] != "concurrent" for pair in pairs) > 0


def test_conflict_strategies():
    result = conflict_experiment()
    assert result["concurrent"] is True
    assert result["lww"]["value"] == 0
    assert result["merge"]["value"] == 1
    assert result["conflicts_detected"] == 1
