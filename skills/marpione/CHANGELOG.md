# Changelog — `marpione` (`marpi1`)

## [0.2.0] - 2026-12-03
### Added & Fixed
- Registered `"file_extensions": [".marp", ".marp.md"]` in `scripts/sidecar.json` (`*.marp` opens inline on single click; `*.marp.md` preserves Markdown editor support and registers in `"Open with -> Marpione Slides 🎭"`).
- Updated `scripts/main.mjs` to accept both `?file=` and `?path=` query parameters in `/view.html`, forward `?conversationId=` into session resolution, and read generated HTML via `fs.readFileSync` instead of spawning `cat`.
- Updated `scripts/marpione.py` to prefer local `marp` binary before falling back to `npx`, support `.marp` and compound `.marp.md` stems cleanly, and match `.marp` source watermarks.
- Removed workstation-specific references from `SKILL.md` and `scripts/main.mjs`.

## [0.1.0] - 2026-11-06
### Added
- Initial release of **Marpione** (`marpi1`) interactive Marp inline slide viewer (`<agent-embed>`) and Antigravity Aux Pane UI Sidecar (`~/.gemini/config/sidecars/marpione`).
- Added `$SKILL_DIR/scripts/marpione.py` with built-in `@import` manifest compiler, SHA-256 cached `@marp-team/marp-cli` PNG rendering, WebP/PNG data URL encoding, speaker notes extraction, **`📋 Copy PNG`** (`ClipboardItem`), and **`💬 Paste to Conversation`** via Sidecar bridge.
- Added `$SKILL_DIR/scripts/main.mjs`, `sidecar.json`, and `install_marpione.sh` for 1-command installation across macOS and Linux.
