#!/usr/bin/env node
/**
 * Builds self-contained, zero-runtime-dependency bundles for the GLB Viewer MCP App:
 *   - dist/app.html   (single-file HTML with bundled @modelcontextprotocol/ext-apps + Three.js r170)
 *   - dist/server.mjs (single-file ESM Node.js MCP server — runnable with plain `node dist/server.mjs`)
 */
import { mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import esbuild from 'esbuild';

const ROOT = dirname(fileURLToPath(import.meta.url));
const DIST = join(ROOT, 'dist');
const VENDOR = join(ROOT, 'vendor');

mkdirSync(DIST, { recursive: true });

// Plugin that resolves bare "three" and Three.js addon relative imports to our vendored r170 files
const vendoredThreePlugin = {
  name: 'vendored-three',
  setup(build) {
    build.onResolve({ filter: /^three$/ }, () => ({
      path: join(VENDOR, 'three.module.js'),
    }));
    build.onResolve({ filter: /^\.\.\/utils\/BufferGeometryUtils\.js$/ }, () => ({
      path: join(VENDOR, 'BufferGeometryUtils.js'),
    }));
  },
};

// 1. Bundle browser UI client -> single self-contained dist/app.html
const uiResult = await esbuild.build({
  entryPoints: [join(ROOT, 'src', 'app-client.mjs')],
  bundle: true,
  minify: true,
  format: 'iife',
  target: ['es2022'],
  write: false,
  plugins: [vendoredThreePlugin],
});

const uiJs = uiResult.outputFiles[0].text.replace(/<\/script/gi, '<\\/script');
const templateHtml = readFileSync(join(ROOT, 'src', 'app.template.html'), 'utf-8');
if (!templateHtml.includes('/*__APP_BUNDLE__*/')) {
  throw new Error('Missing /*__APP_BUNDLE__*/ placeholder in src/app.template.html');
}
const finalHtml = templateHtml.replace('/*__APP_BUNDLE__*/', () => uiJs);
const appHtmlPath = join(DIST, 'app.html');
writeFileSync(appHtmlPath, finalHtml, 'utf-8');

// 2. Bundle MCP stdio server -> single zero-dep dist/server.mjs
const serverOutPath = join(DIST, 'server.mjs');
await esbuild.build({
  entryPoints: [join(ROOT, 'src', 'server.mjs')],
  bundle: true,
  minify: false,
  platform: 'node',
  format: 'esm',
  target: ['node20'],
  outfile: serverOutPath,
  banner: {
    js: [
      'import { createRequire as __createRequire } from "node:module";',
      'const require = __createRequire(import.meta.url);',
    ].join('\n'),
  },
});

const htmlSizeKb = (statSync(appHtmlPath).size / 1024).toFixed(1);
const srvSizeKb = (statSync(serverOutPath).size / 1024).toFixed(1);
console.log(`✅ Built ${resolve(appHtmlPath)} (${htmlSizeKb} KB)`);
console.log(`✅ Built ${resolve(serverOutPath)} (${srvSizeKb} KB)`);
