from __future__ import annotations

import json

from src.simulation import write_results
from src.visualizer import create_time_space_diagram


if __name__ == "__main__":
    output = write_results()
    diagram = create_time_space_diagram()
    print(json.dumps({"statistics": output["statistics"], "conflict": output["conflict"], "diagram": str(diagram)}, ensure_ascii=False, indent=2))
