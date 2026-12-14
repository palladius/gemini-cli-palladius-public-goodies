# Nano Banana 3: what it does natively vs. what we build on top

Field notes from live tests of `gemini-nano-banana-3` (GA 8 Dec 2026, **paid tier only**, Interactions API `v1beta`), run on 10 Dec 2026.

> [!IMPORTANT]
> **Native NB3 abilities:** transparent RGBA output, layer decomposition, depth/height maps, object segmentation, 8K, and layered SVG.
> **Not NB3 abilities:** parallax, 2.5D motion, and sprite animation. Those are computed offline by our scripts from NB3's outputs. NB3 supplies the building blocks; the motion comes from us.

| Script | What it does | API? |
| :--- | :--- | :---: |
| `scripts/generate_image_nb3.py` | NB3 generate/edit, `--background transparent`, `--layers N`, `--depth scene\|sticker\|metric`, 8K | ✅ NB3 |
| `scripts/generate_image.py` | legacy Nano Banana Pro / 2.x via `generateContent`, **unchanged since v0.8** | ✅ legacy |
| `scripts/make_parallax.py` | layers → parallax GIF/WebP + mouse/tilt HTML | offline |
| `scripts/animate_25d.py` | depth map → 2.5D camera orbit (`scene`), card tilt + glint (`sticker`, alpha kept), dolly zoom (`vertigo`, metric depth) | offline |
| `scripts/decode_metric_depth.py` | NB3 rainbow metric depth → metres (`.npy`, 16-bit mm PNG, preview) | offline |
| `scripts/examples/ricc_25d_boat.py` | 2.5D orbit + a boat crossing **behind** the subject (depth occlusion) | offline |
| `scripts/examples/sprite_anim_tram_boat.py` | layers → sprite animation (objects move along paths and scale with distance) | offline |

## 1. Transparent background (native)

```bash
uv run {baseDir}/scripts/generate_image_nb3.py -f sticker.png --background transparent -a 1:1 \
  -p "A cute cartoon banana mascot in a chef hat, waving, Pixar-style 3D render, crisp silhouette edges, zero white outline, zero outer glow, zero drop shadow"
```

![Transparent sticker composited on a checkerboard and on a dark gradient](nb3-transparent-sticker-demo.jpg)

**Logo to die-cut sticker** (input image + `--background transparent`): NB3 kept the SRExt dragon, the Grossmünster skyline and the `SRExt` lettering **exactly**. It turned the lines into extruded glossy tubes with a white vinyl border. Result: 2048², 42% transparent, in 26 s.

- Describe only the subject. Never write "white background" or "checkerboard"; the model paints them into the pixels.
- Say `zero drop shadow, zero outer glow, zero white outline`, otherwise you get halos.
- When computing bounding boxes or sprite crops, count `alpha < 16` as empty.
- Editing a transparent PNG keeps its alpha (`-i icon.png --background transparent`).

## 2. Depth / height maps (native), then 2.5D motion (ours)

NB3 returns **pixel-aligned** maps. Its prompt decides the encoding:

| `--depth` | Encoding | Use |
| :--- | :--- | :--- |
| `scene` | grayscale, white = near, black = far | 2.5D camera orbit / dolly (`animate_25d.py scene`) |
| `sticker` | height map: raised = white, flat base = gray, empty = black | card tilt + moving specular glint (`animate_25d.py sticker`) |
| `metric` | official rainbow in metres (black = 0 m … white = ∞) | real distances; needs hue decoding |

![Grayscale vs rainbow depth of the Riccardo scene, and the sticker height map](nb3-depth-maps.jpg)

The grayscale prompt is **not** documented, but it works well and needs no decoding. Each depth call took 58-84 s with `thinking=high`.

```bash
# Riccardo (5 refs) -> depth -> 2.5D orbit
uv run {baseDir}/scripts/generate_image_nb3.py -f ricc.png -a 16:9 -r 2K -i <5 riccardo refs> -p "Pixar-style ... strong depth for a 2.5D camera move ..."
uv run {baseDir}/scripts/generate_image_nb3.py -f ricc_depth.png -i nano_banana/ricc.png --depth scene
uv run {baseDir}/scripts/animate_25d.py scene nano_banana/ricc.png nano_banana/ricc_depth.png -o ricc_25d   # .mp4 .webp .gif

# Logo -> transparent sticker -> height map -> tilting sticker (alpha preserved in the .webp)
uv run {baseDir}/scripts/generate_image_nb3.py -f srext.png -i logo.png --background transparent -a 1:1 -r 2K -p "Turn this exact logo into a glossy die-cut vinyl sticker ..."
uv run {baseDir}/scripts/generate_image_nb3.py -f srext_h.png -i nano_banana/srext.png --depth sticker
uv run {baseDir}/scripts/animate_25d.py sticker nano_banana/srext.png nano_banana/srext_h.png -o srext_25d --width 512 --frames 48
```

Demos: [nb3-ricc-25d.mp4](nb3-ricc-25d.mp4), [nb3-srext-sticker-tilt.webp](nb3-srext-sticker-tilt.webp) (transparent animated WebP).

![Sticker tilt key frames](nb3-srext-sticker-tilt-keys.jpg)

Tuning:
- Scene: `--amp` 0.008-0.015 (camera shift as a fraction of width) and `--dolly` 0.03-0.05. Larger values tear edges around thin objects (steam, hair).
- Sticker: `--tilt` 10-16°, `--gloss` 0.5-0.8, `--amp` around 0.006. Keep `--width` ≤ 512 for chat-friendly sizes (alpha WebP grows fast).

## 3. Layer decomposition (native), then parallax or sprite animation (ours)

`--layers N` returns N full-canvas, pixel-registered PNGs: layer 0 is the opaque inpainted background, layers 1..N-1 are RGBA.

```bash
uv run {baseDir}/scripts/generate_image_nb3.py -f zurich.png -i scene.png --layers 4 --parallax -r 2K \
  --layer-desc "far background: sky, Alps, hills, fully inpainted" --layer-desc "lake + paddle steamer" \
  --layer-desc "railings, flower boxes, tree branches" --layer-desc "tram, bench with cat, foreground flowers"
```

![Original vs layers vs restacked](nb3-layers-contact-sheet.jpg)

Lessons:
- **Continuous surfaces merge into layer 0.** The lake water went to the background, and only the steamer was isolated.
- **Anything you don't name can vanish.** An unnamed tree disappeared from every layer.
- Objects that share a layer (tram + bench) can be split offline with connected components on alpha. `sprite_anim_tram_boat.py` does exactly that.

**Sprite animation** (second demo): the boat drifts right to left over 12 s. The tram **rides on the rails**: its wheel line is glued to the track line, which is detected automatically from layer_2 with RANSAC on the dark rail ridges (slope ≈ 0.25). It accelerates towards the viewer, grows with ground-plane perspective (scale ∝ distance below the horizon) to about 2x the bench, and leaves through the bottom-right. A soft contact shadow grounds it. Light parallax drift.

> [!TIP]
> **Anti-levitation rule:** a sprite must get **exactly the same camera transform (over-scan + drift) as the layer it stands on**. v1/v2 gave the tram its own drift (opposite sign) and a hand-drawn straight path, which made it float. Glue it to a detected ground line and share the plane's transform.

![Tram and boat key frames](nb3-sprite-tram-boat-keys.jpg)

Video: [nb3-sprite-tram-boat.mp4](nb3-sprite-tram-boat.mp4).

## 4. Metric depth (native rainbow), then decoding and dolly zoom (ours)

`--depth metric` returns NB3's documented rainbow encoding. `decode_metric_depth.py` turns it into metres: it samples the anchor curve (black 0 m → … → pale pink 50 m → white ∞) in inverse depth and matches every pixel to the nearest colour with a KD-tree.

Measured on the Riccardo scene: face **0.67 m**, cup 0.46 m, laptop 1.0 m, railing 1.4 m, near lake 5.5 m, boat ~22 m, mountains "246 m", sky ∞. Close range is very plausible. Far range saturates (pink/white band), which is harmless for a dolly zoom where the background is effectively at infinity.

```bash
uv run {baseDir}/scripts/generate_image_nb3.py -f d_rainbow.png -i scene.png --depth metric
uv run {baseDir}/scripts/decode_metric_depth.py nano_banana/d_rainbow.png -o depth_m        # depth_m.npy (metres)
# clean plate (subject removed) + subject matte (NB3 segmentation) = artifact-free layered dolly zoom:
uv run {baseDir}/scripts/generate_image_nb3.py -f plate.png -i scene.png -p "Remove the man completely ... change NOTHING else"
uv run {baseDir}/scripts/generate_image_nb3.py -f person.png -i scene.png -b transparent -p "Extract ONLY the man and his cup ... EXACT original position ..."
uv run {baseDir}/scripts/animate_25d.py vertigo scene.png depth_m.npy --plate nano_banana/plate.png --matte nano_banana/person.png --subject 0.34,0.30 -o vertigo
```

**Vertigo** = dolly out + zoom in. Each pixel at depth Z is magnified by `((d_s - t)/d_s) · Z/(Z - t)`, so the subject at d_s stays fixed while the background looms (×1.45 here).

- **Without a plate**, a single-layer warp tears at the 0.67 m → ∞ depth edge and leaves ghost outlines.
- **With `--plate` + `--matte`**, the subject (NB3 cut-out alpha) and the clean plate are warped separately. The background depth hidden behind the subject is filled smoothly in 1/m (no seams). The subject is rendered as a **rigid card** (magnification exactly 1). Warping it with its own per-pixel depth (cup 0.46 m, face 0.67 m, torso ~1 m) made the head and arms deform against each other (user-reported; fixed in v0.11.1: subject change 21.9/255 → 0.00/255). Use `--no-rigid-subject` to get the old behaviour.
- **Getting there took 9 iterations, and each one taught something:**
  - A depth-threshold mask pulls in railing bars, which show up as lines.
  - A plate-difference mask is full of holes, because the plate is not pixel-identical everywhere.
  - A tight depth threshold cuts off the torso.
  - **NB3's own segmentation is the reliable subject mask.**
- **The NB3 clean plate was near pixel-perfect**: removing the boat changed the rest of the image by only 0.75/255 on average.

![Vertigo: start vs peak (subject fixed, Alps and steamer loom)](nb3-ricc-vertigo-keys.jpg)

Demos: [nb3-ricc-vertigo.mp4](nb3-ricc-vertigo.mp4), [nb3-ricc-boat-25d.mp4](nb3-ricc-boat-25d.mp4) (the steamer crosses behind Riccardo; it is hidden per pixel wherever the warped scene is nearer than the boat's waterline depth).

## 5. Stickers for decks (Marp / HTML)

![SRE Plugin tilting sticker over dark, gradient and light backgrounds](nb3-sreplugin-overlay-check.png)

Demo: [nb3-sreplugin-sticker-tilt.webp](nb3-sreplugin-sticker-tilt.webp) (logo → NB3 transparent die-cut sticker → NB3 height map → `animate_25d.py sticker`).

Animated WebP keeps **real alpha**, so a tilting sticker floats over any slide theme in a browser-based deck (Marp, reveal.js). GIF only has 1-bit alpha (fringes), so the GIF fallback is composited on a solid colour. Google Slides accepts GIF/PNG but not animated alpha. Use the static RGBA PNG there, or an MP4 on the theme colour.

## 6. Operational gotchas

- **Latency varies a lot.** The same kind of 1K sticker took 97 s in the morning and 26 s at noon. A 2K scene took 183 s, then 42 s. Four layers took 227 s. Use a 600 s client timeout.
- **NB3 is paid-tier only.** For free keys use `generate_image.py --model gemini-nano-banana-2.1`.
- **Run ffmpeg with `-nostdin`** from agents and background shells. Without it, ffmpeg blocks reading stdin and hangs forever. All scripts here pass it.
- Animated GIFs of 2K content get big (6-17 MB). Prefer MP4 for slides and WebP for transparent stickers.

Docs: https://ai.google.dev/gemini-api/docs/image-generation (`#native-alpha-transparency`, `#layer-decomposition`, `#promptable-dense-visual-perception`).
