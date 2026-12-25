# CHANGELOG for glb-viewer-mcp

## 1.0.1 (2026-12-25)
- Fixed missing PBR colors/textures under strict MCP App CSP (`default-src 'none'`) by forcing `THREE.TextureLoader` instead of `ImageBitmapLoader` (which called `fetch('blob:...')` and was silently blocked).
- Added lightweight procedural PMREM studio environment map so metallic PBR materials render with crisp specular reflections.
- Added `--title` / `GLB_VIEWER_TITLE` support and automatically append `v1.0.1` to the MCP App entrypoint title so multi-host instances and versions are unmistakable in the UI.

## 1.0.0 (2026-12-24)
- Initial release of the portable **GLB 3D Viewer MCP App** (`mcp-apps/glb-viewer/`) implementing SEP-1865 (`@modelcontextprotocol/ext-apps`).
- Self-contained zero-runtime-dependency bundles (`dist/server.mjs` + `dist/app.html`, < 1 MB with vendored Three.js r170, GLTFLoader, OrbitControls, BufferGeometryUtils).
- Exposes `view_glb` (with inline + Antigravity `aux_pane`/`global` entrypoints), `list_glb_files`, and app-only `load_glb_data` (extension-whitelisted binary streaming under the 1 MiB trajectory cap).
- Preserves full GLB 3D Viewer v1.0.2 UX (360° auto-rotate turntable, speed presets, wireframe modes, pedestal/background/camera toggles, fixed-width skeletal animation selector, LOD filter, Prev/Next sibling browser, PNG snapshot, In Chat + Model Context pills, and interactive path picker).
- Registered in root `mcp_config.json` for zero-config Antigravity plugin discovery, plus Claude Code `claude mcp add` support.
