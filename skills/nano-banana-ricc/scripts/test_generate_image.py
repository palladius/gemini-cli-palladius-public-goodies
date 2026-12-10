import importlib.util
from pathlib import Path

import pytest

MODULE_PATH = Path(__file__).with_name("generate_image.py")
SPEC = importlib.util.spec_from_file_location("generate_image", MODULE_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


@pytest.mark.parametrize(
    ("max_input_dim", "expected"),
    [
        (0, "1K"),
        (1499, "1K"),
        (1500, "2K"),
        (2999, "2K"),
        (3000, "4K"),
    ],
)
def test_auto_detect_resolution_thresholds(max_input_dim, expected):
    assert MODULE.auto_detect_resolution(max_input_dim) == expected


def test_choose_output_resolution_auto_detects_when_resolution_omitted():
    assert MODULE.choose_output_resolution(None, 2200, True) == ("2K", True)


def test_choose_output_resolution_defaults_to_1k_without_inputs():
    assert MODULE.choose_output_resolution(None, 0, False) == ("1K", False)


def test_choose_output_resolution_respects_explicit_1k_with_large_input():
    assert MODULE.choose_output_resolution("1K", 3500, True) == ("1K", False)


# --- Nano Banana 3 (v0.9) additions ---------------------------------------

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
