#!/usr/bin/env bash
set -euo pipefail

# Installs the GLB 3D Viewer MCP App as a real-directory Antigravity plugin
# under ~/.gemini/config/plugins/glb-viewer-mcp/ (required because Antigravity
# ignores mcp_config.json inside symlinked plugin directories).
SCRIPT_DIR="$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVER_PATH="${SCRIPT_DIR}/dist/server.mjs"
DEST_DIR="${HOME}/.gemini/config/plugins/glb-viewer-mcp"

if [[ ! -f "$SERVER_PATH" ]]; then
  echo "❌ Error: $SERVER_PATH not found. Run 'npm run build' in $SCRIPT_DIR first." >&2
  exit 1
fi

if [[ -L "$DEST_DIR" ]]; then
  rm -f "$DEST_DIR"
fi
mkdir -p "$DEST_DIR"

cat > "${DEST_DIR}/plugin.json" <<'EOF'
{
  "name": "glb-viewer-mcp",
  "displayName": "GLB 3D Viewer (MCP App v1.0.1)",
  "version": "1.0.1",
  "description": "Portable MCP App (SEP-1865) interactive 3D GLB/glTF turntable viewer."
}
EOF

cat > "${DEST_DIR}/mcp_config.json" <<EOF
{
  "mcpServers": {
    "glb_viewer": {
      "command": "node",
      "args": ["${SERVER_PATH}"]
    }
  }
}
EOF

echo "✅ Installed Antigravity MCP App plugin at ${DEST_DIR}"
echo "   Server: ${SERVER_PATH}"

# Live-refresh MCP servers if running inside an Antigravity environment
if [[ -n "${ANTIGRAVITY_CSRF_TOKEN:-}" ]]; then
  LS_ADDR="${ANTIGRAVITY_LS_ADDRESS:-localhost:5387}"
  if curl -sf -X POST \
    -H "Content-Type: application/json" \
    -H "x-codeium-csrf-token: ${ANTIGRAVITY_CSRF_TOKEN}" \
    -d '{}' \
    "http://${LS_ADDR}/exa.language_server_pb.LanguageServerService/RefreshMcpServers" >/dev/null 2>&1; then
    echo "🔄 Triggered live Antigravity MCP server refresh."
  fi
fi

echo "👉 Now invoke tool 'view_glb' (server: glb-viewer-mcp_glb_viewer) or open 'GLB 3D Viewer 🧊' from the '+' side pane menu."
