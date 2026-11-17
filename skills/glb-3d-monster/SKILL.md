---
name: glb-3d-monster
description: >-
  (💛) Procedural 3D .glb monster, character, and prop pipeline using Three.js + GLTFExporter in Node.js,
  paired with a 4-angle WebGL render sheet and an Adversarial Creator/Critic subagent loop (>= 8.5/10 gate).
---

# 3D GLB Monster & Prop Adversarial Pipeline (`glb-3d-monster`)

A battle-tested workflow for generating high-detail, Pixar/arcade-quality `.glb` 3D models purely in Node.js (`three` + `GLTFExporter`), rendering 4-angle inspection sheets with hardware WebGL, and iterating through an **Adversarial Critic** loop until every angle (`FRONT 0°`, `3/4 RIGHT 45°`, `BACK 180°`, `TOP-ISO 35°`) scores `>= 8.5 / 10`.

---

## 1. Architecture: Creator + Adversarial Critic Loop

For each 3D asset (or batch in parallel), run a pair of specialized subagents:

1. **`glb-creator`** (`EnableWriteTools: true`):
   - Writes a standalone ES module `scripts/gen_<slug>.mjs` using `three` + `GLTFExporter` -> `public/assets/models/<filename>.glb`.
   - Grounded at `y = 0` (`box.min.y = 0`), centered on X/Z, facing `+Z`.
   - Target budget: `8,000–16,000` triangles (up to `~45,000` for dense multi-item props like treasure hoards).
   - Renders a `1024×1024` 2×2 multi-angle sheet (`FRONT 0°`, `3/4 RIGHT 45°`, `BACK 180°`, `TOP-ISO 35°`) via `scripts/render_glb_sheet.mjs` (using `BypassSandbox: true` when Chrome lives outside the sandbox).
   - Verifies the PNG with `read_file` before reporting.

2. **`glb-critic`** (`EnableWriteTools: false`, multimodal `read_file`):
   - Inspects the 4-angle PNG sheet via `read_file` — never guesses.
   - Scores `/10` on: **Silhouette & Proportions**, **Face / Focal Details**, **Appendages / Wings / Limbs**, **Materials & Colors**, and **Back & Top Completeness**.
   - **Verdict**: `REJECTED` (`< 8.5/10`) with exact geometric/material fixes, or `APPROVED` (`>= 8.5/10`).
   - Loop continues (`send_message` between coordinator, creator, and critic) until `APPROVED`, then `git commit`.

---

## 2. Mandatory Three.js & GLTFExporter Pitfalls (Learned in Production)

| Pitfall | Symptom | Fix |
|---|---|---|
| **Inverted `LatheGeometry` winding** | Entire head, coins, or torso vanishes in `TOP-ISO (35°)` (backface-culled) | Order profile points **bottom-to-top** (increasing `y`). |
| **Mirrored spline/tube chirality** | Half of symmetrical tubes (e.g. snakes, horns) render inside-out | Check `dot(cross(normal, binormal), tangent) > 0` per frame; negate `binormal` if `< 0`. |
| **Stale `boundingSphere` frustum culling** | Parts of a merged/transformed mesh vanish in `TOP-ISO (35°)` | Call `geo.computeBoundingBox()` and `geo.computeBoundingSphere()` on **every** geometry before export. |
| **`.scale()` around world origin** | Scaling an already-elevated ribcage (`y = 1.4`) drops it `0.22m` into the belly | Scale around local origin *before* translating, or bake radii/heights directly. |
| **`ConeGeometry` apex direction** | Cone points backward/inward | `THREE.ConeGeometry` places apex at `+Y/2` and base at `-Y/2`. |
| **Node `GLTFExporter` textures** | `FileReader` / `Blob` errors in Node | Prefer sRGB-to-Linear **vertex colors** + `MeshStandardMaterial({ vertexColors: true })`, or embed PNG `normalMap`/`map` with Node polyfills (see `scripts/generate_monster_glbs.mjs`). |

---

## 3. Sculpting & Art Quality Checklist

- **No "primitive slop"**: Use `LatheGeometry`, `TubeGeometry` with `CatmullRomCurve3`, `ExtrudeGeometry` with bevels, and vertex-displaced `IcosahedronGeometry` (`mergeVertices` + `computeVertexNormals`).
- **Seamless joints**: Never stick raw sphere caps onto shoulders/hips or leave dark seam rings at wrists/ankles — blend deltoids, thighs, and necks smoothly.
- **Expressive faces**: Recessed eye sockets with brow ridges, colored irises, vertical/round pupils, and dual white specular catchlights (never dead blank spheres).
- **Wings, capes & drapery**: Add 3D aerodynamic camber, bony phalanges, and `THREE.DoubleSide` on open shells.
- **Abundant props & gems**: For coins/treasure, keep the under-mound inset (`0.94` scale) so tilted coins (`metalness: 0.86, roughness: 0.24`) emerge proudly above the surface; use non-indexed faceted geometries (`flatShading: true`, `roughness: 0.05`) for diamonds, rubies, emeralds, and tanzanites.
- **Complete 360°**: Never leave `BACK (180°)` as a smooth bowling ball — add spine ridges, hair/snakes on the nape, cape clasps, or mechanical levers.

---

## 4. Multi-Angle Sheet Renderer

Use [`scripts/render_glb_sheet.mjs`](./scripts/render_glb_sheet.mjs) (served locally over HTTP with `node_modules/three` + `puppeteer-core` + `/usr/bin/google-chrome-stable` with RTX GPU WebGL flags):

```bash
node scripts/render_glb_sheet.mjs public/assets/models/<model>.glb /tmp/<model>_sheet.png
```

## 5. Clickable Output in Antigravity

Always present approved `.glb` files as clickable `file://` Markdown links so the user can inspect them directly in the Antigravity GLB Viewer (`antigravity-glb-viewer`):

```markdown
- **My Monster** *(8.8/10)*: [my_monster.glb](file:///abs/path/to/public/assets/models/my_monster.glb)
```
