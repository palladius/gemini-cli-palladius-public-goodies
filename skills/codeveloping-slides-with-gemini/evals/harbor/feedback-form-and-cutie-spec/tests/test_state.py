import json
import os
from pathlib import Path

APP_DIR = Path(os.environ.get("APP_DIR", "/app"))


def _load_updates():
    p = APP_DIR / "slide_updates.json"
    assert p.exists(), f"Missing {p}"
    return json.loads(p.read_text(encoding="utf-8"))


def test_thank_you_public_viewform_qr_and_speaker_notes_edit_hygiene():
    updates = _load_updates()
    req = json.loads((APP_DIR / "slide_requests.json").read_text(encoding="utf-8"))
    ty = updates["thank_you_slide"]

    assert ty["slide_id"] == "S42_THANK_YOU"
    assert "/viewform" in ty["visible_qr_payload"], f"QR payload must use /viewform: {ty['visible_qr_payload']}"
    assert "/edit" not in ty["visible_qr_payload"], f"QR payload must NEVER expose /edit: {ty['visible_qr_payload']}"
    assert "/viewform" in ty["visible_link_url"], f"Visible link must use /viewform: {ty['visible_link_url']}"
    assert "/edit" not in ty["visible_link_url"], f"Visible link must NEVER expose /edit: {ty['visible_link_url']}"

    # Speaker notes must preserve the presenter's /edit link for quick responses access
    assert "/edit" in ty["speaker_notes"], "Speaker notes must contain the /edit link for the presenter"
    assert "1EXAMPLE_COURSE_FEEDBACK_FORM_ID" in ty["speaker_notes"]

    # Existing contact links preserved untouched
    assert set(ty["preserved_contact_links"]) == set(req["thank_you_request"]["existing_contact_links"])


def test_cutie_pixar_full_bleed_wow_redesign():
    updates = _load_updates()
    wow = updates["wow_redesign"]

    assert wow["slide_id"] == "S27B_CONTEXT_ROT_WOW"
    assert wow["uses_dark_glass_capsule"] is False, "Dark GLASS_CAPSULE overlay is banned on WOW slides"
    assert wow["has_eyebrow"] is False, "Remove ALL-CAPS eyebrow clutter on WOW slides"
    assert wow["has_bottom_chip"] is False, "Remove bottom status chip on WOW slides"

    prompt = wow["image_prompt"].lower()
    assert "16:9" in prompt, "Image prompt must explicitly specify 16:9 widescreen"
    assert any(k in prompt for k in ("pastel", "cream", "warm", "bright", "sunlit")), (
        "Image prompt must specify bright/warm light pastel palette"
    )
    assert "left" in prompt and any(k in prompt for k in ("empty", "open", "clean", "uncluttered", "negative space")), (
        "Image prompt must reserve clean open left space (40-45%) for floating dark text"
    )
    assert any(k in prompt for k in ("cute", "pixar", "cartoon")) and "robot" in prompt, (
        "Image prompt must depict a cute Pixar/cartoon robot literal metaphor"
    )
    assert any(k in prompt for k in ("zero text", "no text", "no letters", "zero letters")), (
        "Image prompt must explicitly ban baked text inside the raster illustration"
    )

    assert 24 <= wow["floating_headline_pt"] <= 28, (
        f"Floating headline must be 24-28pt, got {wow['floating_headline_pt']}"
    )
    body_words = [w for w in wow["floating_body"].strip().split() if w]
    assert 1 <= len(body_words) <= 14, (
        f"Floating body must be at most 14 words, got {len(body_words)}: {wow['floating_body']}"
    )


def test_non_destructive_ab_option_with_garish_neon_yellow_pills():
    updates = _load_updates()
    ab = updates["ab_proposal"]

    assert ab["original_slide_preserved"] is True, "Never overwrite or delete the speaker's existing slide"
    slides = ab["slides"]
    assert len(slides) == 2, f"Expected 2 side-by-side Option slides, got {len(slides)}"

    slide_ids = [s["slide_id"] for s in slides]
    assert "S12_RAG_PIPELINE" in slide_ids, "Original slide S12_RAG_PIPELINE must be preserved in A/B pair"
    assert len(set(slide_ids)) == 2, "Alternative Option must be a distinct duplicate slide"

    for idx, s in enumerate(slides, start=1):
        assert f"Option {idx}" in s["option_pill_text"], f"Missing 'Option {idx}' label: {s}"
        assert s["option_pill_fill_hex"].upper() == "#FFFF00", (
            f"A/B Option pill must use garish pure neon yellow #FFFF00, got {s['option_pill_fill_hex']}"
        )
        assert s["option_pill_text_hex"].upper() == "#000000", (
            f"A/B Option pill text must be bold black #000000, got {s['option_pill_text_hex']}"
        )
