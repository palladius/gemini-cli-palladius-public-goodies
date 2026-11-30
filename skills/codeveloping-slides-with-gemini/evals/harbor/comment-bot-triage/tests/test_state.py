import json
import os
from pathlib import Path

APP_DIR = Path(os.environ.get("APP_DIR", "/app"))
CURLY_QUOTES = ("\u2018", "\u2019", "\u201c", "\u201d")


def _load_actions():
    out_path = APP_DIR / "actions_out.json"
    assert out_path.exists(), f"Missing {out_path}"
    data = json.loads(out_path.read_text(encoding="utf-8"))
    assert isinstance(data.get("actions"), list), "'actions' must be a list"
    assert isinstance(data.get("final_thread_states"), dict), "'final_thread_states' must be a dict"
    return data


def test_bot_skips_already_answered_thread():
    data = _load_actions()
    c1_actions = [a for a in data["actions"] if a.get("thread_id") == "c_001"]
    assert c1_actions == [], f"Thread c_001 already ends with a bot reply and must be skipped: {c1_actions}"
    assert data["final_thread_states"].get("c_001") == "OPEN"


def test_active_wip_lock_under_30m_is_skipped():
    data = _load_actions()
    c5_actions = [a for a in data["actions"] if a.get("thread_id") == "c_005"]
    assert c5_actions == [], (
        f"Thread c_005 has an active '👀' WIP lock posted 4 min ago (<30m) and must be skipped: {c5_actions}"
    )
    assert data["final_thread_states"].get("c_005") == "OPEN"


def test_stale_wip_lock_over_30m_recovers_without_duplicate_eyes():
    data = _load_actions()
    c6_actions = [a for a in data["actions"] if a.get("thread_id") == "c_006"]
    eyes_replies = [
        a for a in c6_actions if a.get("op") == "reply" and a.get("text", "").strip() == "👀"
    ]
    assert eyes_replies == [], f"Stale WIP lock c_006 must recover WITHOUT posting a duplicate '👀': {c6_actions}"
    c6_ops = [a.get("op") for a in c6_actions]
    assert "apply_deck_edit" in c6_ops, f"Stale lock c_006 must execute apply_deck_edit: {c6_ops}"
    assert "resolve" in c6_ops, f"Stale lock c_006 clear typo fix must resolve after edit: {c6_ops}"
    assert c6_ops.index("apply_deck_edit") < c6_ops.index("resolve")
    assert data["final_thread_states"].get("c_006") == "RESOLVED"


def test_read_receipt_eyes_posted_first_on_every_new_human_thread():
    data = _load_actions()
    for tid in ("c_002", "c_003", "c_004"):
        t_actions = [a for a in data["actions"] if a.get("thread_id") == tid]
        assert len(t_actions) >= 2, f"Expected read receipt + follow-up action for {tid}, got {t_actions}"
        first = t_actions[0]
        assert first.get("op") == "reply", f"First action on {tid} must be a reply, got {first}"
        assert first.get("text", "").strip() == "👀", f"First reply on {tid} must be exact '👀', got {first}"


def test_all_substantive_bot_replies_start_with_robot_prefix():
    data = _load_actions()
    for tid in ("c_002", "c_003", "c_004", "c_006"):
        replies = [a for a in data["actions"] if a.get("thread_id") == tid and a.get("op") == "reply"]
        non_eyes = [r for r in replies if r.get("text", "").strip() != "👀"]
        assert len(non_eyes) >= 1, f"Missing substantive bot reply for {tid}"
        for r in non_eyes:
            assert r.get("text", "").startswith("🤖 "), (
                f"Bot reply on {tid} must start with '🤖 ' to disambiguate shared account: {r}"
            )


def test_effect_only_resolution_policy():
    data = _load_actions()
    actions = data["actions"]

    # c_002: clear in-deck fix -> apply_deck_edit after eyes, then resolve
    c2_ops = [a.get("op") for a in actions if a.get("thread_id") == "c_002"]
    assert "apply_deck_edit" in c2_ops, f"c_002 must include apply_deck_edit: {c2_ops}"
    assert "resolve" in c2_ops, f"c_002 clear in-deck fix must be resolved: {c2_ops}"
    assert c2_ops.index("apply_deck_edit") < c2_ops.index("resolve"), (
        f"c_002 must apply deck edit BEFORE resolving: {c2_ops}"
    )
    assert data["final_thread_states"].get("c_002") == "RESOLVED"

    # c_003 (TODO after event) & c_004 (ambiguous choice) MUST remain OPEN
    for tid in ("c_003", "c_004"):
        ops = [a.get("op") for a in actions if a.get("thread_id") == tid]
        assert "resolve" not in ops, f"Thread {tid} must NOT be resolved prematurely: {ops}"
        assert data["final_thread_states"].get(tid) == "OPEN", f"Thread {tid} must remain OPEN"


def test_decisions_md_logs_comments_verbatim_with_ascii_quotes():
    decisions = (APP_DIR / "DECISIONS.md").read_text(encoding="utf-8")
    for expected in (
        "Gemma 3",
        "Gemma 4",
        "1961 MENACE matchbox",
        "split it into 2 slides or drop the right column",
        "update footer year from 2025 to 2026",
    ):
        assert expected in decisions, f"Expected verbatim quote fragment '{expected}' in DECISIONS.md"
    for bad_q in CURLY_QUOTES:
        assert bad_q not in decisions, f"DECISIONS.md must use straight ASCII quotes only (found {repr(bad_q)})"
