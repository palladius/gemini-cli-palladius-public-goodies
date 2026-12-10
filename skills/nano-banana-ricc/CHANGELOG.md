# CHANGELOG for nano-banana-ricc

## 0.9 (2026-12-10)
- 🍌3️⃣ Default model is now `gemini-nano-banana-3` (GA 2026-12-08), called via the Interactions API (`v1beta`); older models still go through `generateContent`.
- 🫥 New `--background auto|transparent|opaque` for native RGBA output. **Fixed a bug**: alpha is now preserved (v0.8 flattened RGBA onto white); `--flatten` restores the old behaviour.
- 🧅 New `--layers N` (3-6) + `--layer-desc` for registered layer decomposition; each layer is saved as `<name>_layer_i.png`.
- 🎞️ New `--parallax` and `scripts/make_parallax.py`: build a parallax GIF/WebP plus a self-contained mouse/tilt HTML page from the layers.
- ➕ `8K` resolution, `--aspect-ratio`, `--thinking minimal|medium|high`.
- 📚 Added `references/nb3-transparency-and-parallax.md` with live-tested timings and prompting rules. 19 pytest unit tests.

## 0.8 (2026-11-06)
- 🔧 Updated default model in `scripts/generate_image.py` from retired `gemini-3-pro-image-preview` to `gemini-3-pro-image` and added `--model` CLI flag.

## 0.7 (2026-05-15)
- 🚚 Added specific instruction to add a Camion emoji if called by Hermes (Ermete Bottazzi).

## 0.6 (2026-05-08)
- 🖼️ Added new pixar demo images to `nano_banana/` folder.

## 0.5 (2026-04-27)
- 🖼️ Added Vegas skyline pixar demo image to `nano_banana/` folder.

## 0.4 (2026-03-22)
- Improve image output path handling with NANOBANANA_OUTPUT_FOLDER.
- Automatically append .png extension.
- nanobanana can infer output filename from prompt.

## 0.3 (2026-03-10)
- Added Riccardo character consistency via assets/riccardo/ images.

## 0.2 (2026-03-10)
- Added emojis and suggestions.

## 0.1 (2026-03-05)
- Initial copy from openclaw skills.
