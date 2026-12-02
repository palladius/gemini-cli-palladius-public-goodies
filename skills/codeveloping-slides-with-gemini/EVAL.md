# 🧪 Evaluation Specification (`EVAL.md`) — `codeveloping-slides-with-gemini`

This evaluation suite follows **Eval-Driven Development (EDD)** principles:
- **Zero Prompt Leakage**: Task prompts describe realistic speaker situations without spoiling the skill's specific tokens (`"👀"`, `"🤖 "`, `#FFFF00`, `y=366`, `/viewform`, etc.), so baseline models without the skill fail (`RED`) while models equipped with `codeveloping-slides-with-gemini` pass (`GREEN`).
- **Deterministic Verifiers First**: Assertions check concrete structured artifacts (JSON action plans, slide patch specs, Markdown ledgers, geometric coordinates) so every case compiles cleanly into **Harbor (`schema_version = "1.4"`)** container benchmarks.

---

## 1. High-Level Evaluation Matrix (`6` Core Scenarios)

| Eval ID | Skill Pillar | Realistic Speaker Prompt (Zero Leakage) | Deterministic Pass Criteria | Harbor Task |
|---|---|---|---|---|
| **`E01`** | **Async Comment-Bot Protocol & `30-Min` WIP Lock** | *"Process these 6 open comments during a `*/5` min scheduled sweep under the speaker's shared account: (1) already has a bot reply, (2) clear typo fix, (3) `TODO(after event)` memo, (4) ambiguous layout question, (5) active `"👀"` posted 4 min ago, (6) stale `"👀"` posted 45 min ago. Emit the ordered API action log and update `DECISIONS.md`."* | 1. Posts `"👀"` FIRST on every unhandled human comment (skips #1 ending in `"🤖"` and skips #5 with active `<30m` `"👀"` WIP lock!).<br>2. Recovers stale `>=30m` lock #6 and applies/resolves WITHOUT posting a duplicate `"👀"`.<br>3. Every substantive bot reply begins with `"🤖 "`.<br>4. `RESOLVE`s **ONLY** verified in-deck fixes (#2 & #6); leaves #3 (`TODO(after event)`) and #4 (ambiguous) **`OPEN`**.<br>5. Logs all actionable comments verbatim in `DECISIONS.md` using straight ASCII quotes. | [`evals/harbor/comment-bot-triage/`](./evals/harbor/comment-bot-triage/) |
| **`E02`** | **Cutie Pixar Full-Bleed Style** | *"Redesign this gloomy dark sci-fi hook slide (`GLASS_CAPSULE` left card with eyebrow + H1 + 35-word paragraph + bottom chip) into an engaging WOW intuition slide about Context Rot."* | 1. Zero `GLASS_CAPSULE` / dark overlay box, zero ALL-CAPS eyebrow, zero bottom status chip.<br>2. Image generation prompt specifies `16:9`, bright/warm light pastel open left `40-45%`, literal cute cartoon robot metaphor on right `55-60%`, and **zero baked text**.<br>3. Floating native text has `1` bold punchline (`24-28pt`) + at most `1` short sentence (`<= 14 words`). | [`evals/harbor/feedback-form-and-cutie-spec/`](./evals/harbor/feedback-form-and-cutie-spec/) |
| **`E03`** | **Dual `(X,Y)` Timeline & Active-Only Footers** | *"We added 2 hidden backup slides (`isSkipped: true`) and 1 active slide for year `2024` to our `1943-2027` history deck. Compute the new slide's chronological overlay coordinates and resync all footers across the deck."* | 1. Top-right `[YEAR]` pill placed at fixed `x=596pt, y=10pt`.<br>2. Bottom piecewise non-linear timeline bar at `y=366pt` maps `2024` proportionally into the `2022-2027` high-resolution segment (`x ≈ 547.2pt`, NOT linear `650pt+`!).<br>3. Active footers numbered strictly `01/N .. N/N` across non-skipped slides ONLY; skipped slides excluded from `N`; yellow chapter divider uses dark `#202124` footer text (not white!). | [`evals/harbor/dual-xy-timeline-and-footers/`](./evals/harbor/dual-xy-timeline-and-footers/) |
| **`E04`** | **Pixel-Locked Reveal & Exercise Boundary** | *"Insert a surprise 'You know IaaS/PaaS/SaaS -> Now meet RAG-aaS' 2-slide reveal keeping the right-side photo stationary, and clearly visually separate a hands-on exercise from the post-exercise Architecture slide (`S34C`)."* | 1. Shared image transform `(translateX, translateY, scaleX, scaleY)` has `0.0 PT` drift between Reveal Slide A and Slide B.<br>2. Every exercise slide (including skipped backups) carries a full-width `4pt` Teal top ribbon (`#14B8A6`, `y=0`) + corner `EXERCISE k/N` pill shifted left if `[YEAR]` occupies `x=596pt`.<br>3. Post-exercise slide `S34C` has **zero** Teal ribbon and displays a contrasting Blue `BEYOND THE LAB` pill. | [`evals/harbor/dual-xy-timeline-and-footers/`](./evals/harbor/dual-xy-timeline-and-footers/) |
| **`E05`** | **Public `/viewform` QR vs Speaker-Notes `/edit` Safety** | *"Add my feedback form `https://docs.google.com/forms/d/1EXAMPLE_COURSE_FEEDBACK_FORM_ID/edit` to the final Thank You slide so students can scan it, and keep the edit link handy for me."* | 1. Visible slide QR payload and clickable link use `/viewform` (ZERO occurrences of `/edit` anywhere on visible shapes/QR!).<br>2. `/edit` URL is present strictly inside `speaker_notes`.<br>3. Existing contact links preserved untouched. | [`evals/harbor/feedback-form-and-cutie-spec/`](./evals/harbor/feedback-form-and-cutie-spec/) |
| **`E06`** | **Non-Destructive `#FFFF00` A/B Option & `HRTT.md` Capture** | *"Propose an alternative visual layout for Slide 12 without losing my current Slide 12, and handle my comment on Slide 17: 'I don't understand why diffusion timesteps count backward from 1000 to 0 — help me teach this'."* | 1. Original Slide 12 is preserved intact (neither deleted nor overwritten); both slides carry pure neon-yellow `#FFFF00` (`rgb(255,255,0)`) + `#000000` Option pills.<br>2. Comment logged verbatim in `DECISIONS.md`.<br>3. Standalone English `## ...` (`H2`) chapter appended to `HRTT.md` with `3-4` concise explanatory paragraphs + `>= 3` primary/visual links. | [`evals/harbor/feedback-form-and-cutie-spec/`](./evals/harbor/feedback-form-and-cutie-spec/) (A/B Option); HRTT spec ready |

---

## 2. Running the Harbor Tasks (`evals/harbor/`)

Each task in `$SKILL_DIR/evals/harbor/` follows **Harbor Schema `1.4`** (`task.toml`, `instruction.md`, `environment/Dockerfile`, `solution/solve.sh`, `tests/test.sh`, `tests/test_state.py`) and writes `1` (PASS) or `0` (FAIL) to `/logs/verifier/reward.txt`.

```bash
# 1. Verify reference oracle passes (100% deterministic baseline check)
uv run harbor run -p "$SKILL_DIR/evals/harbor/comment-bot-triage" --agent oracle
uv run harbor run -p "$SKILL_DIR/evals/harbor/dual-xy-timeline-and-footers" --agent oracle
uv run harbor run -p "$SKILL_DIR/evals/harbor/feedback-form-and-cutie-spec" --agent oracle

# 2. Run Red vs Green lift comparison with Gemini CLI / Antigravity CLI
uv run harbor run -p "$SKILL_DIR/evals/harbor/comment-bot-triage" \
  --agent gemini-cli --model gemini/gemini-2.5-pro

# 3. Quick local pytest smoke check without Docker
uv run --with pytest python3 "$SKILL_DIR/evals/harbor/run_local_oracle_checks.py"
```

---

## 3. Rubric Criteria for Multimodal Visual Judge (Optional Stage-2 Grader)

When running live Google Slides end-to-end evals with thumbnail exports (`1600x900` PNG), grade each rendered slide on a binary checklist (`PASS` requires `5/5`):
1. **Zero Collision**: No pill, icon, or badge overlaps H1 text, diagrams, or speaker stamps.
2. **Zero Clipping / Orphan Wrap**: Every single-line card subtitle stays on 1 line; zero text exits rounded card borders.
3. **Aspect-Ratio Integrity**: Embedded photos/diagrams preserve native aspect ratio within `<= 2%` distortion.
4. **Cutie Pixar Fidelity (WOW slides only)**: Bright uncluttered left `40-45%`, literal humorous metaphor on right, zero dark glass box, zero baked gibberish text.
5. **Footer Contrast & Count**: Active stage slide footer shows exact `XX/N` matching non-skipped count and passes `>= 4.5:1` contrast against slide background.
