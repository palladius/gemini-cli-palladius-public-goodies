#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=10.0.0", "numpy", "scipy"]
# ///
"""
2.5D renderer from an NB3 depth / height map (offline, no API calls).
NB3 supplies the depth map (generate_image_nb3.py --depth scene|sticker); the motion is computed here.

  scene  : "3D photo" camera orbit + gentle dolly-in, using a grayscale depth map (white = near).
  sticker: RGBA sticker + height map -> tilt + moving specular glint, alpha preserved (animated WebP with transparency).

Usage:
  uv run animate_25d.py scene   ricc_scene.png ricc_depth_gray.png -o ricc_25d
  uv run animate_25d.py sticker srext_sticker.png sticker_depth_gray.png -o srext_25d
"""
import argparse
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


def load(path, size=None, mode="RGB"):
    im = Image.open(path).convert(mode)
    if size and im.size != size:
        im = im.resize(size, Image.LANCZOS)
    return np.asarray(im).astype(np.float32)


def warp(img, depth, dx, dy, zoom, iters=3):
    """Backward warp: out(p) = img(p - disp(src)), where disp grows with depth (near moves more).
    Fixed-point iterations approximate the forward mapping; good for small camera moves."""
    h, w = depth.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, h / 2
    sx, sy = xx.copy(), yy.copy()
    for _ in range(iters):
        d = ndimage.map_coordinates(depth, [sy, sx], order=1, mode="nearest")
        sx = xx - (dx * d + (xx - cx) * zoom * d)
        sy = yy - (dy * d + (yy - cy) * zoom * d)
    chans = [ndimage.map_coordinates(img[..., c], [sy, sx], order=1, mode="nearest") for c in range(img.shape[2])]
    return np.stack(chans, axis=-1)


def perspective_coeffs(src, dst):
    """Coefficients for PIL PERSPECTIVE mapping dst quad -> src quad."""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, dtype=np.float64), np.array(B, dtype=np.float64)).tolist()


def card_tilt(rgba: np.ndarray, rx: float, ry: float, persp: float = 0.9) -> np.ndarray:
    """Rotate a flat card by small angles rx (around X) / ry (around Y), radians, with perspective."""
    h, w = rgba.shape[:2]
    f = w * 1.6 / persp
    pts = []
    for x, y in ((0, 0), (w, 0), (w, h), (0, h)):
        X, Y, Z = x - w / 2, y - h / 2, 0.0
        X, Z = X * math.cos(ry) + Z * math.sin(ry), -X * math.sin(ry) + Z * math.cos(ry)
        Y, Z = Y * math.cos(rx) - Z * math.sin(rx), Y * math.sin(rx) + Z * math.cos(rx)
        s = f / (f + Z)
        pts.append((w / 2 + X * s * 0.92, h / 2 + Y * s * 0.92))
    im = Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA")
    out = im.transform((w, h), Image.PERSPECTIVE, perspective_coeffs([(0, 0), (w, 0), (w, h), (0, h)], pts),
                       Image.BICUBIC, fillcolor=(0, 0, 0, 0))
    return np.asarray(out).astype(np.float32)


def save_video(frames, out_base: Path, fps: int, alpha: bool):
    pil = [Image.fromarray(np.clip(f, 0, 255).astype(np.uint8), "RGBA" if alpha else "RGB") for f in frames]
    webp = out_base.with_suffix(".webp")
    pil[0].save(webp, save_all=True, append_images=pil[1:], duration=int(1000 / fps), loop=0, quality=85, method=4)
    gif = out_base.with_suffix(".gif")
    if alpha:  # GIF has no partial alpha: composite on a brand-ish backdrop
        bg = Image.new("RGBA", pil[0].size, (30, 60, 110, 255))
        g = [Image.alpha_composite(bg, p).convert("RGB") for p in pil]
    else:
        g = [p for p in pil]
    g = [x.resize((min(720, x.width), int(x.height * min(720, x.width) / x.width)), Image.LANCZOS) for x in g]
    g[0].save(gif, save_all=True, append_images=g[1:], duration=int(1000 / fps), loop=0, optimize=True)
    outs = [webp, gif]
    if not alpha:
        tmp = out_base.parent / f"{out_base.name}_frames"
        tmp.mkdir(exist_ok=True)
        for i, p in enumerate(pil):
            p.save(tmp / f"f_{i:04d}.png")
        mp4 = out_base.with_suffix(".mp4")
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(tmp / "f_%04d.png"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(mp4)], check=True)
        outs.append(mp4)
    for o in outs:
        print(f"saved {o} ({o.stat().st_size / 1e6:.1f} MB)")


def scene(args):
    im = Image.open(args.image).convert("RGB")
    w = args.width
    h = int(im.height * w / im.width)
    img = load(args.image, (w, h))
    depth = load(args.depth, (w, h), "L") / 255.0
    depth = ndimage.gaussian_filter(depth, 1.5)  # soften edges -> fewer tearing artifacts
    frames = []
    n = args.frames
    for f in range(n):
        t = f / n
        th = 2 * math.pi * t
        dx = args.amp * w * math.cos(th)
        dy = args.amp * 0.5 * w * math.sin(th)
        zoom = args.dolly * (0.5 - 0.5 * math.cos(th))  # dolly in & out once per loop
        frames.append(warp(img, depth, dx, dy, zoom))
    # overscan crop so warped borders never show
    m = int(w * 0.03)
    frames = [fr[m:h - m, m:w - m] for fr in frames]
    save_video(frames, Path(args.output), args.fps, alpha=False)


def sticker(args):
    im = Image.open(args.image).convert("RGBA")
    s = args.width
    img = load(args.image, (s, s), "RGBA")
    hmap = load(args.depth, (s, s), "L") / 255.0
    hmap = ndimage.gaussian_filter(hmap, 1.0)
    # surface normals from the height map, for a moving specular glint
    gy, gx = np.gradient(hmap * args.relief)
    nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
    nx, ny = -gx * nz, -gy * nz
    frames = []
    n = args.frames
    for f in range(n):
        t = f / n
        th = 2 * math.pi * t
        tilt_x, tilt_y = math.cos(th), math.sin(th) * 0.6
        out = warp(img, hmap, args.amp * s * tilt_x, args.amp * s * tilt_y, 0.0)
        # light orbits opposite to the tilt -> glossy highlight sweeps across the extruded tubes
        lx, ly, lz = -tilt_x * 0.7, -tilt_y * 0.7, 0.7
        ln = math.sqrt(lx * lx + ly * ly + lz * lz)
        ndotl = np.clip((nx * lx + ny * ly + nz * lz) / ln, 0, 1)
        nwarp = warp(ndotl[..., None], hmap, args.amp * s * tilt_x, args.amp * s * tilt_y, 0.0)[..., 0]
        spec = np.power(nwarp, 24) * args.gloss
        rgb = out[..., :3] * (0.88 + 0.12 * nwarp[..., None]) + 255 * spec[..., None]
        frame = np.dstack([np.clip(rgb, 0, 255), out[..., 3]])
        frames.append(card_tilt(frame, rx=math.radians(args.tilt) * tilt_y, ry=math.radians(args.tilt) * tilt_x))
    save_video(frames, Path(args.output), args.fps, alpha=True)


def vertigo_factor(Z, d_s, t):
    """Dolly-zoom magnification for a pixel at metric depth Z when the camera dollies by t metres towards the
    subject (t < 0 = backwards) while the focal length compensates so the subject at d_s keeps its size."""
    Zc = np.maximum(Z, abs(t) + 0.05) if t > 0 else Z
    return ((d_s - t) / d_s) * (Zc / (Zc - t))


def vertigo_warp(img, Z, d_s, t, iters=4):
    """Backward-warp img (H,W,C) by the dolly-zoom magnification of its metric depth Z."""
    h, w = Z.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, h / 2
    sx_, sy_ = xx.copy(), yy.copy()
    for _ in range(iters):
        z = ndimage.map_coordinates(Z, [sy_, sx_], order=1, mode="nearest")
        k = vertigo_factor(z, d_s, t)
        sx_ = cx + (xx - cx) / k
        sy_ = cy + (yy - cy) / k
    return np.stack([ndimage.map_coordinates(img[..., c], [sy_, sx_], order=1, mode="nearest")
                     for c in range(img.shape[2])], axis=-1)


def vertigo(args):
    """'Vertigo' / 'Jaws' dolly zoom from a METRIC depth map (.npy in metres, e.g. from decode_metric_depth.py).

    With --plate (the same scene with the subject inpainted away, e.g. via NB3) the subject and the background
    are warped as separate layers, which removes the halos/tearing at the subject silhouette."""
    im = Image.open(args.image).convert("RGB")
    w = args.width
    h = int(im.height * w / im.width)
    img = load(args.image, (w, h))
    Zfull = np.load(args.depth) if str(args.depth).endswith(".npy") else (
        np.asarray(Image.open(args.depth)).astype(np.float32) / 1000.0)  # 16-bit PNG in millimetres
    Zfull = np.where(np.isfinite(Zfull) & (Zfull < 60), Zfull, 1e4).astype(np.float32)
    Z = np.asarray(Image.fromarray(Zfull).resize((w, h), Image.BILINEAR))
    Z = ndimage.median_filter(Z, size=5)
    if args.subject:
        sx, sy = (float(v) for v in args.subject.split(","))
        patch = Z[int(sy * h) - 4:int(sy * h) + 4, int(sx * w) - 4:int(sx * w) + 4]
        d_s = float(np.median(patch))
    else:
        d_s = float(np.percentile(Z, 15))
    T = args.travel * d_s
    print(f"subject distance d_s = {d_s:.2f} m, dolly travel up to {T:.2f} m (background x{vertigo_factor(1e4, d_s, -T):.2f})")
    layered = bool(args.plate)
    if layered:
        near = args.near or 1.3 * d_s
        plate = load(args.plate, (w, h))
        if args.matte:
            # best: NB3 object segmentation of the subject (RGBA cut-out, full canvas, same framing)
            ma = load(args.matte, (w, h), "RGBA")[..., 3] / 255.0
            fg = ndimage.binary_fill_holes(ma >= 0.5)
            matte_alpha = ma
        else:
            matte_alpha = None
        # subject layer = the solid blob nearer than `near` that contains the subject point (just the person);
        # laptop / table / railing stay in the plate WITH their true depth, so nothing gets doubled
        fg_all = ndimage.binary_opening(Z <= near, iterations=max(2, w // 160))
        lab, nlab = ndimage.label(fg_all)
        if matte_alpha is not None:
            pass
        elif args.subject and nlab:
            sx, sy = (float(v) for v in args.subject.split(","))
            k_sub = lab[min(h - 1, int(sy * h)), min(w - 1, int(sx * w))]
            fg = (lab == k_sub) if k_sub else fg_all
        elif nlab:
            areas = ndimage.sum(fg_all, lab, index=np.arange(1, nlab + 1))
            fg = lab == (1 + int(np.argmax(areas)))
        else:
            fg = fg_all
        fg = ndimage.binary_fill_holes(fg)
        fill = ndimage.binary_dilation(fg, iterations=max(2, w // 320))  # behind the person: unknown -> fill
        alpha = (matte_alpha if matte_alpha is not None else ndimage.gaussian_filter(fg.astype(np.float32), 1.2))[..., None]
        # background depth under the subject: smooth fill in INVERSE depth (sky = 0, mountains ~0) via normalized
        # convolution, so the plate warp has no seams where the fill would jump between far planes
        inv = np.where(fill, 0.0, 1.0 / np.maximum(Z, 0.05)).astype(np.float32)
        wgt = (~fill).astype(np.float32)
        sig = max(8.0, w / 60)
        inv_fill = ndimage.gaussian_filter(inv, sig) / np.maximum(ndimage.gaussian_filter(wgt, sig), 1e-4)
        inv_bg = np.where(fill, inv_fill, inv)
        Zbg = 1.0 / np.maximum(ndimage.gaussian_filter(inv_bg, 2), 1e-4)
        # subject depth: edge pixels carry interpolated (wrong) depths that fly outward as an arc during the zoom,
        # so give every subject pixel the depth of the nearby subject INTERIOR (normalized convolution on an eroded core)
        core = ndimage.binary_erosion(fg, iterations=max(2, w // 240)).astype(np.float32)
        sig_fg = max(3.0, w / 240)
        wcore = ndimage.gaussian_filter(core, sig_fg)
        Zfg = ndimage.gaussian_filter(Z * core, sig_fg) / np.maximum(wcore, 1e-4)
        fallback = float(np.median(Z[core > 0])) if core.any() else d_s
        Zfg = np.where(wcore < 0.05, fallback, Zfg)
        Zfg = np.where(core > 0, Z, Zfg)
        Zfg = np.clip(Zfg, 0.05, 3.0 * d_s if matte_alpha is not None else near)
        fg_rgba = np.concatenate([img, alpha * 255.0], axis=-1)
        print(f"layered vertigo: subject layer {fg.mean():.0%} of the frame, plate-filled depth {fill.mean():.0%}")
    frames = []
    n = args.frames
    for f in range(n):
        u = 0.5 - 0.5 * math.cos(2 * math.pi * f / n)       # 0 -> 1 -> 0, smooth
        t = -T * u                                          # dolly OUT + zoom IN: background looms, subject fixed
        if not layered:
            frames.append(vertigo_warp(img, Z, d_s, t))
            continue
        bgf = vertigo_warp(plate, Zbg, d_s, t)
        # rigid subject (default): the whole person is ONE card at d_s -> magnification exactly 1, so head, arms
        # and cup never deform against each other (per-pixel subject depth made the cup shrink and the torso grow)
        fgf = fg_rgba if args.rigid_subject else vertigo_warp(fg_rgba, Zfg, d_s, t)
        a = np.clip(fgf[..., 3:4] / 255.0, 0, 1)
        frames.append(bgf * (1 - a) + fgf[..., :3] * a)
    save_video(frames, Path(args.output), args.fps, alpha=False)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["scene", "sticker", "vertigo"])
    ap.add_argument("image")
    ap.add_argument("depth", help="grayscale depth/height map from NB3 (white = near / raised); "
                                  "for 'vertigo': metric depth .npy (metres) or 16-bit PNG (mm) from decode_metric_depth.py")
    ap.add_argument("-o", "--output", required=True, help="output base path (writes .webp, .gif, and .mp4 for scenes)")
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--frames", type=int, default=72)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--amp", type=float, default=0.012, help="camera shift as a fraction of width (scene) / tilt (sticker)")
    ap.add_argument("--dolly", type=float, default=0.04, help="scene: dolly-in strength")
    ap.add_argument("--relief", type=float, default=40.0, help="sticker: height-map relief for normals")
    ap.add_argument("--gloss", type=float, default=0.55, help="sticker: specular strength")
    ap.add_argument("--tilt", type=float, default=14.0, help="sticker: max card tilt in degrees (0 = no perspective tilt)")
    ap.add_argument("--subject", help="vertigo: subject point as 'x,y' fractions (default: 15th percentile depth)")
    ap.add_argument("--travel", type=float, default=0.45, help="vertigo: max dolly-out distance as a fraction of d_s")
    ap.add_argument("--plate", help="vertigo: clean plate = same scene with the subject removed (NB3 inpaint) -> no halos")
    ap.add_argument("--near", type=float, default=None, help="vertigo+plate: metres; the subject blob is nearer than this (default 1.3*d_s)")
    ap.add_argument("--no-rigid-subject", dest="rigid_subject", action="store_false",
                    help="vertigo+plate: warp the subject with its own per-pixel depth (default: rigid card, no deformation)")
    ap.add_argument("--matte", help="vertigo+plate: RGBA cut-out of the subject (NB3 -b transparent 'extract ONLY the man ...'); its alpha is the subject mask")
    a = ap.parse_args()
    if a.mode == "scene":
        scene(a)
    elif a.mode == "vertigo":
        vertigo(a)
    else:
        sticker(a)


if __name__ == "__main__":
    main()
