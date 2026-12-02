"""Render the static persona markup in personas.html from data/personas.json.

The persona list is plain HTML so that it works without JavaScript; main.js only
filters it. Re-run this script after editing data/personas.json or
data/categories.json:

    python scripts/render_personas.py

It replaces the content between the FILTERS, PERSONAS and CATEGORY-ROWS markers.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
PAGE = SITE / "personas.html"

SOURCE_LABELS = {"LLM": "LLM-generated", "WCAG": "WCAG 2.2", "Expert": "expert feedback"}


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def code_of(persona_id: str) -> str:
    return re.match(r"[A-Z]+", persona_id).group(0)


def render_filters(categories: list[dict], total: int) -> str:
    lines = [
        '            <li><button type="button" class="filter-btn" data-category="all" '
        'data-name="all categories" aria-pressed="true">All '
        f'<span class="count">{total}<span class="visually-hidden"> personas</span></span></button></li>'
    ]
    for cat in categories:
        noun = "persona" if cat["count"] == 1 else "personas"
        lines.append(
            f'            <li><button type="button" class="filter-btn" data-category="{esc(cat["code"])}" '
            f'data-name="{esc(cat["name"])}" aria-pressed="false">{esc(cat["short"])} '
            f'<span class="count">{cat["count"]}<span class="visually-hidden"> {noun}</span></span></button></li>'
        )
    return "\n".join(lines)


def render_personas(categories: list[dict], personas: list[dict]) -> str:
    out: list[str] = []
    for cat in categories:
        code = cat["code"]
        members = [p for p in personas if code_of(p["id"]) == code]
        assert len(members) == cat["count"], (code, len(members), cat["count"])
        slug = code.lower()
        noun = "persona" if len(members) == 1 else "personas"
        # No aria-labelledby: a named section becomes a region landmark, and nine
        # of them would crowd the landmark list. The h3 keeps the structure.
        out.append(f'        <section class="persona-group" id="cat-{slug}">')
        out.append(
            f'          <h3 id="cat-{slug}-title" data-name="{esc(cat["name"])}">{esc(cat["name"])} '
            f'<span class="group-meta">{esc(code)}, {len(members)} {noun}</span></h3>'
        )
        out.append('          <ul class="persona-grid">')
        for p in members:
            pid = p["id"]
            sources = ", ".join(SOURCE_LABELS[s] for s in p["sources"])
            out.append(
                f'            <li class="persona" id="persona-{pid.lower()}" data-id="{esc(pid)}" data-category="{esc(code)}">'
            )
            out.append(
                f'              <h4><span class="persona-id">{esc(pid)}</span> <span class="persona-title">{esc(p["name"])}</span></h4>'
            )
            out.append(f'              <p class="persona-desc">{esc(p["description"])}</p>')
            out.append(
                '              <p class="persona-needs"><span class="label">Recommended actions:</span> '
                f'<span class="persona-needs-text">{esc(p["needs"])}</span></p>'
            )
            out.append(f'              <p class="persona-sources"><span class="label">Sources:</span> {esc(sources)}</p>')
            out.append("            </li>")
        out.append("          </ul>")
        out.append("        </section>")
    return "\n".join(out)


def render_category_rows(categories: list[dict]) -> str:
    biggest = max(c["count"] for c in categories)
    rows = []
    for cat in categories:
        width = round(cat["count"] / biggest * 100, 1)
        rows.append(
            f'            <tr><td>{esc(cat["code"])}</td><th scope="row">{esc(cat["name"])}</th>'
            f'<td class="num">{cat["count"]}</td>'
            f'<td class="bar-cell"><span class="bar" style="width: {width}%" aria-hidden="true"></span></td></tr>'
        )
    return "\n".join(rows)


def replace_block(page: str, marker: str, body: str) -> str:
    pattern = re.compile(rf"(<!-- {marker}:START -->\n).*?(<!-- {marker}:END -->)", re.S)
    if not pattern.search(page):
        raise SystemExit(f"Marker {marker} not found")
    return pattern.sub(lambda m: m.group(1) + body + "\n" + m.group(2), page)


def main() -> None:
    personas = json.loads((SITE / "data/personas.json").read_text(encoding="utf-8"))
    categories = json.loads((SITE / "data/categories.json").read_text(encoding="utf-8"))
    assert len(personas) == 45, len(personas)
    assert sum(c["count"] for c in categories) == len(personas)

    page = PAGE.read_text(encoding="utf-8")
    page = replace_block(page, "FILTERS", render_filters(categories, len(personas)))
    page = replace_block(page, "PERSONAS", render_personas(categories, personas))
    page = replace_block(page, "CATEGORY-ROWS", render_category_rows(categories))
    PAGE.write_text(page, encoding="utf-8", newline="\n")
    print(f"Rendered {len(personas)} personas in {len(categories)} categories into {PAGE.name}")


if __name__ == "__main__":
    main()
