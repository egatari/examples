"""Distance to lightning from the delay between flash and thunder.

Light arrives almost at once; sound travels about 340 m/s in air (about 15 °C).
Writes data/distance.json with the worked examples used on the slides.
Run from the lesson folder:  uv run python scripts/distance.py
"""
import json
from pathlib import Path

SPEED = 340  # m/s, rounded speed of sound in air
HERE = Path(__file__).resolve().parent.parent

rows = [{"seconds": s, "metres": SPEED * s} for s in (3, 10)]
assert rows[0]["metres"] == 1020 and rows[1]["metres"] == 3400
(HERE / "data").mkdir(exist_ok=True)
(HERE / "data/distance.json").write_text(json.dumps({"speed": SPEED, "rows": rows}) + "\n")
print(rows)
