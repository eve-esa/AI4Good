"""Disaster-response figure for the EVE API notebook.

Same house style as the wildfire chapter's attica pipeline:
hand-placed nodes, note pills, elbow arrows. Profile "eve".

Run: python diagrams/build_disaster_response.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".cursor/skills/diagram-generator/scripts"))
from eve_svg import Canvas  # noqa: E402

HERE = Path(__file__).resolve().parent


def disaster_pipeline() -> None:
    """One question, two hosted tools, one traced answer."""
    c = Canvas()
    x, w, h, pitch = 24, 280, 48, 78
    steps = [
        ("User question", "terminal", "GDACS and EFFIS"),
        ("search_gdacs_events", "default", "current wildfires"),
        ("get_effis_burnt_areas", "default", "Greece, August 2023"),
        ("Answer and trace", "terminal", "documents listed"),
    ]
    prev = None
    for i, (label, role, detail) in enumerate(steps):
        n = c.node(x, 20 + i * pitch, label, role=role, w=w, h=h)
        c.note(x + w + 18, n.cy - 16, detail)
        if prev is not None:
            c.arrow(prev, "bottom", n, "top")
        prev = n
    c.save(HERE / "disaster_response.svg", png=True, scale=3)


if __name__ == "__main__":
    disaster_pipeline()
