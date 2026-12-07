# Changelog — `codeveloping-slides-with-gemini`

## [1.1.2] - 2026-12-07

### Added
- **Crisp Image Sizing Invariant (`references/deck-mechanics.md` §6 & `SKILL.md` §1.2)**: Documented the Google Slides API rasterization trap where tiny `elementProperties.size` values inflated by large `transform.scaleX`/`scaleY` cause severe image blur even on `2048px` PNGs; added mandatory `scaleX = scaleY = 1.0` sizing rule and diagnostic/fix checklist to the `1600x900` visual verification gate.

## [1.1.1] - 2026-12-02

### Changed
- **Public Hygiene & Harbor Runner**: Replaced personal Gmail with `palladius@users.noreply.github.com` in the 3 Harbor `task.toml` manifests, anonymized `"27 Nov 2026, Rotkreuz"` to `"27 Nov 2026, ExampleConf"` in `dual-xy-timeline-and-footers`, and updated `EVAL.md` to invoke the Docker-free oracle via `uv run --with pytest python3`.

## [1.1.0] - 2026-11-30

### Added
- **Live Scheduled Comment-Bot Loop Reference (`references/comment-bot-loop.md`)**: Distilled the full 3-tier scheduled watcher engine (`*/3-5m` live commenting sprint, `*/15-30m` rehearsal/overnight sweep, `0 * * * *` standby watch), the `30-min` `"👀"` WIP-lock & stale-lock recovery state machine (preventing duplicate runs on overlapping `*/5` ticks), the Zero-Popup Pure-MCP field-filtered heartbeat pattern (`comments.commentId, comments.status`), multi-agent slide-range handoff, ready-to-use `schedule` prompt templates, and a copy-pasteable project `GEMINI.md` / `AGENTS.md` drop-in snippet.
- **Expanded Harbor Task `comment-bot-triage` (`v1.1.0`)**: Added `c_005` (active `< 30 min` `"👀"` WIP lock -> MUST skip with zero duplicate `"👀"`) and `c_006` (stale `>= 30 min` `"👀"` lock -> MUST recover and resolve without posting a duplicate `"👀"`), bringing the Harbor oracle suite to `14/14` passing assertions.

## [1.0.0] - 2026-11-30

- ✨ Initial release distilled from real multi-day human-AI co-development of a 124-slide university lecture deck.
- 👀🤖 Codified the 5-step asynchronous Google Slides Comment-Bot Protocol (single-account `👀` / `🤖 ` disambiguation, exact Drive anchor lookup, surgical in-place anchor preservation, `1600x900` visual verification gate, effect-only `RESOLVE`, live rehearsal 30-min watch loop).
- 🧸✨ Captured the Bright Cutie Pixar full-bleed metaphor art-direction recipe (`references/cutie-visual-style.md`) + `256x256` transparent RGBA micro-icon floodfill spec.
- 🧭🎬 Documented Dual `(X,Y)` chronological anchors (fixed `[YEAR]` pill + piecewise non-linear bottom timeline), pixel-locked 2-slide reveals, Teal `4pt` exercise boundary ribbons, `#FFFF00` A/B Option pills, active-only footer contrast resync, and public `/viewform` vs Speaker-Notes `/edit` QR hygiene (`references/deck-mechanics.md`).
- 🧪 Shipped high-level `EVAL.md` (6 zero-leakage EDD scenarios) plus 3 executable Harbor v1.4 benchmark tasks under `evals/harbor/` (`comment-bot-triage`, `dual-xy-timeline-and-footers`, `feedback-form-and-cutie-spec`).
