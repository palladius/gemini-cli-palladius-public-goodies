#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10.0.0", "numpy", "scipy"]
# ///
"""
Decode a Nano Banana 3 *metric* depth map (official rainbow encoding) into metres.

NB3 prompt (generate_image_nb3.py --depth metric) encodes distance as:
  black 0m, dark red 0.38, red 0.80, orange 1.28, yellow 1.83, yellow-green 2.47, green 3.23,
  aquamarine 4.14, cyan 5.28, sky blue 6.73, blue 8.71, violet 11.6, magenta 16.5, pink 27.4,
  pale pink 50, white = infinity.
We densely sample that piecewise-linear colour curve, then map every pixel to the nearest curve
sample (KD-tree in RGB) and read back its distance. Depth is interpolated in inverse depth (1/m)
so that 'white = infinity' is well defined.

Outputs: <out>.npy (float32 metres, inf allowed), <out>_16bit.png (millimetres, 65535 = >=65m/inf),
         <out>_preview.jpg (false-colour + legend stats).

Usage:
  uv run decode_metric_depth.py depth_rainbow.png -o depth_m
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

# (metres, RGB) anchors; colour names from the NB3 prompt mapped to plain sRGB values
ANCHORS = [
    (0.00, (0, 0, 0)),          # black
    (0.38, (128, 0, 0)),        # dark red
    (0.80, (255, 0, 0)),        # red
    (1.28, (255, 128, 0)),      # orange
    (1.83, (255, 255, 0)),      # yellow
    (2.47, (154, 205, 50)),     # yellow-green
    (3.23, (0, 200, 0)),        # green
    (4.14, (127, 255, 212)),    # aquamarine
    (5.28, (0, 255, 255)),      # cyan
    (6.73, (135, 206, 235)),    # sky blue
    (8.71, (0, 0, 255)),        # blue
    (11.6, (148, 0, 211)),      # violet
    (16.5, (255, 0, 255)),      # magenta
    (27.4, (255, 105, 180)),    # pink
    (50.0, (255, 209, 220)),    # pale pink
    (np.inf, (255, 255, 255)),  # white = infinity
]


def build_lut(samples_per_segment: int = 64):
    cols, inv = [], []
    for (d0, c0), (d1, c1) in zip(ANCHORS[:-1], ANCHORS[1:]):
        i0 = 1.0 / d0 if d0 > 0 else 1e3
        i1 = 0.0 if np.isinf(d1) else 1.0 / d1
        for t in np.linspace(0, 1, samples_per_segment, endpoint=False):
            cols.append(np.array(c0) * (1 - t) + np.array(c1) * t)
            inv.append(i0 * (1 - t) + i1 * t)
    cols.append(np.array(ANCHORS[-1][1]))
    inv.append(0.0)
    return np.array(cols, np.float32), np.array(inv, np.float32)


def decode(rgb: np.ndarray, max_color_dist: float = 90.0):
    cols, inv = build_lut()
    tree = cKDTree(cols)
    flat = rgb.reshape(-1, 3).astype(np.float32)
    dist, idx = tree.query(flat, k=1)
    inv_d = inv[idx]
    with np.errstate(divide="ignore"):
        metres = np.where(inv_d > 0, 1.0 / inv_d, np.inf)
    conf = np.clip(1.0 - dist / max_color_dist, 0, 1)
    return metres.reshape(rgb.shape[:2]).astype(np.float32), conf.reshape(rgb.shape[:2]).astype(np.float32)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rainbow", help="NB3 metric depth PNG (rainbow encoding)")
    ap.add_argument("-o", "--output", required=True, help="output base path")
    a = ap.parse_args()
    rgb = np.asarray(Image.open(a.rainbow).convert("RGB"))
    m, conf = decode(rgb)
    out = Path(a.output)
    np.save(out.with_suffix(".npy"), m)
    mm = np.where(np.isfinite(m), np.clip(m * 1000, 0, 65534), 65535).astype(np.uint16)
    Image.fromarray(mm).save(out.with_name(out.name + "_16bit.png"))
    finite = m[np.isfinite(m)]
    pct = np.percentile(finite, [1, 10, 50, 90, 99]) if finite.size else [np.nan] * 5
    # preview: inverse-depth grayscale (near = white) + stats strip
    inv = np.where(np.isfinite(m), 1.0 / np.maximum(m, 0.05), 0.0)
    g = (np.clip(inv / np.percentile(inv, 99.5), 0, 1) * 255).astype(np.uint8)
    prev = Image.fromarray(g).convert("RGB")
    prev.thumbnail((1280, 1280))
    d = ImageDraw.Draw(prev)
    txt = (f"metres p1={pct[0]:.2f} p10={pct[1]:.2f} p50={pct[2]:.2f} p90={pct[3]:.2f} p99={pct[4]:.1f} | "
           f"inf={np.isinf(m).mean():.0%} | low-confidence={(conf < 0.5).mean():.1%}")
    d.rectangle((0, 0, prev.width, 22), fill=(0, 0, 0))
    d.text((6, 5), txt, fill=(255, 255, 0))
    prev.save(out.with_name(out.name + "_preview.jpg"), quality=88)
    print(txt)
    print(f"saved {out.with_suffix('.npy')}, {out.name}_16bit.png, {out.name}_preview.jpg")


if __name__ == "__main__":
    main()
