#!/usr/bin/env node
/**
 * End-to-end stdio MCP JSON-RPC smoke test for the bundled GLB Viewer MCP App.
 * Runs against `dist/server.mjs` (zero runtime dependencies beyond Node >= 20).
 */
import assert from 'node:assert/strict';
import { existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { RESOURCE_MIME_TYPE } from '@modelcontextprotocol/ext-apps/server';

const TEST_DIR = dirname(fileURLToPath(import.meta.url));
const SERVER_PATH = join(TEST_DIR, '..', 'dist', 'server.mjs');
const SAMPLE_GLB = process.argv[2] || '';

assert.ok(existsSync(SERVER_PATH), `Missing built server at ${SERVER_PATH}`);

const transport = new StdioClientTransport({
  command: process.execPath,
  args: [SERVER_PATH],
  stderr: 'pipe',
});

const client = new Client({ name: 'glb-viewer-smoke-test', version: '1.0.0' });
await client.connect(transport);

try {
  // 1. Verify tools + MCP App metadata
  const { tools } = await client.listTools();
  const toolNames = tools.map((t) => t.name);
  console.log('Tools:', toolNames);
  assert.ok(toolNames.includes('view_glb'), 'Missing view_glb tool');
  assert.ok(toolNames.includes('list_glb_files'), 'Missing list_glb_files tool');
  assert.ok(toolNames.includes('load_glb_data'), 'Missing load_glb_data app-only tool');

  const viewTool = tools.find((t) => t.name === 'view_glb');
  assert.equal(viewTool._meta?.ui?.resourceUri, 'ui://glb-viewer/app.html');
  assert.equal(viewTool._meta?.['ui/resourceUri'], 'ui://glb-viewer/app.html');
  assert.ok(
    Array.isArray(viewTool._meta?.['com.google.antigravity/ui']?.entrypoints),
    'Missing Antigravity entrypoints on view_glb',
  );

  const loadTool = tools.find((t) => t.name === 'load_glb_data');
  assert.deepEqual(loadTool._meta?.ui?.visibility, ['app']);

  // 2. Verify UI resource listing & content
  const { resources } = await client.listResources();
  const appRes = resources.find((r) => r.uri === 'ui://glb-viewer/app.html');
  assert.ok(appRes, 'Missing ui://glb-viewer/app.html resource');
  assert.equal(appRes.mimeType, RESOURCE_MIME_TYPE);

  const readRes = await client.readResource({ uri: 'ui://glb-viewer/app.html' });
  const item = readRes.contents?.[0];
  assert.ok(item?.text && item.text.length > 10000, 'Empty or truncated HTML bundle');
  assert.equal(item.mimeType, RESOURCE_MIME_TYPE);
  assert.ok(
    Buffer.byteLength(item.text, 'utf-8') < 10 * 1024 * 1024,
    'HTML bundle exceeds 10 MiB MCP App limit',
  );
  assert.ok(item.text.includes('GLB 3D Viewer'), 'HTML missing expected title');
  console.log(`UI Resource OK: ${(Buffer.byteLength(item.text, 'utf-8') / 1024).toFixed(1)} KB (${item.mimeType})`);

  // 3. Verify empty-arg entrypoint launch `{}`
  const emptyRes = await client.callTool({ name: 'view_glb', arguments: {} });
  assert.ok(!emptyRes.isError, 'Empty view_glb({}) call should not error');
  console.log('Empty view_glb({}) OK');

  // 4. Verify security whitelist rejects non-GLB files
  const badRes = await client.callTool({ name: 'load_glb_data', arguments: { file: '/etc/passwd' } });
  assert.equal(badRes.isError, true, 'load_glb_data MUST reject /etc/passwd');
  console.log('Security whitelist (/etc/passwd rejected) OK');

  // 5. If a sample .glb path was supplied, verify full view_glb + load_glb_data roundtrip
  if (SAMPLE_GLB && existsSync(SAMPLE_GLB)) {
    const viewRes = await client.callTool({ name: 'view_glb', arguments: { file: SAMPLE_GLB } });
    assert.ok(!viewRes.isError, 'view_glb failed on sample GLB');
    assert.ok(viewRes.structuredContent?.info?.filename, 'Missing info.filename');
    assert.equal(
      viewRes.structuredContent?.base64,
      undefined,
      'view_glb must NOT inline base64 (keeps trajectory result < 1 MiB)',
    );
    const viewPayloadSize = Buffer.byteLength(JSON.stringify(viewRes), 'utf-8');
    assert.ok(viewPayloadSize < 1024 * 1024, 'view_glb result exceeds 1 MiB cap');
    console.log(`view_glb(${viewRes.structuredContent.info.filename}) OK (${viewPayloadSize} B payload)`);

    const dataRes = await client.callTool({ name: 'load_glb_data', arguments: { file: SAMPLE_GLB } });
    assert.ok(!dataRes.isError, 'load_glb_data failed on sample GLB');
    const b64 = dataRes.structuredContent?.base64;
    assert.ok(typeof b64 === 'string' && b64.length > 0, 'Missing base64 payload');
    const magic = Buffer.from(b64.slice(0, 16), 'base64').subarray(0, 4).toString('utf-8');
    assert.equal(magic, 'glTF', `Expected glTF magic header, got "${magic}"`);
    console.log(
      `load_glb_data(${dataRes.structuredContent.info.filename}) OK (magic=${magic}, siblings=${dataRes.structuredContent.info.totalSiblings})`,
    );

    const listRes = await client.callTool({
      name: 'list_glb_files',
      arguments: { directory: dirname(SAMPLE_GLB), maxDepth: 1 },
    });
    assert.ok(!listRes.isError && listRes.structuredContent?.count >= 1, 'list_glb_files failed');
    console.log(`list_glb_files OK (${listRes.structuredContent.count} files)`);
  }

  console.log('✅ All MCP App smoke tests passed!');
} finally {
  await client.close();
}
