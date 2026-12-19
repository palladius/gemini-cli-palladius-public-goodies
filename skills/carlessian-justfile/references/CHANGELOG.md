# Changelog — `carlessian-justfile`

## [1.1.0] - 2026-12-19

### Added
- 🔡 §0: prefer lowercase `justfile` (every casing is valid; do not rename on a whim).
- 🧹 §3/§3b: `clean` must be unattended-safe and skip precious outputs (opt-in `clean-renders`-style recipes); new read-only `clean-inspect` pair, optionally delegated to `$GIC/bin/repo-clean-inspect`.

## [1.0.0] - 2026-12-04

### Added
- 🛠️ Initial public release of the `carlessian-justfile` skill, consolidating Carlessian `justfile` / `Justfile` conventions:
  - Explicit safe `default: @just --list` + `list: default` first.
  - Canonical Agent Experience (AX) & `/chumbia` targets (`list`, `test`, `run`/`deploy`, `clean`) with `_` internal helper convention.
  - Safe `clean` invariants (never delete `*.tfstate*`, agent worktrees, or run `git clean -fd`).
  - Cross-machine portability (`env_var("HOME")`, `justfile_directory()`).
  - Untracked `justfile.riccardo` overlay pattern via `.git/info/exclude` for upstream repos.
