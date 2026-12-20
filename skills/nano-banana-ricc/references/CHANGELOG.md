# CHANGELOG for nano-banana-ricc

## 0.11.2 (2026-12-20)
- 🪒 Character consistency: Riccardo is ALWAYS clean-shaven (was: only for Pixar/cartoon renders). The beard in the reference photos leaked into every non-cartoon image.

## 0.11.1 (2026-12-14)
- 🐛 `animate_25d.py vertigo --plate`: the subject is now a rigid card by default. Per-pixel subject depth made the head and arms wobble (cup shrank, torso grew). Measured subject change frame 0 → peak: 21.9/255 → 0.00/255. `--no-rigid-subject` restores the old warp.

## 0.11 (2026-12-10)
- 📏 New `scripts/decode_metric_depth.py`: decodes NB3 rainbow metric depth into metres (`.npy`, 16-bit mm PNG, preview with percentiles), with a round-trip unit test on the anchor colours.
- 🎬 New `animate_25d.py vertigo` mode: Hitchcock dolly zoom from metric depth (subject fixed, background looms). `--plate` (NB3 clean plate) + `--matte` (NB3 subject cut-out) add layered rendering with no halos, no edge arcs and no doubled objects. The hidden background depth is filled in inverse depth; subject edges take their interior depth.
- ⛴️ New `examples/ricc_25d_boat.py`: 2.5D camera orbit plus a sprite crossing **behind** the subject, using per-pixel depth occlusion on a boat-less NB3 plate and an NB3 transparent boat cut-out.
- 📚 Guide: metric depth section, Vertigo recipe, and deck-sticker notes (animated WebP keeps real alpha; GIF does not).

## 0.10.1 (2026-12-10)
- 🚋 `examples/sprite_anim_tram_boat.py`: the tram now rides on the rails. It detects the rail line (RANSAC on layer_2), glues the wheel line to it, uses ground-plane perspective scaling and a contact shadow, and shares the rails' camera transform (fixes the "levitating" tram). Correct depth order: flowers in front, bench behind.

## 0.10 (2026-12-10)
- ✂️ **Split into two scripts for backward compatibility.** `scripts/generate_image.py` is restored to the exact v0.8 behaviour (Nano Banana Pro / 2.x via `generateContent`). The new `scripts/generate_image_nb3.py` is Interactions-API-only for `gemini-nano-banana-3`.
- 🗺️ New `--depth scene|sticker|metric` in the NB3 script. Grayscale depth (white = near) and sticker height-map prompts were live-tested; `metric` uses the official rainbow encoding.
- 🎥 New `scripts/animate_25d.py` (offline): 2.5D camera orbit + dolly for scenes; perspective card tilt + specular glint for stickers, with alpha kept in animated WebP.
- 🚋 New `scripts/examples/sprite_anim_tram_boat.py`: layers to sprite animation (the boat drifts, the tram approaches and scales up).
- 📝 Corrected the docs: parallax and 2.5D are **built on top of** NB3 outputs; they are not NB3 features. `references/nb3-guide.md` replaces the old reference doc, with new demos (Riccardo 2.5D, SRExt tilting sticker, tram/boat).
- 🐛 All ffmpeg calls use `-nostdin`; without it they hang in background/agent shells.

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
