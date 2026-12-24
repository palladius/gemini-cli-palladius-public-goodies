---
name: glb-viewer-mcp
description: >-
  (💛) Portable MCP App (SEP-1865) 3D GLB / glTF turntable viewer compatible with
  Google Antigravity, Claude Code, Claude Desktop, and any MCP Apps host. Use
  whenever the user wants to view, inspect, or browse local .glb / .gltf 3D
  models via MCP tools (`view_glb`, `list_glb_files`) instead of an
  Antigravity-only sidecar.
compatibility: Antigravity, Claude Code, Gemini CLI
metadata:
  version: 1.0.0
  changelog: "references/CHANGELOG.md"
---
# GLB 3D Viewer MCP App (`glb-viewer-mcp`)

## Overview
A standards-based **MCP App** (`@modelcontextprotocol/ext-apps`, SEP-1865) located in `mcp-apps/glb-viewer/` inside `palladius-public-goodies`. Unlike the legacy Antigravity-only sidecar (`sidecars/glb-viewer/`), this viewer is a standard stdio MCP server exposing a `ui://glb-viewer/app.html` (`text/html;profile=mcp-app`) resource so **any MCP Apps host** (Antigravity, Claude Code, Claude Desktop, Cursor, VS Code) can render it.

## Available MCP Tools
- **`view_glb({ file? })`**: Opens the interactive 3D turntable viewer (inline in chat, Antigravity `aux_pane`, or `global` sidebar). Accepts a local `.glb`/`.gltf` file path, a `file://` URI, a directory containing models, or `{}` (opens with a path picker).
- **`list_glb_files({ directory?, maxDepth? })`**: Lists `.glb` and `.gltf` models inside a local folder.
- **`load_glb_data({ file })`** *(app-only, hidden from model)*: Streams the `.glb` binary payload into the UI iframe on demand so `view_glb` results stay well below the 1 MiB trajectory cap.

## Invocation Examples

### Antigravity
If `palladius-public-goodies` is symlinked into `~/.gemini/config/plugins/`, run the bundled 1-line installer (Antigravity ignores `mcp_config.json` inside symlinked plugins):
```bash
bash ~/git/gemini-cli-palladius-public-goodies/mcp-apps/glb-viewer/install_glb_mcp_plugin.sh
```
Then:
1. Call tool `view_glb` (server `glb-viewer-mcp_glb_viewer`) with `{ "file": "/abs/path/to/model.glb" }` (or a folder path).
2. Or open **GLB 3D Viewer 🧊** from the side pane `+` menu or left sidebar.

### Claude Code
```bash
claude mcp add glb-viewer -- node ~/git/gemini-cli-palladius-public-goodies/mcp-apps/glb-viewer/dist/server.mjs
```

### Build & Smoke Test
```bash
cd ~/git/gemini-cli-palladius-public-goodies/mcp-apps/glb-viewer
npm run build
node test/smoke_test.mjs /abs/path/to/model.glb
```

## Related
- `antigravity-glb-viewer` — legacy Antigravity-only `sidecar_sdk` version (`sidecars/glb-viewer/`), preserved intact alongside this MCP App.
