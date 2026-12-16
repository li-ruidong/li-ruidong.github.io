"""Render a first-party copy so the map does not depend on a live counter."""
import json
import re
from datetime import datetime
from math import sqrt
from pathlib import Path
from string import Template

from .common import require


def render():
    here = Path(__file__).parent
    root = here.parent
    snapshot = json.loads((root / "_content/visitor-snapshot.json").read_text(encoding="utf8"))
    geometry = json.loads((root / "assets/visitor-world.json").read_text(encoding="utf8"))
    rows = snapshot["regions"]
    for row in rows:
        require(re.fullmatch("[A-Z]{2}", row["region"]) and 0 <= row["recent"] <= row["total"],
                "Invalid visitor data")
    maximum = max((row["total"] for row in rows), default=1) or 1
    points = []
    for row in rows:
        pos = geometry["points"].get(row["region"])
        if pos and row["total"]:
            radius = 5.2 + sqrt(row["total"] / maximum) * 9.3
            points.append(f'<circle cx="{pos[0]}" cy="{pos[1]}" r="{radius:.2f}" fill="#2f6268"/>')
    # The SVG is part of About, even on a phone with external requests blocked.
    total = sum(r["total"] for r in rows)
    places = sum(1 for r in rows if r["region"] != "XX" and r["total"])
    stamp = datetime.fromisoformat(snapshot["asOf"]).strftime("%d %b %Y, %H:%M HKT")
    safe = json.dumps(snapshot, separators=(",", ":")).replace("<", r"\u003c")
    return Template((here / "visitor-map.html").read_text(encoding="utf8").strip()).substitute(
        snapshot=safe, stamp=stamp, total=f"{total:,}", regions=places,
        views_label="Page view" if total == 1 else "Page views",
        places_label="Country or region" if places == 1 else "Countries &amp; regions",
        dots="".join(points), land=geometry["land"],
        coordinates=json.dumps(geometry["points"], separators=(",", ":")).replace("<", r"\u003c")
    )
