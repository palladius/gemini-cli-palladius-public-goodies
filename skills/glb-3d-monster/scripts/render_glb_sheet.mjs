#!/usr/bin/env node
/**
 * scripts/render_glb_sheet.mjs
 * Usage: node scripts/render_glb_sheet.mjs <input.glb> <output.png>
 * Renders a 1024x1024 2x2 multi-angle sheet (Front 0°, 3/4 Right, Back 180°, Top-Iso)
 * using Three.js + puppeteer-core + /usr/bin/google-chrome (RTX 5080 WebGL).
 */
import * as fs from 'fs';
import * as path from 'path';
import * as http from 'http';
import puppeteer from 'puppeteer-core';

const [, , inputGlb, outputPng] = process.argv;
if (!inputGlb || !outputPng) {
  console.error('Usage: node scripts/render_glb_sheet.mjs <input.glb> <output.png>');
  process.exit(1);
}

const glbAbs = path.resolve(inputGlb);
const pngAbs = path.resolve(outputPng);
const threeDir = path.resolve('node_modules/three');

if (!fs.existsSync(glbAbs)) {
  console.error('GLB not found:', glbAbs);
  process.exit(1);
}
fs.mkdirSync(path.dirname(pngAbs), { recursive: true });

const html = `<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { width: 1024px; height: 1024px; background: #0d1324; overflow: hidden; position: relative; font-family: monospace; }
    canvas { width: 1024px; height: 1024px; display: block; }
    .label { position: absolute; color: #e2e8f0; background: rgba(15,23,42,0.75); padding: 4px 10px; border-radius: 4px; font-size: 15px; font-weight: bold; border: 1px solid #334155; }
    #l1 { top: 10px; left: 10px; }
    #l2 { top: 10px; left: 522px; }
    #l3 { top: 522px; left: 10px; }
    #l4 { top: 522px; left: 522px; }
  </style>
  <script type="importmap">
    {
      "imports": {
        "three": "/three/build/three.module.js",
        "three/addons/": "/three/examples/jsm/"
      }
    }
  </script>
</head>
<body>
  <canvas id="c" width="1024" height="1024"></canvas>
  <div id="l1" class="label">FRONT (0°)</div>
  <div id="l2" class="label">3/4 RIGHT (45°)</div>
  <div id="l3" class="label">BACK (180°)</div>
  <div id="l4" class="label">TOP-ISO (35°)</div>
  <script type="module">
    import * as THREE from 'three';
    import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

    const canvas = document.getElementById('c');
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    renderer.setSize(1024, 1024, false);
    renderer.setScissorTest(true);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.25;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x111827);

    scene.add(new THREE.AmbientLight(0xffffff, 1.3));
    const key = new THREE.DirectionalLight(0xfff7ed, 2.4);
    key.position.set(4, 6, 5);
    scene.add(key);
    const rim = new THREE.DirectionalLight(0x60a5fa, 1.4);
    rim.position.set(-4, 3, -5);
    scene.add(rim);
    const fill = new THREE.DirectionalLight(0xfde68a, 0.8);
    fill.position.set(0, -4, 3);
    scene.add(fill);

    const grid = new THREE.GridHelper(6, 12, 0x334155, 0x1e293b);
    scene.add(grid);

    const loader = new GLTFLoader();
    loader.load('/model.glb', async (gltf) => {
      const root = gltf.scene;
      const box = new THREE.Box3().setFromObject(root);
      const size = box.getSize(new THREE.Vector3());
      const center = box.getCenter(new THREE.Vector3());
      const maxDim = Math.max(size.x, size.y, size.z, 0.001);
      const scale = 2.0 / maxDim;
      root.scale.setScalar(scale);
      root.position.set(-center.x * scale, -box.min.y * scale, -center.z * scale);
      scene.add(root);

      const targetY = (size.y * scale) * 0.45;
      const dist = 3.6;

      const views = [
        { x: 0, y: 512, pos: [0, targetY + 0.3, dist] },
        { x: 512, y: 512, pos: [dist * 0.72, targetY + 0.5, dist * 0.72] },
        { x: 0, y: 0, pos: [0, targetY + 0.3, -dist] },
        { x: 512, y: 0, pos: [dist * 0.65, targetY + dist * 0.75, dist * 0.65] },
      ];

      let tris = 0;
      root.traverse((o) => {
        if (o.isMesh && o.geometry) {
          const g = o.geometry;
          g.computeBoundingBox();
          g.computeBoundingSphere();
          o.frustumCulled = false;
          tris += g.index ? g.index.count / 3 : g.attributes.position.count / 3;
        }
      });

      const camera = new THREE.PerspectiveCamera(38, 1, 0.05, 100);
      for (const v of views) {
        renderer.setViewport(v.x, v.y, 512, 512);
        renderer.setScissor(v.x, v.y, 512, 512);
        camera.position.set(...v.pos);
        camera.lookAt(0, targetY, 0);
        renderer.render(scene, camera);
        await new Promise((r) => setTimeout(r, 40));
      }

      requestAnimationFrame(() => {
        requestAnimationFrame(() => {
          window.__RENDER_DONE = { tris: Math.round(tris), size: { x: +size.x.toFixed(2), y: +size.y.toFixed(2), z: +size.z.toFixed(2) } };
        });
      });
    }, undefined, (err) => {
      window.__RENDER_ERR = String(err);
    });
  </script>
</body>
</html>`;

const server = http.createServer((req, res) => {
  if (req.url === '/') {
    res.writeHead(200, { 'Content-Type': 'text/html' });
    res.end(html);
  } else if (req.url === '/model.glb') {
    res.writeHead(200, { 'Content-Type': 'model/gltf-binary' });
    fs.createReadStream(glbAbs).pipe(res);
  } else if (req.url.startsWith('/three/')) {
    const rel = req.url.slice('/three/'.length);
    const filePath = path.join(threeDir, rel);
    if (fs.existsSync(filePath) && fs.statSync(filePath).isFile()) {
      res.writeHead(200, { 'Content-Type': filePath.endsWith('.js') ? 'application/javascript' : 'application/octet-stream' });
      fs.createReadStream(filePath).pipe(res);
    } else {
      res.writeHead(404);
      res.end('Not found');
    }
  } else {
    res.writeHead(404);
    res.end('Not found');
  }
});

await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const port = server.address().port;

const chromePath = ['/usr/bin/google-chrome-stable', '/opt/google/chrome/google-chrome', '/usr/bin/google-chrome'].find((p) => fs.existsSync(p));
if (!chromePath) {
  console.error('No Chrome executable found');
  process.exit(1);
}

const browser = await puppeteer.launch({
  executablePath: chromePath,
  headless: 'new',
  args: [
    '--no-sandbox',
    '--disable-setuid-sandbox',
    '--use-gl=angle',
    '--use-angle=gl',
    '--enable-gpu-rasterization',
    '--enable-webgl',
    '--ignore-gpu-blocklist',
  ],
});

try {
  const page = await browser.newPage();
  await page.setViewport({ width: 1024, height: 1024, deviceScaleFactor: 1 });
  await page.goto(`http://127.0.0.1:${port}/`, { waitUntil: 'domcontentloaded' });
  const info = await page.waitForFunction(() => window.__RENDER_DONE || window.__RENDER_ERR, { timeout: 15000 });
  const val = await info.jsonValue();
  if (typeof val === 'string') {
    throw new Error('Render error: ' + val);
  }
  await page.screenshot({ path: pngAbs });
  console.log(JSON.stringify({ ok: true, png: pngAbs, ...val }));
} finally {
  await browser.close();
  server.close();
}
