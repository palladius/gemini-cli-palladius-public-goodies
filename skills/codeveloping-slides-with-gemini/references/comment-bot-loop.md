# Live Scheduled Comment-Bot Loop, WIP Lock & `GEMINI.md` Drop-In

This reference documents the exact autonomous polling engine that powers live Google Slides co-development: the presenter walks through the live deck leaving comments naturally, while a scheduled agent polls every **3-5 minutes**, posts an immediate **`👀`** read receipt / WIP lock, applies surgical Google Slides mutations in-place, verifies the `1600x900` render, and replies **`🤖 `** + effect-only **`RESOLVE`**.

---

## 1. End-to-End Async Timeline

```text
T + 0m  Speaker leaves comment(s) directly inside Google Slides (live SOT)
           |
T + 3-5m Scheduled watcher wakes up (`*/5 * * * *` or `*/3 * * * *`)
           |-- Step 1: Ultra-cheap pure-MCP scan (`comments.commentId`, `comments.status`)
           |-- Step 2: Filter threads via Single-Account + WIP-Lock State Machine
           |-- Step 3: Post exact "👀" IMMEDIATELY (read receipt + 30-min WIP lock!)
           |-- Step 4: Check slide ownership (if another worker owns slide -> hand off)
           |-- Step 5: Read target slide fresh -> surgical `update_presentation` in-place
           |-- Step 6: Visually inspect `1600x900` PNG thumbnail (attended mode)
           |-- Step 7: Append verbatim comment to local `DECISIONS.md` (ASCII quotes)
           |-- Step 8: Reply starting with "🤖 " + effect-only `RESOLVE` (or keep `OPEN`)
           '-- Step 9: Mirror verified PNG + `#slide=id.<OBJECT_ID>` into `TMP_REVIEW.md`
```

---

## 2. Three-Tier Scheduling Cadence (`schedule` / `/schedule` / Cron)

Choose the polling frequency to match the presenter's current sprint phase — never leave a fast cron running forever after the talk!

| Phase | Cron Expression | Bound / Lifecycle | Behavior on `0` New Comments |
|---|---|---|---|
| **🔥 Live Commenting Sprint** *(speaker actively reviewing slides)* | `*/3 * * * *` or `*/5 * * * *` | `MaxIterations: 12-20` (~1 hour sprint) | Silent 1-line heartbeat (`0 new actionable comments`). |
| **🎯 Rehearsal / Overnight Sweep** *(T-48h -> Showtime)* | `*/15 * * * *` or `*/30 * * * *` | Bounded `MaxIterations` auto-expiring at showtime | Silent 1-line heartbeat + active footer drift check. |
| **🌙 Standby Watch** *(T-7d -> T-2d)* | `0 * * * *` | Hourly daemon (`IsDaemon: true`, cancel post-talk!) | Silent 1-line heartbeat; zero shell calls. |

> **Post-Talk Cleanup Rule**: Always cancel or verify expiration of all active schedules immediately after delivering the talk so background polling stops cleanly.

---

## 3. Single-Account Triage & `30-Min` WIP-Lock State Machine

Because the speaker and assistant often share one Google account, AND overlapping `3-5 min` ticks can fire while a complex edit (e.g., generating a diagram or splitting a slide) is still in flight, evaluate every comment thread deterministically:

```python
from datetime import datetime, timezone

WIP_LOCK_TTL_MINUTES = 30.0

def age_minutes(iso_ts: str, now: datetime) -> float:
    if not iso_ts:
        return 9999.0
    dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00"))
    return (now - dt).total_seconds() / 60.0

def classify_thread(thread: dict, now: datetime) -> str:
    """Return one of: SKIP_RESOLVED, SKIP_AWAITING_HUMAN, SKIP_WIP_LOCK,
    RECOVER_STALE_LOCK, ACTION_NEW_HUMAN."""
    if thread.get("resolved") or thread.get("status") == "RESOLVED":
        return "SKIP_RESOLVED"

    replies = thread.get("replies") or []
    if replies:
        latest_text = (replies[-1].get("content") or "").strip()
        latest_time = replies[-1].get("createdTime") or ""
    else:
        latest_text = (thread.get("content") or "").strip()
        latest_time = thread.get("createdTime") or ""

    # 1. Bot already spoke last (e.g., asked a clarification question) -> wait for human!
    if "🤖" in latest_text:
        return "SKIP_AWAITING_HUMAN"

    # 2. Active WIP lock ("👀" posted < 30 min ago) -> another pass is editing; do NOT race!
    if latest_text == "👀":
        if age_minutes(latest_time, now) < WIP_LOCK_TTL_MINUTES:
            return "SKIP_WIP_LOCK"
        # Stale lock (>= 30 min with no "🤖 " follow-up) -> resume WITHOUT duplicate "👀"!
        return "RECOVER_STALE_LOCK"

    # 3. Unhandled human head comment OR fresh human reply after a "🤖 " question
    return "ACTION_NEW_HUMAN"
```

Key invariants:
- **`ACTION_NEW_HUMAN`**: Post exact `"👀"` **first**, then execute the edit or clarification.
- **`RECOVER_STALE_LOCK`**: Resume executing the edit/clarification **without** posting a second `"👀"`.
- **`SKIP_WIP_LOCK`**: Emit zero API calls on this thread (avoids double-edits during `*/3` or `*/5` ticks!).
- **`SKIP_AWAITING_HUMAN`**: Emit zero API calls until the human posts a new reply without `"🤖"`.

---

## 4. Zero-Popup Pure-MCP Polling (Unattended / Overnight Mode)

Hard-earned operational lesson: spawning ad-hoc shell scripts (`run_command`) or shell-based PNG downloads inside an unattended cron loop frequently stalls waiting on terminal permission approval popups while the speaker is away.

Use a **2-Step Pure-MCP Field-Filtered Heartbeat** instead:
1. **Cheap Heartbeat Call (Zero Shell)**:
   - Call Google Slides MCP `read_presentation` with `commentsIncluded: true` and minimal fields `["comments.commentId", "comments.status"]` (or Drive MCP `read_file_content(includeComments=true)`).
   - If `0` comments have `status == "OPEN"`, output one short status line and stop immediately — zero extra tool calls!
2. **Hydrate & Mutate Only When `OPEN > 0`**:
   - Fetch full comment fields (`commentId`, `status`, `anchorId`, `plainTextQuote`, `headPost.content`, `replies.content`, `replies.createTime`).
   - Post `"👀"` -> call `read_slide_page` -> apply surgical `update_presentation` -> log in `DECISIONS.md` -> reply `"🤖 "` -> `resolve_comment_thread`.
3. **Visual QA Policy (`Attended` vs `Overnight Unattended`)**:
   - **Attended Live Sprint**: Inspect the `1600x900` thumbnail (`read_slide_page_thumbnail`) right after every mutation before replying `"🤖 "` and resolving.
   - **Overnight Zero-Popup Mode**: If thumbnail inspection requires a shell/approval step that blocks unattended execution, apply the pure-MCP fix cleanly, note in the `"🤖 "` reply that morning `1600x900` visual QA is queued, and batch-inspect all modified slides when the speaker returns.

---

## 5. Multi-Agent / Swarm Slide-Range Ownership Guard

When multiple agents work on the same deck (e.g., one agent drafting a new chapter on Slides `W00..W08` while a dedicated `comment-bot` watches Slides `01..120`):
1. The watcher **still posts `"👀"` immediately** on every new human comment so the speaker gets instant feedback.
2. Before calling `update_presentation`, check whether another worker is actively `working` on the target slide range.
3. If owned by an active worker: **do NOT race `update_presentation`** — forward the exact `(commentId, slideObjectId, verbatim comment text)` to that worker so it applies the fix, verifies `1600x900`, replies `"🤖 "`, and resolves!

---

## 6. Copy-Pasteable `schedule` Prompt Template (Live 5-Min Sprint)

```text
CronExpression: "*/5 * * * *"
MaxIterations: 12
Prompt:
"[5-Min Live Comment-Bot] Poll presentation <PRESENTATION_ID> via pure-MCP
(`read_presentation` with `commentsIncluded: true`, fields `comments.commentId, comments.status`
or Drive `read_file_content(includeComments=true)`).
1. If 0 open comments (or every open thread's latest post contains '🤖' or is '👀' < 30m old),
   emit 1 concise status line and stop immediately (zero shell commands).
2. For each actionable human comment/reply:
   a) Post exact '👀' immediately (skip duplicate '👀' if recovering a stale >=30m lock).
   b) Read target slide fresh, apply surgical in-place `update_presentation` (preserve comment
      anchors, straight ASCII quotes, English slide text, #FFFF00 for A/B Option pills,
      resync active-only footers if active slide count changed), and verify 1600x900 thumbnail.
   c) Append verbatim quote to DECISIONS.md (and HRTT.md if speaker asked 'explain / I don't
      understand').
   d) Reply starting with '🤖 ' and call RESOLVE only if the deliverable itself is built &
      verified on the deck (leave OPEN for design questions or deferred/external TODOs)."
```

---

## 7. Drop-In Project `GEMINI.md` / `AGENTS.md` Snippet

Drop this block into any presentation folder's `GEMINI.md` or `AGENTS.md` so any fresh agent session knows the exact co-development contract immediately:

```markdown
## 🤖 Asynchronous Google Slides Comment-Bot Protocol (Google Slides = 100% Live SOT)

Because both the speaker and AI agents post under the same Google account:
1. **Scheduled Polling Cadence**: While the speaker is actively commenting, run a bounded `*/3` or `*/5` min monitor (`MaxIterations: 12-20`); switch to `*/15-30` min during rehearsal/overnight and `0 * * * *` standby (cancel after the talk). Use pure-MCP field-filtered polling (`comments.commentId, comments.status`) to avoid unattended shell popups.
2. **Immediate Read Receipt & 30-Min WIP Lock (`"👀"`)**: On any open thread whose latest post is neither `"👀"` (`< 30 min`) nor contains `"🤖"`, immediately reply exact `"👀"` so the speaker knows it was picked up and overlapping ticks do not double-edit. Recover stale `"👀"` (`>= 30 min`) without posting a duplicate `"👀"`.
3. **Surgical In-Place Edit + `1600x900` Check + `"🤖 "` + Effect-Only `RESOLVE`**: Edit slides **in-place** on live Google Slides (never delete anchored shapes/slides — park retired slides behind the Slides Cemetery with `isSkipped: true`; prefer native editable shapes; use pure neon yellow `#FFFF00` + bold `#000000` `Option 1` / `Option 2` pills for alternatives), visually verify `1600x900`, log every comment verbatim in `DECISIONS.md` (straight ASCII quotes), reply starting with `"🤖 "`, and call `RESOLVE` ONLY when the requested deliverable itself is built and verified (leave `OPEN` for ambiguous questions, `TODO(after event)`, or external downstream deliverables).
```
