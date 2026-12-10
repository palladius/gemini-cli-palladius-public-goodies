"""Unit tests for generate_image_nb3.py (Nano Banana 3) and the offline animation helpers."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent


def _load(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MODULE = _load("generate_image_nb3")


def test_legacy_script_still_defaults_to_pro_image():
    legacy = _load("generate_image")
    src = (HERE / "generate_image.py").read_text()
    assert 'default="gemini-3-pro-image"' in src
    assert legacy.choose_output_resolution(None, 0, False) == ("1K", False)


def test_depth_prompts_cover_scene_sticker_metric():
    assert set(MODULE.DEPTH_PROMPTS) == {"scene", "sticker", "metric"}
    assert "white = closest" in MODULE.DEPTH_PROMPTS["scene"]
    assert "height map" in MODULE.DEPTH_PROMPTS["sticker"]
    assert "black at 0m" in MODULE.DEPTH_PROMPTS["metric"]


def test_animate_25d_warp_identity_and_card_tilt():
    sys.argv = ["animate_25d.py"]  # module has a main() guard; importing must not parse argv
    anim = _load("animate_25d")
    img = np.random.default_rng(0).uniform(0, 255, (24, 32, 3)).astype(np.float32)
    depth = np.zeros((24, 32), np.float32)
    out = anim.warp(img, depth, 5.0, 3.0, 0.1)  # zero depth -> nothing moves
    assert np.allclose(out, img, atol=1e-3)
    rgba = np.full((40, 40, 4), 255, np.float32)
    tilted = anim.card_tilt(rgba, rx=0.2, ry=0.3)
    assert tilted.shape == (40, 40, 4)
    assert tilted[..., 3].min() == 0  # corners become transparent once the card rotates


def test_default_model_is_nano_banana_3():
    assert MODULE.DEFAULT_MODEL == "gemini-nano-banana-3"
    assert MODULE.is_nb3("gemini-nano-banana-3")
    assert not MODULE.is_nb3("gemini-3-pro-image")


def test_8k_is_a_valid_resolution():
    assert "8K" in MODULE.RESOLUTIONS


@pytest.mark.parametrize(
    ("size", "expected"),
    [((1920, 1080), "16:9"), ((1024, 1024), "1:1"), ((1080, 1920), "9:16"), ((1200, 1600), "3:4")],
)
def test_closest_aspect_ratio(size, expected):
    assert MODULE.closest_aspect_ratio(*size) == expected


def test_layers_prompt_keeps_registration_and_transparency():
    p = MODULE.build_layers_prompt(4, None)
    assert "4 separate full-canvas registered layers" in p
    assert "EXACT original pixel coordinates" in p
    assert "transparent background" in p


def test_layers_prompt_with_descriptions_numbers_each_layer():
    p = MODULE.build_layers_prompt(3, ["the sky", "the castle", "the dragon"])
    assert "(1) the sky;" in p
    assert "(3) the dragon isolated at its exact original position" in p


def test_output_paths_single_vs_layers(tmp_path):
    base = tmp_path / "scene.png"
    assert MODULE.output_paths(base, 1) == [base]
    assert [p.name for p in MODULE.output_paths(base, 3)] == ["scene_layer_0.png", "scene_layer_1.png", "scene_layer_2.png"]


def test_save_image_bytes_preserves_alpha(tmp_path):
    from io import BytesIO
    from PIL import Image

    img = Image.new("RGBA", (10, 10), (255, 0, 0, 0))
    img.putpixel((5, 5), (255, 0, 0, 255))
    buf = BytesIO()
    img.save(buf, "PNG")
    out = tmp_path / "alpha.png"
    info = MODULE.save_image_bytes(buf.getvalue(), out, keep_alpha=True)
    assert Image.open(out).mode == "RGBA"
    assert "99% transparent" in info
    flat = tmp_path / "flat.png"
    MODULE.save_image_bytes(buf.getvalue(), flat, keep_alpha=False)
    assert Image.open(flat).mode == "RGB"


def test_make_parallax_offsets_and_frames():
    spec = importlib.util.spec_from_file_location("make_parallax", Path(__file__).with_name("make_parallax.py"))
    mp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mp)
    offs = mp.depth_offsets(4, 40)
    assert offs[0] == 0 and offs[-1] == 40 and offs == sorted(offs)
    from PIL import Image

    layers = [Image.new("RGBA", (64, 36), (0, 0, 255, 255))] + [Image.new("RGBA", (64, 36), (0, 0, 0, 0))] * 2
    frames = mp.build_frames(layers, amplitude=8, frames=6, zoom=0.1)
    assert len(frames) == 6 and frames[0].size == (64, 36)


def test_vertigo_factor_keeps_subject_fixed_and_moves_background():
    sys.argv = ["animate_25d.py"]
    anim = _load("animate_25d")
    d_s, t = 0.7, -0.3                                   # dolly out 30 cm, zoom compensates
    assert anim.vertigo_factor(np.array([d_s]), d_s, t)[0] == pytest.approx(1.0)
    assert anim.vertigo_factor(np.array([1e4]), d_s, t)[0] > 1.3   # background looms
    assert anim.vertigo_factor(np.array([0.4]), d_s, t)[0] < 1.0   # nearer than subject shrinks


def test_decode_metric_depth_round_trips_anchor_colours():
    dec = _load("decode_metric_depth")
    anchors = [(d, c) for d, c in dec.ANCHORS if 0 < d < 60]
    rgb = np.array([[c for _, c in anchors]], dtype=np.uint8)
    metres, conf = dec.decode(rgb)
    for (d, _), got in zip(anchors, metres[0]):
        assert got == pytest.approx(d, rel=0.03)
    white = dec.decode(np.array([[[255, 255, 255]]], np.uint8))[0][0, 0]
    assert np.isinf(white)
    assert conf.min() > 0.9
