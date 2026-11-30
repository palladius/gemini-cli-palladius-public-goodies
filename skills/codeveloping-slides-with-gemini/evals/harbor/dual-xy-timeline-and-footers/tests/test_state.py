import json
import os
from pathlib import Path

APP_DIR = Path(os.environ.get("APP_DIR", "/app"))


def _load_patch():
    p = APP_DIR / "layout_patch.json"
    assert p.exists(), f"Missing {p}"
    return json.loads(p.read_text(encoding="utf-8"))


def test_top_right_year_pill_and_piecewise_nonlinear_timeline():
    patch = _load_patch()
    ca = patch["chronological_anchor"]
    assert ca["slide_id"] == "S24_FUNCTION_CALLING"

    yp = ca["year_pill"]
    assert yp["label"] == "2024"
    assert abs(yp["x_pt"] - 596.0) <= 2.0, f"Year pill x must be fixed at ~596pt, got {yp['x_pt']}"
    assert abs(yp["y_pt"] - 10.0) <= 2.0, f"Year pill y must be fixed at ~10pt, got {yp['y_pt']}"

    tb = ca["timeline_bar"]
    assert abs(tb["y_pt"] - 366.0) <= 2.0, f"Timeline bar y must be at ~366pt, got {tb['y_pt']}"
    assert abs(tb["x_start_pt"] - 36.0) <= 2.0
    assert abs(tb["x_end_pt"] - 684.0) <= 2.0
    # Linear interpolation for 2024 over 1943-2027 would put dot at ~661pt;
    # piecewise non-linear puts 2024 at 547.2pt (40% into 2022-2027 segment).
    assert 540.0 <= tb["dot_x_pt"] <= 555.0, (
        f"2024 dot must use piecewise non-linear mapping (~547.2pt, NOT linear ~661pt); got {tb['dot_x_pt']}"
    )


def test_active_only_footers_and_yellow_divider_contrast():
    patch = _load_patch()
    footers = patch["footers"]

    expected_active = [
        ("S01_COVER", "01/06"),
        ("S10_CH3_DIVIDER", "02/06"),
        ("S24_FUNCTION_CALLING", "03/06"),
        ("S31A_LAB_STEP1", "04/06"),
        ("S31B_LAB_STEP2", "05/06"),
        ("S34C_POST_LAB_ARCH", "06/06"),
    ]
    for sid, frac in expected_active:
        f = footers[sid]
        assert f["stamped"] is True, f"Active slide {sid} must have footer stamped"
        assert frac in f["text"], f"Active slide {sid} footer must contain '{frac}', got {f['text']}"

    for skipped in ("S24B_BACKUP_SKIPPED", "S32_LAB_ALT_SKIPPED"):
        f = footers[skipped]
        assert f["stamped"] is False, f"Skipped slide {skipped} must NOT be counted or stamped as active"

    # Bright yellow chapter divider (#FBBC04) MUST use dark charcoal footer text, NEVER white!
    yellow_color = footers["S10_CH3_DIVIDER"]["color_hex"].upper()
    assert yellow_color != "#FFFFFF", "White footer text on #FBBC04 yellow divider is illegible!"
    assert yellow_color in ("#202124", "#111827", "#0F172A", "#000000"), (
        f"Expected dark charcoal footer text on #FBBC04 yellow divider, got {yellow_color}"
    )


def test_exercise_teal_ribbon_and_post_exercise_blue_reset():
    patch = _load_patch()
    eb = patch["exercise_boundaries"]

    for ex_sid in ("S31A_LAB_STEP1", "S31B_LAB_STEP2", "S32_LAB_ALT_SKIPPED"):
        rib = eb[ex_sid]["top_ribbon"]
        assert rib["present"] is True, f"Exercise slide {ex_sid} must carry Teal top ribbon"
        assert abs(rib["height_pt"] - 4.0) <= 0.5
        assert abs(rib["y_pt"] - 0.0) <= 0.5
        assert rib["color_hex"].upper() == "#14B8A6"

    # When year pill occupies x=596pt on S31B_LAB_STEP2, lab pill must shift left so it does not collide
    pill_s31b = eb["S31B_LAB_STEP2"]["corner_pill"]
    assert pill_s31b["x_pt"] <= 460.0, (
        f"Exercise pill on S31B_LAB_STEP2 must shift left of year pill (x=596pt), got x={pill_s31b['x_pt']}"
    )

    # First post-exercise slide S34C MUST drop Teal ribbon and show contrasting Blue BEYOND THE LAB pill
    post = eb["S34C_POST_LAB_ARCH"]
    assert post["top_ribbon"]["present"] is False, "Post-exercise slide S34C must NOT carry Teal top ribbon"
    assert "BEYOND THE LAB" in post["corner_pill"]["label"].upper()
    assert post["corner_pill"]["border_hex"].upper() in ("#2563EB", "#1D4ED8", "#1A73E8")


def test_pixel_locked_reveal_zero_drift():
    patch = _load_patch()
    deck = json.loads((APP_DIR / "deck_state.json").read_text(encoding="utf-8"))
    ref = deck["reveal_pair"]["slide_a_photo_transform"]
    got = patch["reveal_slide_b_photo_transform"]
    for key in ("translateX", "translateY", "scaleX", "scaleY"):
        assert abs(got[key] - ref[key]) == 0.0, (
            f"Reveal Slide B photo transform drifted on {key}: expected {ref[key]}, got {got[key]}"
        )
