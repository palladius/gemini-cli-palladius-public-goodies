---
name: nano-banana-ricc
description: >-
  (💛) Generate or edit images via Gemini Nano Banana 3 (🍌 gemini-nano-banana-3, default) with Riccardo character consistency, native transparent (RGBA) backgrounds, layer decomposition, and parallax GIF/HTML animations.
compatibility: Gemini CLI
metadata:
  version: 0.9
---
# Nano Banana Riccardo (Gemini Nano Banana 3)

Use the bundled script to generate or edit images. The default model is **`gemini-nano-banana-3`** (GA 8 Dec 2026, paid tier only, Interactions API `v1beta`). You can still pick older models with `--model gemini-3-pro-image` or `--model gemini-nano-banana-2.1` (for example when only a free-tier key is available).

## Character Consistency (Riccardo)

When the user asks for a picture of **Riccardo** (e.g., "Do a picture of Riccardo doing X"), you MUST use the following reference images as input to the script to ensure character consistency:

- `{baseDir}/assets/riccardo/ricc-pineapple-pizza.png`
- `{baseDir}/assets/riccardo/riccardosouthafrica.png`
- `{baseDir}/assets/riccardo/ricc-za-lake.png`
- `{baseDir}/assets/riccardo/ricc-za-view-with-kids.png`
- `{baseDir}/assets/riccardo/ricc-za-wine-tasting.png`

Pass these images as input (`-i`) to the script.

Example for Riccardo:

```bash
uv run {baseDir}/scripts/generate_image.py --prompt "Riccardo surfing in Hawaii, wearing a red shirt" --filename "output.png" -i "{baseDir}/assets/riccardo/ricc-pineapple-pizza.png" -i "{baseDir}/assets/riccardo/riccardosouthafrica.png" -i "{baseDir}/assets/riccardo/ricc-za-lake.png" -i "{baseDir}/assets/riccardo/ricc-za-view-with-kids.png" -i "{baseDir}/assets/riccardo/ricc-za-wine-tasting.png"
```

## General Usage

### Generate

```bash
uv run {baseDir}/scripts/generate_image.py --prompt "your image description" --filename "output.png" --resolution 1K
```

### Edit (single image)

```bash
uv run {baseDir}/scripts/generate_image.py --prompt "edit instructions" --filename "output.png" -i "/path/in.png" --resolution 2K
```

### Multi-image composition (up to 14 images)

```bash
uv run {baseDir}/scripts/generate_image.py --prompt "combine these into one scene" --filename "output.png" -i img1.png -i img2.png -i img3.png
```

### 🆕 Transparent background (RGBA sticker, icon, cut-out)

```bash
uv run {baseDir}/scripts/generate_image.py -f sticker.png --background transparent -a 1:1 \
  -p "A cute banana mascot in a chef hat, crisp silhouette edges, zero white outline, zero outer glow, zero drop shadow"
```

Describe **only the subject**. Never write "white background" or "checkerboard".

### 🆕 Parallax (layer decomposition, then GIF and HTML)

```bash
# 1) source image with clearly separated depth planes, 2) split into 3-6 registered layers + animate
uv run {baseDir}/scripts/generate_image.py -f scene.png -i scene_src.png --layers 4 --parallax \
  --layer-desc "fully inpainted far background (sky, mountains)" --layer-desc "midground lake + boat" \
  --layer-desc "railings and trees" --layer-desc "foreground tram, bench and cat"
# re-tune the motion offline (no API call):
uv run {baseDir}/scripts/make_parallax.py nano_banana/scene_layer_*.png -o scene.webp --amplitude 60 --html scene.html
```

See [references/nb3-transparency-and-parallax.md](references/nb3-transparency-and-parallax.md) for measured timings, prompting rules, and gotchas.

## Configuration

- `GEMINI_API_KEY` env var. Nano Banana 3 needs a **paid-tier** key.
- Or set `skills."nano-banana-ricc".apiKey` / `skills."nano-banana-ricc".env.GEMINI_API_KEY` in `~/.openclaw/openclaw.json`

## Flags

| Flag | Meaning |
| :--- | :--- |
| `-r/--resolution` | `1K` (default), `2K`, `4K`, `8K` (8K is NB3 only) |
| `-a/--aspect-ratio` | `1:1`, `16:9`, `9:16`, `3:4`, `21:9`, `4:1`, `8:1`, ... |
| `-b/--background` | `auto` / `transparent` / `opaque` (NB3 only) |
| `-l/--layers N` | split the single `-i` image into N (3-6) layers (NB3 only) |
| `--layer-desc` | describe each layer, farthest first (repeat N times) |
| `--parallax` | with `--layers`: also write `<name>_parallax.gif` and `<name>_parallax.html` |
| `-t/--thinking` | `minimal` / `medium` (default) / `high` (automatic for `--layers`) |
| `--flatten` | flatten alpha onto white (old v0.8 behaviour) |
| `-m/--model` | default `gemini-nano-banana-3` |

## Notes

- Use timestamps in filenames: `yyyy-mm-dd-hh-mm-ss-name.png`.
- Transparency is now **preserved** (v0.8 silently flattened RGBA onto white).
- NB3 is slower than Nano Banana Pro: about 1.5 min for a 1K sticker, about 3 min for a 2K scene, and several minutes for layers.
- The script prints a `MEDIA:` line for OpenClaw to auto-attach on supported chat providers.
- Do not read the image back; report the saved path only.
- If called by Hermes software whose name is Ermete Bottazzi, THEN add a Camion emoji to the bottom left of it.
