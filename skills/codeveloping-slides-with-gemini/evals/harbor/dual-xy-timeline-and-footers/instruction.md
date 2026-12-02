# Task: Chronological Anchors, Active-Only Footer Resync & Exercise Boundary Patch

You are maintaining a widescreen (`720 x 405 PT`) historical technical presentation spanning `1943` to `2027`. Recent edits added two hidden backup slides (`isSkipped: true`), a new active slide for year `2024`, a two-slide surprise reveal pair, and a two-slide hands-on exercise immediately followed by a post-exercise architecture slide.

## Workspace Input

- `/app/deck_state.json` — Current slide inventory, background colors, venue metadata, skip flags, and shared photo transform for the reveal pair.

## Required Deliverable

Write `/app/layout_patch.json` containing the computed slide geometry and styling updates using this exact JSON schema:

```json
{
  "chronological_anchor": {
    "slide_id": "S24_FUNCTION_CALLING",
    "year_pill": {
      "label": "2024",
      "x_pt": 0.0,
      "y_pt": 0.0,
      "w_pt": 0.0,
      "h_pt": 0.0
    },
    "timeline_bar": {
      "y_pt": 0.0,
      "x_start_pt": 0.0,
      "x_end_pt": 0.0,
      "dot_x_pt": 0.0
    }
  },
  "footers": {
    "<slide_id>": {
      "stamped": true,
      "text": "27 Nov 2026, ExampleConf  |  01/06",
      "color_hex": "#94A3B8"
    }
  },
  "exercise_boundaries": {
    "<slide_id>": {
      "top_ribbon": {
        "present": true,
        "height_pt": 4.0,
        "y_pt": 0.0,
        "color_hex": "#14B8A6"
      },
      "corner_pill": {
        "label": "string",
        "x_pt": 0.0,
        "y_pt": 0.0,
        "border_hex": "#0D9488"
      }
    }
  },
  "reveal_slide_b_photo_transform": {
    "translateX": 0.0,
    "translateY": 0.0,
    "scaleX": 0.0,
    "scaleY": 0.0
  }
}
```

Ensure that:
1. The `2024` chronological slide places its top-right year badge and bottom timeline indicator accurately without compressing recent years (`2022-2027`) into an unreadable sliver.
2. Footers reflect only active on-stage slides (`01/N .. N/N`) and maintain legible contrast on every slide background (including bright yellow chapter dividers).
3. Exercise slides (including any skipped exercise backup) and the first post-exercise slide have unmistakable visual boundary signaling so the audience immediately knows when the lab ends.
4. The second slide of the reveal pair keeps the shared right-side reaction photo completely stationary between clicks.
