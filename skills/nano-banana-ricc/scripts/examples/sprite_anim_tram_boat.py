#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10.0.0", "numpy", "scipy"]
# ///
"""Example: sprite animation from NB3 layer decomposition (zurich_layer_0..3.png).

Boat drifts right-to-left slowly. Tram rides ON THE RAILS: its wheel line is glued to the track line
(through the tram's original position, with the rail slope detected from layer_2), it accelerates towards
the viewer and grows with ground-plane perspective until it is ~2x the bench, then leaves the frame.
Every sprite gets exactly the same camera transform as the layer it stands on (no floating).

Usage: uv run sprite_anim_tram_boat.py <folder-with-zurich_layer_0..3.png>
"""
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("nano_banana")
W_OUT, FPS, SECONDS = 960, 15, 12
N = FPS * SECONDS
PAD = 1.04            # over-scan so the camera drift never shows empty borders
CAM = {"bg": 3, "boat": 5, "mid": 10, "front": 14}   # px of camera drift per plane ("un pelino di parallasse")
HORIZON = 0.47        # y/H of the lake horizon (ground-plane vanishing line) for perspective scaling

L = [Image.open(D / f"zurich_layer_{i}.png").convert("RGBA") for i in range(4)]
W, H = L[0].size
s = W_OUT / W
H_OUT = int(H * s)


def blobs_of(alpha_mask):
    lab, n = ndimage.label(ndimage.binary_dilation(alpha_mask, iterations=6))
    out = []
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        out.append(dict(area=len(xs), x0=xs.min(), x1=xs.max(), y0=ys.min(), y1=ys.max(), k=k))
    return lab, sorted(out, key=lambda b: -b["area"])


# --- 1. split layer_3: tram vs left-front (flowers) vs right-front (bench + cat)
a3 = np.array(L[3])
mask3 = a3[..., 3] >= 16
lab, blobs = blobs_of(mask3)
tram_b = max((b for b in blobs if (b["x0"] + b["x1"]) / 2 < W * 0.5 and b["y1"] - b["y0"] > H * 0.15), key=lambda b: b["area"])
bench_b = max((b for b in blobs if (b["x0"] + b["x1"]) / 2 > W * 0.6), key=lambda b: b["area"])
tram_mask = (lab == tram_b["k"]) & mask3


def masked(arr, keep):
    out = arr.copy()
    out[..., 3] = np.where(keep, arr[..., 3], 0)
    return Image.fromarray(out)


tram = masked(a3, tram_mask).crop((tram_b["x0"], tram_b["y0"], tram_b["x1"] + 1, tram_b["y1"] + 1))
xx = np.arange(W)[None, :].repeat(H, 0)
front_left = masked(a3, mask3 & ~tram_mask & (xx < W * 0.5))    # flowers bottom-left: always nearer than the tram there
front_right = masked(a3, mask3 & ~tram_mask & (xx >= W * 0.5))  # bench + cat: farther than the tram once it gets there

# wheel line = lowest opaque row of the tram sprite (ignore faint antialias); anchor at bottom-centre
ta = np.asarray(tram)[..., 3]
rows = np.nonzero((ta >= 128).sum(1) > ta.shape[1] * 0.15)[0]
wheel_row = rows.max()
ANCHOR_X = tram_b["x0"] + tram.width / 2
ANCHOR_Y = tram_b["y0"] + wheel_row

# --- 2. rail slope from layer_2 (dark thin ridges on the cobblestones, RANSAC on steep-ish lines)
a2 = np.asarray(L[2]).astype(np.float32)
lum = a2[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)
lum[a2[..., 3] < 200] = 255
dark = (ndimage.median_filter(lum, size=(25, 1)) - lum) > 45
pts = []
for x in range(0, int(W * 0.6), 16):
    ys = np.nonzero(dark[int(H * 0.72):, x])[0] + int(H * 0.72)
    for g in np.split(ys, np.nonzero(np.diff(ys) > 3)[0] + 1) if len(ys) else []:
        if 2 <= len(g) <= 25:
            pts.append((x, g.mean()))
pts = np.array(pts)
rng = np.random.default_rng(0)
best = (0, 0.25)
for _ in range(4000):
    a, b = pts[rng.choice(len(pts), 2, replace=False)]
    if abs(b[0] - a[0]) < 300:
        continue
    m = (b[1] - a[1]) / (b[0] - a[0])
    if not 0.2 < m < 0.35:          # rails are steeper than the curb / railing lines
        continue
    q = a[1] - m * a[0]
    n_in = int((np.abs(pts[:, 1] - (m * pts[:, 0] + q)) < 4).sum())
    if n_in > best[0]:
        best = (n_in, m)
SLOPE = best[1]
print(f"tram {tram.size} anchor=({ANCHOR_X:.0f},{ANCHOR_Y:.0f}) | rail slope {SLOPE:.4f} ({best[0]} inliers) | bench w={bench_b['x1'] - bench_b['x0']}")


def rail_y(x):
    return ANCHOR_Y + SLOPE * (x - ANCHOR_X)


def persp(y):
    """Ground-plane perspective: apparent size grows linearly with distance below the horizon."""
    return (y - HORIZON * H) / (ANCHOR_Y - HORIZON * H)


# path: start fully off-screen left, end when the wheels are well below the frame (tram leaving towards us)
bench_w = bench_b["x1"] - bench_b["x0"]
X_START = -0.30 * W
X_END = ANCHOR_X + (1.30 * H - ANCHOR_Y) / SLOPE
print(f"tram scale start {persp(rail_y(X_START)):.2f} -> exit {persp(rail_y(X_END)):.2f}  "
      f"(2x bench reached at scale {2 * bench_w / tram.width:.2f})")
TRAM_T0, TRAM_T1 = 0.08, 0.66


# --- 3. screen mapping identical to the layer the object stands on
def to_screen(x, y, plane, cam):
    X = (x * s - W_OUT / 2) * PAD + W_OUT / 2 - cam * CAM[plane]
    Y = (y * s - H_OUT / 2) * PAD + H_OUT / 2
    return X, Y


def plane_img(img):
    big = img.resize((int(W_OUT * PAD), int(H_OUT * PAD)), Image.LANCZOS)
    return big


def crop_cam(big, plane, cam):
    ox = (big.width - W_OUT) / 2 + cam * CAM[plane]
    oy = (big.height - H_OUT) / 2
    return big.crop((int(round(ox)), int(round(oy)), int(round(ox)) + W_OUT, int(round(oy)) + H_OUT))


bg, mid = plane_img(L[0]), plane_img(L[2])
fl, fr = plane_img(front_left), plane_img(front_right)
a1 = np.asarray(L[1])
ys, xs = np.nonzero(a1[..., 3] >= 16)
boat = L[1].crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
boat_s = boat.resize((int(boat.width * s * PAD), int(boat.height * s * PAD)), Image.LANCZOS)
boat_y = to_screen(0, ys.min(), "boat", 0)[1]


def ease_in_out_accel(u):
    """Rolls in, accelerates towards the viewer (smooth start, no jerk)."""
    return u ** 1.7


frames = []
for f in range(N):
    t = f / N
    cam = math.sin(2 * math.pi * t)
    canvas = crop_cam(bg, "bg", cam).copy()

    span = W_OUT + boat_s.width                      # boat: R -> L, wraps exactly once per loop
    canvas.alpha_composite(boat_s, (int(W_OUT - t * span - cam * CAM["boat"]), int(boat_y)))

    canvas.alpha_composite(crop_cam(mid, "mid", cam))   # rails live here
    canvas.alpha_composite(crop_cam(fr, "front", cam))  # bench + cat (behind the tram when they overlap)

    if TRAM_T0 <= t <= TRAM_T1:
        u = ease_in_out_accel((t - TRAM_T0) / (TRAM_T1 - TRAM_T0))
        x = X_START + (X_END - X_START) * u
        y = rail_y(x)                                   # wheels exactly on the track line
        k = persp(y)
        sw = max(1, int(tram.width * k * s * PAD))
        sh = max(1, int(tram.height * k * s * PAD))
        spr = tram.resize((sw, sh), Image.LANCZOS)
        X, Y = to_screen(x, y, "mid", cam)              # same camera as the rails
        wheel_off = wheel_row / tram.height * sh
        # soft contact shadow on the cobblestones under the wheels
        sh_w, sh_h = int(sw * 0.95), max(4, int(sh * 0.07))
        shadow = Image.new("RGBA", (sh_w + 40, sh_h + 40), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).ellipse((20, 20, 20 + sh_w, 20 + sh_h), fill=(20, 12, 8, 110))
        shadow = shadow.filter(ImageFilter.GaussianBlur(8))
        canvas.alpha_composite(shadow, (int(X - shadow.width / 2), int(Y - shadow.height / 2)))
        canvas.alpha_composite(spr, (int(round(X - sw / 2)), int(round(Y - wheel_off))))

    canvas.alpha_composite(crop_cam(fl, "front", cam))  # foreground flowers stay in front
    frames.append(canvas.convert("RGB"))

frames_dir = D / "anim_frames"
frames_dir.mkdir(exist_ok=True)
for old in frames_dir.glob("f_*.png"):
    old.unlink()
for i, fr_ in enumerate(frames):
    fr_.save(frames_dir / f"f_{i:04d}.png")
mp4 = D / "zurich_tram_boat.mp4"
subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames_dir / "f_%04d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(mp4)], check=True)
gif = D / "zurich_tram_boat.gif"
subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", str(mp4), "-vf",
                "fps=15,scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
                str(gif)], check=True)
# QA: onion-skin of 7 tram positions on one still (wheels must trace the rail) + 4 key frames
keys = [int(N * x) for x in (0.20, 0.36, 0.50, 0.60)]
sheet = Image.new("RGB", (W_OUT * 2, H_OUT * 2))
for j, k in enumerate(keys):
    sheet.paste(frames[k], ((j % 2) * W_OUT, (j // 2) * H_OUT))
sheet.resize((W_OUT, H_OUT)).save(D / "zurich_tram_boat_keys.jpg", quality=85)
onion = frames[0].copy().convert("RGBA")
for j in np.linspace(TRAM_T0 + 0.02, TRAM_T1 - 0.03, 7):
    fr_ = frames[int(j * N)].convert("RGBA")
    onion = Image.blend(onion, fr_, 0.35)
onion.convert("RGB").save(D / "zurich_tram_onion.jpg", quality=85)
print(f"MP4 {mp4} {mp4.stat().st_size / 1e6:.1f}MB | GIF {gif.stat().st_size / 1e6:.1f}MB")
