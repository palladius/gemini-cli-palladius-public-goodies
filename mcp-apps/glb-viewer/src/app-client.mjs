import {
  App,
  applyDocumentTheme,
  applyHostStyleVariables,
} from '@modelcontextprotocol/ext-apps';
import * as THREE from 'three';
import { OrbitControls } from '../vendor/OrbitControls.js';
import { GLTFLoader } from '../vendor/GLTFLoader.js';

const LOD_RE = /(?:[._-]lod\d+|[._-]mobile)\.(glb|gltf)$/i;

const app = new App({ name: 'GLB 3D Viewer', version: '1.0.1' }, {});

let hostCaps = {};
let currentFile = '';
let glbMeta = null;
let allSiblings = [];
let siblings = [];
let currentIndex = 0;
let showLod = false;
let loadRequestSeq = 0;

// DOM refs
const container = document.getElementById('canvas-container');
const statusOverlay = document.getElementById('status-overlay');
const statusText = document.getElementById('status-text');
const pathBar = document.getElementById('path-bar');
const pathInput = document.getElementById('path-input');
const siblingSelect = document.getElementById('sibling-select');
const animSelect = document.getElementById('anim-select');
const btnContext = document.getElementById('btn-context');

// Three.js scene setup
const renderer = new THREE.WebGLRenderer({
  antialias: true,
  alpha: true,
  preserveDrawingBuffer: true,
  powerPreference: 'high-performance',
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(container.clientWidth || 640, container.clientHeight || 420);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.18;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
container.appendChild(renderer.domElement);

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(
  38,
  (container.clientWidth || 640) / (container.clientHeight || 420),
  0.05,
  100,
);
camera.position.set(0, 1.45, 3.6);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.target.set(0, 0.95, 0);
controls.autoRotate = true;
controls.autoRotateSpeed = 3.6;
controls.minDistance = 0.4;
controls.maxDistance = 18;

const hemiLight = new THREE.HemisphereLight(0xffffff, 0x334155, 1.35);
hemiLight.position.set(0, 10, 0);
scene.add(hemiLight);

const keyLight = new THREE.DirectionalLight(0xfff7ed, 2.2);
keyLight.position.set(3.5, 5.5, 4.0);
keyLight.castShadow = true;
keyLight.shadow.mapSize.width = 1024;
keyLight.shadow.mapSize.height = 1024;
keyLight.shadow.camera.near = 0.5;
keyLight.shadow.camera.far = 15;
scene.add(keyLight);

const fillLight = new THREE.DirectionalLight(0x93c5fd, 1.15);
fillLight.position.set(-4.0, 2.8, 2.0);
scene.add(fillLight);

const rimLight = new THREE.DirectionalLight(0xfde047, 1.25);
rimLight.position.set(0, 4.0, -4.5);
scene.add(rimLight);

// Lightweight procedural PMREM studio environment so metallic PBR materials
// (gold armor, chrome, glass) reflect rich highlights instead of flat black.
try {
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  envScene.background = new THREE.Color(0x2b3040);
  const envLight1 = new THREE.Mesh(
    new THREE.PlaneGeometry(12, 12),
    new THREE.MeshBasicMaterial({ color: 0xfff8eb, side: THREE.DoubleSide }),
  );
  envLight1.position.set(5, 7, 5);
  envLight1.lookAt(0, 0, 0);
  envScene.add(envLight1);
  const envLight2 = new THREE.Mesh(
    new THREE.PlaneGeometry(10, 10),
    new THREE.MeshBasicMaterial({ color: 0x93c5fd, side: THREE.DoubleSide }),
  );
  envLight2.position.set(-6, 4, -3);
  envLight2.lookAt(0, 0, 0);
  envScene.add(envLight2);
  const envLight3 = new THREE.Mesh(
    new THREE.PlaneGeometry(14, 14),
    new THREE.MeshBasicMaterial({ color: 0x475569, side: THREE.DoubleSide }),
  );
  envLight3.position.set(0, -5, 0);
  envLight3.lookAt(0, 0, 0);
  envScene.add(envLight3);
  scene.environment = pmrem.fromScene(envScene, 0.04).texture;
  pmrem.dispose();
} catch (e) {
  console.warn('[glb-viewer-mcp] PMREM studio env skipped:', e);
}

const pedestalGroup = new THREE.Group();
const discMesh = new THREE.Mesh(
  new THREE.CylinderGeometry(1.15, 1.24, 0.08, 64),
  new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.65, roughness: 0.32 }),
);
discMesh.position.y = -0.04;
discMesh.receiveShadow = true;
pedestalGroup.add(discMesh);

const ringMesh = new THREE.Mesh(
  new THREE.RingGeometry(1.11, 1.145, 64),
  new THREE.MeshBasicMaterial({
    color: 0x60a5fa,
    side: THREE.DoubleSide,
    transparent: true,
    opacity: 0.65,
  }),
);
ringMesh.rotation.x = -Math.PI / 2;
ringMesh.position.y = 0.002;
pedestalGroup.add(ringMesh);

const gridHelper = new THREE.PolarGridHelper(1.1, 12, 5, 64, 0x334155, 0x1e293b);
gridHelper.position.y = 0.001;
pedestalGroup.add(gridHelper);
scene.add(pedestalGroup);

const modelRoot = new THREE.Group();
scene.add(modelRoot);

const wireOverlayRoot = new THREE.Group();
scene.add(wireOverlayRoot);

const loader = new GLTFLoader();
// MCP Apps run under strict default CSP (`default-src 'none'`; `img-src` allows `blob:`/`data:`,
// while `connect-src` blocks `fetch('blob:...')`). Three.js GLTFLoader defaults to
// `ImageBitmapLoader` which calls `fetch(blobUrl)` and silently drops every embedded texture!
// Force `THREE.TextureLoader` (uses <img> with `blob:`/`data:`) so all PBR colors & textures load.
loader.register((parser) => {
  parser.textureLoader = new THREE.TextureLoader(parser.options.manager);
  parser.textureLoader.setCrossOrigin(parser.options.crossOrigin);
  parser.textureLoader.setRequestHeader(parser.options.requestHeader);
  return { name: 'MCP_APP_CSP_TEXTURE_LOADER' };
});
const clock = new THREE.Clock();

let mixer = null;
let animations = [];
let activeAnimIdx = 0;
let currentAction = null;

let autoRotateEnabled = true;
const speedPresets = [
  { label: '⚡ 1x', speed: 3.6 },
  { label: '🏃 2x', speed: 7.2 },
  { label: '🚀 4x', speed: 14.4 },
  { label: '🐢 0.5x', speed: 1.8 },
  { label: '↩️ -1x', speed: -3.6 },
];
let speedIdx = 0;

let wireMode = 0;
let pedestalVisible = true;
const bgClasses = ['', 'bg-emerald', 'bg-black', 'bg-light', 'bg-checker'];
let bgIdx = 0;

const camPresets = [
  { name: '3/4', pos: [0, 1.38, 3.35], target: [0, 0.92, 0] },
  { name: 'Front', pos: [0, 1.05, 3.2], target: [0, 0.95, 0] },
  { name: 'Side', pos: [3.2, 1.1, 0], target: [0, 0.95, 0] },
  { name: 'Top', pos: [0, 4.2, 0.01], target: [0, 0, 0] },
];
let camPresetIdx = 0;

const runtimeStats = {
  triangles: 0,
  vertices: 0,
  meshes: 0,
  materials: 0,
  bones: 0,
  bboxSize: [0, 0, 0],
};

function formatBytes(b) {
  if (!b) return '0 B';
  if (b < 1024) return `${b} B`;
  if (b < 1024 * 1024) return `${(b / 1024).toFixed(1)} KB`;
  return `${(b / (1024 * 1024)).toFixed(2)} MB`;
}

function formatNum(n) {
  return Number(n || 0).toLocaleString('it-IT');
}

function escapeHtml(s) {
  return String(s ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function base64ToArrayBuffer(b64) {
  const bin = atob(b64);
  const len = bin.length;
  const bytes = new Uint8Array(len);
  for (let i = 0; i < len; i++) {
    bytes[i] = bin.charCodeAt(i);
  }
  return bytes.buffer;
}

function showStatus(msg, { openPathPicker = false } = {}) {
  statusOverlay.style.display = 'flex';
  statusText.textContent = msg;
  if (openPathPicker) {
    pathBar.classList.add('open');
  }
}

function hideStatus() {
  statusOverlay.style.display = 'none';
}

function applyHostContext(ctx) {
  if (!ctx) return;
  if (ctx.theme) applyDocumentTheme(ctx.theme);
  if (ctx.styles?.variables) applyHostStyleVariables(ctx.styles.variables);
}

function updateGifBadge() {
  const pill = document.getElementById('gif-pill');
  const txt = document.getElementById('gif-status-text');
  const btn = document.getElementById('btn-autorotate');
  const pauseBtn = document.getElementById('btn-pause');
  const preset = speedPresets[speedIdx];
  if (autoRotateEnabled) {
    pill.classList.remove('paused');
    txt.textContent = 'AUTO-ROTATE GIF • ' + preset.label.replace(/^[^ ]+ /, '');
    btn.classList.add('active');
    btn.textContent = '🔄 Auto-Rotate: ON';
    pauseBtn.classList.remove('active');
    pauseBtn.textContent = '⏸️ Pausa';
  } else {
    pill.classList.add('paused');
    txt.textContent = '⏸️ IN PAUSA (CLICCA O SPAZIO PER PLAY)';
    btn.classList.remove('active');
    btn.textContent = '🔄 Auto-Rotate: OFF';
    pauseBtn.classList.add('active');
    pauseBtn.textContent = '▶️ Play';
  }
}

function updateNavUI() {
  const total = Math.max(1, siblings.length);
  const cur = siblings.length > 0 ? currentIndex + 1 : 1;
  document.getElementById('model-counter').textContent = `${cur} / ${total}`;

  const disablePrev = siblings.length <= 1 || currentIndex <= 0;
  const disableNext = siblings.length <= 1 || currentIndex >= siblings.length - 1;
  document.getElementById('top-prev').disabled = disablePrev;
  document.getElementById('top-next').disabled = disableNext;
  document.getElementById('mega-prev').disabled = disablePrev;
  document.getElementById('mega-next').disabled = disableNext;

  const titleEl = document.getElementById('filename');
  if (siblings.length > 1) {
    siblingSelect.style.display = 'inline-block';
    titleEl.style.display = 'none';
    siblingSelect.innerHTML = '';
    siblings.forEach((s, idx) => {
      const opt = document.createElement('option');
      opt.value = s.file;
      opt.textContent = `${idx + 1}. ${s.filename}`;
      if (idx === currentIndex) opt.selected = true;
      siblingSelect.appendChild(opt);
    });
  } else {
    siblingSelect.style.display = 'none';
    titleEl.style.display = 'inline';
  }
}

function applyLodFilter() {
  siblings = showLod
    ? allSiblings.slice()
    : allSiblings.filter((s) => !LOD_RE.test(s.filename || '') || s.file === currentFile);
  const idx = siblings.findIndex((s) => s.file === currentFile);
  currentIndex = idx >= 0 ? idx : 0;
  const lodBtn = document.getElementById('btn-lod');
  lodBtn.textContent = showLod ? '🧹 LOD: SÌ' : '🧹 LOD: NO';
  lodBtn.classList.toggle('active', !showLod);
  updateNavUI();
}

function clearCurrentModel() {
  if (mixer) {
    mixer.stopAllAction();
    mixer = null;
  }
  animations = [];
  currentAction = null;
  while (modelRoot.children.length > 0) {
    modelRoot.remove(modelRoot.children[0]);
  }
  while (wireOverlayRoot.children.length > 0) {
    wireOverlayRoot.remove(wireOverlayRoot.children[0]);
  }
}

function applyWireframeMode() {
  const btn = document.getElementById('btn-wire');
  btn.classList.toggle('active', wireMode > 0);
  if (wireMode === 0) btn.textContent = '🕸️ Wire';
  else if (wireMode === 1) btn.textContent = '🕸️ Overlay';
  else btn.textContent = '🕸️ Pure';

  wireOverlayRoot.visible = wireMode === 1;
  modelRoot.traverse((child) => {
    if (child.isMesh && child.material) {
      const mats = Array.isArray(child.material) ? child.material : [child.material];
      mats.forEach((m) => {
        m.wireframe = wireMode === 2;
      });
    }
  });
}

function populateInfoDrawer() {
  if (!glbMeta) return;
  const grid = document.getElementById('info-grid');
  const dims = runtimeStats.bboxSize.map((v) => v.toFixed(2)).join(' × ');
  const rows = [
    ['File', glbMeta.filename],
    ['Dimensione', formatBytes(glbMeta.sizeBytes)],
    ['Triangoli', formatNum(runtimeStats.triangles)],
    ['Vertici', formatNum(runtimeStats.vertices)],
    ['Mesh / Nodi', `${runtimeStats.meshes} / ${glbMeta.nodesCount || '–'}`],
    ['Materiali / Tex', `${runtimeStats.materials} / ${glbMeta.texturesCount || 0}`],
    ['Ossa (Rig)', formatNum(runtimeStats.bones)],
    ['Animazioni', String(animations.length)],
    ['BBox (orig)', dims],
    [
      'glTF / Gen',
      (glbMeta.gltfVersion || '2.0') + (glbMeta.generator ? ` • ${glbMeta.generator}` : ''),
    ],
  ];
  grid.innerHTML = rows
    .map(([k, v]) => `<dt>${escapeHtml(k)}</dt><dd>${escapeHtml(v)}</dd>`)
    .join('');
  document.getElementById('info-extra').innerHTML =
    `<b>Percorso:</b> <code>${escapeHtml(glbMeta.file)}</code>`;
}

function buildTelemetryMarkdown() {
  if (!glbMeta) return '';
  return [
    `🧊 **[${glbMeta.filename}](file://${glbMeta.file})** (${formatBytes(glbMeta.sizeBytes)})`,
    `- **Poligoni:** ${formatNum(runtimeStats.triangles)} triangoli (${formatNum(runtimeStats.vertices)} vertici)`,
    `- **Mesh / Materiali:** ${runtimeStats.meshes} mesh, ${runtimeStats.materials} materiali`,
    `- **Animazioni / Ossa:** ${animations.length} animazioni, ${runtimeStats.bones} ossa`,
    `- **Percorso:** \`${glbMeta.file}\``,
  ].join('\n');
}

async function renderFromBundle(bundle) {
  const info = bundle.info;
  glbMeta = info;
  currentFile = info.file;
  pathInput.value = info.file;
  allSiblings = info.siblings || [];
  applyLodFilter();

  document.getElementById('filename').textContent = info.filename;
  document.getElementById('filename').title = info.file;
  document.getElementById('size-badge').textContent = formatBytes(info.sizeBytes);
  updateNavUI();

  const arrayBuffer = base64ToArrayBuffer(bundle.base64);
  const gltf = await new Promise((resolveLoad, rejectLoad) => {
    loader.parse(arrayBuffer, '', resolveLoad, rejectLoad);
  });

  clearCurrentModel();

  const model = gltf.scene || gltf.scenes[0];

  const box = new THREE.Box3().setFromObject(model);
  const size = box.getSize(new THREE.Vector3());
  runtimeStats.bboxSize = [size.x, size.y, size.z];

  const maxDim = Math.max(size.x, size.y, size.z, 0.001);
  const targetScale = 1.95 / maxDim;
  model.scale.setScalar(targetScale);

  const scaledBox = new THREE.Box3().setFromObject(model);
  const scaledCenter = scaledBox.getCenter(new THREE.Vector3());
  model.position.x -= scaledCenter.x;
  model.position.z -= scaledCenter.z;
  model.position.y -= scaledBox.min.y;

  let tris = 0;
  let verts = 0;
  let meshes = 0;
  let bones = 0;
  const matSet = new Set();

  model.traverse((child) => {
    if (child.isBone) bones++;
    if (child.isMesh) {
      meshes++;
      child.castShadow = true;
      child.receiveShadow = true;
      const geo = child.geometry;
      if (geo) {
        const pos = geo.attributes.position;
        if (pos) verts += pos.count;
        if (geo.index) tris += Math.round(geo.index.count / 3);
        else if (pos) tris += Math.round(pos.count / 3);
      }
      const mats = Array.isArray(child.material) ? child.material : [child.material];
      mats.forEach((m) => {
        if (!m) return;
        matSet.add(m.uuid);
        if (geo && geo.attributes.color && !m.map) {
          m.vertexColors = true;
          m.needsUpdate = true;
        }
      });
    }
  });

  runtimeStats.triangles = tris;
  runtimeStats.vertices = verts;
  runtimeStats.meshes = meshes;
  runtimeStats.materials = matSet.size;
  runtimeStats.bones = bones;

  modelRoot.add(model);

  const wireClone = model.clone(true);
  const wireOverlayMat = new THREE.MeshBasicMaterial({
    color: 0x38bdf8,
    wireframe: true,
    transparent: true,
    opacity: 0.38,
    depthTest: true,
  });
  wireClone.traverse((c) => {
    if (c.isMesh) c.material = wireOverlayMat;
  });
  wireOverlayRoot.add(wireClone);
  applyWireframeMode();

  const finalBox = new THREE.Box3().setFromObject(model);
  const finalHeight = Math.max(0.4, finalBox.max.y - finalBox.min.y);
  controls.target.set(0, finalHeight * 0.48, 0);
  controls.update();

  animations = gltf.animations || [];
  if (animations.length > 0) {
    mixer = new THREE.AnimationMixer(model);
    activeAnimIdx = 0;
    currentAction = mixer.clipAction(animations[0]);
    currentAction.play();
    animSelect.innerHTML = '';
    animations.forEach((clip, idx) => {
      const opt = document.createElement('option');
      opt.value = String(idx);
      opt.textContent = `🎬 ${idx + 1}/${animations.length} ${clip.name || `Anim ${idx + 1}`}`;
      animSelect.appendChild(opt);
    });
    const staticOpt = document.createElement('option');
    staticOpt.value = 'static';
    staticOpt.textContent = '⏸️ Posa Statica';
    animSelect.appendChild(staticOpt);
    animSelect.value = '0';
    animSelect.style.display = 'inline-block';
  } else {
    animSelect.style.display = 'none';
  }

  document.getElementById('poly-pill').textContent =
    `${formatNum(tris)} tris • ${formatNum(verts)} verts • ${meshes} ${meshes === 1 ? 'mesh' : 'meshes'}`;

  populateInfoDrawer();
  hideStatus();
}

async function loadGlbViaServer(filePath) {
  if (!filePath) {
    showStatus('📂 Inserisci il percorso di un file .glb / .gltf nella barra in alto', {
      openPathPicker: true,
    });
    return;
  }

  const seq = ++loadRequestSeq;
  const label = filePath.split('/').pop() || filePath;
  showStatus(`⏳ Caricamento 3D ${label}...`);

  try {
    const res = await app.callServerTool({
      name: 'load_glb_data',
      arguments: { file: filePath },
    });
    if (seq !== loadRequestSeq) return; // superseded by newer selection

    const data = res?.structuredContent;
    if (res?.isError || data?.error || !data?.base64) {
      const errMsg =
        data?.error ||
        res?.content?.find((c) => c.type === 'text')?.text ||
        'Errore nel caricamento del modello GLB.';
      showStatus(`⚠️ ${errMsg}`, { openPathPicker: true });
      return;
    }

    pathBar.classList.remove('open');
    await renderFromBundle(data);
  } catch (err) {
    if (seq !== loadRequestSeq) return;
    console.error('[glb-viewer-mcp] load error:', err);
    showStatus(`⚠️ Errore caricamento GLB: ${err.message}`, { openPathPicker: true });
  }
}

// UI actions
function stepModel(delta) {
  if (siblings.length <= 1) return;
  const nextIdx = Math.max(0, Math.min(siblings.length - 1, currentIndex + delta));
  if (nextIdx !== currentIndex) {
    loadGlbViaServer(siblings[nextIdx].file);
  }
}

function toggleAutoRotate() {
  autoRotateEnabled = !autoRotateEnabled;
  controls.autoRotate = autoRotateEnabled;
  updateGifBadge();
}

function cycleSpeed() {
  speedIdx = (speedIdx + 1) % speedPresets.length;
  const preset = speedPresets[speedIdx];
  controls.autoRotateSpeed = preset.speed;
  document.getElementById('btn-speed').textContent = preset.label;
  if (!autoRotateEnabled) {
    autoRotateEnabled = true;
    controls.autoRotate = true;
  }
  updateGifBadge();
}

function cycleWireframe() {
  wireMode = (wireMode + 1) % 3;
  applyWireframeMode();
}

function togglePedestal() {
  pedestalVisible = !pedestalVisible;
  pedestalGroup.visible = pedestalVisible;
  document.getElementById('btn-pedestal').classList.toggle('active', pedestalVisible);
}

function cycleBackground() {
  const wrapper = document.getElementById('viewport-wrapper');
  bgClasses.forEach((cls) => {
    if (cls) wrapper.classList.remove(cls);
  });
  bgIdx = (bgIdx + 1) % bgClasses.length;
  if (bgClasses[bgIdx]) wrapper.classList.add(bgClasses[bgIdx]);
}

function cycleCameraPreset() {
  camPresetIdx = (camPresetIdx + 1) % camPresets.length;
  const p = camPresets[camPresetIdx];
  camera.position.set(p.pos[0], p.pos[1], p.pos[2]);
  controls.target.set(p.target[0], p.target[1], p.target[2]);
  controls.update();
  document.getElementById('btn-cam').textContent = `🎥 ${p.name}`;
}

function selectAnimation(val) {
  if (!mixer || animations.length === 0) return;
  mixer.stopAllAction();
  if (val === 'static') {
    activeAnimIdx = animations.length;
    return;
  }
  const idx = Math.max(0, Math.min(animations.length - 1, parseInt(val, 10) || 0));
  activeAnimIdx = idx;
  currentAction = mixer.clipAction(animations[idx]);
  currentAction.reset().play();
}

function toggleInfoDrawer() {
  const drawer = document.getElementById('info-drawer');
  const open = drawer.style.display === 'block';
  drawer.style.display = open ? 'none' : 'block';
  document.getElementById('btn-info').classList.toggle('active', !open);
}

async function copyPngSnapshot() {
  const btn = document.getElementById('btn-snap');
  const orig = btn.textContent;
  try {
    renderer.render(scene, camera);
    const blob = await new Promise((r) => renderer.domElement.toBlob(r, 'image/png'));
    if (blob && navigator.clipboard && window.ClipboardItem) {
      await navigator.clipboard.write([new ClipboardItem({ 'image/png': blob })]);
      btn.textContent = '✅ PNG Copiato!';
    } else {
      const url = renderer.domElement.toDataURL('image/png');
      const a = document.createElement('a');
      a.href = url;
      a.download = (glbMeta?.filename || 'model').replace(/\.(glb|gltf)$/i, '') + '-snapshot.png';
      a.click();
      btn.textContent = '💾 Scaricato!';
    }
  } catch (e) {
    console.error(e);
    btn.textContent = '⚠️ Errore';
  }
  setTimeout(() => {
    btn.textContent = orig;
  }, 2000);
}

async function sendToChat() {
  if (!glbMeta) return;
  const btn = document.getElementById('btn-chat');
  const orig = btn.textContent;
  const msg = buildTelemetryMarkdown();
  try {
    btn.textContent = '⏳...';
    if (hostCaps?.message) {
      const res = await app.sendMessage({
        role: 'user',
        content: [{ type: 'text', text: msg }],
      });
      if (!res?.isError) {
        btn.textContent = '✅ Inviato!';
        setTimeout(() => {
          btn.textContent = orig;
        }, 2000);
        return;
      }
    }
    await navigator.clipboard.writeText(msg);
    btn.textContent = '📋 Copiato!';
  } catch (e) {
    console.error(e);
    btn.textContent = '⚠️ Errore';
  }
  setTimeout(() => {
    btn.textContent = orig;
  }, 2000);
}

async function attachModelContext() {
  if (!glbMeta || !hostCaps?.updateModelContext) return;
  const orig = btnContext.textContent;
  try {
    btnContext.textContent = '⏳...';
    const summary = `${formatNum(runtimeStats.triangles)} tris, ${runtimeStats.meshes} meshes, ${formatBytes(glbMeta.sizeBytes)}`;
    await app.updateModelContext({
      content: [
        {
          type: 'text',
          text: buildTelemetryMarkdown(),
          _meta: {
            'com.google.antigravity/ui': {
              label: `🧊 ${glbMeta.filename}`,
              description: summary,
            },
          },
        },
      ],
    });
    btnContext.textContent = '✅ Allegato!';
  } catch (e) {
    console.error(e);
    btnContext.textContent = '⚠️ Errore';
  }
  setTimeout(() => {
    btnContext.textContent = orig;
  }, 2000);
}

// Wire DOM events
document.getElementById('top-prev').addEventListener('click', (e) => { stepModel(-1); e.currentTarget.blur(); });
document.getElementById('top-next').addEventListener('click', (e) => { stepModel(1); e.currentTarget.blur(); });
document.getElementById('mega-prev').addEventListener('click', (e) => { stepModel(-1); e.currentTarget.blur(); });
document.getElementById('mega-next').addEventListener('click', (e) => { stepModel(1); e.currentTarget.blur(); });
document.getElementById('btn-open').addEventListener('click', (e) => {
  pathBar.classList.toggle('open');
  if (pathBar.classList.contains('open')) pathInput.focus();
  e.currentTarget.blur();
});
document.getElementById('btn-load-path').addEventListener('click', () => loadGlbViaServer(pathInput.value.trim()));
document.getElementById('btn-close-path').addEventListener('click', () => pathBar.classList.remove('open'));
pathInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') loadGlbViaServer(pathInput.value.trim());
  if (e.key === 'Escape') pathBar.classList.remove('open');
});
siblingSelect.addEventListener('change', (e) => {
  if (e.target.value) loadGlbViaServer(e.target.value);
});
document.getElementById('btn-lod').addEventListener('click', (e) => {
  showLod = !showLod;
  applyLodFilter();
  e.currentTarget.blur();
});
document.getElementById('btn-pause').addEventListener('click', (e) => { toggleAutoRotate(); e.currentTarget.blur(); });
document.getElementById('btn-autorotate').addEventListener('click', (e) => { toggleAutoRotate(); e.currentTarget.blur(); });
document.getElementById('gif-pill').addEventListener('click', toggleAutoRotate);
document.getElementById('btn-speed').addEventListener('click', (e) => { cycleSpeed(); e.currentTarget.blur(); });
document.getElementById('btn-wire').addEventListener('click', (e) => { cycleWireframe(); e.currentTarget.blur(); });
document.getElementById('btn-pedestal').addEventListener('click', (e) => { togglePedestal(); e.currentTarget.blur(); });
document.getElementById('btn-bg').addEventListener('click', (e) => { cycleBackground(); e.currentTarget.blur(); });
document.getElementById('btn-cam').addEventListener('click', (e) => { cycleCameraPreset(); e.currentTarget.blur(); });
animSelect.addEventListener('change', (e) => { selectAnimation(e.target.value); e.currentTarget.blur(); });
document.getElementById('btn-info').addEventListener('click', (e) => { toggleInfoDrawer(); e.currentTarget.blur(); });
document.getElementById('btn-close-info').addEventListener('click', toggleInfoDrawer);
document.getElementById('btn-snap').addEventListener('click', (e) => { copyPngSnapshot(); e.currentTarget.blur(); });
document.getElementById('btn-chat').addEventListener('click', (e) => { sendToChat(); e.currentTarget.blur(); });
btnContext.addEventListener('click', (e) => { attachModelContext(); e.currentTarget.blur(); });

document.querySelectorAll('a[data-external-href]').forEach((link) => {
  link.addEventListener('click', (e) => {
    const url = link.getAttribute('data-external-href');
    if (url && hostCaps?.openLinks) {
      e.preventDefault();
      app.openLink({ url }).catch(() => {});
    }
  });
});

renderer.domElement.addEventListener('pointerdown', () => {
  try {
    window.focus();
    container.focus({ preventScroll: true });
  } catch {
    // ignore
  }
});

window.addEventListener(
  'keydown',
  (e) => {
    if (
      e.target &&
      (e.target.tagName === 'INPUT' ||
        e.target.tagName === 'SELECT' ||
        e.target.tagName === 'TEXTAREA')
    ) {
      return;
    }
    if (e.key === 'ArrowLeft' || e.key === 'PageUp') {
      e.preventDefault();
      stepModel(-1);
    } else if (e.key === 'ArrowRight' || e.key === 'PageDown') {
      e.preventDefault();
      stepModel(1);
    } else if (e.code === 'Space' || e.key === ' ') {
      e.preventDefault();
      e.stopPropagation();
      toggleAutoRotate();
    } else if (e.key === 'w' || e.key === 'W') {
      cycleWireframe();
    }
  },
  true,
);

const ro = new ResizeObserver(() => {
  const w = container.clientWidth || 640;
  const h = container.clientHeight || 420;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
});
ro.observe(container);

function animate() {
  requestAnimationFrame(animate);
  const dt = clock.getDelta();
  if (mixer) mixer.update(dt);
  controls.update();
  renderer.render(scene, camera);
}
animate();
updateGifBadge();

// Register ALL MCP App handlers BEFORE app.connect() so no notification is missed!
app.ontoolinput = ({ arguments: args }) => {
  if (args?.file) {
    showStatus(`⏳ Preparazione ${String(args.file).split('/').pop()}...`);
  }
};

app.ontoolresult = (result) => {
  const sc = result?.structuredContent;
  if (result?.isError || sc?.error) {
    const msg =
      sc?.error ||
      result?.content?.find((c) => c.type === 'text')?.text ||
      'Errore apertura file GLB.';
    showStatus(`⚠️ ${msg}`, { openPathPicker: true });
    return;
  }

  // Case 1: full bundle already included
  if (sc?.info && sc?.base64) {
    renderFromBundle(sc).catch((err) => showStatus(`⚠️ ${err.message}`, { openPathPicker: true }));
    return;
  }

  // Case 2: lightweight metadata returned by view_glb -> stream binary via app-only load_glb_data
  if (sc?.info?.file) {
    loadGlbViaServer(sc.info.file);
    return;
  }

  // Case 3: launched with `{}` and no default model found
  showStatus(sc?.message || '📂 Inserisci un percorso .glb / .gltf nella barra in alto', {
    openPathPicker: true,
  });
};

app.ontoolcancelled = () => {
  showStatus('⏹️ Operazione annullata.');
};

app.onhostcontextchanged = (ctx) => {
  applyHostContext(ctx);
};

// Connect to MCP Apps host
async function boot() {
  try {
    await app.connect();
    const ctx = app.getHostContext();
    applyHostContext(ctx);
    hostCaps = app.getHostCapabilities() || {};
    if (hostCaps.updateModelContext) {
      btnContext.style.display = 'inline-flex';
    }
  } catch (err) {
    console.error('[glb-viewer-mcp] connect failed:', err);
    showStatus(`⚠️ MCP host handshake failed: ${err.message}`);
  }
}

boot();
