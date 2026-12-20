from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

from .simulation import RESULTS, run_event_simulation


def create_time_space_diagram(output: Path | None = None) -> Path:
    output = output or RESULTS / "time_space_diagram.png"
    output.parent.mkdir(exist_ok=True)
    events = run_event_simulation()
    rows = {"P1": 2, "P2": 1, "P3": 0}
    positions = {(event.process_id, index): (index, rows[event.process_id])
                 for index, event in enumerate(events)}
    fig, ax = plt.subplots(figsize=(14, 7))
    for process, y in rows.items():
        ax.axhline(y, color="#b0b8c4", linewidth=1)
        ax.text(-0.8, y, process, ha="right", va="center", fontsize=11, weight="bold")
    for index, event in enumerate(events):
        x, y = positions[(event.process_id, index)]
        color = {"INTERNAL": "#2e86de", "SEND": "#16a085", "RECEIVE": "#8e44ad"}[event.event_type.value]
        ax.scatter(x, y, s=150, color=color, edgecolor="white", linewidth=1.5, zorder=3)
        label = f"e{event.event_id}\nL={event.lamport_timestamp}\n{list(event.vector_clock)}"
        ax.text(x, y + 0.18, label, ha="center", va="bottom", fontsize=7)
    send_by_message = {event.message: event for event in events if event.event_type.value == "SEND"}
    for index, event in enumerate(events):
        if event.event_type.value == "RECEIVE" and event.message in send_by_message:
            source = send_by_message[event.message]
            source_index = events.index(source)
            x1, y1 = positions[(source.process_id, source_index)]
            x2, y2 = positions[(event.process_id, index)]
            ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="->", mutation_scale=12,
                                         connectionstyle="arc3,rad=0.12", color="#34495e", linewidth=1.2))
    ax.set_title("Time-space diagram: three-process logical clock simulation")
    ax.set_xlabel("Event order in the simulation")
    ax.set_yticks([])
    ax.set_xlim(-1, len(events))
    ax.set_ylim(-0.7, 2.9)
    ax.grid(axis="x", alpha=0.15)
    fig.tight_layout()
    fig.savefig(output, dpi=180)
    plt.close(fig)
    return output


if __name__ == "__main__":
    print(create_time_space_diagram())
