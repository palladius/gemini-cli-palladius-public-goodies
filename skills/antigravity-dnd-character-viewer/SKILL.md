---
name: antigravity-dnd-character-viewer
description: >-
  (💛) Interactive 1982 D&D BECMI Character Record Sheet UI Sidecar for Google Antigravity's
  right-hand Aux Pane (file_extensions: [".character.json", ".dnd.json"]). Zero-NPM Node.js
  sidecar that renders raw character JSON files with classic STR/DEX/CON/INT/WIS/CHA ability
  scores, BECMI modifiers, HP, AC, Saving Throws, General Skills (GEMINI.md), and Class
  Skills (SKILL.md). Emit a `sidecar://dnd-character-viewer/view.html?path=/abs/hero.character.json`
  pill link whenever an agent creates or edits a character sheet.
compatibility: Antigravity, Gemini CLI
metadata:
  version: "0.1.0"
  author: "Riccardo Carlesso"
  changelog: "references/CHANGELOG.md"
---

# Antigravity D&D Character Sheet Viewer Sidecar (`antigravity-dnd-character-viewer`)

## Problem Solved
Raw `hero.character.json` files look like dry curly braces in a code editor. This zero-dependency UI Sidecar registers `file_extensions: [".character.json", ".dnd.json"]` in Google Antigravity's Aux Pane and renders them as a crisp, vintage 1982 D&D BECMI Character Record Sheet with live `STR / DEX / CON / INT / WIS / CHA` numbers, modifiers, HP/AC badges, Saving Throws, and Equipment.

## Bundled Files (`$SKILL_DIR/`)
- `scripts/main.mjs` -- self-contained Node.js `sidecar_sdk` + standalone HTTP server and vintage BECMI HTML/CSS renderer.
- `scripts/sidecar.json` -- sidecar manifest declaring `SIDECAR_UI_ENTRYPOINT_AUX_PANE` and `file_extensions: [".character.json", ".dnd.json"]`.
- `scripts/test_dnd_viewer.sh` -- standalone curl smoke test (zero external deps).
- `examples/raistlin.character.json` -- ready-to-render sample BECMI character file.

## Local Quick Test
```bash
node scripts/main.mjs examples/raistlin.character.json
# or run the automated smoke test:
bash scripts/test_dnd_viewer.sh
```
