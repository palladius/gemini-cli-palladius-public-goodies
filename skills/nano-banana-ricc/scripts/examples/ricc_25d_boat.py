#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10.0.0", "numpy", "scipy"]
# ///
"""Example: 2.5D camera move on a Riccardo scene + a paddle steamer crossing the lake BEHIND him.

NB3 inputs (see references/nb3-guide.md):
  scene_noboat.png   - the scene with the boat inpainted away   (generate_image_nb3.py -i scene.png -p "remove the boat ...")
  depth_noboat.png   - grayscale depth of it, white = near        (generate_image_nb3.py -i scene_noboat.png --depth scene)
  boat_cut.png       - the boat alone on a transparent full canvas (generate_image_nb3.py -i scene.png -b transparent -p "extract ONLY the boat ...")

The boat gets exactly the displacement of the lake plane it floats on (its depth sampled at its waterline), and is
hidden per pixel wherever the warped scene is NEARER than the boat (Riccardo, cup, table, railing) = depth occlusion.

Usage: uv run ricc_25d_boat.py scene_noboat.png depth_noboat.png boat_cut.png -o ricc_boat_25d
"""
import argparse
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from animate_25d import load, warp  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("scene")
ap.add_argument("depth")
ap.add_argument("boat")
ap.add_argument("-o", "--output", required=True)
ap.add_argument("--width", type=int, default=960)
ap.add_argument("--seconds", type=float, default=10)
ap.add_argument("--fps", type=int, default=24)
ap.add_argument("--amp", type=float, default=0.010)
ap.add_argument("--dolly", type=float, default=0.035)
a = ap.parse_args()

src = Image.open(a.scene)
w = a.width
h = int(src.height * w / src.width)
img = load(a.scene, (w, h))
depth = ndimage.gaussian_filter(load(a.depth, (w, h), "L") / 255.0, 1.5)
boat_full = Image.open(a.boat).convert("RGBA").resize((w, h), Image.LANCZOS)
ba = np.asarray(boat_full)
ys, xs = np.nonzero(ba[..., 3] >= 16)
bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
boat = boat_full.crop((bx0, by0, bx1 + 1, by1 + 1))
# depth of the lake plane under the boat: sample the boat-less depth along the waterline
d_boat = float(np.median(depth[min(h - 1, by1 + 2), bx0:bx1 + 1]))
print(f"boat {boat.size} at ({bx0},{by0}), waterline depth {d_boat:.3f}")

n = int(a.seconds * a.fps)
cx, cy = w / 2, h / 2
frames = []
for f in range(n):
    t = f / n
    th = 2 * math.pi * t
    dx = a.amp * w * math.cos(th)
    dy = a.amp * 0.5 * w * math.sin(th)
    zoom = a.dolly * (0.5 - 0.5 * math.cos(th))
    frame = warp(img, depth, dx, dy, zoom)
    wdepth = warp(depth[..., None], depth, dx, dy, zoom)[..., 0]   # depth seen from the moved camera
    # boat: right -> left across the whole frame once per loop, floating on the lake plane at d_boat
    span = w + boat.width
    x_world = (w - t * span)                       # left edge in the original image coordinates
    y_world = by0
    X = x_world + dx * d_boat + (x_world + boat.width / 2 - cx) * zoom * d_boat
    Y = y_world + dy * d_boat + (y_world + boat.height / 2 - cy) * zoom * d_boat
    k = 1 + zoom * d_boat                          # boat scales with its own plane during the dolly
    bs = boat.resize((max(1, int(boat.width * k)), max(1, int(boat.height * k))), Image.LANCZOS)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer.alpha_composite(bs, (int(round(X)), int(round(Y)))) if -bs.width < X < w else None
    la = np.asarray(layer).astype(np.float32)
    visible = (wdepth <= d_boat + 0.03).astype(np.float32)          # depth occlusion: hide behind nearer stuff
    visible = ndimage.gaussian_filter(visible, 0.8)                 # soft edge around Riccardo's silhouette
    alpha = la[..., 3:4] / 255.0 * visible[..., None]
    frame = frame * (1 - alpha) + la[..., :3] * alpha
    frames.append(frame)

m = int(w * 0.03)
frames = [np.clip(fr[m:h - m, m:w - m], 0, 255).astype(np.uint8) for fr in frames]
out = Path(a.output)
tmp = out.parent / f"{out.name}_frames"
tmp.mkdir(parents=True, exist_ok=True)
for i, fr in enumerate(frames):
    Image.fromarray(fr).save(tmp / f"f_{i:04d}.png")
subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", str(tmp / "f_%04d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(out.with_suffix(".mp4"))], check=True)
subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", str(out.with_suffix(".mp4")), "-vf",
                "fps=15,scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
                str(out.with_suffix(".gif"))], check=True)
print(f"saved {out.with_suffix('.mp4')} and {out.with_suffix('.gif')}")
