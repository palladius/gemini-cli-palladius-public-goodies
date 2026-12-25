## [0.6.78] - 2026-12-25

- 🎨🧊 **`glb-viewer-mcp` (`v1.0.1`)**: Fixed missing PBR textures/colors under strict MCP App CSP (`default-src 'none'`) by forcing `THREE.TextureLoader` instead of `ImageBitmapLoader` (`fetch('blob:...')` was blocked), added procedural PMREM studio environment map for metallic armor/materials, added `--title` / `GLB_VIEWER_TITLE` + automatic `v1.0.1` version suffix in MCP App titles, and added `install_glb_mcp_plugin.sh`.
- 🚀 Synced version to `0.6.78` across all 4 extension/plugin manifests.

## [0.6.77] - 2026-12-24

- 🧊 **Portable GLB 3D Viewer MCP App (`mcp-apps/glb-viewer/` + `skills/glb-viewer-mcp/` + root `mcp_config.json`)**: Refactored the Antigravity-only GLB Visualizer into a standards-based **MCP App (SEP-1865 / `@modelcontextprotocol/ext-apps`)** compatible with Antigravity, Claude Code, Claude Desktop, VS Code, and Cursor, while keeping the legacy sidecar (`sidecars/glb-viewer/`) completely intact. Ships zero-runtime-dependency bundles (`dist/server.mjs` + `dist/app.html` < 1 MB with vendored Three.js r170), exposes `view_glb`, `list_glb_files`, and app-only `load_glb_data` (keeping `CallToolResult` well below the 1 MiB trajectory cap).
- 🚀 Synced version to `0.6.77` across all 4 extension/plugin manifests.

## [0.6.76] - 2026-12-23

- 🇮🇹 **Antigravity UI Theme (`Italia — Pioggia di Pasta`)**: Added gently fluttering, faded vintage Italian flags (`#bandierina`) raining alongside the pasta in `chat-pasta-{light,dark}.svg` and a whisper-soft faded Tricolore top ribbon in `chat-column-pasta-{light,dark}.svg`.
- 🚀 Synced version to `0.6.76` across all 4 extension/plugin manifests.

## [0.6.75] - 2026-12-23

- 🇮🇹🍝 **Antigravity UI Theme (`Italia — Pioggia di Pasta` — Dark & Light)**: Added `themes/italia-pasta-light.json` and `themes/italia-pasta-dark.json` with muted vintage Tricolore (faded green/white/red) WCAG-verified palettes, Nano Banana 3 C.C. "Riccardo eating pasta under pasta rain" Home wallpapers (Light & Dark), and CSS-animated falling pasta Chat SVGs (spaghetti, fusilli, maccheroni, penne, farfalle, basil leaves & cherry tomatoes) under `assets/themes/italia-pasta/`.
- 🚀 Synced version to `0.6.75` across all 4 extension/plugin manifests.

## [0.6.74] - 2026-12-20

- 🪒 **`nano-banana-ricc` (`v0.11.2`)**: Riccardo is **always clean-shaven**, in every style (not only Pixar/cartoon). The reference photos include a beard, so every Riccardo prompt must say "strictly clean-shaven, zero beard, zero moustache, zero stubble". This was why he came out bearded everywhere.
- 🚀 Bumped version to 0.6.74.

## [0.6.73] - 2026-12-19

- 🔡🧹 **`carlessian-justfile` (`v1.1.0`)**: prefer lowercase `justfile` (even if `Justfile` is valid); `clean` must be unattended-safe (no precious outputs) and paired with a read-only `clean-inspect` (optionally via `$GIC/bin/repo-clean-inspect`).
- 🚀 Bumped version to 0.6.73.

## [0.6.72] - 2026-12-15

- 💛 **`gemini-model-selector` (`v0.3.5`)**: Added `gemini-transcribe-1` / `gemini-transcribe-live-1` (Dec 10) and `gemini-4-live` (Dec 2). Fixed the Lyria rows (`lyria-3.5` = full-length songs, 44.1 kHz, text/image input; `lyria-3-clip-preview` = 30s clips). Alerts for Veo (gone from the Gemini API), Imagen 4, Argon → Carbon and Lyria RealTime (both Dec 15), Omni 1.1 → 1.2, and the Jan 12, 2027 Gemini 4 caching price change.
- 🎥 **`veo` (`v0.2.1`)**: Model-status warning. Veo is no longer in the Gemini API; Veo 3.1 GA remains on Gemini Enterprise Agent Platform (Vertex mode); API-key users should use `gemini-omni-1.2-flash`.
- 🚀 Bumped version to 0.6.72.

## [0.6.71] - 2026-12-14

- 🐛 **`nano-banana-ricc` (`v0.11.1`)**: Vertigo dolly zoom keeps the subject rigid (no more wobbling head and arms); demo re-rendered.
- 🚀 Bumped version to 0.6.71.

## [0.6.70] - 2026-12-14

- 📦🛠️ **Per-Skill `references/CHANGELOG.md` Migration (`palladius/pvt-skillume#5`)**: Migrated all 58 per-skill `CHANGELOG.md` files to `references/CHANGELOG.md` with explicit `metadata.changelog: "references/CHANGELOG.md"` in `SKILL.md`, updated `test/validate_skills.py`, and re-enabled `DIR002` in `skill-lint.toml` (zero `DIR002`/`MD019` violations, zero runtime context bloat).
- 🚀 Bumped version to 0.6.70 across all 4 extension/plugin manifests.

## [0.6.69] - 2026-12-10

- 🎬📏 **`nano-banana-ricc` (`v0.11`)**: New `decode_metric_depth.py` (NB3 rainbow depth to metres), an `animate_25d.py vertigo` dolly zoom with layered `--plate`/`--matte` rendering (artifact-free after 9 iterations), `examples/ricc_25d_boat.py` (2.5D orbit plus a boat passing behind the subject via depth occlusion), and the SRE Plugin tilting-sticker demo.
- 🚀 Bumped version to 0.6.69.

## [0.6.68] - 2026-12-10

- 🚋 **`nano-banana-ricc` (`v0.10.1`)**: Tram sprite example now rides on the detected rail line (no more levitating), with perspective scaling, contact shadow and proper depth order.
- 🚀 Bumped version to 0.6.68.

## [0.6.67] - 2026-12-10

- 🍌✂️ **`nano-banana-ricc` (`v0.10`)**: Split into the legacy `generate_image.py` (restored to v0.8, backward compatible) and the new `generate_image_nb3.py` (Interactions API). Added `--depth scene|sticker|metric`, offline `animate_25d.py` (2.5D orbit + transparent sticker tilt/glint), and `examples/sprite_anim_tram_boat.py`. Corrected the docs: parallax/2.5D are built on NB3 outputs, not NB3 features. New `references/nb3-guide.md` with Riccardo 2.5D, SRExt sticker and tram/boat demos.
- 🚀 Bumped version to 0.6.67.

## [0.6.66] - 2026-12-10

- 🍌3️⃣ **`nano-banana-ricc` (`v0.9`)**: Default model is now `gemini-nano-banana-3` (Interactions API `v1beta`). Added `--background transparent` (native RGBA; fixed the old flatten-to-white bug), `--layers N` + `--layer-desc` layer decomposition, `--parallax` plus new `scripts/make_parallax.py` (GIF/WebP + self-contained HTML), `8K`, `--aspect-ratio`, and `--thinking`. Added `references/nb3-transparency-and-parallax.md` with live-tested demos. 19 unit tests.
- 💛 **`gemini-model-selector` (`v0.3.4`)**: Added `gemini-nano-banana-3`, `gemini-4-neon`, `genie-4`, `gemini-4-live-translate`; Argon (Dec 15) and Lyria RealTime (Dec 15) deprecation alerts.
- 🚀 Bumped version to 0.6.66.

## [0.6.65] - 2026-12-07

- 🛠️ Added `skill-lint.toml` (`ignore = ["DIR002", "SEM"]`) to allow per-skill `CHANGELOG.md` files at the skill root (`codeveloping-slides-with-gemini` and sibling skills pass `skill-lint` cleanly with `0` errors).
- 🚀 Bumped version to 0.6.65 across all 4 extension/plugin manifests.

## [0.6.64] - 2026-12-04

- 🧠💃 **`chumbia` (`v1.5.6`)**: Updated Phase 3 (`/learn` Piggyback) routing to distinguish cross-machine chezmoi learnings (`AGENTS_GLOBAL.md`), Git-repo learnings (`<repo>/GEMINI.md` / `AGENTS.md`), and single-host memories (`AGENTS_LOCAL.md`).
- 🚀 Bumped version to 0.6.64 across all 4 extension/plugin manifests.

## [0.6.63] - 2026-12-04

- 🛠️ **`carlessian-justfile` (`v1.0.0`)**: Added new public skill codifying Carlessian `justfile` / `Justfile` conventions — explicit safe `default: @just --list` + `list: default` first, standard AX & `/chumbia` recipes (`list`, `test`, `run`/`deploy`, `clean`), safe `clean` invariants (`*.tfstate*` & agent worktree protection), portable paths (`env_var("HOME")`, `justfile_directory()`), and untracked `justfile.riccardo` overlays via `.git/info/exclude` for upstream repos.
- 🚀 Bumped version to 0.6.63 across all 4 extension/plugin manifests.

## [0.6.62] - 2026-12-03

- 📄🐛 **`antigravity-pdf-viewer` (`v0.1.4`)**: Fixed frontend query param parsing in `scripts/main.mjs` to accept both `?file=` and `?path=` (`params.get('file') || params.get('path') || ''`) so manual `sidecar://pdf-viewer/view.html?path=...` links work identically to auto-intercepted `?file=` links.
- 🚀 Bumped version to 0.6.62 across all 4 extension/plugin manifests.

## [0.6.61] - 2026-12-03

- 🎭 **`marpione` (`v0.2.0`)**: Added `"file_extensions": [".marp", ".marp.md"]` to `scripts/sidecar.json` (`*.marp` 1-click inline Aux Pane open, `*.marp.md` Markdown-friendly + `"Open with -> Marpione Slides"`), accepted both `?file=` / `?path=` and `?conversationId=` in `scripts/main.mjs`, preferred local `marp` binary + `.marp`/`.marp.md` stem/watermark handling in `scripts/marpione.py`, and added `skills/marpione/CHANGELOG.md`.
- 🚀 Bumped version to 0.6.61 across all 4 extension/plugin manifests.

## [0.6.60] - 2026-12-02

- 🎲📜 **`antigravity-dnd-character-viewer` (`v0.1.0`)**: Added zero-NPM 1982 D&D BECMI Character Record Sheet UI Sidecar (`scripts/main.mjs`, `scripts/sidecar.json`, `examples/raistlin.character.json`, `scripts/test_dnd_viewer.sh`, `CHANGELOG.md`) with smoke test and `0` validation warnings.
- 🚀 Bumped version to 0.6.60 across all 4 extension/plugin manifests.

## [0.6.59] - 2026-12-02

- 💛 **All skills (`67/67`)**: Standardized every `SKILL.md` frontmatter `description` to start with `(💛) ` (updated 26 skills that were missing the prefix or used bare `💛` / `(💛🍓)`).
- 🚀 Bumped version to 0.6.59 across all 4 extension/plugin manifests.

## [0.6.58] - 2026-12-02

- 🧹💛 **`codeveloping-slides-with-gemini` (`v1.1.1`)**: Public hygiene polish — replaced personal email with `palladius@users.noreply.github.com` in Harbor `task.toml` manifests, anonymized `"27 Nov 2026, Rotkreuz"` to `"27 Nov 2026, ExampleConf"` in `dual-xy-timeline-and-footers`, updated `EVAL.md` local oracle command to `uv run --with pytest`, and added the skill to `README.md`.
- 🚀 Bumped version to 0.6.58 across all 4 extension/plugin manifests.

## [0.6.57] - 2026-11-30

- 👀⏱️🤖 **`codeveloping-slides-with-gemini` (`v1.1.0`)**: Added **`references/comment-bot-loop.md`** capturing the full scheduled Google Slides comment-bot engine: 3-tier polling cadence (`*/3-5m` live commenting sprint, `*/15-30m` rehearsal/overnight sweep, `0 * * * *` standby), `30-min` `"👀"` WIP-lock & stale-lock recovery (preventing double-edits across overlapping ticks), Zero-Popup Pure-MCP field-filtered heartbeat (`comments.commentId, comments.status`), multi-agent slide-range handoff, ready-to-use `schedule` prompt templates, and a copy-pasteable project `GEMINI.md` / `AGENTS.md` drop-in block. Upgraded Harbor task `comment-bot-triage` to `v1.1.0` (`14/14` oracle assertions passing).
- 🚀 Bumped version to 0.6.57 across all 4 extension/plugin manifests.

## [0.6.56] - 2026-11-30

- ✨📽️🤖 **`codeveloping-slides-with-gemini` (`v1.0.0`)**: New public skill distilling end-to-end live human-agent Google Slides co-development:
  - **Asynchronous Comment-Bot Protocol** (`"👀"` instant read receipt -> surgical `batchUpdate` -> `1600x900` visual QA -> `"🤖 "` reply -> effect-only `RESOLVE` + verbatim `DECISIONS.md` ledger).
  - **Bright "Cutie Pixar" Full-Bleed Visual Style** (`references/cutie-visual-style.md`): `16:9` sunlit pastel open left `40-45%` + literal cute cartoon robot metaphor on right `55-60%`, zero baked text, floating 1-punchline + `<= 14`-word sentence, zero dark `GLASS_CAPSULE` boxes, plus `256x256` RGBA micro-icon floodfill spec.
  - **Signature Deck Mechanics** (`references/deck-mechanics.md`): Dual `(X,Y)` piecewise non-linear chronological timeline (`x=596, y=10` + `y=366`), pixel-locked 2-slide reveals (`0 PT` drift), Teal `4pt` exercise ribbons + Blue `BEYOND THE LAB` reset pills, garish `#FFFF00` A/B Option pills, active-only footer luminance resync, and public `/viewform` QR vs Speaker-Notes `/edit` hygiene.
  - **Eval-Driven Development & Harbor v1.4 Benchmark Suite**: `EVAL.md` (`E01..E06` zero-leakage scenarios + Stage-2 multimodal visual rubric) + `3` executable Harbor `schema_version = "1.4"` tasks (`comment-bot-triage`, `dual-xy-timeline-and-footers`, `feedback-form-and-cutie-spec`) + Docker-free local oracle runner (`12/12` pytest assertions passing).
- 📽️🎓📐 **`presentation-that-riccardo-likes` (`v1.8.0`)**: Added **§20 Help Riccardo Teach This (`HRTT.md`) — Math-Calibrated Speaker Study Guide**: whenever Riccardo flags any concept, acronym, diagram, or milestone as unclear in chat or Google Slides/Docs comments (*"non capisco X"*, *"spiegamelo"*, *"explain Y"*, `#HRTT`, `#TRTT`), logs the verbatim comment in local `DECISIONS.md` and appends a standalone English `## <Topic>` (`H2`) chapter to `HRTT.md` (`3-4` `#parlacomemangi` paragraphs + `3-5` primary/visual links) calibrated to Riccardo's strong Mathematics/Physics/SRE profile while unpacking ML/AI buzzwords and non-Ruby idioms from zero.
- 🚀 Bumped version to 0.6.56 across all 4 extension/plugin manifests.

## [0.6.55] - 2026-11-28

- 💃🚫 **`chumbia` (`v1.5.5`)**: Replaced the fake Antigravity "📦 Archivia Chat" applet (POST to a non-existent `/_sidecar/send-message`, error swallowed, false "Sessione Archiviata") with an honest static Sign-Off Card + manual archive instructions, and added a rule to render it only when all Phase 1 gates pass.
- 🚀 Bumped version to 0.6.55.

## [0.6.54] - 2026-11-23

- 📽️🚦🧩 **`presentation-that-riccardo-likes` (`v1.7.0`)**: Added **§19 Anti-Wall-of-Tabs, Semantic Traffic-Light Colors & "70-Year-Old Mom" Clarity**: splits dense `6-8` tab grids into uniform `1/N..N/N` Card + Visual sequences (with real editable examples like an Enterprise AI Model Inventory table), enforces strict semantic colors (`Red` = danger/broken/banned ONLY, `Green` = safe/fix, `Amber` = regulated/caution, `Blue/Teal` = neutral architecture), bans unexplained 3-letter acronyms (`Zero Data Retention (ZDR)` spelled out on sight), mandates `Month + Year` regulatory dates + clickable primary links, styles code/token identifiers (`sub=alice`, `~/.config`, `0.95^20`) in `Roboto Mono` pills, and enforces `Gemma 4` over deprecated `Gemma 3`.
- 🚀 Bumped version to 0.6.54.

## [0.6.53] - 2026-11-20

- 💃🧭 **`chumbia` (`v1.5.4`)**: Updated Phase 3 (`/learn` Target Routing) to forbid editing chezmoi-managed `~/.gemini/AGENTS.md` / `GEMINI.md` directly and route global learnings to `~/.gemini/carlessian/AGENTS_LOCAL.md`, work-only learnings to `~/.gemini/carlessian/AGENTS_WORK.md`, and repo/skill learnings to the local repo `AGENTS.md` or `SKILL.md`.
- 🔧 Re-aligned `gemini-extension.json` version (fixing `0.6.49` downgrade in `43e28cc`) and bumped all manifests to `0.6.53`. (Maintained by `gc-skillume-bot-v0_2`)

## [0.6.52] - 2026-11-19

- 💃🕺🎺🤖 **`chumbia` (`v1.5.3`)**: Integrated the **Agent Experience (AX) Virtuous Feedback Loop** into Phase 3 (`/learn` Piggyback) and Phase 4 Sign-Off so any end-of-session agent friction (CLI hangs, unbounded outputs, ambiguous multi-path docs, missing `llms.txt` / `AGENTS.md`) is automatically fed back into `carlessian-agent-experience` via `ax_toolkit.py learn` and `/learn [AX]`. (Maintained by `gc-skillume-bot-v0_2`)
- 🚀 Bumped version to 0.6.52.

## [0.6.51] - 2026-11-19

- 📽️🟨 **`presentation-that-riccardo-likes` (`v1.6.1`)**: Updated **§15** A/B Option pill specification from soft pastel yellow (`#FEF9C3`) to intentionally garish pure neon yellow (`#FFFF00` / `rgb(255, 255, 0)`, `1.5pt solid #000000` border, bold `#000000` text) so side-by-side `Option 1` / `Option 2` review badges scream visually during deck review and can never be missed before going on stage.
- 🚀 Bumped version to 0.6.51.

## [0.6.50] - 2026-11-18

- 📰💛 **`publish-to-medium` (`v0.4.0`)**: Hardened `scripts/cdp_medium_draft.py` and `references/medium.md` with focusless `Emulation.setFocusEmulationEnabled` + OS desktop toasts (`--no-notify`), exclusion of Medium's `1*b31hiO4ynbDLRrXWEFF4aQ.png` white skeleton race + `--prefer-local-files`, native `Range`+`Backspace` Graf deletion (eliminating `.remove()` corruption), post-upload `<figcaption>` hydration (`populate_all_figure_captions`), `--expect-account`, `--delete-first`, and complete 2-step `/settings` canonical link + SEO/Topics automation.
- 💃🕺🎺 **`chumbia` (`v1.5.2`)**: Fixed `grep -v '^-'` exit-code-1 trap under `set -euo pipefail` in `scripts/chumbia_audit.sh`.
- 🧹🔒 **OSS Hygiene (`gemini-finops` `v0.0.2` & `justfile`)**: Replaced internal console URL with public `console.cloud.google.com` in `skills/gemini-finops/scripts/apikey_usage.py` and replaced hardcoded absolute home path in `justfile` with `~/`.
- 🚀 Bumped version to 0.6.50.

## [0.6.49] - 2026-11-18

- 💛🚀 **`gemini-model-selector` (`v0.3.3`)**: Self-healed skill with the 2 newly released mid-November 2026 models (`gemini-4-hydrogen` GA `2026-11-12` replacing `gemini-3.8-flash` as default daily driver + `xhigh` thinking, and `gemini-decision-1` `2026-11-11` zero-output-token Decisions API classifier) plus Nov 17 `gemini-3.5-transcribe` voice editing.
- 🚀 Bumped version to 0.6.49.

## [0.6.48] - 2026-11-18

- 📽️🧸 **`presentation-that-riccardo-likes` (`v1.6.0`)**:
  - Added **§18 Anti-Pattern Ban: No "50% Dark Glass-Capsule" Over Moody Sci-Fi Stock — Use Bright Cutie-Cartoon Metaphors + Floating 1-Punchline**: bans 50%-width dark translucent cards (`GLASS_CAPSULE`) with 4 stacked text layers (`eyebrow + title + paragraph + chip`) over dark generic sci-fi backgrounds; mandates bright, cutie, cartoony literal visual metaphors with **1 bold punchline + at most 1 short sentence floating directly over the open zone of the image**.
- 🚀 Bumped version to 0.6.48.

## [0.6.47] - 2026-11-18

- 📽️🪦 **`presentation-that-riccardo-likes` (`v1.5.0`)**:
  - Added **§16 Canonical `1 .. N+1` Deck Spine & Noir "Slides Cemetery"** (`1`: colorful Riccardo Developer Advocate cover; `2`: About Me; `3..N-2`: core slides; `N-1`: Resources + `>= 1/4` QR; `N`: Thank You + LinkedIn/blog/socials + optional Feedback QR; `N+1` hidden `skip: true`: pitch-black **Slides Cemetery** with dark noir Halloween-humorous NanoBanana graveyard art).
  - Added **§17 Native Google Slides Composability ("`N` Native Pieces > `1` Monolithic Image")**: mandates building cards, badges, exponents (`10^5 .. 10^170`), code snippets, and bars from native editable Google Slides shapes rather than locking text inside a single raster PNG.
- 🧭🧩 **`slide-diagram-router` (`v1.1.0`)**: Added the Native-First Google Slides Composability Gate at the top of the router.
- 🚀 Bumped version to 0.6.47.

## [0.6.46] - 2026-11-18

- 🧭🍌📐 **`slide-diagram-router` (`v1.0.0`)**: Added new Tri-Engine Slide Diagram Router skill (`SKILL.md`, `references/nanobanana-lego-prompts.md`, and deterministic `2x` Retina renderer `scripts/render_slide_diagram.py` with automated Headless Chrome DOM font/overflow auditing) routing technical visuals across:
  1. **Engine 1** (`gemini-3-pro-image` "Physical Lego" + `N >= 4` adversarial vision filter) for cloud pipelines blending physical objects (`PDF` pages, `ACL` padlock, `GPU` chip) with cloud blocks;
  2. **Engine 2** (Deterministic `2x` Topological SVG `--mode bipartite`) for `M × N` vs `M + N` multi-icon connector graphs;
  3. **Engine 3** (Custom HiDPI Multi-Tab Contrast Cards `--mode multitab`) for side-by-side `1..4` column comparisons with verbatim monospace `SYSTEM PROMPT`s and JSON.
- 📽️💛 **`presentation-that-riccardo-likes` (`v1.4.0`)**: Added §14 Tri-Engine Diagram Routing cross-reference and §15 **"Creation Is Expensive, Destruction Takes 2 Seconds"** (`#FEF9C3` light-yellow `Option 1` / `Option 2` highlighter badges on side-by-side slides + `skip: true` / Slide Graveyard archival).
- 🚀 Bumped version to 0.6.46.

## [0.6.45] - 2026-11-17

- 🗑️ **`article-creator`**: Removed legacy duplicate `skills/article-creator` from `public-goodies` (consolidated into `private-goodies` `v2.0.0`, while keeping public Medium/LinkedIn staging in `publish-to-medium`).
- 📰💛 **`publish-to-medium` (`v0.3.1`)**: Added automatic **SEO Title**, **SEO Description**, and **5 Topics/Keywords** Story Settings population in `scripts/cdp_medium_draft.py` plus enterprise Chrome DLP file-upload prompt guidance in `references/medium.md`.
- 📰💛 **`publish-to-medium` (`v0.3.0`)**:
  - Added new multi-platform cross-posting skill (`SKILL.md`, `references/medium.md`, `references/linkedin.md`) enforcing a strict Human-in-the-Loop Draft-Only (`NEVER PUBLISH`) gate and bidirectional Canonical URL SEO architecture.
  - Added zero-dependency `scripts/preflight_article.py` validator, offline-cached `scripts/render_blocks.py` (3x Retina Mermaid -> PNG and 300-DPI `pdflatex` / KaTeX math -> PNG), and single-connection WebSocket CDP stager `scripts/cdp_medium_draft.py` (native Blink Copy+Paste auto-uploading remote images + direct `DOM.setFileInputFiles` upload for local PNGs/GIFs + reload persistence verification).
- 🚀 Bumped version to 0.6.45.

## [0.6.44] - 2026-11-15

- 🍓🎮 **`raspberry-pi-game-optimization` (`v0.1.0`)**:
  - Standardized YAML frontmatter using folded strip block scalar (`description: >-`).
  - Added compatibility tags (`Gemini CLI, Antigravity, T3 Code`), metadata version, and single-skill `CHANGELOG.md`.
- 🚀 Bumped version to 0.6.44.

## [0.6.43] - 2026-11-13

- 🏖️ **`git-coding` (`v0.0.5`)**:
  - Updated Mandate #4 (`Push Etiquette`) and Workflow Example to run `autopush-enabled`: when it exits `0` (Relaxx Mode 🏖️), agents automatically `git commit` and `git push` without asking the user for confirmation.
- 🚀 Bumped version to 0.6.43.

## [0.6.42] - 2026-11-13

- 💃🕺🎺 **`chumbia` (`v1.5.1`)**:
  - Added bounded network timeout (`timeout 8 git fetch --prune origin` + `GIT_SSH_COMMAND="ssh -o ConnectTimeout=5"`) in `scripts/chumbia_audit.sh` and `SKILL.md` to prevent multi-minute hangs behind firewalls that block outbound SSH port 22.
  - Switched `scripts/chumbia_applet.html` from `https://cdn.tailwindcss.com` (blocked by `<agent-embed>` CSP) to the allowlisted `https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js` with semantic CSS variables (`var(--card)`, `var(--foreground)`) and documented mandatory `ArtifactMetadata` (`UserFacing: true`, `RequestFeedback: false`).
- 🇨🇭🍌🔊 **`zurich-morning-weather` (`v0.2.1`)**:
  - Updated daily range separator to `🌡️ min° ÷ max°C` with icy-blue min (`#2563EB`) and coral-red max (`#DC2626`).
  - Added `--location` / `-l` and comma-separated province disambiguation (`"Argenta, Ferrara"`), omitting water thermometer for inland cities.
  - Added `--cast-nest` (`16:9` widescreen card + Tuscan `+10%` "Generale Robertino" voice bulletin via `gemini-2.5-flash-preview-tts` + 30-minute `faststart` H.264+AAC MP4 stream for Google Nest Hub).
- 🚀 Bumped version to 0.6.42.

## [0.6.41] - 2026-11-12

- 📽️💛 **`presentation-that-riccardo-likes` (`v1.3.0`)**: Upgraded skill with Riccardo's Clean Editorial Slide Flow (Anti-Tax-Form Contract: zero `01 /` or `02 /` prefixes, zero arbitrary ALL-CAPS sub-headers, zero visible `FIG XX` pills, 100%-fit cover-cropped photos with 4 smooth rounded corners instead of dark `#0f172a` dead frames), 3-column tabulated Speaker Bio social grid (official vector brand icons + clickable links), whisper-thin `7pt` proportional footer (`DD Mon YYYY, Venue | XX/YY`), Multi-Event Crystallization, and In-Place Google Slides Comment Actioning.
- 🔀 **`git-coding` (`v0.0.4`)**: Mandate #2 now requires `git fetch origin` and reading the version on `origin/main` before bumping, so parallel agent sessions (worktrees) don't claim the same version number.
- 🚀 Bumped version to 0.6.41.

## [0.6.40] - 2026-11-11

- 💛🚀 **`gemini-model-selector` (`v0.3.2`)**: Self-healed skill with the 2 newly released November 2026 models (`gemini-4-carbon` released `2026-11-10` and `gemini-omni-1.2-flash` released `2026-11-05`) plus auto-routing/deprecation alerts for `gemini-omni-1.1-flash` (Dec 3, 2026) and `gemini-embedding-2-preview` (Nov 6, 2026).
- 🚀 Bumped version to 0.6.40.

## [0.6.39] - 2026-11-09

- ⚰️💀 **`agy-cli-to-t3-import`**:
  - Added `from __future__ import annotations` in `scripts/agy2t3.py` so `dict | None` union type hints work with macOS system Python 3.9.
- 🚀 Bumped version to 0.6.39.

## [0.6.39] - 2026-11-08

- 🇨🇭🍌 **`zurich-morning-weather` (`v0.2.0`)**:
  - Updated vertical iPhone-card typography: compact date (`Sun **8 Nov 2026**`), top-center daily range `🌡️ min° % max°C` + rain/umbrella verdict, miniature 3D glass water thermometer in the Limmat/Lake Zurich, and subtle bottom corners for current morning temp (`Now X°C`) and sunrise/sunset (`🌅 HH:MM • 🌇 HH:MM`).
  - Added fast `wiewarm.ch` JSON API primary lookup for Zürichsee water temperature.

## [0.6.38] - 2026-11-07

- 🇨🇭🍌 **`zurich-morning-weather` (`v0.1.1`)**:
  - Updated default model in `scripts/generate_weather_art.py` from retired `gemini-3-pro-image-preview` to `gemini-3-pro-image` and added `--model` (`-m`) CLI flag.
  - Updated `SKILL.md` CLI usage to reference `$SKILL_DIR`.

## [0.6.38] - 2026-11-14

- 🧊🔄 **`antigravity-glb-viewer` (`v0.2.1`) & Plugin `sidecars/glb-viewer/`**:
  - Added interactive 3D Turntable GLB/GLTF Viewer Sidecar (`file_extensions: [".glb", ".gltf"]`) for Google Antigravity's Aux Pane and standalone CLI/web mode (`node main.mjs <file.glb>`).
  - Bundled under both `skills/antigravity-glb-viewer/` and `<plugin_root>/sidecars/glb-viewer/` so Antigravity 2.28+ auto-discovers and starts the UI sidecar automatically whenever the `palladius-public-goodies` plugin is enabled.
  - Self-contained single-script Three.js + OrbitControls + GLTFLoader bundle compatible with Electron `plugin://` custom protocol schemes, with 360° GIF-like auto-rotation, Prev/Next sibling navigation, wireframe overlay, skeletal animation support, PNG snapshot, and Chat context injection.

## [0.6.37] - 2026-11-07

- 🍌💛 **`nano-banana-ricc` (`v0.8.0`)**:
  - Updated default model in `scripts/generate_image.py` from retired `gemini-3-pro-image-preview` to production `gemini-3-pro-image`.
  - Added CLI flag `--model` (`-m`) to customize image generation model.
  - Bumped skill metadata version to 0.8.
- 🚀 Bumped version to 0.6.37 -- signed by `gc-skillume-bot-v0_2`.

## [0.6.36] - 2026-11-07

- 🇪🇺⚖️ **`ai-ethics` (`v1.1.0` — Carlessian Commons Ethics v1.1 + EU AI Act Safety Ladder)**:
  - Integrated the **EU AI Act (`Regulation (EU) 2024/1689`) "Safety Ladder"** (*Prohibited*, *High-Risk*, *General-Purpose / Transparency*, *Lower Risk*) into `SKILL.md`, `references/CARLESSIAN_CONSTITUTION.md`, and `references/AI_ETHICS.template.md` (`SHA-256: 1cc43a4ed145d95b...`).
  - Added developer reference `references/EU_AI_ACT.md` mapping Articles 5, 6, 9–15, 50, 51–55, and 95 to concrete software architecture and code safeguards (HITL override gates, automatic audit logging, AI bot disclosure, and `SynthID`/`C2PA` synthetic media provenance).
- 🚀 Bumped version to 0.6.36.

## [0.6.35] - 2026-11-06

- 🧹💛 **`gemini-notebook-api` (`v1.0.1`)**:
  - Removed internal tooling mentions from `SKILL.md`, `.env.dist`, and `notebook_cli.py` so the public skill is 100% laser-focused on the Gemini Notebook API and standard git-ignored `.env` files.
- 🚀 Bumped version to 0.6.35.

## [0.6.34] - 2026-11-06

- 📓💛 **`gemini-notebook-api` (`v1.0.0`)**:
  - Added public parameterized skill for the **Gemini Notebook API v1** (`https://notebook.googleapis.com/v1` and MCP `https://notebook.googleapis.com/mcp`).
  - Added `skills/gemini-notebook-api/.env.dist` (`GMAIL_ACCOUNT`, `QUOTA_PROJECT_ID`, `NOTEBOOK_CLIENT_ID_FILE`, `NOTEBOOK_CLOUDSDK_CONFIG`, `GEMINI_API_KEY`) and configured `.gitignore`.
  - Documented the 6 real-world caveats in **"What Could Possibly Go Wrong?"** (`403 WORKSPACE_ACCOUNT_NOT_SUPPORTED`, OAuth `"This app is blocked"` bypass via custom Desktop OAuth Client ID, `x-goog-user-project` quota header, `pdftotext` PDF-to-Markdown conversion, `20 RPM` `CreateSource` rate limit, and local source caching for `ask`).
- 🚀 Bumped version to 0.6.34.

## [0.6.33] - 2026-11-06

- 🎭💛 **`marpione` & `marpi1` (`v0.1.0`)**:
  - Added interactive Marp Inline Slide Deck Widget (`<agent-embed>`) and Antigravity Aux Pane UI Sidecar (`~/.gemini/config/sidecars/marpione`) under codenames `marpione` and `marpi1`.
  - Features left/right overlay & bottom cursors (`1 -> 2 -> 3 ...`), color-coded chapter scrubber bar, slide selector dropdown, speaker notes inspector (`📝 Notes`), 1-click **`📋 Copy PNG`** (`ClipboardItem` `image/png` via offscreen `<canvas>`), and **`💬 Paste to Conversation`** via the local Sidecar bridge (`/_sidecar/send-message`).
  - Includes `$SKILL_DIR/scripts/install_marpione.sh` for 1-command installation of the sidecar, CLI binaries (`~/.local/bin/marpione` & `marpi1`), and skills across macOS and Linux (`derek`).
- 🚀 Bumped version to 0.6.33 -- signed by `gc-skillume-bot-v0_2`.

## [0.6.32] - 2026-11-05

- 🌤️🎨 **`zurich-morning-weather` (`v0.1.0`)**:
  - Added automated daily 45° top-down isometric 3D miniature diorama generator of Zurich using Nano Banana Pro (Gemini 3 Pro Image) with live weather conditions from Open-Meteo.
  - Renders Grossmünster twin towers, Fraumünster turquoise steeple, Limmat river, and blue-and-white VBZ tram.
  - Automatically embeds centered weather typography at top (City, 3D weather glyph, ordinal date, current/min/max temperature).
  - Emits both full-resolution PNG and compressed 85% JPEG for native Telegram delivery via `MEDIA:`.
- 🚀 Bumped version to 0.6.32.

## [0.6.31] - 2026-11-05

- 📸💛 **`gemini-model-selector` (`v0.3.1`)**: Added high-DPI terminal screenshot (`skills/gemini-model-selector/references/output-screenshot.png`) showcasing `gemini-list-models.py --full --by-date -n 10` and the `UNKNOWN (*)` / `(*) TODO(Gemini)` self-healing workflow, and updated `SKILL.md` to reference `short_description`.
- 🚀 Bumped version to 0.6.31.

## [0.6.30] - 2026-11-05

- 📄🤖 **`ai-coding` (`v0.1.4`)**: Added [`skills/ai-coding/references/google-docs-best-practices.md`](skills/ai-coding/references/google-docs-best-practices.md) with collaborative Google Docs AI-editing invariants: protect the Human Header Zone above `<hr>` (`---`), write only after `<hr>`, restrict autonomous edits to AI-owned `H2+` (`##`) sections, re-read immediately before writing to prevent live race conditions, and honor header page-budget constraints.
- 🚀 Bumped version to 0.6.30.

## [0.6.29] - 2026-11-05

- 💛📝 **`gemini-model-selector` (`v0.3.0`)**: Promoted skill from `palladius-private-goodies` to `palladius-public-goodies` (100% public Gemini API catalog), updated to November 2026 (`gemini-4-argon`, `gemini-nano-banana-2.1`, `gemini-3.8-flash`, `gemini-omni-1.1-flash`, `lyria-3.5`, `gemini-3.8-flash-tts`, `antigravity-preview-09-2026`), and added concise `<=280` char `short_description` capability summaries backed by `~/git/gemini-tools/etc/gemini_models.yaml`.
- 🚀 Bumped version to 0.6.29.

## [0.6.28] - 2026-11-05

- 🍏📄 **`antigravity-pdf-viewer` (`v0.1.3`)**: Added cross-platform Poppler binary discovery (`findPopplerBin`) in `scripts/main.mjs` supporting macOS Homebrew (`/opt/homebrew/bin`, `/usr/local/bin`) alongside Linux `/usr/bin` for `pdftoppm`, `pdfinfo`, and `pdftotext`.
- 🤖 Signed by `gc-skillume-bot-v0_2`.
- 🚀 Bumped version to 0.6.28.

## [0.6.27] - 2026-11-04

- 📄🖨️ **`antigravity-pdf-viewer` (`v0.1.2`)**: Bundled a self-contained `$SKILL_DIR/scripts/xdg-open-as` helper (with built-in Python `Local State` `--profile-directory` resolver + `chrome-for-identity` delegation) alongside `main.mjs`, `sidecar.json`, and `install_pdf_sidecar.sh`.
- 🚀 Bumped version to 0.6.27.

## [0.6.26] - 2026-11-04

- 📄📦 **`antigravity-pdf-viewer` (`v0.1.1`)**: Moved `main.mjs` and `sidecar.json` directly inside `skills/antigravity-pdf-viewer/scripts/` alongside `install_pdf_sidecar.sh` so the skill folder is 100% self-contained.
- 🚀 Bumped version to 0.6.26.

## [0.6.25] - 2026-11-04

- 🎨✨ **`a2ui` (`v1.0`)**: Streamlined A2UI skill (`skills/a2ui/SKILL.md` + `references/express_basic_catalog.md`) for declarative Generative UI creation (`<a2ui>` Express DSL, `basic` catalog widgets, live `<agent-embed>` interactive chat surfaces, and Python/Web integration).
- 🚀 Bumped version to 0.6.25.

## [0.6.24] - 2026-11-03

- 📄✨ **`antigravity-pdf-viewer` (`v0.1.0`) & `sidecars/pdf-viewer/`**:
  - Added interactive high-DPI PDF Viewer UI Sidecar (`sidecars/pdf-viewer/sidecar.json` + `main.mjs`) that intercepts `.pdf` files in Google Antigravity's right-hand Aux Pane (`file_extensions: [".pdf"]`), replacing broken raw `%PDF-1.x` binary text previews.
  - Features floating mega `◀ Prev` / `▶ Next` page navigation buttons, Single-Page (`📖 Singola`) vs. Continuous Scroll (`📜 Continuo`) modes, keyboard arrow navigation, extracted text inspection (`📝 Testo`), and 1-click Chat Context injection (`💬 Invia a Chat`).
  - Added `🖨️ Apri in Chrome per Stampa` button with dynamic Chrome profile discovery (`~/.config/google-chrome/Local State`) and `xdg-open-as` integration.
- 🚀 Bumped version to 0.6.24.

## [0.6.23] - 2026-11-03

- 🎮✨ **`niccolo-game-design`**: Use YAML folded strip block scalar syntax (`description: >-`) to align with frontmatter linter and pass `test_all_repo_skills_use_folded_description`.
- 🤖 Signed by `gc-skillume-bot-v0_2`.
- 🚀 Bumped version to 0.6.23.

## [0.6.22] - 2026-11-02

- ⚖️🌱 **`ai-ethics` (`v1.0.0` — Carlessian Commons Ethics v1.0)**:
  - Added canonical `/AI_ETHICS.md` template (`references/AI_ETHICS.template.md`) and full philosophical/operational manifesto (`references/CARLESSIAN_CONSTITUTION.md`) fusing Isaac Asimov's Four Laws of Robotics (0–3) with Anthropic's Claude Constitution (Jan 2026, CC0 1.0), Italian/Googley cultural DNA (*"Parla come mangi"*, White-Hat Responsible Disclosure, Corporate/Work Non-Exfiltration, Anti-Sycophancy), and the Two Supreme Carlessian Dogmas (Combatting Global Warming & Combatting Fake News).
  - Bundled `scripts/verify_ai_ethics.py` (SHA-256 tamper detector for Lines 3..EOF, unified diff reporter, and `--install` helper) and `scripts/estimate_swarm_carbon.py` (ecological compute and carbon footprint calculator for multi-agent swarms).
- 🤖 **`ai-coding` (`v0.1.3`)**: Linked `ai-ethics` and `/AI_ETHICS.md` as the zero-bloat ethical anchor for `AGENTS.md` / `GEMINI.md` and `CONSTITUTION.md`.
- 🚀 Bumped version to 0.6.22.

## [0.6.21] - 2026-10-31

- 🥖🍷 **`parla-come-mangi` (`v0.1.0`) & `dude` (`v0.1.0`)**: Added `/parla-come-mangi` skill and its `/dude` wrapper alias skill (`skills/parla-come-mangi/` and `skills/dude/`). Repeats and translates the last technical explanation of the conversation into ultra-concise, zero-jargon street metaphors using an affectionately condescending Romagnolo Bar Sport mansplaining persona in Italian (*"Oh burdel, posa il sangiovese..."*, with Bolognese/Ferrarese overrides) or a "Dude/Bro" mansplainer persona in English.
- 🚀 Bumped version to 0.6.21.

## [0.6.20] - 2026-10-27

- 🧹💾 **`git-disk-cleanup` (`v1.0.0`)**: Added workspace-wide disk cleanup and Git worktree/branch hygiene skill (`skills/git-disk-cleanup/SKILL.md` + `scripts/git_disk_cleanup.py`) supporting `$GIT_WORKSPACE_DIR` (`~/git` or `~/workspace`), `.chumbia.touch` interrupted-session detection, timestamp freshness guard (`--protect-days 7`), merged vs. dirty worktree audit, and "Gold" media archive protection.
- 💃📌 **`chumbia` (`v1.3.0`)**: Added Phase 0 `<GIT_ROOT>/.chumbia.touch` breadcrumb creation in `scripts/chumbia_audit.sh` and Phase 4 removal via `chumbia_audit.sh --complete` so `git-disk-cleanup` can detect interrupted `/chumbia` sessions.
- 🚀 Bumped version to 0.6.20.

## [0.6.19] - 2026-10-27

- 📖 Docs: Clarified what `agc` is and added repository links in `README.md` (fixes #2).
- 🚀 Bumped version to 0.6.19.

## [0.6.18] - 2026-10-27

- ✨ **`events-report-zurigo` (`v2.0.2`)**:
  - Added Eawag Alplakes REST API (Delft3D 3D hydrodynamic model and forward forecast) fallback for Lake Zurich water temperature in `scripts/bike_weather.py`.
  - Added `safe_urlopen` SSL fallback handler to prevent macOS SSL certificate verification errors.
  - Corrected frontmatter schema (`metadata.version: 2.0.2`, moved top-level fields inside metadata).
- 🤖 Signed by `gc-skillume-bot-v0_2`.
- 🚀 Bumped version to 0.6.18.

## [0.6.17] - 2026-10-25

- 🤖✨ **`ai-coding` (`v0.1.0`)**: Added new skill for AI-assisted coding and agent prompt hygiene (`AGENTS.md` over `GEMINI.md` for inclusivity + symlink strategy, anti-bloat guardrails against `CRAMMED_LINE` and `OVERFITTING_H2_SECTION`, and bundled `scripts/analyze_bloat_history.py` + `scripts/analize_bloat_history.py`).
- 🧹 **`git-coding` (`v0.0.3`)**: Added Mandate #6 (*Anti-Bloat Guardrails for Agent System Prompts* covering `GEMINI.md`, `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `SPECS.md`, `INSTRUCTIONS.md`, `SKILL.md`), bundled `scripts/analyze_bloat_history.py` (and `scripts/analize_bloat_history.py` alias) with fast deterministic heuristics (`OVERFITTING_H2_SECTION`, `CRAMMED_LINE`, `APPEND_ONLY_EOF`, `CONFLICT_OR_GARBAGE`, `WALL_OF_TEXT`) and `--llm` strict JSON mode (`gemini-flash-latest` / `gemini-3-flash-preview` / `gemini-3.1-flash-lite`).
- 📏 **Antigravity Glob Rule (`prompt-anti-bloat.md`)**: Added `rules/prompt-anti-bloat.md` and `.agent/rules/prompt-anti-bloat.md` with `trigger: glob` matching system prompt markdowns to automatically enforce anti-bloat checks.
- 🚀 Bumped version to 0.6.17.

## [0.6.16] - 2026-10-25

- 💃🧹 **`chumbia` (`v1.2.0`)**:
  - Expanded trigger description to match *"check git / git st and commit push if the work is finished, or tell me what is missing"*.
  - Added **Stale `.git/sequencer/` Guardrail**: check full `git status` (since `git status -s` / `--porcelain` hides in-progress cherry-pick/rebase sequencer state) and use `git cherry-pick --quit` (never `--abort`) when commits are already on `HEAD`.
  - Added **Cherry-Picked / Squashed Worktree Detection** (`git cherry -v origin/main <branch>` when `git merge-base --is-ancestor` returns `1`).
  - Symlinked `chumbia` into `~/.gemini/config/skills/chumbia` and `~/.gemini/antigravity/skills/chumbia` for automatic Antigravity CLI discovery.
- 🚀 Bumped version to 0.6.16.

- 🛠️ Fix `events-report-zurigo` frontmatter fields (`version` and `author` moved into `metadata`) to adhere to agent-skills schema and ensure clean `just test` validation pass.
- 🤖 Signed by `gc-skillume-bot-v0_2`.
- 🚀 Bumped version to 0.6.15.

## [0.6.14] - 2026-10-24

- 🔀 Merged branch `origin/main` into `main`.
- 🧠💃 **`chumbia` (`v1.1.0`)**: Added mandatory **Phase 3 (`/learn` Piggyback — "Cosa Abbiamo Imparato Oggi?")** and updated the final `CHUMBIA!` sign-off template to always piggyback session learnings, persistence status, and a ready-to-paste `/learn` command before closing a conversation.
- 🛠️ Migrated 40 SKILL.md frontmatter descriptions to folded strip block scalar syntax (`description: >-`) and fixed `events-report-zurigo` metadata schema & tier emoji (💛) to achieve 100% `just test` pass rate.
- 🤖 Signed by `gc-skillume-bot-v0_2`.
- 🚀 Bumped version to 0.6.14.

## [0.6.13] - 2026-10-23

- ✨ **`events-report-zurigo` (`v2.0.1`)**:
  - Added direct Tecson live sensor hardware telemetry fallback (Wasserschutzpolizei harbor origin at Tiefenbrunnen and Mythenquai) to Lake Zurich water temp feeds in `scripts/bike_weather.py`.
  - Harmonized from Hermes; added Zurich cycling & lake weather ("Zona T-Shirt" protocol) and `scripts/bike_weather.py`, multi-source live Lake Zurich water temperature feeds, and `references/event_verification_protocol.md`.
- 🚀 Bumped version to 0.6.13.

## [0.6.12] - 2026-10-23

- 💛 **`spec-to-code-tdd` (`v0.1.0`)**: Added Spec-Driven Development meets Test-Driven Development skill for Antigravity, Gemini CLI, and Claude Code. Orchestrates implementation of `respec` (`speck`) specifications in dedicated external repositories while enforcing the Foundry Isolation Principle (never code inside the spec foundry).
- 💛 **`add-to-portfolio-app` (`v0.2.0`)**: Upgraded from placeholder to comprehensive portfolio management workflow covering `etc/data.yaml`, `etc/videos.yaml`, `db/portfolio.sqlite3` (`just import`), curated on-stage speaker photos (`riccardo-stage-default.png`), TDD checks (`npx vitest run src/`), and GitHub Actions WIF auto-deploy to Cloud Run.
- 🚀 Bumped version to 0.6.12.

## [0.6.11] - 2026-10-21

- 🧪 Updated `test/validate_skills.py` to enforce `description: >-` folded strip block scalar syntax compliance in sub-repository tests.
- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.
- 🚀 Bumped version to 0.6.11.

## [0.6.10] - 2026-10-15

- 💃🕺🎺 **`chumbia` (`v1.0.0`)**: Added end-of-session verification and post-work cleanup skill ("le pulizie dopo la fatica"). Audits whether all work is committed, tested, and merged to `main` (refusing to say Chumbia if anything remains); cleans up temporary Git worktrees, merged local & remote feature branches, leftover `node_modules/` and build caches via `just clean`, stops background crons, and concludes with `CHUMBIA!` so the conversation can be safely archived/destroyed. Includes `scripts/chumbia_audit.sh`.
- 🚀 Bumped version to 0.6.10.

## [0.6.9] - 2026-10-15

- 🛠️ Fixed Agent Skills YAML frontmatter schema compliance across `article-creator`, `llm-wiki`, and `auto-org` skills (moved root-level non-standard fields into `metadata` and added `compatibility`).
- 🧪 Ran `just test` validation suite — all 41 skills pass cleanly with 0 errors.
- 🤖 Maintenance run and validation by `gc-skillume-bot-v0_2`.
- 🚀 Bumped version to 0.6.9.

## [0.6.8] - 2026-10-12

- 🎵 Skill update: `spartiti-md` (`v1.0.2`) — Added Umberto Tozzi's *Gloria* example score (`examples/gloria-umberto-tozzi.md`) with piano/synthesizer performance tips and full ChordPro brackets.
- 🤖 Maintenance run and validation by `gc-skillume-bot-v0_2`.
- 🚀 Bumped version to 0.6.8.

## [0.6.7] - 2026-10-12

- 🏨📶 Feat: Added `karl-captiveportal-wifi-wisdom` skill (`v0.1.0`): Captive portal & hotel Wi-Fi troubleshooting playbook by Karl Weinmeister (provenance: LinkedIn), covering Private Wi-Fi MAC address fix ("Fixed" vs "Rotating"), `neverssl.com` unencrypted HTTP redirect trigger, network forget/rejoin, VPN/DNS blocker fallbacks, macOS CLI quick references, and `scripts/diagnose_wifi.sh`.
- 🚀 Bumped version to 0.6.7.

## [0.6.6] - 2026-10-11

- 🎹 **`spartiti-md` (`v1.0.1`)**: Added comprehensive standard `unittest` test suite in `tests/test_validate_spartito.py` (chords parsing, Italian/English notation, syntax error intercept), documented testing workflows in `SKILL.md`, and marked validator script executable.
- 🤖 Maintenance run and validation by `gc-skillume-bot-v0_2`.
- 🚀 Bumped version to 0.6.6.

## [0.6.5] - 2026-10-11

- 🗿🎨 **`niccolo-game-design` (`v0.2.0`)**: Added `references/2d-to-3d-sdf-uv-baking.md` covering zero-GPU local 2D-to-3D `.glb` reconstruction (**Mode A**: `rembg` neural segmentation + halo-free RGB dilation + 3D Signed Distance Field visual-hull & luminance relief carving + Taubin smoothing + boundary-matched seamless `1024×1024` UV baking) and **Mode B** (2D portrait face-grafting onto existing `TRELLIS.2` / `Hunyuan3D` `.glb` meshes).
- 🚀 Bumped version to 0.6.5.

## [0.6.4] - 2026-10-10

- 🎹 Feat: Added `spartiti-md` skill (`v1.0.0`): "Markdown Smart" standard for pianist/keyboardist chords and lyrics (inline ChordPro brackets + semantic section emoji headers), conversion guidelines from web chord sites, and validation script `scripts/validate_spartito.py`.
- 🧪 Test: Hardened `justfile` test runner with `uv run --with pyyaml` for hermetic test execution, added unit test in `skills/spartiti-md/tests/test_validate_spartito.py`.
- 🤖 Maintenance run and validation by `gc-skillume-bot-v0_2`.
- 🚀 Bumped version to 0.6.4.

## [0.6.3] - 2026-10-10

- ✨ Feat: Added `install-jev-for-antigravity` skill with complete installation procedures for TypeSafe Jev (System One classification engine) across Antigravity CLI and IDE, covering both the skill plugin and the MCP proxy server (`jev-proxy`).
- 🤖 Maintenance run and validation by `gc-skillume-bot-v0_2`.
- 🚀 Bumped version to 0.6.3.

## [0.6.2] - 2026-10-09

- 🛡️ **Frontmatter Validator (`test/validate_skills.py`)**: Replaced naive `line.split(':', 1)` parser with strict `yaml.safe_load` parsing, validating scalar string types on `name`, `description`, and `metadata.*` and warning on non-kebab-case `name`.
- 🐛 **Fix (`skills/auto-org/SKILL.md`)**: Resolved merge conflict markers in YAML frontmatter `metadata` block.
- 🚀 Bumped version to 0.6.2.

## [0.6.1] - 2026-10-09

- 🛡️ Feat: Added extensible `gcp-hardening` skill (`v1.0.0`) with a dedicated **Google Cloud Storage (GCS) Hardening** section (`roles/storage.legacyObjectReader` vs `roles/storage.objectViewer` XML bucket listing leak prevention, V4 Signed URL "Snapchat Mode" best practices, and 4-surface pre-open-source GCP & repository audit checklist).
- 🚀 Bumped version to 0.6.1.

## [0.6.0] - 2026-10-08

- 🎬 Feat: Converged terminal demo recording (`vhs` / `.tape`) and browser demo recording (`shot-scraper video`) into single unified `demo-agentic-video` skill.
- 📚 Docs: Refactored `demo-agentic-video` to progressive disclosure architecture with `references/browser_recording.md` and `references/terminal_recording.md`.
- 🎥 Veo: Enhanced public `veo` skill to be the authoritative FAT implementation supporting both API Key and Vertex AI modes, with `$SKILL_DIR` standard paths.
- 🚀 Bumped minor version to 0.6.0.

## [0.5.27] - 2026-10-08

- ✨ Feat: Added `niccolo-game-design` skill: manager-based game architecture (EventBus, GameFlow state machine, MapManager owning Game Over/Victory, DropManager pity-timer luck meter, object pools, data-driven registries), strangler-fig refactor recipe, MR review checklist, `tsc --strict`-verified TypeScript skeletons with Monte-Carlo self-test, and Godot 4 mapping. Origin: Niccolò's code review + Nystrom's *Game Programming Patterns*.
- 🚀 Bumped version to 0.5.27.

## [0.5.26] - 2026-10-06

- 🐛 Fix: Flatten nested hermes metadata in `skills/auto-org/SKILL.md` to comply with `@govcraft/agent-skills` schema validator.
- 🚀 Bumped version to 0.5.26 by `gc-skillume-bot-v0_2`.

## [0.5.25] - 2026-10-05

## [0.5.25] - 2026-10-05

- ✨ Feat: Added `auto-org` skill for intelligent triage and categorization of messy Desktop and Downloads folders into `~/Auto.org/` subfolders (`screenshots`, `scontrini`, `viaggi`, `presentazioni`, `idee`, `documenti`, `media`).
- 🛡️ Vecchiume: Non-destructive staging quarantine area for obsolete installers and past travel documents, paired with human audit prompts.
- 📝 Logging: Markdown logging in `~/Auto.org/TRIAGE_LOG.md` with auto-tags and optional Obsidian sync.
- 🚀 Bumped version to 0.5.25.

## [0.5.24] - 2026-10-04

- 🔧 Chore: Aligned plugin.json and client plugin version specifications with `gemini-extension.json` configuration.
- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.

## [0.5.23] - 2026-09-22

- 🐛 Fix: Flatten nested hermes metadata in `skills/llm-wiki/SKILL.md` to comply with `@govcraft/agent-skills` schema validator.
- 🚀 Bumped version to 0.5.23 by `gc-skillume-bot-v0_2`.

## [0.5.22] - 2026-09-09

- ✨ Feat: Added `rails8app-billing` skill and Ruby script `rails8app_billing.rb` to estimate real-time GCP incurred costs and remaining budget for attendees with \$5.00 GDP credits.
- 🚀 Bumped version to 0.5.22.

## [0.5.21] - 2026-09-09

- ✨ Feat: Added `marp-slides` skill with layout boundary guidelines, overflow detection methods, and `scripts/preview_slide.sh` helper to render slide preview artifacts for Riccardo.
- 🚀 Bumped version to 0.5.21.

## [0.5.20] - 2026-08-24

- 📦 Transformed extension into official Agent Plugin (v1.0.0 schema) via `plugin.json`.
- 🚀 Bumped version to 0.5.20.

## [0.5.19] - 2026-07-17

- 📖 Docs: Enhanced `create-cli-best-practices` skill with pagination examples (`--max-items`, `--page`), non-interactive TTY bypass details, and `--ai-help` markdown requirements.
- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.

## [0.5.18] - 2026-07-15

- ✨ Feat: Added `REVIEW_AGENT_CHECKLIST.md` logic for the Phase 2 Sequential Review Agent.
- ✨ Feat: Added `hitl_threshold` to `main.json` telemetry logging.
- 📊 Dashboard: Updated dashboard to visualize `review.json` states for Phase 2.

## [0.5.17] - 2026-07-14

- ✨ Feat: Added `romin-security` skill to review hackathon repos for security leaks.

## [0.5.16] - 2026-07-06

- ✨ Feat: Added `article-creator` skill (v1.0) to compile, build, test, and publish ricc.rocks and Medium articles, including checklist templates and personal style reference files.

## [0.5.15] - 2026-07-04

- 🧹 Chore: Deleted legacy `lyria2-music-generation` skill in favor of unified `musicgen-lyria3` skill.

## [0.5.14] - 2026-07-03

- 🔌 Feat: Adapted README.md for the post-Gemini CLI world (Antigravity & Claude Code), added `plugin.json` manifests for Antigravity, Claude Code, and Codex.
- 🐛 Fix: Repaired YAML frontmatter errors in `demo-agentic-video/SKILL.md` to pass validation tests.

## [0.5.13] - 2026-07-02

- ✨ New: Added `openclaudio-host-monitoring` skill to automate the deployment of a zero-config CPU/RAM monitoring system (cron script + visualization) for `hermes`, `openclaw`, and `tailscale`.

## [0.5.12] - 2026-06-26

- 📖 Docs: Moved the skill's CHANGELOG.md to references/ to comply with skill-lint, and bumped version to 0.5.12.

## [0.5.11] - 2026-06-26

- 📖 Docs: Condensed execution speed and performance conventions in the `create-cli-best-practices` skill to a single sentence and bumped version to 0.5.11.

## [0.5.10] - 2026-06-26

- 📖 Docs: Enriched execution speed and performance conventions in the `create-cli-best-practices` skill and bumped version to 0.5.10.

## [0.5.9] - 2026-06-26

- 📖 Docs: Added execution speed and performance guidelines to the `create-cli-best-practices` skill and bumped version to 0.5.9.

## [0.5.8] - 2026-06-26

- 📖 Docs: Added watch command code block formatting and cleaned up validation warnings in the `create-cli-best-practices` skill.

## [0.5.7] - 2026-06-26

- 📖 Docs: Condensed deterministic ordering guideline in `create-cli-best-practices` to 1 line, and bumped version to 0.5.7.

## [0.5.6] - 2026-06-26

- 📖 Docs: Added deterministic ordering guideline to the `create-cli-best-practices` skill to prevent watch glitches and noisy diffs, and bumped version to 0.5.6.

## [0.5.5] - 2026-06-26

- 📖 Docs: Highly suggested Bubble Tea for Go CLIs in the `create-cli-best-practices` skill and bumped version to 0.5.5.

## [0.5.4] - 2026-06-26

- 📖 Docs: Added Golang CLI recommendations from Daniela (Cobra, Viper, Bubble Tea) to the `create-cli-best-practices` skill.

## [0.5.3] - 2026-06-25

- 📖 Docs: Added `--ai-help` best practice to `create-cli-best-practices` skill and updated TODO.md.

## [0.5.2] - 2026-06-25

- 📖 Docs: Added Alies Lapatsin reference link to `create-cli-best-practices` skill and updated the version to 0.5.2.

## [0.5.1] - 2026-06-25

- 📖 Docs: Updated `create-cli-best-practices` skill with AI-friendly CLI design guidelines (idempotence, dry-run, bare quiet output, actionable errors, non-interactive TTY detection) and added reference links.

## [0.5.0] - 2026-06-25

- ✨ Feat: Added `gemini-finops` skill to monitor and analyze GenAI expenditure on Google Cloud (Vertex AI/Gemini).
- 🐛 Bugfix: Renamed `skills/gcp-finops` to `skills/gemini-finops` to resolve folder/specification mismatch validation errors.
- 🧪 Unit Tests: Refactored `skills/nano-banana-ricc/scripts/generate_image.py` to extract `auto_detect_resolution` and `choose_output_resolution` to pass the 8 pytest unit tests.

## [0.4.16] - 2026-06-17

- 🤖 Maintenance run by gc-skillume-bot-v0_2.
- 🧹 Routine checks and minor updates.

## [0.4.15] - 2026-06-16

- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.
- 🧹 Routine checks and minor updates.

## [0.4.14] - 2026-06-13

- 🤖 Routine audit: verified 25 skills, all tests passed.
- 🚀 Bumped version to 0.4.14.

## [0.4.13] - 2026-06-01

- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.
- 📝 Corrected README.md to actually include missing skills: `carlessian-gog` and `git-repo-documenter` (fixing incomplete 0.4.12 sync).

## [0.4.12] - 2026-05-31

- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.
- 📝 Updated README.md to include missing skills: `carlessian-gog`, `git-repo-documenter`, and `zurich-badi-info`.

## [0.4.11] - 2026-05-30

- 🏖️ Added `zurich-badi-info` skill providing real-time water temperatures, open/closed status for Zurich outdoor pools, lakes, and Limmat/Letten river. Includes custom family weather recommendations (>25°C), morning Ironman swim highlights, and safety advice for Limmat canotto floating.
- 💡 Integrated Lake Zurich West vs. East side microclimate observations into the skill logic.
- 📝 Translated the entire CLI script output and documentation into Italian, and added a baseline comparison system for Pegel water height with SECCA alerts.
- 📓 Automatically detects and saves daily reports directly into the active Obsidian vault.

## [0.4.10] - 2026-05-29

- 🛑 Added a critical agent guardrail warning in caps lock to protect user safety and restrict hazardous automated operations.

## [0.4.9] - 2026-05-29

- ✨ Added `carlessian-gog` skill containing Carlesso-opinionated safety setup and daily workflows (Gmail, Calendar, Drive).
- 🔗 Symlinked the `carlessian-gog` skill into GIC workspace.

## [0.4.8] - 2026-05-27


- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.
- 🧹 Routine checks and minor updates.

## [0.4.7] - 2026-05-26

- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.
- 🧹 Routine checks and minor updates.

## [0.4.6] - 2026-05-25

- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.
- 🛠️ Routine checks and minor updates.

## [0.4.5] - 2026-05-24

- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.
- 🛠️ Routine checks and minor updates.

## [0.4.4] - 2026-05-22

- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.
- 🛠️ Routine checks and minor updates.

## [0.4.3] - 2026-05-21

- 📝 Updated README.md to include the `tmux-renamer` skill.
- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.

## [0.4.2] - 2026-05-18

- 🎙️ Updated `google-stt` to use `gemini-3.1-flash-lite` model for faster/cheaper transcription.
- ✨ Feat: Added multi-account support for `openclaw message send` in `learn-german-hummerli` skill.
- 🚚 Added specific instruction to `nano-banana-ricc` for Hermes (Ermete Bottazzi).
- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.

## [0.4.1] - 2026-05-16

- ✨ Feat: Added multi-account support for `openclaw message send` in `learn-german-hummerli` skill.

## [0.4.0] - 2026-05-11

- ✨ Feat: Added `tmux-renamer` skill to audit and rename tmux sessions.

## [0.3.10] - 2026-05-08
- 🖼️ Added new pixar demo images to `nano-banana-ricc` skill.
- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.

## [0.3.9] - 2026-05-07
- 🤖 Maintenance run by `gc-skillume-bot-v0_2`: Fixed typos in `GEMINI.md`.

## [0.3.8] - 2026-05-04

- 📝 Updated README.md with missing `lyria2-music-generation` skill.
- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.

## [0.3.7] - 2026-05-03

- ✨ Feat: Added `lyria2-music-generation` skill to generate music using Google's Lyria model.

## [0.3.6] - 2026-05-03

- 🔒 Security: Removed hardcoded OpenAI API key from `octts` script.
- 🐛 Bugfix: Added environment variable check for `OPENAI_API_KEY` in `octts`.

## [0.3.5] - 2026-05-01
3 updated hummerli

## [0.3.4] - 2026-05-01

- ✨ Added `take-screenshot` skill to the main CHANGELOG.
- 🐛 Fixed invalid YAML frontmatter in `devrel-cfp-generator/SKILL.md`.
- 📝 Updated README.md with the full list of available skills.
- 🤖 Maintenance run by `gc-skillume-bot-v0_2`.

## [0.3.3] - 2026-04-30

- ✨ Added `devrel-cfp-generator` skill (v0.0.1) to create highly structured and validated conference proposals.

## [0.3.2] - 2026-04-30

- 🤖 Maintenance run and version bump -- gc-skillume-bot-v0_2.

## [0.3.1] - 2026-04-29

- 🧠 Implemented reasoning loop with Interrogator, Elephant, and Goldfish phases.
- 🤖 Auto-populated by Lobby 🦞.

## [0.2.2] - 2026-04-27
