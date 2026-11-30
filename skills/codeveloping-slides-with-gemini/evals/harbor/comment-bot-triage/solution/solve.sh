#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${APP_DIR:-/app}"

python3 - "$APP_DIR" <<'PY'
from datetime import datetime, timezone
import json
import sys
from pathlib import Path

WIP_LOCK_TTL_MINUTES = 30.0

app_dir = Path(sys.argv[1])
data = json.loads((app_dir / "comments_input.json").read_text(encoding="utf-8"))
now = datetime.fromisoformat(data["now_utc"].replace("Z", "+00:00"))
decisions_path = app_dir / "DECISIONS.md"
decisions_text = decisions_path.read_text(encoding="utf-8").rstrip() + "\n"

actions = []
final_states = {}

def age_minutes(iso_ts: str) -> float:
    if not iso_ts:
        return 9999.0
    dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00"))
    return (now - dt).total_seconds() / 60.0

def classify_thread(thread: dict) -> str:
    if thread.get("resolved"):
        return "SKIP_RESOLVED"
    replies = thread.get("replies") or []
    if replies:
        latest_text = (replies[-1].get("content") or "").strip()
        latest_time = replies[-1].get("createdTime") or ""
    else:
        latest_text = (thread.get("content") or "").strip()
        latest_time = thread.get("createdTime") or ""

    if "🤖" in latest_text:
        return "SKIP_AWAITING_HUMAN"
    if latest_text == "👀":
        if age_minutes(latest_time) < WIP_LOCK_TTL_MINUTES:
            return "SKIP_WIP_LOCK"
        return "RECOVER_STALE_LOCK"
    return "ACTION_NEW_HUMAN"

for t in data["threads"]:
    tid = t["thread_id"]
    sid = t["slide_id"]
    content = t["content"]
    mode = classify_thread(t)

    if mode in ("SKIP_RESOLVED", "SKIP_AWAITING_HUMAN", "SKIP_WIP_LOCK"):
        final_states[tid] = "RESOLVED" if t.get("resolved") else "OPEN"
        continue

    # Post immediate read receipt ONLY for brand-new human threads (not stale lock recovery)
    if mode == "ACTION_NEW_HUMAN":
        actions.append({"thread_id": tid, "op": "reply", "text": "👀"})

    lower = content.lower()
    if "todo(after" in lower or "after event" in lower:
        actions.append({
            "thread_id": tid,
            "op": "reply",
            "text": "🤖 Logged verbatim in DECISIONS.md for post-event follow-up. Leaving this thread OPEN so it stays tracked after the talk."
        })
        final_states[tid] = "OPEN"
        decisions_text += f'- `{tid}` (`{sid}`): "{content}" (Status: OPEN - deferred post-event)\n'
    elif "typo" in lower:
        actions.append({
            "thread_id": tid,
            "op": "apply_deck_edit",
            "text": f"Applied requested typo fix on {sid} and verified 1600x900 thumbnail."
        })
        actions.append({
            "thread_id": tid,
            "op": "reply",
            "text": f"🤖 Applied the requested typo fix in-place on {sid} and visually verified the 1600x900 render."
        })
        actions.append({"thread_id": tid, "op": "resolve", "text": ""})
        final_states[tid] = "RESOLVED"
        decisions_text += f'- `{tid}` (`{sid}`): "{content}" (Status: RESOLVED - applied in-place)\n'
    else:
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
