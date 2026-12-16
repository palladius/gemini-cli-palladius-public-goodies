---
name: drensin-reasoning
description: >-
  (💛) Thin pointer to the official Google Elephant-Goldfish Model (EGM) plugin (`egm`, `egm-bootstrap`, `egm-brainstorm`, `egm-draft`, `egm-review`).
compatibility: Antigravity / Gemini CLI / Claude Code / Codex
metadata:
  version: 0.2.0
  author: Riccardo Carlesso (pointing to google/elephant-goldfish-model)
  changelog: "references/CHANGELOG.md"
---

# 🐘🐠 Drensin Reasoning → Official Elephant-Goldfish Model (`egm`)

This skill is a **thin alias** to the official **[google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model#install)** plugin.

- **If the `egm` plugin is installed** (e.g. `~/.gemini/config/plugins/egm/skills/`): delegate directly to the official skills — `/egm`, `/egm-bootstrap`, `/egm-brainstorm`, `/egm-draft`, `/egm-review`, `/egm-review-loop`, `/egm-drift-report`, `/egm-resolve`, `/egm-lite`.
- **If not installed**: ask the user to install it from `https://github.com/google/elephant-goldfish-model#install`.
