---
name: codeveloping-slides-with-gemini
description: >-
  (💛) Live human-AI co-development workflow for Google Slides decks with Gemini: asynchronous
  comment-bot protocol (👀 read receipts, surgical in-place edits preserving anchors, 1600x900
  visual verification, 🤖 replies, effect-only RESOLVE), bright Cutie Pixar full-bleed metaphor
  art direction (open pastel left zone + floating punchline, zero dark glass boxes), Dual (X,Y)
  chronological anchors (fixed [YEAR] pill + piecewise bottom timeline bar), pixel-locked 2-slide
  reveals, Teal exercise boundary ribbons, garish #FFFF00 A/B Option pills, public /viewform QR
  hygiene, and Harbor-ready EVAL benchmarks.
compatibility: "gemini-cli, antigravity, claude-code"
metadata:
  author: "Riccardo Carlesso"
  version: "1.1.2"
  tags: "slides, google-slides, co-development, comments, cron-watcher, cutie-pixar, timeline, harbor, evals"
  changelog: "references/CHANGELOG.md"
---

# Co-Developing Slides with Gemini (`codeveloping-slides-with-gemini`) 📽️👀🧸🤖

This skill defines the battle-tested **human-AI live co-development loop** for building, rehearsing, and polishing live **Google Slides** decks together without ever colliding with the speaker's manual edits.

> **Companion Skills (Zero Duplication):**
> - Static editorial typography, `1..N+1` canonical spine, semantic traffic-light colors, and `HRTT.md` study guide rules live in **`presentation-that-riccardo-likes`**.
> - Tri-Engine diagram selection (`NanoBanana Pro` vs deterministic `2x` Retina SVG vs HiDPI multi-tab code cards) lives in **`slide-diagram-router`**.
> - This skill owns the **live Google Slides collaboration loop**, the **Cutie Pixar WOW art-direction recipe**, **navigational & reveal mechanics**, and the **Harbor-ready evaluation suite (`$SKILL_DIR/EVAL.md` & `$SKILL_DIR/evals/harbor/`)**.

---

## 1. 👀 -> 🛠️ -> 🖼️ -> 🤖 Asynchronous Google Slides Comment-Bot Protocol

Once a Google Slides deck enters live review or rehearsal, **the live Google Slides presentation is the 100% Source of Truth (SOT)**. Never run full-deck `--reset` or batch-overwrite generators that wipe manual edits or orphan comment anchors.

### 1.1 Single-Account Identity Convention
Often both the human speaker and the AI agent post under the **same Google account**. Enforce strict syntactic disambiguation:
- **Read receipt**: exact string `"👀"`.
- **Agent reply**: MUST start with `"🤖 "` (e.g., `"🤖 Updated Slide 40 in-place..."`).
- **Human instruction**: any comment head or reply that is **not** `"👀"` and does **not** contain `"🤖"`.

### 1.2 The 5-Step Comment Action State Machine
For every newly detected human comment or follow-up reply:
1. **Immediate Read Receipt (`👀`)**: Post a reply `"👀"` right away so the speaker sees the comment is queued while continuing rehearsal.
2. **Exact Anchor Discovery (Never Guess!)**:
   - Inspect the Drive API comment `anchor` metadata (`pageObjectId` / `shapeId`) and read the target slide fresh (`read_slide_page` + `read_slide_page_thumbnail` at `LARGE` `1600x900`) BEFORE crafting edits.
   - Maintain **single-writer discipline**: only ONE agent/worker mutates the live deck at a time.
3. **Surgical In-Place Mutation (Preserve Anchors!)**:
   - Modify text/styles in-place (`deleteText` + `insertText` + `updateTextStyle`) and swap visuals via 2-pass `replaceImage` whenever possible.
   - If a complex element must be replaced by native shapes, **tuck the original anchored shape to `1x1 PT` transparent/hidden** rather than deleting its `objectId`, keeping the Drive comment anchor intact.
   - **Never overwrite manual human edits** (e.g. speaker-chosen agendas, custom stickers/stamps, manually tweaked titles).
4. **Mandatory `1600x900` Visual Verification Gate**:
   - After every edit, fetch the `LARGE` (`1600x900`) thumbnail and visually inspect it with image reading before replying.
   - Check: zero 3-line text overflow, zero overlapping pills/stamps, zero stretched aspect ratios, zero blurry/upscaled images (verify `size` holds true rendered `PT`/`EMU` dimensions at `scaleX ≈ 1, scaleY ≈ 1` — never a tiny `size` inflated by `scaleX >> 2`; see `references/deck-mechanics.md` §6), and crisp footer contrast on dark/colored dividers.
   - Mirror verified PNGs + clickable `#slide=id.<OBJECT_ID>` deep links into a live side-pane review document (`TMP_REVIEW.md`).
5. **Effect-Only Resolution (`RESOLVE` vs Keep `OPEN`)**:
   - **Clear in-deck fix applied & verified**: Reply starting with `"🤖 "` summarizing the exact change, log verbatim in local `DECISIONS.md` (straight ASCII quotes), and **`RESOLVE`** the thread.
   - **Ambiguous / needs design choice**: Reply starting with `"🤖 "` with a crisp 1–2 line question and leave **`OPEN`**.
   - **Downstream deliverable or post-event memo** (e.g., `TODO(after event)`, `JFYI`, *"add to another deck / build demo app"*): Log verbatim in `DECISIONS.md` (and `TODO.md`), reply starting with `"🤖 "` confirming where it is tracked, and leave **`OPEN`** until the downstream deliverable actually ships!

### 1.3 Live Scheduled Watch Loop (`Human Comments -> */5m Poll -> 👀 WIP Lock -> GSlides Action`)
The real magic of co-developing slides is **zero-friction asynchronous flow**: the speaker walks through Google Slides dropping comments naturally, while a scheduled watcher polls every **3-5 minutes**, immediately replies **`👀`**, and actions every change directly in Google Slides a few minutes later!

See **`$SKILL_DIR/references/comment-bot-loop.md`** for the exact `schedule` prompt templates, `30-min` WIP-lock code, zero-popup pure-MCP polling pattern, and a copy-pasteable project **`GEMINI.md` / `AGENTS.md` drop-in block**. Core loop rules:
1. **3-Tier Cadence**:
   - **Live Commenting Sprint**: `*/3 * * * *` or `*/5 * * * *` (`MaxIterations: 12-20`, ~1 hour while speaker is actively commenting).
   - **Rehearsal / Overnight Sweep**: `*/15 * * * *` or `*/30 * * * *` (bounded `MaxIterations` auto-expiring at showtime).
   - **Standby Watch (`T-7d -> T-2d`)**: `0 * * * *` (cancel immediately after the talk!).
2. **`30-Min` WIP Lock & Stale-Lock Recovery**:
   - If latest post contains **`"🤖"`**: **SKIP** (bot already replied; waiting for human!).
   - If latest post is **`"👀"`** posted **`< 30 min` ago**: **SKIP** (active WIP lock — prevents duplicate edits across overlapping `*/3` or `*/5` ticks!).
   - If latest post is **`"👀"`** posted **`>= 30 min` ago**: **RECOVER** and complete the edit **without** posting a duplicate `"👀"`.
   - Otherwise (new human comment or fresh human follow-up after `"🤖 "`): immediately post **`"👀"`**, then execute §1.2!
3. **Zero-Popup Pure-MCP Heartbeat (Unattended / Overnight Safety)**:
   - Never invoke ad-hoc shell scripts (`run_command`) for routine comment polling — they stall unattended crons on approval prompts.
   - Poll via pure-MCP `read_presentation` with `commentsIncluded: true` and minimal `fields: ["comments.commentId", "comments.status"]` (or Drive `read_file_content(includeComments=true)`). On `0` open actionable comments, emit one quiet status line and exit immediately.
   - If a comment asks *"I don't understand X / explain Y"*, append a self-contained English `## <Topic>` chapter to `HRTT.md` (and rebuild `HRTT.pdf` if present).
4. **Zero-Collision Multi-Agent Handoff**:
   - If another active worker owns the target slide range (`working` state), still post `"👀"` immediately as read receipt, then hand off `(commentId, slideObjectId, verbatim text)` to the owning worker rather than racing `update_presentation`.

---

## 2. 🧸✨ The Bright "Cutie Pixar" Full-Bleed Visual Style

For **WOW / Intuition / Punchline** slides, replace dreary dark sci-fi templates and 50%-width dark glass boxes (`GLASS_CAPSULE`) with **bright, sunlit, cute 3D Pixar-style literal metaphors**.

See **`$SKILL_DIR/references/cutie-visual-style.md`** for exact prompt templates, palette tokens, and the companion transparent RGBA micro-icon recipe. Core invariants:
1. **Asymmetric Open-Left Canvas (`40-45%` Left Airy Zone | `55-60%` Right Action)**:
   - Seamless warm ivory/cream (`#FAF4E8 -> #FFFDF9`) or soft sky (`#EEF6FF -> #F8FBFF`) gradient filling `100%` of the `16:9` slide (`1600x900`).
   - Keep the **Left `40-45%` completely uncluttered** so dark native typography floats directly over the image with zero box behind it.
2. **Literal, Playful Character Metaphor**:
   - Cast a cute, expressive white-and-blue rounded AI robot literally acting out the technical concept (e.g., graduation robot daydreaming a rainbow unicorn castle for LLM hallucination; yellow-harness robot dizzy behind a mountain of scrolls with a glowing golden key while a happy twin holds 3 tidy cards for Context Rot; 3 robots in glowing glass cloud-bubbles serving coffee-sipping humans below for Managed Cloud Agents).
3. **Zero Baked Text + Minimal Floating Typography**:
   - Generate the artwork with **ZERO baked text/letters** (unless deliberate crisp 1–2 word props verified by eye like `PRD.json` / `while true`).
   - Float **ONLY 1 bold native punchline (`24-28pt Google Sans Bold`, `#0F172A`) + AT MOST 1 short plain sentence (`12.5-14pt`, `#334155`, `<= 14 words`)** directly on the open left zone. **Zero dark box, zero ALL-CAPS eyebrow, zero bottom chip.**
4. **Companion Transparent RGBA Micro-Icons (`256x256`)**:
   - For historical eras (Pyramids, Napoleon hat, Moon landing) and lab badges (bubbling Teal flask), use uniform Deep-Navy (`#1B365D`) bold rounded line art + duotone Gold/Blue/Teal fills with exterior flood-fill alpha knockout (interior white highlights stay opaque, zero white fringe on `#FFF7ED` or `#F0FDFA`).

---

## 3. 🧭🎬 Signature Deck Mechanics & Navigational Polish

See **`$SKILL_DIR/references/deck-mechanics.md`** for exact EMU/point geometry and formulas. High-leverage patterns distilled from live multi-hour talks:

1. **Dual `(X, Y)` Chronological Anchors**:
   - **Top-Right Fixed `[YEAR]` Pill** (`x=596pt, y=10pt, w=88pt, h=22pt`, color-matched to chapter) + **Piecewise Non-Linear Bottom Timeline Bar** (`y=366pt`, `x=36..684pt`) with a crisp milestone needle dot.
   - Use **piecewise scale segments** (e.g., `1943-2012` slow decades = `45%` width; `2012-2027` modern explosion = `55%` width) so 70 years of history and 4 explosive recent years both remain visually legible!
2. **Pixel-Locked 2-Slide Comedic / Conceptual Reveals**:
   - Duplicate Slide `A` -> Slide `B` and lock shared visual anchors (character photo, card container, timeline bar) to **exact identical EMU coordinates** while morphing only the headline and left stack (e.g., *"You know THIS: Pizza as a Service (IaaS/PaaS/SaaS)"* -> *"...but you might NOT know THIS: RAG as a Service!"*).
3. **Unmistakable Multi-Slide Exercise Boundary Signaling**:
   - Tag every slide belonging to an embedded group exercise with a **`4pt` full-width Teal top ribbon (`x=0, y=0, w=720pt, h=4pt`, `#14B8A6`)** + a top-right **Teal Lab Flask corner pill (`EXERCISE 1/N .. N/N`)** + a closing bridge whisper on `N/N`.
   - On the very next slide after the exercise ends, **remove the Teal ribbon completely** and flash a contrasting **Blue `BEYOND THE LAB`** corner pill — zero extra transition slides required!
4. **Non-Destructive A/B Option Pills (`#FFFF00`) & `N+1` Slides Cemetery**:
   - Never delete or overwrite a good candidate slide when proposing an alternative. Place candidates side-by-side tagged with an intentionally garish pure neon-yellow **`#FFFF00`** (`rgb(1,1,0)`) pill with `1.5pt` `#000000` border and bold `#000000` text (`Option 1: ...` / `Option 2: ...`). Park runner-ups (`isSkipped: true`) behind the pitch-black **Slides Cemetery**.
5. **Active-Only Footer Resync & Public-Safe Form QR**:
   - After any insert/delete/skip change, resync footers (`01/N .. N/N`) **strictly across non-skipped (`isSkipped != true`) stage slides**, matching footer text color (`#FFFFFF` vs `#202124` vs `#94A3B8`) to each slide's background luminance.
   - For feedback forms on the Thank-You slide, **ALWAYS** encode and link the verified `HTTP 200` public **`/viewform`** responder URL on the visible slide (chunky `ERROR_CORRECT_M` QR `>= 1/4` slide height), and place the **`/edit`** URL strictly inside **Speaker Notes**!
6. **Zero-Hours Clickable Agenda & Version-Sync Discipline**:
   - When creating an agenda slide for a flexible live talk, omit clock times if requested, link every chapter badge/title via native `pageObjectId` (`underline: false`), and visually distinguish historical narrative from technical/hands-on blocks.
   - Whenever updating live slides before/during an event, track handout/PDF export version parity (e.g., `v1.0.2` vs `v1.0.4`) so localized student handouts never drift silently behind the live deck.

---

## 4. 🧪 Evals & Harbor Benchmark Suite

- **High-Level Evaluation Specification**: `$SKILL_DIR/EVAL.md` (6 zero-leakage EDD scenarios covering every invariant above, with deterministic assertions + rubric criteria).
- **Executable Harbor Tasks (`schema_version = "1.4"`)**: `$SKILL_DIR/evals/harbor/` contains 3 self-contained Docker/pytest Harbor tasks (`comment-bot-triage`, `dual-xy-timeline-and-footers`, `feedback-form-and-cutie-spec`) ready to run with `harbor run -p <task_dir> --agent oracle|gemini-cli|antigravity-cli`.
