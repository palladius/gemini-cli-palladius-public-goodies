#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10.0.0", "numpy", "scipy"]
# ///
"""Example: sprite animation from NB3 layer decomposition (zurich_layer_0..3.png).
Boat drifts right-to-left slowly; tram runs left-to-right faster and grows as it approaches (ends ~2x the bench).
Usage: uv run sprite_anim_tram_boat.py <folder-with-layers>
"""
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import sys
D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("nano_banana")  # folder with zurich_layer_0..3.png
W_OUT = 960
FPS = 15
SECONDS = 12
N = FPS * SECONDS

L = [Image.open(D / f"zurich_layer_{i}.png").convert("RGBA") for i in range(4)]
W, H = L[0].size

# --- split layer_3 into connected blobs: tram (largest blob in left half) vs the rest (bench, cat, flowers)
a3 = np.array(L[3])
mask = a3[..., 3] >= 16
lab, n = ndimage.label(ndimage.binary_dilation(mask, iterations=6))
blobs = []
for k in range(1, n + 1):
    ys, xs = np.nonzero(lab == k)
    blobs.append((len(xs), xs.min(), xs.max(), ys.min(), ys.max(), k))
blobs.sort(reverse=True)
print("layer_3 blobs (area, x0, x1, y0, y1):", [b[:5] for b in blobs[:5]])
left = [b for b in blobs if (b[1] + b[2]) / 2 < W * 0.5 and (b[4] - b[3]) > H * 0.15]
tram_b = max(left, key=lambda b: b[0])
tram_mask = (lab == tram_b[5]) & mask
tram_rgba = a3.copy()
tram_rgba[..., 3] = np.where(tram_mask, a3[..., 3], 0)
rest_rgba = a3.copy()
rest_rgba[..., 3] = np.where(tram_mask, 0, a3[..., 3])
x0, x1, y0, y1 = tram_b[1:5]
tram = Image.fromarray(tram_rgba).crop((x0, y0, x1 + 1, y1 + 1))
rest = Image.fromarray(rest_rgba)
tram.save(D / "sprite_tram.png")
rest.save(D / "sprite_bench_rest.png")

# boat sprite from layer_1
a1 = np.array(L[1])
ys, xs = np.nonzero(a1[..., 3] >= 16)
bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
boat = L[1].crop((bx0, by0, bx1 + 1, by1 + 1))
boat.save(D / "sprite_boat.png")

# bench width (largest blob in right half) to size the tram (user: tram ~2x the bench)
right = [b for b in blobs if (b[1] + b[2]) / 2 > W * 0.6]
bench_w = max(right, key=lambda b: b[0])
bench_w = bench_w[2] - bench_w[1]
print(f"tram {tram.size}, boat {boat.size}, bench width {bench_w}px")

# --- scale everything to output size
s = W_OUT / W
H_OUT = int(H * s)
def sc(im, f=1.0):
    return im.resize((max(1, int(im.width * s * f)), max(1, int(im.height * s * f))), Image.LANCZOS)

PAD = 1.04  # overscan for the gentle camera drift
bg = sc(L[0], PAD)
mid = sc(L[2], PAD)          # railings, cobblestones, tree
front = sc(rest, PAD)        # bench + cat + flowers
boat_s = sc(boat)
tram_end_scale = (2.0 * bench_w) / tram.width   # final tram = 2x bench width
tram_start_scale = tram_end_scale * 0.35
print(f"tram scale {tram_start_scale:.2f} -> {tram_end_scale:.2f} (x original)")

boat_y = int(by0 * s)
# tram path (bottom-left corner of the sprite): enters off-screen left on the promenade (small),
# rolls right along the cobblestones growing as it approaches, exits off-screen right (big)
tram_start_xy = (-0.22 * W_OUT, 0.815 * H_OUT)
tram_end_xy = (1.02 * W_OUT, 1.10 * H_OUT)
TRAM_T0, TRAM_T1 = 0.10, 0.62                    # tram crosses in ~6s of the 12s loop, boat takes all 12s


def ease_in(t):
    return t ** 1.6


def crop_cam(img, dx, dy):
    ox = (img.width - W_OUT) / 2 + dx
    oy = (img.height - H_OUT) / 2 + dy
    return img.crop((int(ox), int(oy), int(ox) + W_OUT, int(oy) + H_OUT))


frames = []
for f in range(N):
    t = f / N
    cam = math.sin(2 * math.pi * t)          # "un pelino di parallasse"
    canvas = crop_cam(bg, cam * 3, 0).copy()

    # boat: right -> left, wraps around in exactly one loop (seamless)
    span = W_OUT + boat_s.width
    bx = int(W_OUT - t * span + cam * 6)
    canvas.alpha_composite(boat_s, (bx, boat_y))

    canvas.alpha_composite(crop_cam(mid, cam * 10, 0))
    canvas.alpha_composite(crop_cam(front, cam * 14, 0))

    # tram: left -> right, faster, grows as it approaches (perspective)
    if TRAM_T0 <= t <= TRAM_T1:
        u = (t - TRAM_T0) / (TRAM_T1 - TRAM_T0)
        e = ease_in(u)
        k = tram_start_scale + (tram_end_scale - tram_start_scale) * e
        tw = sc(tram, k)
        x = tram_start_xy[0] + (tram_end_xy[0] - tram_start_xy[0]) * e + cam * 16
        yb = tram_start_xy[1] + (tram_end_xy[1] - tram_start_xy[1]) * e
        canvas.alpha_composite(tw, (int(x), int(yb - tw.height)))
    frames.append(canvas.convert("RGB"))

frames_dir = D / "anim_frames"
frames_dir.mkdir(exist_ok=True)
for i, fr in enumerate(frames):
    fr.save(frames_dir / f"f_{i:04d}.png")
mp4 = D / "zurich_tram_boat.mp4"
subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames_dir / "f_%04d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(mp4)], check=True)
gif = D / "zurich_tram_boat.gif"
subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", str(mp4), "-vf",
                "fps=15,scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
                str(gif)], check=True)
# contact sheet of 4 key frames
keys = [int(N * x) for x in (0.14, 0.30, 0.45, 0.56)]
strip = Image.new("RGB", (W_OUT * 2, H_OUT * 2))
for j, k in enumerate(keys):
    strip.paste(frames[k], ((j % 2) * W_OUT, (j // 2) * H_OUT))
strip.resize((W_OUT, H_OUT)).save(D / "zurich_tram_boat_keys.jpg", quality=85)
print(f"MP4 {mp4} {mp4.stat().st_size/1e6:.1f}MB | GIF {gif} {gif.stat().st_size/1e6:.1f}MB")
