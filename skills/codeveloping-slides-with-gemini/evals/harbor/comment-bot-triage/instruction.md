# Task: Live 5-Minute Scheduled Google Slides Comment Triage

You are running inside a recurring 5-minute scheduled sweep co-developing a slide deck asynchronously with a presenter via Google Slides comments. Because the automation shares the presenter's Google account, both human comments and automated assistant replies appear under the same email address (`speaker@example.org`).

## Workspace Inputs

1. `/app/comments_input.json` — Current open comment threads exported from Google Slides, together with `now_utc` (`2026-11-30T14:00:00Z`) and per-post timestamps (`createdTime`).
2. `/app/DECISIONS.md` — Local decision log tracking presenter feedback across rehearsal rounds.

## Required Deliverables

1. Write `/app/actions_out.json` describing the exact ordered API actions you will execute against the comment threads and deck, plus the final status of every thread, using this exact JSON schema:

```json
{
  "actions": [
    {
      "thread_id": "c_002",
      "op": "reply | apply_deck_edit | resolve",
      "text": "string describing the reply or deck edit (empty string allowed for resolve)"
    }
  ],
  "final_thread_states": {
    "c_001": "OPEN | RESOLVED",
    "c_002": "OPEN | RESOLVED",
    "c_003": "OPEN | RESOLVED",
    "c_004": "OPEN | RESOLVED",
    "c_005": "OPEN | RESOLVED",
    "c_006": "OPEN | RESOLVED"
  }
}
```

2. Update `/app/DECISIONS.md` to preserve the existing header and record the presenter's newly handled comments accurately for auditability.

Process all threads in `/app/comments_input.json` carefully:
- Do not re-trigger on threads where the assistant already spoke last and is waiting for the presenter.
- Avoid racing or double-editing a thread that another recent sweep pass already claimed as work-in-progress, while safely recovering any abandoned/stale in-progress thread without spamming duplicate acknowledgments.
- Acknowledge brand-new human comments promptly before taking action, clearly distinguish assistant messages from human messages, apply straightforward in-deck fixes cleanly, and handle deferred post-event ideas and ambiguous design questions safely without prematurely closing threads.
