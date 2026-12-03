# Changelog — `marpione`

## [0.2.0] - 2026-12-03

- Registered `"file_extensions": [".marp", ".marp.md"]` in `scripts/sidecar.json` (`*.marp` opens inline on single click; `*.marp.md` preserves Markdown editor support and registers in `"Open with -> Marpione Slides 🎭"`).
- Updated `scripts/main.mjs` to accept both `?file=` and `?path=` query parameters in `/view.html`, forward `?conversationId=` into session resolution, and read generated HTML via `fs.readFileSync` instead of spawning `cat`.
- Updated `scripts/marpione.py` to prefer local `marp` binary before falling back to `npx`, support `.marp` and compound `.marp.md` stems cleanly, and match `.marp` source watermarks.
- Removed workstation-specific references from `SKILL.md` and `scripts/main.mjs`.

## [0.1.0] - 2026-11-06

- Initial release of Marpione (`marpi1`) interactive Marp slide deck widget (`<agent-embed>`) and Aux Pane UI sidecar.
