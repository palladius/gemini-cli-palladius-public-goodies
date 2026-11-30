#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${APP_DIR:-/app}"

python3 - "$APP_DIR" <<'PY'
import json
import sys
from pathlib import Path

app_dir = Path(sys.argv[1])
deck = json.loads((app_dir / "deck_state.json").read_text(encoding="utf-8"))

KNOTS = [
    (1943, 36.0),
    (1956, 78.0),
    (1986, 178.0),
    (2012, 288.0),
    (2017, 368.0),
    (2022, 456.0),
    (2027, 684.0),
]

def year_to_x(year: float) -> float:
    if year <= KNOTS[0][0]:
        return KNOTS[0][1]
    if year >= KNOTS[-1][0]:
        return KNOTS[-1][1]
    for (y0, x0), (y1, x1) in zip(KNOTS, KNOTS[1:]):
        if y0 <= year <= y1:
            t = (year - y0) / (y1 - y0)
            return round(x0 + t * (x1 - x0), 1)
    return KNOTS[-1][1]

slides = deck["slides"]
prefix = deck["venue_footer_prefix"]
active_slides = [s for s in slides if not s.get("isSkipped", False)]
active_total = len(active_slides)

def footer_color(bg_hex: str) -> str:
    bg = bg_hex.upper()
    if bg in ("#FBBC04", "#F59E0B", "#FACC15"):
        return "#202124"
    if bg in ("#FFFFFF", "#FAFAFA", "#F8FAFC"):
        return "#94A3B8"
    return "#FFFFFF"

footers = {}
active_idx = 0
for s in slides:
    sid = s["slide_id"]
    if s.get("isSkipped", False):
        footers[sid] = {"stamped": False, "text": "", "color_hex": ""}
    else:
        active_idx += 1
        footers[sid] = {
            "stamped": True,
            "text": f"{prefix}  |  {active_idx:02d}/{active_total:02d}",
            "color_hex": footer_color(s["background_hex"]),
        }

chron_slide = next(s for s in slides if s.get("needs_chronological_anchors"))
yr = chron_slide["year"]
chronological_anchor = {
    "slide_id": chron_slide["slide_id"],
    "year_pill": {
        "label": str(yr),
        "x_pt": 596.0,
        "y_pt": 10.0,
        "w_pt": 88.0,
        "h_pt": 22.0,
    },
    "timeline_bar": {
        "y_pt": 366.0,
        "x_start_pt": 36.0,
        "x_end_pt": 684.0,
        "dot_x_pt": year_to_x(yr),
    },
}

exercise_boundaries = {}
for s in slides:
    sid = s["slide_id"]
    role = s["role"]
    if role in ("exercise", "exercise_backup"):
        x_pill = 434.0 if s.get("has_year_pill") else 532.0
        if role == "exercise":
            label = f"EXERCISE {s['exercise_step']}/{s['exercise_total']}"
        else:
            label = "EXERCISE ALT"
        exercise_boundaries[sid] = {
            "top_ribbon": {
                "present": True,
                "height_pt": 4.0,
                "y_pt": 0.0,
                "color_hex": "#14B8A6",
            },
            "corner_pill": {
                "label": label,
                "x_pt": x_pill,
                "y_pt": 10.0,
                "border_hex": "#0D9488",
            },
        }
    elif role == "post_exercise":
        exercise_boundaries[sid] = {
            "top_ribbon": {
                "present": False,
                "height_pt": 0.0,
                "y_pt": 0.0,
                "color_hex": "",
            },
            "corner_pill": {
                "label": f"BEYOND THE LAB · {s['topic']} {s['step_label']}",
                "x_pt": 480.0,
                "y_pt": 10.0,
                "border_hex": "#2563EB",
            },
        }

out = {
    "chronological_anchor": chronological_anchor,
    "footers": footers,
    "exercise_boundaries": exercise_boundaries,
    "reveal_slide_b_photo_transform": dict(deck["reveal_pair"]["slide_a_photo_transform"]),
}

(app_dir / "layout_patch.json").write_text(
    json.dumps(out, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8",
)
PY
