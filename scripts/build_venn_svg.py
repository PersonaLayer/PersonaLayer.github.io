"""Print the inline SVG Venn diagram used on personas.html (persona origins).

Region counts come from data/personas.json ("sources"), which reproduces the
persona-origins Venn diagram in Chapter 3 of the dissertation: LLM only 19,
WCAG only 10, Expert only 4, LLM+WCAG 5, LLM+Expert 2, WCAG+Expert 1, all
three 4.

Each number is placed at the point of its region that lies furthest from every
circle edge (grid search), so it can never fall into the wrong region. The
script asserts that each label point really is in its region.

Usage: python scripts/build_venn_svg.py .

Paste the printed <svg> into the persona-origins figure in personas.html.
"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

SITE = Path(sys.argv[1])
personas = json.loads((SITE / "data" / "personas.json").read_text(encoding="utf-8"))
counts = Counter(tuple(p["sources"]) for p in personas)

W, H = 800, 500
# Circle areas roughly follow the set sizes (LLM 30, WCAG 20, Expert 11).
CIRCLES = {
    "LLM": (250.0, 262.0, 200.0),
    "Expert": (450.0, 160.0, 130.0),
    "WCAG": (530.0, 295.0, 175.0),
}
REGIONS = [
    (("LLM",), "LLM only"),
    (("WCAG",), "WCAG 2.2 only"),
    (("Expert",), "Expert only"),
    (("LLM", "WCAG"), "LLM and WCAG 2.2"),
    (("LLM", "Expert"), "LLM and expert"),
    (("WCAG", "Expert"), "WCAG 2.2 and expert"),
    (("LLM", "WCAG", "Expert"), "all three"),
]
expected = {("LLM",): 19, ("WCAG",): 10, ("Expert",): 4, ("LLM", "WCAG"): 5,
            ("LLM", "Expert"): 2, ("WCAG", "Expert"): 1, ("LLM", "WCAG", "Expert"): 4}
for key, n in expected.items():
    assert counts[key] == n, (key, counts[key], n)
assert sum(counts.values()) == 45


def inside(name, x, y):
    cx, cy, r = CIRCLES[name]
    return math.hypot(x - cx, y - cy) < r


def membership(x, y):
    return tuple(n for n in ("LLM", "WCAG", "Expert") if inside(n, x, y))


def clearance(x, y):
    return min(abs(math.hypot(x - cx, y - cy) - r) for cx, cy, r in CIRCLES.values())


best = {}
for gx in range(20, W - 20, 2):
    for gy in range(20, H - 20, 2):
        key = membership(gx, gy)
        if key not in expected:
            continue
        c = clearance(gx, gy)
        if c > best.get(key, (-1, 0, 0))[0]:
            best[key] = (c, gx, gy)

for key, _ in REGIONS:
    c, x, y = best[key]
    assert membership(x, y) == key and c >= 18, (key, c)

out = []
out.append(f'<svg class="venn" viewBox="0 0 {W} {H}" role="img" aria-labelledby="venn-svg-title" focusable="false">')
out.append('  <title id="venn-svg-title">Venn diagram of three overlapping circles labelled LLM, WCAG 2.2 and Expert. '
           'LLM only: 19. WCAG only: 10. Expert only: 4. LLM and WCAG: 5. LLM and Expert: 2. '
           'WCAG and Expert: 1. All three: 4. Total 45 personas.</title>')
cls = {"LLM": "v-llm", "WCAG": "v-wcag", "Expert": "v-expert"}
for name in ("LLM", "WCAG", "Expert"):
    cx, cy, r = CIRCLES[name]
    out.append(f'  <circle class="{cls[name]}" cx="{cx:g}" cy="{cy:g}" r="{r:g}"/>')
for key, _ in REGIONS:
    _, x, y = best[key]
    out.append(f'  <text class="v-num" x="{x}" y="{y}">{expected[key]}</text>')
# Set labels sit outside every circle.
labels = [("LLM", 26, 486, "start"), ("Expert", 612, 58, "start"), ("WCAG 2.2", 786, 486, "end")]
for text, x, y, anchor in labels:
    out.append(f'  <text class="v-label" x="{x}" y="{y}" text-anchor="{anchor}">{text}</text>')
out.append('</svg>')
print("\n".join(out))
for key, label in REGIONS:
    c, x, y = best[key]
    print(f"<!-- {label}: ({x}, {y}) clearance {c:.0f} -->", file=sys.stderr)
