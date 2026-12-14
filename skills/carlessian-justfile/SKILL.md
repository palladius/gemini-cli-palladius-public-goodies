---
name: carlessian-justfile
description: >-
  (💛) Opinionated Carlessian standards for creating, editing, and auditing `justfile` /
  `Justfile` task runners across repositories. Enforces an explicit safe `default:` target
  (`@just --list` + `list: default`), Agent Experience (AX) & `/chumbia` standard recipes
  (`list`, `test`, `run`/`deploy`, `clean`), safe cleanup invariants, portable paths, and
  untracked `justfile.riccardo` overlays for upstream third-party repositories.
compatibility: gemini-cli, antigravity, claude, codex, t3-code
metadata:
  version: "1.0.0"
  author: "Riccardo Carlesso"
  tags: "justfile, just, task-runner, safety, ax, chumbia, cleanup, overlays"
  changelog: "references/CHANGELOG.md"
---

# 🛠️ Carlessian Justfile Standards (`carlessian-justfile`)

A `justfile` is the front door of every repository for both **humans** and **AI coding agents**. Running bare `just` must always be 100% safe, self-documenting, and predictable.

---

## Core Principles

### 1. Explicit Safe `default:` + `list:` First
- **Never** let bare `just` mutate state, deploy, delete files, or run a heavy build.
- Always put an explicit **`default:`** recipe at the very top running `@just --list`, paired with a `list: default` alias.
- **Why explicit `default:`?** Do not rely solely on `just`'s implicit rule that "the first recipe is the default" — if someone later inserts a recipe above it, bare `just` becomes dangerous. Explicit `default:` stays safe even after reordering.

### 2. Canonical Skeleton (AX & `/chumbia` Ready)
Every repository `justfile` should expose the standard Agent Experience (`carlessian-agent-experience`) and `/chumbia` lifecycle targets where applicable:

```justfile
# Safe fallback: running bare `just` only lists available recipes
default:
    @just --list

# Lists available targets
list: default

# Run automated tests / linters (invoked by /chumbia Phase 1)
test:
    echo "Run test suite here..."

# Start local dev server or primary workload
run:
    echo "Run app here..."

# Clean ephemeral caches & build outputs (invoked by /chumbia Phase 2)
clean:
    rm -rf tmp/ dist/ build/
```

- Document every public recipe with a concise `# Comment` immediately above it so `just --list` renders a clean, self-explanatory menu.
- Prefix internal helper recipes with `_` (e.g., `_check-deps:`) so they stay out of the top-level user menu.

### 3. Safe `clean` Invariants
When authoring or updating a `clean` recipe:
- **NEVER** delete Terraform state files (`*.tfstate*`).
- **NEVER** delete agent worktrees (`~/.gemini/jetski/worktrees`, `~/.gemini/antigravity/worktrees`).
- **NEVER** run `git clean -fd` or `git reset --hard` inside a recipe (untracked files may hold active work from the user or parallel agents).
- Restrict `clean` to reproducible build artifacts, caches, and temporary outputs (`dist/`, `build/`, `.pytest_cache/`, `__pycache__/`, etc.).

### 4. Portability Across Machines (Linux & macOS)
- **Never hardcode absolute user home paths** (e.g., `/Users/<name>` or `/home/<name>`).
- Use built-in `just` functions:
  - `env_var("HOME")` (or `$HOME` inside recipe bodies)
  - `justfile_directory()` for repo-root-relative paths
  - `os()` / `arch()` when branching between Linux and macOS

### 5. Upstream / Third-Party Repositories (`justfile.riccardo` Overlay)
When working inside an upstream or third-party repository you do not own:
- **Do not** add or modify a tracked `justfile` that would pollute PRs.
- Instead, keep personal helper recipes in an **untracked `justfile.riccardo`** (invoked with `just -f justfile.riccardo <target>`).
- Exclude it locally via `.git/info/exclude` (never in the upstream `.gitignore`), and store the canonical copy in your personal overlays directory (e.g., `$OVERLAYS_DIR/<repo>/justfile.riccardo`).

### 6. Safety & Ergonomics for Dangerous Recipes
- Guard destructive or remote-mutating recipes (e.g., `deploy`, `destroy`, `publish`) with dry-run options (`-n` / `DRY_RUN=1`) or explicit target names rather than short ambiguous aliases.
- If a repository supports automated pushes (`autopush-enabled`), exposing an explicit `autopush:` recipe documents trunk-only push intent cleanly.
