#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "google-genai>=3.2.0",
#     "pillow>=10.0.0",
# ]
# ///
"""
Gemini Nano Banana 3 (gemini-nano-banana-3) image tool. Uses the Interactions API (v1beta) only.
For older models (Nano Banana Pro / 2.x via generateContent) use generate_image.py; it is unchanged.

NB3-only abilities exposed here:
  * --background transparent   -> native RGBA PNG with alpha channel (stickers, icons, cut-outs)
  * --layers N (with -i image) -> N (3-6) registered full-canvas PNG layers
                                  (layer_0 = inpainted background, 1..N-1 = transparent foregrounds)
  * --depth scene|sticker|metric (with -i image) -> pixel-aligned depth / height map
  * --resolution 8K, --thinking minimal|medium|high, --aspect-ratio 16:9 ...

Offline helpers built ON TOP of those outputs (motion is ours, not an NB3 feature):
  * --parallax (with --layers) or scripts/make_parallax.py  -> layer parallax GIF + HTML
  * scripts/animate_25d.py                                   -> 2.5D camera orbit / sticker tilt from a depth map

Usage:
    uv run generate_image_nb3.py -p "a cute robot" -f robot.png
    uv run generate_image_nb3.py -p "a brass compass icon" -f icon.png --background transparent
    uv run generate_image_nb3.py -f scene.png -i scene_src.png --layers 4 --parallax
    uv run generate_image_nb3.py -f scene_depth.png -i scene.png --depth scene

Multi-image editing / character references (up to 14 images):
    uv run generate_image_nb3.py -p "combine these images" -f out.png -i img1.png -i img2.png
"""

import argparse
import base64
import mimetypes
import os
import re
import sys
from io import BytesIO
from pathlib import Path

DEFAULT_MODEL = "gemini-nano-banana-3"
NB3_MODELS = ("gemini-nano-banana-3",)
RESOLUTIONS = ["1K", "2K", "4K", "8K"]


def get_api_key(provided_key: str | None) -> str | None:
    """API key from argument, then GEMINI_API_KEY env var."""
    if provided_key:
        return provided_key
    return os.environ.get("GEMINI_API_KEY")


def auto_detect_resolution(max_input_dim: int) -> str:
    """Detect appropriate resolution based on max dimension of input images."""
    if max_input_dim >= 3000:
        return "4K"
    elif max_input_dim >= 1500:
        return "2K"
    return "1K"


def choose_output_resolution(
    resolution: str | None, max_input_dim: int, is_input_provided: bool
) -> tuple[str, bool]:
    """Select output resolution: explicit choice, then auto-detection from inputs, then 1K."""
    if resolution is not None:
        return resolution, False
    if is_input_provided and max_input_dim > 0:
        return auto_detect_resolution(max_input_dim), True
    return "1K", False


def is_nb3(model: str) -> bool:
    return model.startswith(NB3_MODELS)


def closest_aspect_ratio(width: int, height: int) -> str:
    """Map an input image size to the nearest supported aspect ratio (layers must match the source)."""
    ratios = ["1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9", "21:9", "1:4", "4:1"]
    target = width / height

    def val(r: str) -> float:
        a, b = r.split(":")
        return int(a) / int(b)

    return min(ratios, key=lambda r: abs(val(r) - target))


def build_layers_prompt(n_layers: int, descriptions: list[str] | None) -> str:
    """Prompt template for registered full-canvas layer decomposition (3 to 6 layers)."""
    head = (
        f"Decompose this image into {n_layers} separate full-canvas registered layers, keeping every element at "
        "its EXACT original pixel coordinates and scale (do not re-center, enlarge, or crop any layer): "
    )
    if descriptions:
        parts = []
        for idx, desc in enumerate(descriptions, start=1):
            suffix = "" if idx == 1 else " isolated at its exact original position and size on a transparent background"
            parts.append(f"({idx}) {desc}{suffix}")
        return head + "; ".join(parts) + "."
    return head + (
        "(1) the clean, fully inpainted far background with all foreground subjects removed; "
        f"then {n_layers - 1} more layers ordered from farthest to nearest, each containing one depth plane "
        "(midground to foreground subjects) isolated at its exact original position and size on a transparent background."
    )


DEPTH_PROMPTS = {
    # Relative grayscale depth: what animate_25d.py consumes directly (white = near).
    "scene": (
        "Produce a relative depth map of this image as a smooth continuous GRAYSCALE gradient: pure white = closest "
        "to the camera, pure black = farthest (sky / infinity). Blend depth smoothly, no original colors, textures, "
        "outlines, text or shadows. Keep the exact framing and aspect ratio."
    ),
    # Height map for stickers / logos / icons: raised parts white, flat base mid-gray, empty background black.
    "sticker": (
        "Produce a relative depth map of this sticker as a smooth continuous GRAYSCALE height map: pure white = the "
        "most raised / extruded parts closest to the viewer, mid gray = the flat sticker base, pure black = empty "
        "transparent background. No colors, no outlines, no text rendering, no shadows. Keep exact framing."
    ),
    # Official metric encoding from the NB3 docs (rainbow, black = 0 m, white = infinity). Needs hue decoding.
    "metric": (
        "Produce a metric depth map of this image using a continuous rainbow gradient: black at 0m, dark red at 0.38m, "
        "red at 0.80m, orange at 1.28m, yellow at 1.83m, yellow-green at 2.47m, green at 3.23m, aquamarine at 4.14m, "
        "cyan at 5.28m, sky blue at 6.73m, blue at 8.71m, violet at 11.6m, magenta at 16.5m, pink at 27.4m, pale pink "
        "at 50m, and white at infinity. Blend depth smoothly without original colors, textures, or shadows."
    ),
}


def output_paths(base: Path, count: int) -> list[Path]:
    if count <= 1:
        return [base]
    return [base.with_name(f"{base.stem}_layer_{i}{base.suffix}") for i in range(count)]


def save_image_bytes(data: bytes, path: Path, keep_alpha: bool = True) -> str:
    """Save image bytes as PNG, preserving alpha (NB3 transparency) unless keep_alpha=False."""
    from PIL import Image as PILImage

    image = PILImage.open(BytesIO(data))
    if image.mode in ("RGBA", "LA") or (image.mode == "P" and "transparency" in image.info):
        if keep_alpha:
            image.convert("RGBA").save(str(path), "PNG")
        else:
            rgba = image.convert("RGBA")
            flat = PILImage.new("RGB", rgba.size, (255, 255, 255))
            flat.paste(rgba, mask=rgba.split()[3])
            flat.save(str(path), "PNG")
    else:
        image.convert("RGB").save(str(path), "PNG")
    return describe_alpha(path)


def describe_alpha(path: Path) -> str:
    from PIL import Image as PILImage

    im = PILImage.open(path)
    if im.mode != "RGBA":
        return f"{im.size[0]}x{im.size[1]} {im.mode} (opaque)"
    hist = im.getchannel("A").histogram()
    total = sum(hist) or 1
    clear = sum(hist[:16]) / total  # NB3 docs: treat alpha < 16 as empty
    return f"{im.size[0]}x{im.size[1]} RGBA, {clear:.0%} transparent"


def run_nb3(client, args, input_paths: list[str], prompt: str, resolution: str, aspect: str | None) -> list[bytes]:
    """Nano Banana 3 via Interactions API. Returns every image produced (layers come back as N images)."""
    blocks = []
    for p in input_paths:
        mime = mimetypes.guess_type(p)[0] or "image/png"
        blocks.append({"type": "image", "mime_type": mime, "data": base64.b64encode(Path(p).read_bytes()).decode()})
    blocks.append({"type": "text", "text": prompt})

    response_format = {"type": "image", "mime_type": "image/png", "image_size": resolution}
    if aspect:
        response_format["aspect_ratio"] = aspect
    if args.background and not args.layers:
        response_format["background"] = args.background  # layers: leave 'auto' so layer_0 stays opaque

    kwargs = {"model": args.model, "input": blocks, "response_format": response_format}
    thinking = args.thinking or ("high" if (args.layers or getattr(args, "depth", None)) else None)
    if thinking:
        kwargs["generation_config"] = {"thinking_level": thinking}

    interaction = client.interactions.create(**kwargs)
    images = []
    for step in interaction.steps or []:
        if getattr(step, "type", None) != "model_output":
            continue
        for block in step.content or []:
            btype = getattr(block, "type", None)
            if btype == "image" and block.data:
                data = block.data
                images.append(base64.b64decode(data) if isinstance(data, str) else data)
            elif btype == "text" and getattr(block, "text", None):
                print(f"Model response: {block.text}")
    return images


def main():
    parser = argparse.ArgumentParser(description=f"Generate/edit images with Nano Banana 3 ({DEFAULT_MODEL}, Interactions API)")
    parser.add_argument("--prompt", "-p", help="Image description / edit instructions (optional with --layers / --depth)")
    parser.add_argument("--filename", "-f", required=True, help="Output filename (e.g., sunset-mountains.png)")
    parser.add_argument("--input-image", "-i", action="append", dest="input_images", metavar="IMAGE",
                        help="Input image path(s). Repeat up to 14 times.")
    parser.add_argument("--resolution", "-r", choices=RESOLUTIONS, default=None,
                        help="Output resolution: 1K (default), 2K, 4K, 8K (8K: Nano Banana 3 only)")
    parser.add_argument("--aspect-ratio", "-a", default=None,
                        help="Aspect ratio, e.g. 1:1, 16:9, 9:16, 3:4, 21:9, 4:1, 8:1 (default: model decides / source match for --layers)")
    parser.add_argument("--background", "-b", choices=["auto", "transparent", "opaque"], default=None,
                        help="NB3 only: 'transparent' = RGBA PNG with alpha channel; 'opaque' forces a background")
    parser.add_argument("--layers", "-l", type=int, choices=range(3, 7), metavar="N", default=None,
                        help="NB3 only: decompose the input image into N (3-6) registered full-canvas PNG layers")
    parser.add_argument("--layer-desc", action="append", dest="layer_descs", metavar="TEXT",
                        help="Describe each layer (farthest first). Repeat N times; layer 1 = inpainted background.")
    parser.add_argument("--parallax", action="store_true",
                        help="After --layers, also write <name>_parallax.gif and <name>_parallax.html (offline)")
    parser.add_argument("--depth", "-d", choices=sorted(DEPTH_PROMPTS), default=None,
                        help="Return a depth map of the single -i image: 'scene' (grayscale, white=near), "
                             "'sticker' (height map), 'metric' (official rainbow metres). Feed to animate_25d.py")
    parser.add_argument("--thinking", "-t", choices=["minimal", "medium", "high"], default=None,
                        help="Thinking level (default: medium; 'high' auto-selected for --layers / --depth)")
    parser.add_argument("--flatten", action="store_true",
                        help="Flatten any alpha onto white (old behaviour; default keeps transparency)")
    parser.add_argument("--api-key", "-k", help="Gemini API key (overrides GEMINI_API_KEY env var)")
    parser.add_argument("--model", "-m", default=DEFAULT_MODEL,
                        help=f"Interactions-API image model (default: {DEFAULT_MODEL}); for older models use generate_image.py")
    args = parser.parse_args()

    input_paths = args.input_images or []
    if len(input_paths) > 14:
        sys.exit(f"Error: Too many input images ({len(input_paths)}). Maximum is 14.")
    if args.layers and args.depth:
        sys.exit("Error: choose either --layers or --depth, not both.")
    if (args.layers or args.depth) and len(input_paths) != 1:
        sys.exit("Error: --layers / --depth need exactly one input image (-i source.png).")
    if args.layer_descs and args.layers and len(args.layer_descs) != args.layers:
        sys.exit(f"Error: got {len(args.layer_descs)} --layer-desc for --layers {args.layers}.")
    if args.parallax and not args.layers:
        sys.exit("Error: --parallax requires --layers N.")
    if args.depth and args.background:
        sys.exit("Error: --background makes no sense with --depth (depth maps are opaque grayscale/rainbow PNGs).")
    if args.depth:
        prompt = DEPTH_PROMPTS[args.depth] + (f" Extra guidance: {args.prompt}" if args.prompt else "")
    else:
        prompt = args.prompt or (build_layers_prompt(args.layers, args.layer_descs) if args.layers else None)
    if not prompt:
        sys.exit("Error: --prompt is required (unless using --layers or --depth).")
    if args.layers and args.prompt and "decompose" not in args.prompt.lower():
        prompt = build_layers_prompt(args.layers, args.layer_descs) + " Extra guidance: " + args.prompt

    api_key = get_api_key(args.api_key)
    if not api_key:
        print("Error: No API key provided. Use --api-key or set GEMINI_API_KEY.", file=sys.stderr)
        sys.exit(1)

    from google import genai
    from PIL import Image as PILImage

    # Output path (Lobby patch: NANOBANANA_OUTPUT_FOLDER)
    filename = args.filename if args.filename.lower().endswith(".png") else args.filename + ".png"
    output_folder = os.environ.get("NANOBANANA_OUTPUT_FOLDER", "nano_banana/")
    if output_folder and not os.path.isabs(filename):
        Path(output_folder).mkdir(parents=True, exist_ok=True)
        filename = os.path.join(output_folder, filename)
    output_path = Path(filename)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    max_input_dim, aspect = 0, args.aspect_ratio
    for p in input_paths:
        try:
            with PILImage.open(p) as img:
                w, h = img.size
            print(f"Loaded input image: {p} ({w}x{h})")
            max_input_dim = max(max_input_dim, w, h)
            if (args.layers or args.depth) and not aspect:
                aspect = closest_aspect_ratio(w, h)
        except Exception as e:  # noqa: BLE001
            sys.exit(f"Error loading input image '{p}': {e}")

    resolution, is_auto = choose_output_resolution(args.resolution, max_input_dim, bool(input_paths))
    if is_auto:
        print(f"Auto-detected resolution: {resolution} (from max input dimension {max_input_dim})")

    if args.depth:
        mode = f"{args.depth} depth map"
    else:
        mode = f"{args.layers}-layer decomposition" if args.layers else ("editing" if input_paths else "generation")
    extra = f", background={args.background}" if args.background else ""
    print(f"🍌 {args.model}: {mode} at {resolution}{extra} ...")

    try:
        client = genai.Client(api_key=api_key, http_options={"api_version": "v1beta", "timeout": 600_000})
        images = run_nb3(client, args, input_paths, prompt, resolution, aspect)
    except Exception as e:  # noqa: BLE001
        print(f"Error generating image: {e}", file=sys.stderr)
        sys.exit(1)

    if not images:
        print("Error: No image was generated in the response.", file=sys.stderr)
        sys.exit(1)

    saved = []
    for path, data in zip(output_paths(output_path, len(images)), images):
        info = save_image_bytes(data, path, keep_alpha=not args.flatten)
        saved.append(path)
        print(f"\nImage saved: {path.resolve()}  [{info}]")
        print(f"MEDIA: {path.resolve()}")

    if args.parallax and len(saved) > 1:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from make_parallax import build_frames, write_html

        layers = [PILImage.open(p).convert("RGBA") for p in saved]
        base = layers[0].size
        layers = [lay if lay.size == base else lay.resize(base) for lay in layers]
        if base[0] > 720:
            r = 720 / base[0]
            layers = [lay.resize((720, int(base[1] * r))) for lay in layers]
        frames = build_frames(layers, amplitude=28, frames=48, zoom=0.06)
        gif = output_path.with_name(f"{output_path.stem}_parallax.gif")
        frames[0].save(gif, save_all=True, append_images=frames[1:], duration=42, loop=0, optimize=True)
        html = output_path.with_name(f"{output_path.stem}_parallax.html")
        write_html(saved, html, amplitude=36)
        print(f"\nParallax GIF: {gif.resolve()}\nMEDIA: {gif.resolve()}\nParallax HTML: {html.resolve()}")

    if args.depth in ("scene", "sticker") and saved:
        here = Path(__file__).resolve().parent
        print(f"\n💡 2.5D animation (offline): uv run {here / 'animate_25d.py'} {args.depth} "
              f"{input_paths[0]} {saved[0]} -o {output_path.with_suffix('')}_25d")


if __name__ == "__main__":
    main()
