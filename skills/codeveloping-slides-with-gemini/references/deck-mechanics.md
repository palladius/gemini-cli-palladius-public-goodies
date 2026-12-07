# Signature Google Slides Mechanics & Geometry Reference

Standard widescreen Google Slides canvas: **`720 x 405 PT`** (`9,144,000 x 5,143,500 EMU`, where `1 PT = 12,700 EMU`).

---

## 1. Dual `(X, Y)` Chronological Anchors

Keep the audience oriented in time across long historical or evolutionary decks using two synchronized visual coordinates on every chronological slide:

1. **Top-Right Fixed `[YEAR]` Pill**:
   - Exact slot: **`x = 596 PT`, `y = 10 PT`, `w = 88 PT`, `h = 22 PT`** (`ROUND_RECTANGLE`, `1.2pt` chapter accent border, soft tint fill, `10pt Roboto Mono Bold`, centered).
   - Never collides with the H1 title (keep H1 width `<= 545 PT`).
2. **Bottom Piecewise Non-Linear Timeline Bar (`y = 366 PT`)**:
   - Track span: **`x_start = 36 PT`** to **`x_end = 684 PT`** (`width = 648 PT`), track thickness `2.5 PT` (`#E2E8F0` remaining track + chapter accent color filled track from `x_start` to `x_dot`).
   - Milestone dot: `8 x 8 PT` circle centered on `(x_dot, 366 PT)` in the chapter's accent color.
   - **Why Piecewise Non-Linear?** A linear 84-year axis (`1943 -> 2027`) crushes `2022-2027` into a `6%` sliver! Define monotonically increasing anchor knots `(year_i, x_i)` and linearly interpolate within each segment:

```python
KNOTS = [
    (1943, 36.0),
    (1956, 78.0),
    (1986, 178.0),
    (2012, 288.0),
    (2017, 368.0),
    (2022, 456.0),
    (2027, 684.0),
]

def year_to_x(year: float, knots=KNOTS) -> float:
    if year <= knots[0][0]:
        return knots[0][1]
    if year >= knots[-1][0]:
        return knots[-1][1]
    for (y0, x0), (y1, x1) in zip(knots, knots[1:]):
        if y0 <= year <= y1:
            t = (year - y0) / (y1 - y0)
            return round(x0 + t * (x1 - x0), 1)
    return knots[-1][1]
```

---

## 2. Pixel-Locked 2-Slide Reveals

When comparing a familiar baseline (`Slide A`) with a surprising punchline (`Slide B`):
1. Duplicate `Slide A` -> `Slide B` (or emit both from the exact same coordinate constants).
2. Lock shared elements (e.g., reaction photo on the right, card outer bounds, year pill, bottom timeline bar, footer) to **identical `(translateX, translateY, scaleX, scaleY)` EMU transforms** down to `0 PT` delta.
3. Mutate **only** the headline (`"You know THIS: ..."` -> `"...but you might NOT know THIS: ..."`) and the left content columns. On stage, clicking Next creates an effortless native morph animation with zero jarring layout jump.

---

## 3. Multi-Slide Exercise Boundary Signaling

When embedding a `K`-slide group exercise inside a lecture (so the room never wonders *"are we still in the exercise or back to theory?"*):
- **On every exercise slide (`1/K .. K/K`, plus skipped alt backups)**:
  - Full-width **`4 PT` Teal top ribbon**: `x = 0 PT, y = 0 PT, w = 720 PT, h = 4 PT`, solid `#14B8A6`, no outline.
  - Top-right **Teal Lab Flask Pill** (`#F0FDFA` fill, `1.4 PT` `#0D9488` outline, `#0F766E` `8.5pt Google Sans Bold`, `18x18 PT` transparent flask icon inside):
    - Place at `x = 532 PT, y = 10 PT, w = 152 PT, h = 24 PT` if no year pill exists, OR immediately left of the `[YEAR]` pill (`x = 434 PT, y = 10 PT, w = 154 PT, h = 24 PT`) if `[YEAR]` occupies `x = 596 PT`.
  - On the **final exercise slide (`K/K`)**: add a subtle bottom-right transition chip above the timeline (`Exercise Done -> Next: <Next Section>`).
- **On the very first post-exercise slide**:
  - **ZERO Teal top ribbon** (instant visual reset!).
  - Place a contrasting **Blue Pill** (`#EFF6FF` fill, `1.4 PT` `#2563EB` border, `#1D4ED8` bold text): `BEYOND THE LAB · <TOPIC> 1/2`.

---

## 4. Garish `#FFFF00` A/B Option Pills & Active-Only Footer Sync

- **A/B Option Pill Spec**:
  - `fill = #FFFF00` (`rgb(1.0, 1.0, 0.0)`), `outline = 1.5 PT solid #000000`, `text = 8.5-10pt Google Sans Bold #000000`.
  - Position cleanly at `x = 36 PT, y = 7 PT, h = 17 PT` (above the H1) or left of `[YEAR]` pill so it never overlaps text, yet screams unmistakably during review.
- **Active-Only Footer Resync Rule**:
  - Let `active_slides = [s for s in slides if not s.get("slideProperties", {}).get("isSkipped", False)]`.
  - Stamp `DD Mon YYYY, <Venue>  |  {idx:02d}/{len(active_slides)}` ONLY onto active slides.
  - Match footer text color to slide background luminance:
    - Light canvas (`#FFFFFF`, `#FAFAFA`, pastel): `#94A3B8` (subtle slate).
    - Dark / saturated blue / red / green chapter dividers: `#FFFFFF` (white).
    - Bright yellow chapter dividers (`#FBBC04` / `#F59E0B`): `#202124` (charcoal — never invisible white-on-yellow!).

---

## 5. Public-Safe Feedback Form QR Hygiene

When a speaker shares a Google Form link (`.../forms/d/<ID>/edit`):
1. **NEVER** encode or hyperlink `/edit` on a visible slide or QR code.
2. Resolve the public responder URL via `curl -sL` against `https://docs.google.com/forms/d/<ID>/viewform` and verify `HTTP 200 OK` (no corporate login redirect).
3. Generate the QR with **`ERROR_CORRECT_M`** (`border=3`, high-contrast `#1A73E8` or `#0F172A` on `#FFFFFF`) on the shortest `HTTP 200` / `302->200` `/viewform` URL so QR modules remain chunky and scannable from 15 meters.
4. Place the **`/edit`** URL strictly inside **Speaker Notes** (`- Feedback Form (Speaker EDIT / Responses): https://docs.google.com/forms/d/<ID>/edit`) so the presenter has instant 1-click access to responses without exposing edit links to the room.

---

## 6. Crisp Image Sizing — Never Inflate a Tiny `size` with Large `scaleX`/`scaleY`

Google Slides samples/rasterizes an image against its intrinsic `elementProperties.size` (`width`, `height`) **before** applying `transform.scaleX` / `scaleY`.

- **Anti-pattern (causes severe blur even on `2048px` PNGs):**
  - Setting `size = 14,000 x 6,100 EMU` (`~1.1 x 0.5 PT`) with `scaleX = 400, scaleY = 400`.
  - Visually occupies `5,600,000 x 2,440,000 EMU`, but renders as an unreadable upscaled thumbnail.
- **Mandatory Rule:**
  - Always pass the **true rendered dimensions** in `elementProperties.size` (in `PT` or full `EMU`, e.g., `441 x 192 PT` / `5,600,000 x 2,440,000 EMU`) and keep **`scaleX = 1.0, scaleY = 1.0`**.
- **Diagnostic & Fix Recipe for Blurry Slides:**
  1. Inspect the slide via `read_slide_page` (`fields: ["pageElements.objectId", "pageElements.size", "pageElements.transform", "pageElements.image.contentUrl"]`).
  2. Flag any image where `abs(scaleX) > 2.0` (or `abs(scaleY) > 2.0`) paired with a tiny `size`.
  3. Compute true rendered dimensions `W = size.width * scaleX`, `H = size.height * scaleY`, recreate the image at `(W, H)` with `scaleX = 1, scaleY = 1` at the same `(translateX, translateY)`, restore Z-order (`SEND_TO_BACK` if callout arrows sit on top), and verify with a `LARGE` (`1600x900`) thumbnail.
