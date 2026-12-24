import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { homedir } from 'node:os';
import { basename, dirname, extname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ALLOWED_EXTS = new Set(['.glb', '.gltf']);
const LOD_RE = /(?:[._-]lod\d+|[._-]mobile)\.(glb|gltf)$/i;
export const MAX_GLB_BYTES = 25 * 1024 * 1024; // 25 MiB safety cap for base64 transport

export function isAllowedGlbExtension(filePath) {
  return ALLOWED_EXTS.has(extname(filePath).toLowerCase());
}

export function resolveInputPath(rawPath) {
  if (!rawPath || typeof rawPath !== 'string') return null;
  let p = rawPath.trim();
  if (!p) return null;
  if (p.startsWith('file://')) {
    try {
      p = fileURLToPath(p);
    } catch {
      p = decodeURIComponent(p.replace(/^file:\/\//, ''));
    }
  }
  if (p === '~') {
    p = homedir();
  } else if (p.startsWith('~/')) {
    p = join(homedir(), p.slice(2));
  }
  return resolve(p);
}

/**
 * Resolves a local .glb / .gltf file path, or if given a directory,
 * picks the first .glb / .gltf model inside it (preferring non-LOD files).
 */
export function normalizeGlbFilePath(rawPath) {
  const p = resolveInputPath(rawPath);
  if (!p || !existsSync(p)) {
    return { ok: false, error: `Path not found: ${rawPath || '(empty)'}` };
  }
  let st;
  try {
    st = statSync(p);
  } catch (err) {
    return { ok: false, error: `Cannot access path: ${err.message}` };
  }

  if (st.isDirectory()) {
    const models = listGlbFilesInDirectory(p);
    if (models.length === 0) {
      return { ok: false, error: `No .glb or .gltf files found in directory: ${p}` };
    }
    const preferred = models.find((m) => !LOD_RE.test(m.filename)) || models[0];
    return { ok: true, filePath: preferred.file };
  }

  if (!st.isFile()) {
    return { ok: false, error: `Not a regular file: ${p}` };
  }
  if (!isAllowedGlbExtension(p)) {
    return {
      ok: false,
      error: `Unsupported file extension "${extname(p) || '(none)'}" — only .glb and .gltf files are allowed.`,
    };
  }
  return { ok: true, filePath: p };
}

export function parseGlbHeaderMetadata(filePath) {
  const meta = {
    gltfVersion: '2.0',
    generator: '',
    meshesCount: 0,
    nodesCount: 0,
    materialsCount: 0,
    texturesCount: 0,
    animationsCount: 0,
    skinsCount: 0,
    accessorsCount: 0,
    animationNames: [],
    materialNames: [],
    meshNames: [],
  };

  try {
    const ext = extname(filePath).toLowerCase();
    let json = null;

    if (ext === '.gltf') {
      json = JSON.parse(readFileSync(filePath, 'utf-8'));
    } else {
      const buf = readFileSync(filePath);
      if (buf.length >= 20) {
        const magic = buf.readUInt32LE(0);
        const version = buf.readUInt32LE(4);
        const chunk0Len = buf.readUInt32LE(12);
        const chunk0Type = buf.readUInt32LE(16);
        meta.gltfVersion = String(version);
        if (magic === 0x46546c67 && chunk0Type === 0x4e4f534a && buf.length >= 20 + chunk0Len) {
          const jsonStr = buf.subarray(20, 20 + chunk0Len).toString('utf-8');
          json = JSON.parse(jsonStr);
        }
      }
    }

    if (json && typeof json === 'object') {
      if (json.asset?.version) meta.gltfVersion = String(json.asset.version);
      if (json.asset?.generator) meta.generator = String(json.asset.generator);
      meta.meshesCount = Array.isArray(json.meshes) ? json.meshes.length : 0;
      meta.nodesCount = Array.isArray(json.nodes) ? json.nodes.length : 0;
      meta.materialsCount = Array.isArray(json.materials) ? json.materials.length : 0;
      meta.texturesCount = Array.isArray(json.textures) ? json.textures.length : 0;
      meta.animationsCount = Array.isArray(json.animations) ? json.animations.length : 0;
      meta.skinsCount = Array.isArray(json.skins) ? json.skins.length : 0;
      meta.accessorsCount = Array.isArray(json.accessors) ? json.accessors.length : 0;
      if (Array.isArray(json.animations)) {
        meta.animationNames = json.animations.map((a, i) => a?.name || `Animation_${i + 1}`);
      }
      if (Array.isArray(json.materials)) {
        meta.materialNames = json.materials.map((m, i) => m?.name || `Material_${i + 1}`);
      }
      if (Array.isArray(json.meshes)) {
        meta.meshNames = json.meshes.map((m, i) => m?.name || `Mesh_${i + 1}`);
      }
    }
  } catch (err) {
    console.error('[glb-viewer-mcp] header parse warning:', err.message);
  }

  return meta;
}

export function listGlbFilesInDirectory(dirPath, { maxDepth = 1, maxFiles = 200 } = {}) {
  const results = [];
  const root = resolveInputPath(dirPath);
  if (!root || !existsSync(root)) return results;

  function walk(dir, depth) {
    if (results.length >= maxFiles) return;
    let entries;
    try {
      entries = readdirSync(dir, { withFileTypes: true });
    } catch {
      return;
    }
    for (const entry of entries) {
      if (results.length >= maxFiles) break;
      if (entry.name.startsWith('.') || entry.name === 'node_modules') continue;
      const full = resolve(dir, entry.name);
      if (entry.isFile() && isAllowedGlbExtension(entry.name)) {
        let sizeBytes = 0;
        try {
          sizeBytes = statSync(full).size;
        } catch {
          // ignore
        }
        results.push({ filename: entry.name, file: full, sizeBytes });
      } else if (entry.isDirectory() && depth < maxDepth) {
        walk(full, depth + 1);
      }
    }
  }

  walk(root, 1);
  results.sort((a, b) => a.filename.localeCompare(b.filename, undefined, { numeric: true }));
  return results;
}

export function listSiblingGlbFiles(filePath) {
  const dir = dirname(filePath);
  const siblings = listGlbFilesInDirectory(dir, { maxDepth: 1, maxFiles: 500 });
  const currentIndex = Math.max(
    0,
    siblings.findIndex((s) => s.file === filePath),
  );
  return {
    directory: dir,
    siblings,
    currentIndex,
    totalSiblings: siblings.length,
  };
}

export function getGlbInfo(filePath) {
  const stat = statSync(filePath);
  const headerMeta = parseGlbHeaderMetadata(filePath);
  const folderInfo = listSiblingGlbFiles(filePath);
  return {
    file: filePath,
    filename: basename(filePath),
    sizeBytes: stat.size,
    mtimeMs: stat.mtimeMs,
    ...headerMeta,
    ...folderInfo,
  };
}

export function getGlbBundle(filePath) {
  const info = getGlbInfo(filePath);
  if (info.sizeBytes > MAX_GLB_BYTES) {
    throw new Error(
      `File "${info.filename}" is ${(info.sizeBytes / (1024 * 1024)).toFixed(1)} MB, which exceeds the ${(MAX_GLB_BYTES / (1024 * 1024)).toFixed(0)} MB inline transport limit.`,
    );
  }
  const base64 = readFileSync(filePath).toString('base64');
  return { info, base64 };
}

export function findDefaultFallbackGlb() {
  const envDefault = process.env.GLB_VIEWER_DEFAULT_FILE;
  if (envDefault) {
    const res = normalizeGlbFilePath(envDefault);
    if (res.ok) return res.filePath;
  }

  // Check current working directory (depth up to 2) for a sensible default model
  const cwdModels = listGlbFilesInDirectory(process.cwd(), { maxDepth: 2, maxFiles: 20 });
  if (cwdModels.length > 0) {
    const preferred = cwdModels.find((m) => !LOD_RE.test(m.filename)) || cwdModels[0];
    return preferred.file;
  }

  return null;
}

export function formatBytes(bytes) {
  if (!bytes) return '0 B';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}
