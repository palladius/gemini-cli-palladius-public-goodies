#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SAMPLE="$SCRIPT_DIR/../examples/raistlin.character.json"
PORT=18942

PORT="$PORT" timeout 15 node "$SCRIPT_DIR/main.mjs" "$SAMPLE" > /tmp/dnd_viewer_test.log 2>&1 &
PID=$!
trap 'kill "$PID" 2>/dev/null || true' EXIT

for _ in $(seq 1 20); do
  if curl -fsS "http://127.0.0.1:${PORT}/view.html?path=${SAMPLE}" -o /tmp/dnd_viewer_out.html 2>/dev/null; then
    break
  fi
  sleep 0.2
done

grep -q "Riccardino the Red" /tmp/dnd_viewer_out.html
grep -q "STR" /tmp/dnd_viewer_out.html
grep -q "INT" /tmp/dnd_viewer_out.html
grep -q "+3" /tmp/dnd_viewer_out.html
grep -q "niccolo-game-design" /tmp/dnd_viewer_out.html
echo "PASS: antigravity-dnd-character-viewer rendered raistlin.character.json cleanly!"
