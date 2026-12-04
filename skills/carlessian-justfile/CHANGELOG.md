# Changelog — `carlessian-justfile`

## [1.0.0] - 2026-12-04

### Added
- 🛠️ Initial public release of the `carlessian-justfile` skill, consolidating Carlessian `justfile` / `Justfile` conventions:
  - Explicit safe `default: @just --list` + `list: default` first.
  - Canonical Agent Experience (AX) & `/chumbia` targets (`list`, `test`, `run`/`deploy`, `clean`) with `_` internal helper convention.
  - Safe `clean` invariants (never delete `*.tfstate*`, agent worktrees, or run `git clean -fd`).
  - Cross-machine portability (`env_var("HOME")`, `justfile_directory()`).
  - Untracked `justfile.riccardo` overlay pattern via `.git/info/exclude` for upstream repos.
