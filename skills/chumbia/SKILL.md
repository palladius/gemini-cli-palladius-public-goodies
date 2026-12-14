---
name: chumbia
description: >-
  (💛) End-of-session verification, post-work cleanup ('le pulizie dopo la fatica'), '/learn'
  piggyback, and harness-aware auto-archival/settle skill. Use when the user says 'chumbia',
  '/chumbia', 'possiamo chiudere?', 'are we done? if yes say chumbia', or asks to 'check git / git st
  and commit push if the work is finished, or tell me what is missing'. Audits whether all work
  is committed, tested, and merged to main; if not done, reports what remains. If done, cleans up
  stale git sequencer states (cherry-pick/rebase), merged local/remote feature branches, temporary
  git worktrees (with safe common-dir navigation & ancestor verification), leftover node_modules/
  and build caches (via 'just clean'), cancels active background timers, piggybacks a mandatory
  '/learn' session-learnings distillation, settles/archives the thread on T3 Code via MCP
  ('t3_thread_organize') or renders a static sign-off card with manual archive steps on Antigravity,
  and concludes with CHUMBIA! so the session can be archived.
compatibility: gemini-cli, antigravity, claude, t3-code
metadata:
  version: "1.5.6"
  author: "Riccardo Carlesso"
  tags: "cleanup, git, worktree, branch, workflow, session-end, chumbia, hygiene, learn, learnings, breadcrumbs, superpowers, t3-code, mcp, auto-archive"
  changelog: "references/CHANGELOG.md"
---

# 💃🕺🎺 Chumbia! — End-of-Session Verification, Cleanup, `/learn` Piggyback & Auto-Archive

> **Lineage & References:** See [`references/about.md`](references/about.md) for how `chumbia` compares to and supersedes `obra/superpowers` (`finishing-a-development-branch`, `verification-before-completion`).

**Chumbia** is the end-of-conversation protocol ("le pulizie DOPO la fatica + `/learn` piggyback + auto-archiviazione").
For weekly workspace-wide sweeps across `$GIT_WORKSPACE_DIR`, see **`git-disk-cleanup`**.

When invoked, run the 5-step protocol below:

0. **Phase 0 — Breadcrumb Lock (`.chumbia.touch`)**:
   - `chumbia_audit.sh` creates `<GIT_ROOT>/.chumbia.touch` with timestamp, branch, and PID.
   - Removed only at the end of Phase 4 (`--complete`) so `git-disk-cleanup` can detect interrupted `/chumbia` runs.
1. **Phase 1 — Readiness Audit ("Abbiamo davvero finito?")**: Verify the task is tested, version-bumped, committed, pushed, and merged into `main`.
   - **If NO**: Stop (leave `.chumbia.touch` in place) and list what is pending.
2. **Phase 2 — Post-Work Cleanup ("Le Pulizie Dopo la Fatica")**:
   - Detect linked Git worktrees via `git rev-parse --git-dir` vs `--git-common-dir`.
   - Remove merged worktrees (`~/.gemini/antigravity/worktrees/`), merged branches, temporary `node_modules/`, and run `just clean`.
3. **Phase 3 — 🧠 `/learn` & 🤖 AX Piggyback**: Distill session and Agent Experience (AX) learnings, log AX items via `ax_toolkit.py learn`, and emit a `/learn` snippet.
4. **Phase 4 — Harness-Aware Settle/Archive, Clear `.chumbia.touch` & Sign-Off**:
   - On **T3 Code**: Automatically call `t3_thread_organize` with `action: "archive"` (or `"settle"`).
   - On **Antigravity**: No archive API exists — render the static **Chumbia Sign-Off Card** via `<agent-embed>` (only if Phase 1 passed) and tell the user to archive manually from the sidebar.
   - Conclude with **`CHUMBIA! 💃🕺🎺🦖✨`**.

---

## 🛡️ Ironclad Safety Rules (NEVER Violate)

- 🚫 **NEVER run `git clean -fd` or `git reset --hard`**. Untracked files may contain active work by the user or other agents.
- 🚫 **NEVER touch `.env` or `.riccardo/`**.
- 🚫 **NEVER delete unmerged branches** (`git branch -D` is forbidden unless you have first proven `git merge-base --is-ancestor <branch> origin/main` returns `0` or `git cherry -v origin/main <branch>` confirms all patches landed).
- 🚫 **NEVER run `git cherry-pick --abort` or `git rebase --abort` blindly on `main`** if a stale `.git/sequencer/` exists after commits were already landed manually — `--abort` rewinds `HEAD` to `.git/sequencer/abort-safety`! Verify whether commits are already on `HEAD`, and use `git cherry-pick --quit` to clear stale sequencer state safely without moving `HEAD`.
- 🚫 **NEVER delete protected branches** (`main`, `master`, `gh-pages`, `production`, `release/*`).
- 🚫 **NEVER delete `node_modules/` in the primary active repository** if the user is actively running a foreground dev server there — only remove `node_modules/` inside temporary/secondary worktrees or sub-repos after work is finished, or via the project's own `just clean` recipe.

---

## 🔍 Phase 1: Readiness Audit ("Abbiamo davvero finito?")

Run a non-destructive diagnostic check (or run `bash "$SKILL_DIR/scripts/chumbia_audit.sh"` / `bash "$SKILL_DIR/scripts/chumbia_audit.sh --json"` if available) covering these 6 gates:

1. **Working Tree & Sequencer Status (`git status` + `git status --porcelain`)**:
   - Are there modified, staged, or newly created files from this session that haven't been committed?
   - **Always check full `git status` (or `.git/sequencer/`, `.git/CHERRY_PICK_HEAD`, `.git/REBASE_HEAD`)**: `git status -s` / `--porcelain` hides in-progress cherry-pick/rebase sequencer state! If `.git/sequencer/` is left over from a cherry-pick whose commits are already on `HEAD`, clear it safely with `git cherry-pick --quit` (never `--abort`).
2. **Version & Changelog Hygiene**:
   - If code or skills were modified in this session and the repo maintains `VERSION` / `gemini-extension.json` and `CHANGELOG.md`, were they bumped and updated?
3. **Test Suite (`just test`)**:
   - If a `justfile` with a `test` recipe exists (`just -l | grep -E '^\s*test\b'`), are the tests passing?
4. **Branch & Upstream Sync**:
   - Run `timeout 8 git fetch --prune origin`.
   - Identify base branch (`origin/main`, `origin/master`).
   - If on `main`: are there unpushed local commits (`git rev-list --count origin/main..HEAD`)?
   - If on a feature branch (`<feature-branch>`): has `<feature-branch>` been merged into `origin/main` (`git merge-base --is-ancestor HEAD origin/main`), or is there still an open PR/MR waiting to land?
   - **Cherry-Picked / Squashed Worktree Check**: If a worktree branch was cherry-picked or squashed onto `main` rather than merged with `git merge`, `git merge-base --is-ancestor` returns `1`. Check `git cherry -v origin/main <branch>` (all lines prefixed with `-` means all patches are in `origin/main`) or inspect the commit log/diff on `main` to confirm the work has landed.
5. **Conductor Track State (if applicable)**:
   - If a Conductor track was active in this session (`conductor/tracks/<track-id>/metadata.json`), are all tasks checked off?
6. **Conversation Deliverables**:
   - Review the user's requests in the current conversation. Was every question answered and every requested artifact/file delivered?

### 🛑 Decision Point
- **If ANY gate fails**:
  - **STOP.** Do **NOT** utter the word "Chumbia" as a completion signal.
  - Report a crisp checklist of what remains (e.g., *"Non siamo ancora da Chumbia! Manca: 1. Commit di X, 2. Merge del branch `feat/foo` su `main`..."*) and ask if you should complete those steps right now.
- **If ALL gates pass**:
  - Proceed immediately to **Phase 2**.

---

## 🧹 Phase 2: Post-Work Cleanup ("Le Pulizie Dopo la Fatica")

Once you have verified that all work is safely on `origin/main`, perform the post-work cleanup:

### 1. Stop Background Timers & Tasks
- Check active background tasks or scheduled crons (e.g., `manage_task` with `Action: "list"`).
- Kill any recurring `schedule` watchers (such as MR/PR polling crons) started during this conversation.

### 2. Environment Detection & Temporary Git Worktree Cleanup
Detect whether the current directory is a standard repo checkout or a linked worktree:

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
```

- **Case A — Inside a Linked Git Worktree (`GIT_DIR != GIT_COMMON`)**:
  1. Determine the primary repository root safely via common dir:
     ```bash
     MAIN_ROOT=$(git -C "$(git rev-parse --git-common-dir)/.." rev-parse --show-toplevel 2>/dev/null || git worktree list --porcelain | head -n 1 | sed 's/^worktree //')
     WORKTREE_PATH=$(git rev-parse --show-toplevel)
     FEATURE_BRANCH=$(git branch --show-current)
     ```
  2. Verify that `<FEATURE_BRANCH>` is an ancestor of `origin/main` (or squashed/cherry-picked):
     ```bash
     git merge-base --is-ancestor HEAD origin/main || [ "$(git cherry -v origin/main "$FEATURE_BRANCH" | grep -v '^-' | wc -l)" -eq 0 ]
     ```
  3. Clean up ephemeral caches inside the worktree before unlinking:
     ```bash
     rm -rf "$WORKTREE_PATH/node_modules" "$WORKTREE_PATH/.turbo" "$WORKTREE_PATH/.next"
     ```
  4. Navigate safely out of the worktree back to the primary repo root before deleting the worktree:
     ```bash
     cd "$MAIN_ROOT"
     timeout 8 git fetch --prune origin
     git checkout main && git pull --ff-only origin main
     git worktree remove "$WORKTREE_PATH"
     if [ -n "$FEATURE_BRANCH" ] && [ "$FEATURE_BRANCH" != "main" ]; then
       git branch -d "$FEATURE_BRANCH"
     fi
     ```

- **Case B — In Primary Repository or Stale Merged Worktrees Exist (`GIT_DIR == GIT_COMMON`)**:
  - Inspect `git worktree list`. If there are leftover secondary worktrees from this session whose branches are already merged into `origin/main` and whose `git status --porcelain` is clean, remove them with `git worktree remove <path>` and `git branch -d <branch>`.
  - Run `git worktree prune`.
  - If currently on a merged feature branch in the primary repo, switch back to `main`, pull `origin/main`, and delete the local feature branch (`git branch -d <feature-branch>`).

### 3. Remote Merged Branch Cleanup
- Check if the feature branch from this session is still lingering on `origin`:
  ```bash
  git branch -r --merged origin/main | grep -vE 'HEAD|origin/(main|master|gh-pages|production|release)'
  ```
- Delete the remote feature branch(es) created for this session/repo that are confirmed merged into `origin/main`:
  ```bash
  git push origin --delete "<feature-branch>"
  timeout 8 git fetch --prune origin
  ```

### 4. `just clean` & Ephemeral Artifact / `node_modules/` Sweep
- **Run `just clean` if available**:
  - Check if the repo has a `clean` recipe in its `justfile`:
    ```bash
    if [ -f justfile ] && just -l 2>/dev/null | grep -qE '^\s*clean\b'; then
      just clean
    fi
    ```
- **Leftover `node_modules/` & Scratch Caches**:
  - Remove surgically leftover `node_modules/` in secondary worktrees or temporary test directories.
  - Clean up temporary scratch files in `/tmp` without ever running `git clean`.

### 5. Conductor Metadata Finalization (if applicable)
- If a Conductor track was completed in this session, ensure its `metadata.json` status is set to `"DONE"`.

---

## 🧠 Phase 3: `/learn` & 🤖 AX (Agent Experience) Piggyback ("Cosa Abbiamo Imparato Oggi?")

Before declaring `CHUMBIA!`, run a `/learn` pass and an **Agent Experience (AX)** feedback check:

1. **Scan the Conversation Trajectory**:
   - **General Learnings**: User corrections, style rules, gotchas, tricky setups, or reusable recipes.
   - **🤖 AX Friction Check**: Did the agent hit CLI hangs (`[y/N]`), context floods, missing `--ai-help` / `AGENTS.md` / `llms.txt`, or ambiguous multi-path docs?
2. **Feed the Virtuous AX Growth Loop (`carlessian-agent-experience`)**:
   - If AX friction or a reusable agent-friendliness pattern was found, record it via `ax_toolkit.py learn`:
     ```bash
     AX_SCRIPT="$HOME/.gemini/config/skills/carlessian-agent-experience/scripts/ax_toolkit.py"
     if [ -f "$AX_SCRIPT" ]; then
       python3 "$AX_SCRIPT" learn \
         --category <cli|workload|content|gcp-clarity> \
         --symptom "<what confused, hung, or bloated the agent>" \
         --fix "<the deterministic AX rule or Golden Path fix>"
     fi
     ```
3. **Target Routing — NEVER Edit Rendered `~/.gemini/AGENTS.md` / `GEMINI.md` Directly**:
   - 🚫 **NEVER edit `~/.gemini/AGENTS.md`, `~/.gemini/GEMINI.md`, `~/AGENTS.md`, or `~/GEMINI.md` directly** — those are rendered by chezmoi!
   - Route each learning to the proper destination:
     - **Repo / project-specific** (anything tied to a Git repo, which already syncs across all machines via Git) -> that repo's `GEMINI.md` / `AGENTS.md` (or `skills/<name>/SKILL.md`).
     - **Cross-machine / ALL computers** (universal rules, gotchas, tooling lessons) -> **`~/.local/share/chezmoi/acadame/dot_gemini/carlessian/AGENTS_GLOBAL.md`** (then `just apply-agents`; respects `autopush-enabled`).
     - **Machine-local ONLY** (host-specific hardware, local mounts/paths) -> **`~/.gemini/carlessian/AGENTS_LOCAL.md`** (unmanaged by chezmoi after creation).
     - **Work-only learning** (only on work machines) -> **`~/.gemini/carlessian/AGENTS_WORK.md`** (never leak work details into personal or public repos).
4. **Persist or Stage the Learnings**:
   - Save directly to the appropriate routed file above if clearly warranted, and always output a ready-to-copy `/learn` snippet with the right destination (`<repo>/GEMINI.md` for repo-specific, chezmoi `AGENTS_GLOBAL.md` for cross-machine, `AGENTS_LOCAL.md` only for machine-local), so built-in `/learn` commands never pollute `~/.gemini/GEMINI.md` or strand cross-machine/git learnings on a single host.

---

## 🎺 Phase 4: Clear `.chumbia.touch`, Auto-Archive & Sign-Off

When Phases 1, 2, and 3 are complete:

1. **Remove the `.chumbia.touch` Breadcrumb**:
   ```bash
   bash "$SKILL_DIR/scripts/chumbia_audit.sh" --complete
   ```

2. **Harness-Aware Auto-Archive / Settle**:
   - **If on T3 Code (MCP `t3-code` available)**:
     Call the T3 MCP tool to settle and archive the active thread cleanly:
     ```json
     call_mcp_tool(
       ServerName="t3-code",
       ToolName="t3_thread_organize",
       Arguments={"action": "archive"}
     )
     ```
     *(Note: omitting `threadId` targets the current thread; settling applies automatically at the end of the turn).*

   - **If on Antigravity (Desktop / IDE / agy CLI)**:
     > ⚠️ **No programmatic archive exists on Antigravity.** There is no documented MCP tool, CLI command, or `<agent-embed>` JS bridge to archive the hosting conversation (verified 2026-11-28). Versions ≤ 1.5.4 POSTed to a made-up `/_sidecar/send-message` endpoint, swallowed the error, and falsely showed "Sessione Archiviata". **Never claim the chat was archived**, never invent host endpoints, and never poke undocumented local services or app state to fake it.
     >
     > 🚦 **Render the card ONLY if every Phase 1 gate passed.** If Phase 1 stopped (e.g. a pending credentials mismatch), do NOT render it — its "all green" badges would contradict the blocker.

     Render the static **Chumbia Sign-Off Card** inline in chat (status + manual archive instructions, no fake button):
     1. Write `$SKILL_DIR/scripts/chumbia_applet.html` to `<appDataDir>/brain/<conversation-id>/chumbia_applet.html` using the native file-creation tool (`write_file` / `write_to_file`, **not** shell `cp`) with `ArtifactMetadata` (`UserFacing: true`, `RequestFeedback: false`). Ensure the HTML loads the CSP-allowlisted Tailwind script (`https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js`) rather than `https://cdn.tailwindcss.com` (blocked by `<agent-embed>` CSP).
     2. Render the inline embed widget in your response:
        ```html
        <agent-embed src="file:///<appDataDir>/brain/<conversation-id>/chumbia_applet.html"></agent-embed>
        ```
     *(This displays a status card telling the user to archive manually: Sidebar → right-click → **Archive**, after **Unpin** if pinned).*

3. **End with the Joyful Chumbia Sign-Off**:

```markdown
## 💃🕺🎺 CHUMBIA! 🦖✨

Tutto pulito e archiviato su `main` — puoi chiudere o distruggere questa conversazione in totale tranquillità!

- ✅ **Git & Main**: `origin/main` allineato (`vX.Y.Z`), working tree pulito, test verdi.
- 🌿 **Branch & Worktree**: [Rimosso worktree temporaneo / eliminato branch locale e remoto `<branch>` / `git fetch --prune` eseguito].
- 🧹 **Pulizie Disco & Task**: [`just clean` eseguito / rimossi `node_modules` temporanei / nessun task o cron rimasto attivo].
- 📦 **Session Status**: [Archiviata / Settled via T3 MCP | Antigravity: da archiviare a mano dalla sidebar].
- 🧠 **Learnings & 🤖 AX Loop (`/learn` Piggyback)**:
  - 💡 *Takeaways*: [1–3 bullet sintetici].
  - 🤖 *AX Growth (`carlessian-agent-experience`)*: [Registrato via `ax_toolkit.py learn` / Nessuna frizione AX rilevata].
  - 📌 *Persistenza*: [Già salvato / Consigliato prima di chiudere: `/learn ...`].
```
