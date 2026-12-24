# GLB 3D Viewer — Portable MCP App (SEP-1865) 🧊

A portable **MCP App** (`@modelcontextprotocol/ext-apps`, SEP-1865) that turns any MCP Apps–capable client (**Google Antigravity**, **Claude Code**, **Claude Desktop**, **VS Code**, **Cursor**) into an interactive 3D `.glb` / `.gltf` turntable viewer.

> Built alongside (without modifying) the original Antigravity-only sidecar in [`sidecars/glb-viewer/`](../../sidecars/glb-viewer/).

## Why MCP App instead of an Antigravity-only Sidecar?

| Feature | Legacy Antigravity Sidecar (`sidecars/glb-viewer`) | **MCP App (`mcp-apps/glb-viewer`)** |
| --- | --- | --- |
| Protocol | Antigravity `sidecar_sdk` (`sidecar://`) | Standard **MCP + MCP Apps (SEP-1865)** (`ui://`) |
| Works in Antigravity | ✅ Aux Pane | ✅ Inline chat + Aux Pane (`+`) + Global sidebar |
| Works in Claude Code / Desktop / VS Code / Cursor | ❌ | ✅ Any MCP Apps host |
| Callable by any LLM agent | Via markdown `sidecar://` link | Directly via MCP tool `view_glb(file)` |
| Zero external CDN / offline | ✅ Vendored Three.js r170 | ✅ Vendored Three.js r170 + bundled SDK (< 1 MB) |
| Large `.glb` files (> 1 MiB) | HTTP `/api/bundle` | App-only tool `load_glb_data` (`visibility: ["app"]`) |

## MCP Tools & Resources

- **UI Resource**: `ui://glb-viewer/app.html` (`text/html;profile=mcp-app`) — single-file HTML bundle (< 1 MB, zero external requests, passes strict `default-src 'none'` CSP).
- **`view_glb({ file? })`** *(model + app, Antigravity `aux_pane` & `global` entrypoints)* — opens the interactive 3D viewer for a local `.glb`/`.gltf` file or directory. Returns lightweight telemetry (< 20 KB, safely under the 1 MiB trajectory cap).
- **`list_glb_files({ directory?, maxDepth? })`** *(model + app)* — discovers local `.glb` / `.gltf` models in a directory.
- **`load_glb_data({ file })`** *(app-only, `visibility: ["app"]`)* — hidden from the LLM; streams base64 binary data directly into the UI iframe via `app.callServerTool()` (enforces `.glb`/`.gltf` extension whitelist).

## How to Invoke

### 1. Google Antigravity
If `palladius-public-goodies` is symlinked into `~/.gemini/config/plugins/`, Antigravity skips `mcp_config.json` inside symlinked plugin directories. Run the 1-line installer to register a real plugin directory at `~/.gemini/config/plugins/glb-viewer-mcp/`:
```bash
bash mcp-apps/glb-viewer/install_glb_mcp_plugin.sh
```
Then:
- Ask the agent: *"Show me `/path/to/model.glb` with `view_glb`"* (server `glb-viewer-mcp_glb_viewer`).
- Or open **GLB 3D Viewer 🧊** directly from the side pane **`+`** menu or the left sidebar.
- Works across **remote machines** too (install on the remote host where the `.glb` files live, then view the 3D model from Antigravity on your laptop!).

### 2. Claude Code
```bash
claude mcp add glb-viewer -- node /path/to/gemini-cli-palladius-public-goodies/mcp-apps/glb-viewer/dist/server.mjs
```
Then ask Claude: *"Inspect `/path/to/model.glb` with `view_glb`."*

### 3. Generic MCP Client (`mcp_config.json` / Claude Desktop / Cursor / Gemini CLI)
```json
{
  "mcpServers": {
    "glb-viewer": {
      "command": "node",
      "args": ["/path/to/gemini-cli-palladius-public-goodies/mcp-apps/glb-viewer/dist/server.mjs"]
    }
  }
}
```

## Development & Testing

`dist/server.mjs` and `dist/app.html` are pre-built so runtime requires **only Node.js >= 20** (no `npm install`).

To rebuild after editing `src/`:
```bash
cd mcp-apps/glb-viewer
npm install
npm run build
node test/smoke_test.mjs /abs/path/to/model.glb
```
