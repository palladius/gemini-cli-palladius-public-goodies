#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10.0.0"]
# ///
"""
Build a parallax animation from Nano Banana 3 layer-decomposition PNGs.

Input:  layer_0.png (opaque background, farthest) .. layer_N.png (transparent RGBA, nearest).
Output: an animated GIF (and/or WebP) "camera pan" where nearer layers move more,
        plus an optional self-contained HTML page with mouse/tilt parallax.

Usage:
    uv run make_parallax.py layer_0.png layer_1.png layer_2.png layer_3.png -o parallax.gif
    uv run make_parallax.py nano_banana/scene_layer_*.png -o parallax.gif --html parallax.html --amplitude 40
"""

import argparse
import base64
import math
from pathlib import Path

from PIL import Image


def depth_offsets(n_layers: int, amplitude: float) -> list[float]:
    """Layer 0 (background) moves least, the last (nearest) layer moves `amplitude` pixels."""
    if n_layers <= 1:
        return [0.0] * n_layers
    return [amplitude * (i / (n_layers - 1)) ** 1.2 for i in range(n_layers)]


def build_frames(layers: list[Image.Image], amplitude: float, frames: int, zoom: float) -> list[Image.Image]:
    w, h = layers[0].size
    # Over-scale every layer a bit so edges never reveal empty canvas while panning.
    pad_scale = 1.0 + zoom
    big = [lay.resize((int(w * pad_scale), int(h * pad_scale)), Image.LANCZOS) for lay in layers]
    bw, bh = big[0].size
    ox, oy = (bw - w) / 2, (bh - h) / 2
    offs = depth_offsets(len(layers), amplitude)
    out = []
    for f in range(frames):
        phase = math.sin(2 * math.pi * f / frames)  # smooth ping-pong pan
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 255))
        for lay, off in zip(big, offs):
            dx = int(round(ox + phase * off))
            dy = int(round(oy + phase * off * 0.15))
            canvas.alpha_composite(lay.crop((dx, dy, dx + w, dy + h)))
        out.append(canvas.convert("RGB"))
    return out


def _inline_webp(path: Path, max_width: int) -> str:
    """Downscale + encode a layer as WebP (keeps alpha, ~10-20x smaller than 2K PNG) and base64 it."""
    from io import BytesIO

    im = Image.open(path).convert("RGBA")
    if im.width > max_width:
        im = im.resize((max_width, int(im.height * max_width / im.width)), Image.LANCZOS)
    buf = BytesIO()
    im.save(buf, "WEBP", quality=82, method=6)
    return base64.b64encode(buf.getvalue()).decode()


def write_html(layer_paths: list[Path], html_path: Path, amplitude: float, max_width: int = 1600) -> None:
    """Self-contained mouse-move parallax page (layers inlined as base64 WebP)."""
    imgs = []
    offs = depth_offsets(len(layer_paths), amplitude)
    for p, off in zip(layer_paths, offs):
        data = _inline_webp(p, max_width)
        imgs.append(f'<img class="layer" data-depth="{off:.1f}" src="data:image/webp;base64,{data}">')
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Parallax</title>
<style>
 body{{margin:0;background:#111;display:flex;align-items:center;justify-content:center;height:100vh;overflow:hidden}}
 #stage{{position:relative;width:min(96vw,160vh);aspect-ratio:var(--ar);overflow:hidden;border-radius:12px}}
 .layer{{position:absolute;inset:-4%;width:108%;height:108%;object-fit:cover;transition:transform .08s linear;will-change:transform}}
</style></head><body><div id="stage">{''.join(imgs)}</div>
<script>
const st=document.getElementById('stage');const L=[...document.querySelectorAll('.layer')];
const first=L[0];first.onload=()=>st.style.setProperty('--ar',first.naturalWidth+'/'+first.naturalHeight);
if(first.complete)first.onload();
function move(nx,ny){{L.forEach(l=>{{const d=+l.dataset.depth;l.style.transform=`translate(${{-nx*d}}px,${{-ny*d*0.4}}px)`;}});}}
st.addEventListener('mousemove',e=>{{const r=st.getBoundingClientRect();move((e.clientX-r.left)/r.width*2-1,(e.clientY-r.top)/r.height*2-1);}});
st.addEventListener('mouseleave',()=>move(0,0));
window.addEventListener('deviceorientation',e=>move((e.gamma||0)/30,(e.beta-45||0)/30));
</script></body></html>"""
    html_path.write_text(html, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description="Compose NB3 layers into a parallax GIF/WebP/HTML")
    ap.add_argument("layers", nargs="+", help="Layer PNGs in z-order: background first, nearest last")
    ap.add_argument("-o", "--output", default="parallax.gif", help="Output .gif or .webp")
    ap.add_argument("--html", help="Optional interactive HTML output path")
    ap.add_argument("--amplitude", type=float, default=36.0, help="Max pixel shift of the nearest layer (default 36)")
    ap.add_argument("--frames", type=int, default=48, help="Frames per loop (default 48)")
    ap.add_argument("--fps", type=int, default=24, help="Frames per second (default 24)")
    ap.add_argument("--zoom", type=float, default=0.06, help="Over-scale ratio to hide edges (default 0.06)")
    ap.add_argument("--max-width", type=int, default=720, help="Downscale width for the GIF/WebP (default 720)")
    args = ap.parse_args()

    paths = [Path(p) for p in args.layers]
    layers = [Image.open(p).convert("RGBA") for p in paths]
    base = layers[0].size
    if any(l.size != base for l in layers):
        print("⚠️  Layers have different sizes; resizing all to layer_0 size", base)
        layers = [l.resize(base, Image.LANCZOS) for l in layers]
    if base[0] > args.max_width:
        ratio = args.max_width / base[0]
        layers = [l.resize((args.max_width, int(base[1] * ratio)), Image.LANCZOS) for l in layers]
    amp = args.amplitude

    frames = build_frames(layers, amp, args.frames, args.zoom)
    out = Path(args.output)
    duration = int(1000 / args.fps)
    if out.suffix.lower() == ".webp":
        frames[0].save(out, save_all=True, append_images=frames[1:], duration=duration, loop=0, quality=85)
    else:
        frames[0].save(out, save_all=True, append_images=frames[1:], duration=duration, loop=0, optimize=True)
    print(f"Parallax animation saved: {out.resolve()}")
    print(f"MEDIA: {out.resolve()}")
    if args.html:
        write_html(paths, Path(args.html), args.amplitude)
        print(f"Interactive parallax page: {Path(args.html).resolve()}")


if __name__ == "__main__":
    main()
