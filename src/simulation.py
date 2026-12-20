from __future__ import annotations

import csv
import json
from itertools import combinations
from pathlib import Path

from .event import Event
from .process import Message, SimulatedProcess
from .versioned_kv import VersionedKV
from .vector_clock import VectorClock


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def _renumber(events: list[Event]) -> list[Event]:
    return [Event(event_id=i, process_id=e.process_id, event_type=e.event_type,
                  lamport_timestamp=e.lamport_timestamp, vector_clock=e.vector_clock,
                  peer=e.peer, message=e.message, key=e.key, value=e.value)
            for i, e in enumerate(events, 1)]


def run_event_simulation() -> list[Event]:
    processes = {name: SimulatedProcess(name, i, 3) for i, name in enumerate(("P1", "P2", "P3"))}
    events: list[Event] = []

    def collect(process: SimulatedProcess, event: Event | None = None) -> None:
        events.append(process.events[-1] if event is None else event)

    p1, p2, p3 = processes["P1"], processes["P2"], processes["P3"]
    collect(p1, p1.internal("prepare update"))
    m1 = p1.send("P2", "m1: request")
    collect(p1)
    collect(p2, p2.receive(m1))
    m2 = p2.send("P3", "m2: forward")
    collect(p2)
    collect(p3, p3.receive(m2))
    collect(p3, p3.internal("local computation"))
    m3 = p3.send("P1", "m3: result")
    collect(p3)
    collect(p1, p1.receive(m3))
    m4 = p1.send("P3", "m4: confirmation")
    collect(p1)
    collect(p3, p3.receive(m4))
    m5 = p2.send("P1", "m5: independent update")
    collect(p2)
    collect(p1, p1.receive(m5))
    return _renumber(events)


def causal_pairs(events: list[Event]) -> list[dict[str, object]]:
    pairs = []
    for first, second in combinations(events, 2):
        if VectorClock.happens_before(first.vector_clock, second.vector_clock):
            relation = "e1 -> e2"
        elif VectorClock.happens_before(second.vector_clock, first.vector_clock):
            relation = "e2 -> e1"
        else:
            relation = "concurrent"
        pairs.append({"event_1": first.event_id, "event_2": second.event_id, "relation": relation})
    return pairs


def conflict_experiment() -> dict[str, object]:
    def run(strategy: str) -> tuple[VersionedKV, list[int], list[int]]:
        store = VersionedKV(3, merge_strategy=strategy)
        initial = store.seed("x", 0)
        p1_clock = [1, 0, 0]
        p2_clock = [0, 1, 0]
        store.put("x", 1, p1_clock, physical_time_ns=100)
        store.put("x", 0, p2_clock, physical_time_ns=200)
        return store, p1_clock, p2_clock

    lww_store, p1_clock, p2_clock = run("lww")
    merge_store, _, _ = run("merge")
    lww_version = lww_store.get("x")
    merge_version = merge_store.get("x")
    return {
        "initial": {"key": "x", "value": 0, "vector_clock": [0, 0, 0]},
        "update_p1": {"operation": "x = x + 1", "value": 1, "vector_clock": p1_clock},
        "update_p2": {"operation": "x = x * 2", "value": 0, "vector_clock": p2_clock},
        "concurrent": VectorClock.concurrent(p1_clock, p2_clock),
        "lww": {"value": lww_version.value, "vector_clock": list(lww_version.vector_clock)},
        "merge": {"value": merge_version.value, "vector_clock": list(merge_version.vector_clock)},
        "conflicts_detected": len(merge_store.conflicts),
    }


def write_results() -> dict[str, object]:
    RESULTS.mkdir(exist_ok=True)
    events = run_event_simulation()
    with (RESULTS / "events.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["event_id", "process_id", "event_type", "peer", "message", "key", "value", "lamport_timestamp", "vector_clock"])
        writer.writeheader()
        for event in events:
            row = event.to_dict()
            row["vector_clock"] = str(row["vector_clock"])
            writer.writerow(row)
    pairs = causal_pairs(events)
    with (RESULTS / "causal_pairs.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["event_1", "event_2", "relation"])
        writer.writeheader(); writer.writerows(pairs)
    statistics = {
        "events": len(events),
        "event_pairs": len(pairs),
        "causal_pairs": sum(p["relation"] != "concurrent" for p in pairs),
        "concurrent_pairs": sum(p["relation"] == "concurrent" for p in pairs),
    }
    conflict = conflict_experiment()
    (RESULTS / "statistics.json").write_text(json.dumps(statistics, ensure_ascii=False, indent=2), encoding="utf-8")
    (RESULTS / "conflict_results.json").write_text(json.dumps(conflict, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"events": events, "pairs": pairs, "statistics": statistics, "conflict": conflict}


if __name__ == "__main__":
    output = write_results()
    print(json.dumps({"statistics": output["statistics"], "conflict": output["conflict"]}, ensure_ascii=False, indent=2))
