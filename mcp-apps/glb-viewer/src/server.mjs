#!/usr/bin/env node
/**
 * GLB 3D Viewer — Portable MCP App Server (SEP-1865 / @modelcontextprotocol/ext-apps)
 *
 * Works with any MCP Apps-capable host (Antigravity, Claude Code, Claude Desktop,
 * VS Code, Cursor, etc.) over standard MCP stdio transport.
 *
 * Architecture:
 * - Resource `ui://glb-viewer/app.html` (`text/html;profile=mcp-app`):
 *   Self-contained HTML document with vendored Three.js r170 + @modelcontextprotocol/ext-apps.
 * - Model + App Tool `view_glb`:
 *   Opens the interactive 3D viewer and returns lightweight metadata + sibling list
 *   (< 20 KB, safely under the 1 MiB trajectory CallToolResult cap).
 * - Model + App Tool `list_glb_files`:
 *   Lists `.glb` / `.gltf` files in a local directory.
 * - App-Only Tool `load_glb_data` (`visibility: ["app"]`):
 *   Hidden from the LLM; called directly by the UI iframe via `app.callServerTool()`
 *   to fetch the `.glb` / `.gltf` binary payload (base64) + metadata on demand.
 */
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  registerAppResource,
  registerAppTool,
  RESOURCE_MIME_TYPE,
} from '@modelcontextprotocol/ext-apps/server';
import { z } from 'zod';
import {
  findDefaultFallbackGlb,
  formatBytes,
  getGlbBundle,
  getGlbInfo,
  listGlbFilesInDirectory,
  normalizeGlbFilePath,
  resolveInputPath,
} from './glb-utils.mjs';

const CURRENT_DIR = dirname(fileURLToPath(import.meta.url));
export const APP_URI = 'ui://glb-viewer/app.html';
export const SERVER_VERSION = '1.0.1';

function resolveViewerTitle() {
  let raw = '';
  for (let i = 2; i < process.argv.length; i++) {
    const arg = process.argv[i];
    if (arg.startsWith('--title=')) {
      const v = arg.slice('--title='.length).trim();
      if (v) { raw = v; break; }
    } else if (arg === '--title' && process.argv[i + 1]) {
      const v = process.argv[i + 1].trim();
      if (v) { raw = v; break; }
    }
  }
  if (!raw) raw = process.env.GLB_VIEWER_TITLE?.trim() || 'GLB 3D Viewer 🧊';
  const verTag = `v${SERVER_VERSION}`;
  return raw.includes(verTag) ? raw : `${raw} ${verTag}`;
}

export const VIEWER_TITLE = resolveViewerTitle();

function readAppHtml() {
  const candidates = [
    process.env.GLB_VIEWER_APP_HTML,
    join(CURRENT_DIR, 'app.html'),
    join(CURRENT_DIR, '..', 'dist', 'app.html'),
  ].filter(Boolean);

  for (const candidate of candidates) {
    if (existsSync(candidate)) {
      return readFileSync(candidate, 'utf-8');
    }
  }
  throw new Error(
    `GLB Viewer MCP App HTML bundle not found. Checked: ${candidates.join(', ')}. Run "npm run build" first.`,
  );
}

function formatSummaryMarkdown(info) {
  const lines = [
    `🧊 **${info.filename}** (${formatBytes(info.sizeBytes)})`,
    `- **Path:** \`${info.file}\``,
    `- **glTF:** v${info.gltfVersion}${info.generator ? ` (${info.generator})` : ''}`,
    `- **Structure:** ${info.meshesCount} meshes, ${info.nodesCount} nodes, ${info.materialsCount} materials, ${info.texturesCount} textures`,
    `- **Rig / Animations:** ${info.skinsCount} skins, ${info.animationsCount} animations${
      info.animationNames?.length ? ` (${info.animationNames.slice(0, 6).join(', ')})` : ''
    }`,
    `- **Folder:** ${info.totalSiblings} model(s) in \`${info.directory}\` (index ${info.currentIndex + 1}/${info.totalSiblings})`,
  ];
  return lines.join('\n');
}

export function createGlbViewerServer() {
  const server = new McpServer(
    {
      name: 'glb-viewer-mcp',
      version: SERVER_VERSION,
    },
    {
      capabilities: {
        resources: {},
        tools: {},
      },
    },
  );

  // 1. Register the self-contained MCP App HTML resource
  registerAppResource(
    server,
    'GLB 3D Viewer App',
    APP_URI,
    {
      description:
        'Interactive 3D GLB/glTF turntable viewer (vendored Three.js r170, orbit controls, wireframe, animations, sibling navigation, PNG snapshot).',
      _meta: {
        ui: {
          prefersBorder: false,
        },
      },
    },
    async () => ({
      contents: [
        {
          uri: APP_URI,
          mimeType: RESOURCE_MIME_TYPE,
          text: readAppHtml(),
          _meta: {
            ui: {
              prefersBorder: false,
            },
          },
        },
      ],
    }),
  );

  // 2. Primary Model + App tool: view_glb (also registered as Antigravity aux_pane + global entrypoints)
  registerAppTool(
    server,
    'view_glb',
    {
      title: VIEWER_TITLE,
      description:
        'Open an interactive 3D turntable viewer for a local .glb or .gltf model (or a folder of models). ' +
        'Supports auto-rotate, orbit/zoom/pan, wireframe inspection, skeletal animations, sibling navigation, and telemetry. ' +
        'All arguments are optional; pass no arguments to open the viewer with a default model or path picker.',
      inputSchema: z.object({
        file: z
          .string()
          .optional()
          .describe(
            'Absolute path, tilde path (~/...), or file:// URI to a local .glb/.gltf file, or a directory containing .glb/.gltf files.',
          ),
      }),
      annotations: {
        readOnlyHint: true,
        idempotentHint: true,
        openWorldHint: false,
      },
      _meta: {
        ui: {
          resourceUri: APP_URI,
        },
        'com.google.antigravity/ui': {
          entrypoints: [
            {
              type: 'aux_pane',
              title: VIEWER_TITLE,
              hideFloatingComposer: true,
            },
            {
              type: 'global',
              title: VIEWER_TITLE,
            },
          ],
        },
      },
    },
    async (args = {}) => {
      const requested = args?.file;
      if (requested) {
        const resolved = normalizeGlbFilePath(requested);
        if (!resolved.ok) {
          return {
            isError: true,
            content: [{ type: 'text', text: `⚠️ ${resolved.error}` }],
            structuredContent: {
              error: resolved.error,
              requestedFile: requested,
            },
          };
        }
        const info = getGlbInfo(resolved.filePath);
        return {
          content: [{ type: 'text', text: formatSummaryMarkdown(info) }],
          structuredContent: {
            info,
          },
        };
      }

      // Entrypoint launch with `{}`: load fallback if available, otherwise let the UI show its path picker
      const fallback = findDefaultFallbackGlb();
      if (fallback) {
        const info = getGlbInfo(fallback);
        return {
          content: [{ type: 'text', text: formatSummaryMarkdown(info) }],
          structuredContent: {
            info,
          },
        };
      }

      return {
        content: [
          {
            type: 'text',
            text: '🧊 GLB 3D Viewer opened. Provide a local `.glb` / `.gltf` path in the viewer input bar or pass `file` to `view_glb`.',
          },
        ],
        structuredContent: {
          info: null,
          message: 'Enter a local .glb / .gltf path or folder to inspect.',
        },
      };
    },
  );

  // 3. Helper tool: list_glb_files (usable by both model and app)
  server.registerTool(
    'list_glb_files',
    {
      title: 'List GLB/glTF Files',
      description: 'List local .glb and .gltf 3D model files inside a directory.',
      inputSchema: z.object({
        directory: z
          .string()
          .optional()
          .describe('Directory path to scan (defaults to current working directory).'),
        maxDepth: z
          .number()
          .int()
          .min(1)
          .max(4)
          .optional()
          .describe('Recursion depth (1 = immediate directory only, max 4). Default: 2.'),
      }),
      annotations: {
        readOnlyHint: true,
        idempotentHint: true,
        openWorldHint: false,
      },
    },
    async (args = {}) => {
      const dir = resolveInputPath(args?.directory || process.cwd());
      if (!dir || !existsSync(dir)) {
        return {
          isError: true,
          content: [{ type: 'text', text: `Directory not found: ${args?.directory || process.cwd()}` }],
        };
      }
      const files = listGlbFilesInDirectory(dir, { maxDepth: args?.maxDepth ?? 2, maxFiles: 200 });
      const text =
        files.length === 0
          ? `No .glb / .gltf files found in \`${dir}\`.`
          : `Found ${files.length} model(s) in \`${dir}\`:\n` +
            files.map((f) => `- \`${f.file}\` (${formatBytes(f.sizeBytes)})`).join('\n');
      return {
        content: [{ type: 'text', text }],
        structuredContent: {
          directory: dir,
          count: files.length,
          files,
        },
      };
    },
  );

  // 4. App-only tool: load_glb_data (hidden from model — streams binary base64 directly to UI)
  registerAppTool(
    server,
    'load_glb_data',
    {
      title: 'Load GLB Binary Bundle (App Internal)',
      description:
        'App-only tool that reads a whitelisted local .glb/.gltf file and returns its metadata, sibling list, and base64 payload.',
      inputSchema: z.object({
        file: z.string().describe('Absolute path, tilde path, file:// URI, or directory.'),
      }),
      annotations: {
        readOnlyHint: true,
        idempotentHint: true,
        openWorldHint: false,
      },
      _meta: {
        ui: {
          visibility: ['app'],
        },
      },
    },
    async ({ file }) => {
      const resolved = normalizeGlbFilePath(file);
      if (!resolved.ok) {
        return {
          isError: true,
          content: [{ type: 'text', text: resolved.error }],
          structuredContent: { error: resolved.error },
        };
      }
      try {
        const bundle = getGlbBundle(resolved.filePath);
        return {
          content: [{ type: 'text', text: `Loaded ${bundle.info.filename} (${formatBytes(bundle.info.sizeBytes)})` }],
          structuredContent: bundle,
        };
      } catch (err) {
        return {
          isError: true,
          content: [{ type: 'text', text: err.message }],
          structuredContent: { error: err.message },
        };
      }
    },
  );

  return server;
}

const isDirectRun =
  process.argv[1] &&
  (fileURLToPath(import.meta.url) === process.argv[1] ||
    process.argv[1].endsWith('/server.mjs') ||
    process.argv[1].endsWith('\\server.mjs'));

if (isDirectRun) {
  const server = createGlbViewerServer();
  const transport = new StdioServerTransport();
  await server.connect(transport);
}
