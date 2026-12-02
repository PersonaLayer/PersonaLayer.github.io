"""Write data/personas.csv from data/personas.json.

The CSV is the persona list offered for download on the site. It has five
columns: id, name, category, description and needs (the recommended actions),
in UTF-8 with a byte-order mark, so that Excel on Windows shows non-ASCII
characters such as curly quotes correctly when the file is opened by
double-clicking. Only these fields are copied; the construction sources stay in the
JSON file, and no internal IDs, origin notes or personal names are written.
Re-run this script after editing data/personas.json:

    python scripts/build_personas_csv.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
SOURCE = SITE / "data" / "personas.json"
TARGET = SITE / "data" / "personas.csv"
COLUMNS = ["id", "name", "category", "description", "needs"]


def main() -> None:
    personas = json.loads(SOURCE.read_text(encoding="utf-8"))
    assert len(personas) == 45, len(personas)
    ids = [p["id"] for p in personas]
    assert len(set(ids)) == len(ids), "duplicate persona IDs"
    for persona in personas:
        missing = [c for c in COLUMNS if not str(persona.get(c, "")).strip()]
        assert not missing, (persona.get("id"), missing)

    with TARGET.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(COLUMNS)
        for persona in personas:
            writer.writerow([persona[c] for c in COLUMNS])
    print(f"Wrote {len(personas)} personas to {TARGET.relative_to(SITE).as_posix()}")


if __name__ == "__main__":
    main()
