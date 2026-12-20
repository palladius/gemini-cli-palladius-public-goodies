---
name: nano-banana-ricc
description: >-
  (💛) Generate or edit images with Gemini Nano Banana 3 (🍌 gemini-nano-banana-3: transparent RGBA stickers, layer decomposition, depth maps, 8K) or legacy Nano Banana Pro/2.x, with Riccardo character consistency, plus offline 2.5D, parallax and sprite animations built from NB3 outputs.
compatibility: Gemini CLI
metadata:
  version: 0.11.2
  changelog: "references/CHANGELOG.md"
---
# Nano Banana Riccardo (Nano Banana 3 + legacy)

There are two independent scripts, so that old workflows stay backward compatible:

| Script | Model / API | Use for |
| :--- | :--- | :--- |
| `{baseDir}/scripts/generate_image_nb3.py` | **`gemini-nano-banana-3`** via Interactions API (`v1beta`), **paid tier** | default for new work: transparency, layers, depth maps, 8K |
| `{baseDir}/scripts/generate_image.py` | `gemini-3-pro-image` (Nano Banana Pro) / `gemini-nano-banana-2.1` via `generateContent` | unchanged since v0.8; free-tier keys; existing automations (OpenClaw, Hermes) |

> **NB3 native abilities:** transparent background, layer decomposition, depth/height maps, 8K.
> **Built offline on top of them (not NB3 features):** parallax, 2.5D motion, sprite animation (`make_parallax.py`, `animate_25d.py`, `examples/`).

## Character Consistency (Riccardo)

When the user asks for a picture of **Riccardo** (e.g., "Do a picture of Riccardo doing X"), you MUST use the following reference images as input to the script to ensure character consistency:

- `{baseDir}/assets/riccardo/ricc-pineapple-pizza.png`
- `{baseDir}/assets/riccardo/riccardosouthafrica.png`
- `{baseDir}/assets/riccardo/ricc-za-lake.png`
- `{baseDir}/assets/riccardo/ricc-za-view-with-kids.png`
- `{baseDir}/assets/riccardo/ricc-za-wine-tasting.png`

Pass these images as input (`-i`) to the script (works with both scripts).

**🪒 NO BEARD, ALWAYS:** Riccardo is **clean-shaven** in every style (photo, fantasy, Pixar, cartoon, 3D). Some reference photos show a beard, so the model copies it unless told otherwise: **every** Riccardo prompt MUST include "strictly clean-shaven, zero beard, zero moustache, zero stubble". Hair: thick dark-brown salt-and-pepper (brizzolato), never white.

```bash
uv run {baseDir}/scripts/generate_image_nb3.py --prompt "Riccardo surfing in Hawaii, wearing a red shirt" --filename "output.png" -i "{baseDir}/assets/riccardo/ricc-pineapple-pizza.png" -i "{baseDir}/assets/riccardo/riccardosouthafrica.png" -i "{baseDir}/assets/riccardo/ricc-za-lake.png" -i "{baseDir}/assets/riccardo/ricc-za-view-with-kids.png" -i "{baseDir}/assets/riccardo/ricc-za-wine-tasting.png"
```

## Nano Banana 3 (`generate_image_nb3.py`)

```bash
# generate / edit / compose (up to 14 inputs)
uv run {baseDir}/scripts/generate_image_nb3.py -p "your image description" -f output.png -r 2K -a 16:9
# 🫥 transparent sticker / icon / logo -> die-cut sticker
uv run {baseDir}/scripts/generate_image_nb3.py -f sticker.png --background transparent -a 1:1 -p "subject only, zero drop shadow, zero outer glow"
# 🧅 layer decomposition (+ optional offline parallax)
uv run {baseDir}/scripts/generate_image_nb3.py -f scene.png -i src.png --layers 4 --layer-desc "..." (x4) --parallax
# 🗺️ depth map (scene = grayscale white-near; sticker = height map; metric = official rainbow metres)
uv run {baseDir}/scripts/generate_image_nb3.py -f depth.png -i src.png --depth scene
```

| Flag | Meaning |
| :--- | :--- |
| `-r` | `1K` (default), `2K`, `4K`, `8K` |
| `-a` | `1:1`, `16:9`, `9:16`, `3:4`, `21:9`, `4:1`, `8:1`, ... (auto-matched to the source for `--layers` / `--depth`) |
| `-b` | `auto` / `transparent` / `opaque` |
| `-l N` + `--layer-desc` | 3-6 registered layers; name every object, farthest first |
| `-d` | `scene` / `sticker` / `metric` depth map |
| `-t` | `minimal` / `medium` / `high` (automatic `high` for layers and depth) |
| `--flatten` | flatten alpha onto white |

## Offline animation (no API calls)

```bash
uv run {baseDir}/scripts/animate_25d.py scene   img.png depth.png  -o out_25d          # 2.5D camera orbit -> .mp4 .webp .gif
uv run {baseDir}/scripts/animate_25d.py sticker sticker.png height.png -o sticker_25d --width 512 --frames 48   # tilt + glint, alpha kept in .webp
uv run {baseDir}/scripts/decode_metric_depth.py rainbow.png -o depth_m                         # NB3 --depth metric -> metres (.npy)
uv run {baseDir}/scripts/animate_25d.py vertigo img.png depth_m.npy --plate plate.png --matte person.png -o vertigo   # Hitchcock dolly zoom (NB3 clean plate + NB3 subject cut-out)
uv run {baseDir}/scripts/examples/ricc_25d_boat.py noboat.png noboat_depth.png boat_cut.png -o out  # 2.5D orbit + boat passing BEHIND the subject
uv run {baseDir}/scripts/make_parallax.py nano_banana/scene_layer_*.png -o scene.webp --html scene.html
uv run {baseDir}/scripts/examples/sprite_anim_tram_boat.py nano_banana/   # layers -> moving, scaling sprites
```

📚 **Read [references/nb3-guide.md](references/nb3-guide.md)** before NB3 work. It covers live-tested timings, prompt rules, depth encodings, the layer gotchas (continuous surfaces merge into the background; unnamed objects vanish), and demos.

## Legacy (`generate_image.py`, unchanged)

```bash
uv run {baseDir}/scripts/generate_image.py --prompt "your image description" --filename "output.png" --resolution 1K
uv run {baseDir}/scripts/generate_image.py --prompt "edit instructions" --filename "output.png" -i "/path/in.png" --resolution 2K
uv run {baseDir}/scripts/generate_image.py --prompt "..." -f out.png --model gemini-nano-banana-2.1   # free-tier friendly
```

Resolutions `1K`/`2K`/`4K`. Note: this script flattens transparency onto white (historic behaviour).

## Configuration

- `GEMINI_API_KEY` env var (NB3 needs a **paid-tier** key).
- Or set `skills."nano-banana-ricc".apiKey` / `skills."nano-banana-ricc".env.GEMINI_API_KEY` in `~/.openclaw/openclaw.json`

## Notes

- NB3 latency varies a lot: 26 s to 4 min per call. Both scripts use long timeouts.
- Use timestamps in filenames: `yyyy-mm-dd-hh-mm-ss-name.png`.
- Both scripts print a `MEDIA:` line for OpenClaw to auto-attach on supported chat providers.
- Do not read the image back; report the saved path only.
- If called by Hermes software whose name is Ermete Bottazzi, THEN add a Camion emoji to the bottom left of it.
