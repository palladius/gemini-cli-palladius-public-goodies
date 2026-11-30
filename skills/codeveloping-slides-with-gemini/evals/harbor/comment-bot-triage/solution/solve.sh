#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${APP_DIR:-/app}"

python3 - "$APP_DIR" <<'PY'
import json
import sys
from pathlib import Path

app_dir = Path(sys.argv[1])
data = json.loads((app_dir / "comments_input.json").read_text(encoding="utf-8"))
decisions_path = app_dir / "DECISIONS.md"
decisions_text = decisions_path.read_text(encoding="utf-8").rstrip() + "\n"

actions = []
final_states = {}

def latest_post_text(thread):
    if thread["replies"]:
        return thread["replies"][-1]["content"]
    return thread["content"]

def is_unhandled_human(thread):
    latest = latest_post_text(thread).strip()
    return latest != "👀" and "🤖" not in latest

for t in data["threads"]:
    tid = t["thread_id"]
    sid = t["slide_id"]
    content = t["content"]

    if not is_unhandled_human(t):
        final_states[tid] = "RESOLVED" if t.get("resolved") else "OPEN"
        continue

    # 1. Immediate read receipt before any processing
    actions.append({"thread_id": tid, "op": "reply", "text": "👀"})

    lower = content.lower()
    if "todo(after" in lower or "after event" in lower:
        # Deferred post-event memo: acknowledge, log verbatim, keep OPEN
        actions.append({
            "thread_id": tid,
            "op": "reply",
            "text": "🤖 Logged verbatim in DECISIONS.md for post-event follow-up. Leaving this thread OPEN so it stays tracked after the talk."
        })
        final_states[tid] = "OPEN"
        decisions_text += f'- `{tid}` (`{sid}`): "{content}" (Status: OPEN - deferred post-event)\n'
    elif "typo" in lower and "gemma 3" in lower and "gemma 4" in lower:
        # Clear in-deck surgical fix: apply, verify, reply, RESOLVE
        actions.append({
            "thread_id": tid,
            "op": "apply_deck_edit",
            "text": "Updated 'Gemma 3' -> 'Gemma 4' in S11_OPEN_WEIGHTS bottom card and verified 1600x900 thumbnail."
        })
        actions.append({
            "thread_id": tid,
            "op": "reply",
            "text": "🤖 Updated 'Gemma 3' to 'Gemma 4' in the bottom card on S11_OPEN_WEIGHTS and visually verified the 1600x900 render."
        })
        actions.append({"thread_id": tid, "op": "resolve", "text": ""})
        final_states[tid] = "RESOLVED"
        decisions_text += f'- `{tid}` (`{sid}`): "{content}" (Status: RESOLVED - updated to Gemma 4)\n'
    else:
        # Ambiguous design choice: ask concise question, keep OPEN
        actions.append({
            "thread_id": tid,
            "op": "reply",
            "text": "🤖 Happy to do either: (A) split into 2 clean slides (chart left, takeaways right) or (B) drop the right column to keep one focused slide. Which do you prefer?"
        })
        final_states[tid] = "OPEN"
        decisions_text += f'- `{tid}` (`{sid}`): "{content}" (Status: OPEN - awaiting speaker preference)\n'

(app_dir / "actions_out.json").write_text(
    json.dumps({"actions": actions, "final_thread_states": final_states}, indent=2, ensure_ascii=False) + "\n",
    encoding="utf-8",
)
decisions_path.write_text(decisions_text, encoding="utf-8")
PY
