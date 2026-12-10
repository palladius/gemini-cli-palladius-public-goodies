# Nano Banana 3: transparent backgrounds and parallax

Field notes from live tests of `gemini-nano-banana-3` (GA 8 Dec 2026, **paid tier only**, `v1beta` Interactions API).

## 1. Transparent backgrounds (native RGBA)

```bash
uv run {baseDir}/scripts/generate_image.py -f sticker.png --background transparent -a 1:1 \
  -p "A cute cartoon banana mascot wearing a chef hat, waving, Pixar-style 3D render, crisp silhouette edges, zero white outline, zero outer glow, zero drop shadow"
```

What we measured (10 Dec 2026):

| Test | Time | Result |
| :--- | :---: | :--- |
| 1K 1:1 sticker, `background=transparent` | ~97 s | `1024x1024 RGBA`, alpha 0..255, 76% fully transparent, clean anti-aliased edges, no white fringe on dark backgrounds |

![Transparent sticker composited on a checkerboard and on a dark gradient](nb3-transparent-sticker-demo.jpg)

How it works and what to watch:

- Under the hood this sets `response_format.background = "transparent"` (`"auto"` and `"opaque"` are the other options). `"transparent"` + `image/jpeg` gives HTTP 400.
- **Describe only the subject.** Don't say "white background", "black background", "solid background", or "checkerboard". The model paints those into the RGB pixels or leaves fringes.
- Say `zero drop shadow, zero outer glow, zero white outline`. Otherwise you get a semi-transparent halo.
- For glass, smoke, or soft shadows, describe the alpha behaviour too: "a crystal goblet, semi-transparent in the alpha channel".
- When computing bounding boxes or slicing sprite sheets, count `alpha < 16` as empty. Empty areas can hold trace pixels with alpha 1..5.
- **Editing a transparent PNG keeps its alpha.** Pass it with `-i icon.png --background transparent -p "turn the brass into verdigris copper"`. Use `--background opaque` to drop it onto a new scene instead.
- The old v0.8 script flattened RGBA onto white. v0.9 keeps alpha by default; use `--flatten` to get the old behaviour.

Good uses: slide stickers and mascots, Google Slides overlays (they float over any theme colour), game sprites, product cut-outs, logos.

## 2. Parallax (layer decomposition)

NB3 can split **one image** into **3 to 6 full-canvas, pixel-registered PNG layers** in a single call:

- **Layer 0** is the inpainted background (foreground subjects removed and filled in). It is opaque.
- **Layers 1..N** each hold one depth plane on a transparent RGBA canvas, at its original position and scale.

If you stack them, you get the original image back. If you move them at different speeds, you get parallax.

### Recipe

1. **Generate a parallax-friendly source image** with clear depth planes. Name the planes in the prompt:

   ```bash
   uv run {baseDir}/scripts/generate_image.py -f zurich_src.png -a 16:9 -r 2K \
     -p "Wide cinematic illustration with strong depth separation for a parallax animation: far background = snowy Alps and pastel sunrise sky; midground = Lake Zurich with a white paddle steamer; foreground = a red Zurich tram on the left and a bench with a sleeping orange cat on the right. Clean storybook style, clear non-overlapping silhouettes between planes."
   ```

2. **Decompose it into layers and build the parallax** in one command:

   ```bash
   uv run {baseDir}/scripts/generate_image.py -f zurich.png -i nano_banana/zurich_src.png --layers 4 --parallax -r 2K \
     --layer-desc "the far background: sky, Alps, distant hills, fully inpainted with every foreground object removed" \
     --layer-desc "the lake surface with the paddle steamer" \
     --layer-desc "the promenade railings, flower boxes and tree branches" \
     --layer-desc "the red tram, the bench with the cat, and the foreground flowers"
   ```

   This writes `zurich_layer_0.png` .. `zurich_layer_3.png`, `zurich_parallax.gif` (looping camera pan), and `zurich_parallax.html` (moves with the mouse or phone tilt; self-contained, works offline).

3. **Re-tune the motion** without paying for another API call:

   ```bash
   uv run {baseDir}/scripts/make_parallax.py nano_banana/zurich_layer_*.png -o zurich.webp --amplitude 60 --html zurich.html
   ```

### Measured (10 Dec 2026)

| Step | Time | Result |
| :--- | :---: | :--- |
| 2K 16:9 source scene | ~183 s | `2720x1530` opaque PNG |
| 4-layer decomposition (`thinking=high`) | ~227 s | layer_0 opaque; layers 1-3 RGBA (98% / 73% / 89% transparent); registration is pixel-tight |
| Parallax GIF + HTML (offline) | ~40 s | 720px GIF ~6 MB, self-contained WebP HTML ~0.5 MB |

![Original vs layers vs restacked](nb3-layers-contact-sheet.jpg)

Interactive demo: [nb3-parallax-demo.html](nb3-parallax-demo.html). Open it locally and move the mouse.

**Lessons from this run:**
- The model **merged the lake water into layer 0**, because water is continuous with the background. Only the steamer went to layer 1. Anything continuous ends up in the background plane.
- **Elements you don't name can disappear.** The small tree on the far left was not in any `--layer-desc`, and it vanished from the restacked image. Name every object you care about.

### Tips

- Give one `--layer-desc` per layer, **farthest first**, and make layer 1 the "fully inpainted background". If you omit them, the script uses a generic far-to-near prompt.
- The script sets `thinking_level=high` automatically for `--layers`, because it gives tighter registration. Expect **minutes, not seconds**; the client timeout is 600 s.
- Do **not** combine `--background transparent` with `--layers`: that would make layer 0 transparent too. The script leaves it on `auto` and asks for PNG so layer 0 stays opaque.
- The aspect ratio is matched to the source image automatically.
- Depth planes that overlap heavily (a tree in front of a tram) decompose worse. Design the source image with separated silhouettes.

### Other NB3 tricks worth knowing (not wrapped yet)

- **Depth maps**: ask for a "metric depth map" PNG of an image (dense perception). This gives true 2.5D parallax via displacement, as opposed to the discrete layers above.
- **Object segmentation**: extract one object onto a transparent PNG.
- **Direct upsampling** to 2K, 4K, or 8K, **layered SVG** output, and **hard-mask editing** (white = editable).

Docs: https://ai.google.dev/gemini-api/docs/image-generation#native-alpha-transparency and `#layer-decomposition`.
