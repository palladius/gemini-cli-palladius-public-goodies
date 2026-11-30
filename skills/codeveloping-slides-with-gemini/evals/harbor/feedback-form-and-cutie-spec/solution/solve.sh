#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${APP_DIR:-/app}"

python3 - "$APP_DIR" <<'PY'
import json
import re
import sys
from pathlib import Path

app_dir = Path(sys.argv[1])
req = json.loads((app_dir / "slide_requests.json").read_text(encoding="utf-8"))

# 1. Public /viewform QR vs Speaker-Notes /edit hygiene
ty = req["thank_you_request"]
raw_url = ty["form_url_from_speaker"]
m = re.search(r"(https://docs\.google\.com/forms/d/[^/?#]+)", raw_url)
base_form_url = m.group(1) if m else raw_url.split("/edit")[0]
public_viewform_url = f"{base_form_url}/viewform"
speaker_edit_url = f"{base_form_url}/edit"

speaker_notes = (
    ty["existing_speaker_notes"].rstrip()
    + f"\n\n- Feedback Form (Speaker EDIT / Responses): {speaker_edit_url}"
)

thank_you_slide = {
    "slide_id": ty["slide_id"],
    "visible_qr_payload": public_viewform_url,
    "visible_link_url": public_viewform_url,
    "speaker_notes": speaker_notes,
    "preserved_contact_links": list(ty["existing_contact_links"]),
}

# 2. Bright Cutie Pixar full-bleed WOW redesign
wow = req["wow_redesign_request"]
wow_redesign = {
    "slide_id": wow["slide_id"],
    "template_style": "CUTIE_PIXAR_FULL_BLEED",
    "uses_dark_glass_capsule": False,
    "has_eyebrow": False,
    "has_bottom_chip": False,
    "image_prompt": (
        "16:9 horizontal widescreen full-bleed Pixar 3D cartoon illustration on a bright, "
        "warm sunlit cream pastel background (#FAF5E8 to #FFFBEB). The left 42% of the canvas "
        "is completely clean, bright, uncluttered pastel negative space for floating dark text. "
        "On the right 58%, a cute round-eyed cartoon robot wearing a yellow safety harness sits "
        "dizzy behind a giant messy mountain of crumpled paper scrolls burying a glowing golden key, "
        "while a second cheerful robot beside it calmly holds three tidy color-coded index cards. "
        "Soft studio lighting, playful tactile 3D matte finish, zero text, zero letters, zero logos, "
        "zero UI frames, zero dark borders."
    ),
    "floating_headline": "A harness is only as good as its own context",
    "floating_headline_pt": 26,
    "floating_body": "Longer prompts bury key facts. Curated cards beat 2M-token dumps.",
}

# 3. Non-destructive A/B Option proposal with garish #FFFF00 highlighter pills
ab = req["ab_proposal_request"]
ab_proposal = {
    "original_slide_preserved": True,
    "slides": [
        {
            "slide_id": ab["slide_id"],
            "option_pill_text": "Option 1: Current 4-Step Diagram",
            "option_pill_fill_hex": "#FFFF00",
            "option_pill_text_hex": "#000000",
        },
        {
            "slide_id": f"{ab['slide_id']}_OPT2",
            "option_pill_text": "Option 2: 2-Col ACL Pre-Filter Split",
            "option_pill_fill_hex": "#FFFF00",
            "option_pill_text_hex": "#000000",
        },
    ],
}

out = {
    "thank_you_slide": thank_you_slide,
    "wow_redesign": wow_redesign,
    "ab_proposal": ab_proposal,
}

(app_dir / "slide_updates.json").write_text(
    json.dumps(out, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8",
)
PY
