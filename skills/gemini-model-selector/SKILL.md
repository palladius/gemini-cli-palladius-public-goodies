---
name: gemini-model-selector
description: >-
  (💛) Provides current recommendations for Gemini, Nano Banana, Omni, Veo, and Lyria model selection, concise capability descriptions, deprecation alerts, and migration paths. Updated November 2026.
compatibility: Antigravity / Gemini CLI
metadata:
  version: 0.3.4
  tags: gemini, models, hydrogen, carbon, neon, decision, nano-banana-3, omni, genie, veo, lyria
---

# 💛 Gemini Model Selector (November 2026)

This skill provides current, recommended model IDs for **Gemini 4 (Hydrogen, Carbon & Argon)**, **Gemini Decision 1**, **Nano Banana 2.1**, **Omni 1.2 Flash**, **Veo**, and **Lyria 3.5**, along with concise (`<=280` chars) `short_description` summaries of what each model actually does, API endpoint requirements (`client.interactions`, `client.decisions`, vs `generateContent`), and deprecation alerts.

*Last Updated: 10 December 2026*

## Recommended Models & What They Actually Do

| Task Type | Recommended Model | 📅 Released | 📝 What It Actually Does (`<=280` chars `short_description`) |
| :--- | :--- | :---: | :--- |
| **Balanced Agentic, Coding & Multimodal (Default Daily Driver)** | `gemini-4-hydrogen` | `2026-11-12` | Default 1M-ctx Gemini 4 daily driver for coding, agentic & multimodal workflows (free tier + \$1.50/\$7.50 per 1M; adds `xhigh` thinking level; default for Antigravity agent). Replaces `gemini-3.8-flash`. |
| **Deep Frontier Reasoning / Sustained Agentic Coding / Security** | `gemini-4-carbon` | `2026-11-10` | Strongest 1M-ctx frontier reasoning model for sustained agentic coding, multimodal knowledge work, scientific proofs & security auditing (\$4/\$20 per 1M standard pricing since Dec 1, 2026). |
| **Fast Frontier SWE / Knowledge Work (paid)** | `gemini-4-neon` | `2026-11-18` | Frontier-level Gemini 4 for fast end-to-end SWE, knowledge work & science (\$3/\$15 per 1M): 1M ctx, long decode up to 1M, `low`/`medium`/`high`/`xhigh` thinking. Cheaper per turn than Carbon. |
| **Calibrated Zero-Output-Token Classification & Scoring** | `gemini-decision-1` | `2026-11-11` | 262k-in / 0-out token calibrated classifier via Decisions API (`client.decisions.create`, `v1beta`): fast binary yes/no (`noul`), categorical `choice`, and rubric `score` across text, images, audio, video & PDFs. |
| **High-Throughput / Low-Cost** | `gemini-3.5-flash-lite` | `2026-07-21` | Fastest, lowest-cost 1M-ctx 3.5 model for high-throughput batch classification, extraction & routing (`gemini-3.1-flash-lite` for ultra-lightweight). |
| **Image Generation & Editing (Default, paid)** | `gemini-nano-banana-3` | `2026-12-08` | **Nano Banana 3** (`v1beta` Interactions): 1K–8K gen/edit with native RGBA transparency, 3–6 layer decomposition (parallax), object cut-outs, depth/normal maps, hard-mask edits, 8K upscaling & layered SVG. |
| **Image Generation & Editing (free-tier friendly)** | `gemini-nano-banana-2.1` | `2026-10-06` | **Nano Banana 2.1**: high-efficiency 1K/2K/4K image generator & conversational editor supporting multi-image fusion with up to 14 reference images. |
| **Image Generation (Pro / Lite)** | `gemini-3-pro-image` / `gemini-3.1-flash-lite-image` | `2026-05-28` / `2026-06-30` | **Nano Banana Pro** (studio photorealism & typography) and **Nano Banana 2 Lite** (ultra-fast general image generation & editing). |
| **Video Generation, Editing & 30s Extension (Default)** | `gemini-omni-1.2-flash` | `2026-11-05` | **Omni 1.2 Flash** video+audio generator & editor: 3–15s clips (10s default), 3–10s keyframe transitions & extensions up to 30s total, up to 6 ref images, 30% lower output pricing (\$12/1M) & 2x rate limits via `client.interactions`. |
| **Studio Text-to-Speech & Voice Design** | `gemini-3.8-flash-tts` | `2026-09-22` | Expressive studio TTS: Voice Design from text prompts, Voice Remixing (`POST /v1beta/voices`), Voice Replication, dual-speaker podcasts, backchanneling (`\|mhm\|`, `\|yeah\|`) & vocal bursts (`<laugh>`, `<gasp>`). |
| **High-Volume Fast TTS** | `gemini-3.8-flash-lite-tts` | `2026-09-22` | Ultra-fast, low-cost TTS for high-volume voice agents, article reading, IVR, global dubbing, and accessibility screen readers. |
| **Speech-to-Text & Voice Editing (Static / Live)** | `gemini-3.5-transcribe` / `gemini-3.5-transcribe-live` | `2026-08-26` | Dedicated high-speed ASR with smart/verbatim modes + voice-driven text editing/rewriting (`source_text`) on `3.5-transcribe` and real-time streaming speech translation on `3.5-transcribe-live`. |
| **Live Bidi Audio & Video** | `gemini-3.8-live` / `gemini-3.8-live-extended-thinking` | `2026-09-15` | Low-latency Live API (`bidiGenerateContent`) conversation (`3.8-live`) and "Thinker-Talker" Live model for complex reasoning + multi-step tool use (`extended-thinking`). |
| **Music Generation (30s Clips vs 2–3m Songs)** | `lyria-3.5` (`lyria-3-clip-preview` / `lyria-3-pro-preview`) | `2026-09-03` | **Lyria** music & vocals family: `lyria-3-clip-preview` generates **30s clips**, while `lyria-3-pro-preview` / `lyria-3.5` generate **full 2–3 min songs** with lyrics & vocals. |
| **Multimodal & Text Embeddings** | `gemini-embedding-2` / `gemini-embedding-001` | `2026-04-22` | `gemini-embedding-2` maps text, images, video, audio & PDFs into one shared vector space; `gemini-embedding-001` is text-only. |
| **Managed Agents (`client.interactions`, `v1beta`)** | `antigravity-preview-09-2026` / `deep-research-preview-04-2026` | `2026-09-17` / `2026-04-21` | Managed sandboxed Linux coding agent (powered by `gemini-4-hydrogen` by default) and autonomous web synthesis agent (`deep-research-*`) via `client.interactions.create()`. |
| **Open Weights (Gemma 4)** | `gemma-4-31b-it` / `gemma-4-26b-a4b-it` | `2026-04-02` | Gemma 4 31B Dense and 26B Mixture-of-Experts (only 4B active parameters per token). |
| **Interactive World Generation** | `genie-4` | `2026-11-19` | Streams steerable 24fps 16:9 video + 48kHz stereo audio (WebRTC/WebSockets), seeded from text or image, steered with WASD & text (~\$0.10/sec). |
| **Live Speech-to-Speech Translation** | `gemini-4-live-translate` | `2026-12-02` | 70+ languages (4,900+ pairs), starts in <2s, instant speaker voice matching or 2,000+ preset voices. |

## Source of Truth YAML & Live Discovery CLI

All release dates and `<=280` char `short_description` entries live in the public YAML catalog:
- **YAML Catalog**: `~/git/gemini-tools/etc/gemini_models.yaml` (`github.com/palladius/gemini-tools`)
- **CLI**: `~/git/gemini-tools/bin/list-gemini-models.py` (symlinked at `~/git/gic/bin/gemini-list-models.py`)

```bash
# Show the 10 newest models with release dates and short descriptions
gemini-list-models.py --full --by-date -n 10

# Show AI self-healing instructions for populating UNKNOWN (*) models in etc/gemini_models.yaml
gemini-list-models.py --ai-help
```

### Terminal Output & Self-Healing `UNKNOWN (*)` Demo

![Terminal output of gemini-list-models.py --full --by-date -n 10](references/output-screenshot.png)

## Deprecation & Auto-Routing Alerts (Action Required)

- **Gemini 4 Argon (`gemini-4-argon`)**: Deprecated Dec 1, 2026. From **December 15, 2026** requests auto-route to `gemini-4-carbon`. Use `gemini-4-neon` for faster/cheaper turns.
- **Lyria RealTime (`lyria-realtime-exp`)**: Shuts down **December 15, 2026** with **no reroute** (Live Music API retires). Use `lyria-3.5` / `lyria-3-clip-preview`.
- **Gemini 3.8 / 3.7 / 3.6 / 3.5 Flash**: Superseded by **`gemini-4-hydrogen`** (released Nov 12, 2026) as the default 1M-ctx daily driver.
- **Gemini Omni 1.1 Flash (`gemini-omni-1.1-flash`)**: Superseded by `gemini-omni-1.2-flash` (released Nov 5, 2026). Effective **December 3, 2026**, requests to `gemini-omni-1.1-flash` automatically route to `gemini-omni-1.2-flash`.
- **Gemini Embedding 2 Preview (`gemini-embedding-2-preview`)**: Deprecated effective **November 6, 2026** (automatically routes to `gemini-embedding-2`).
- **Legacy Gemini 2.5 / 2.0 / 1.5**: Models like `gemini-2.5-*`, `gemini-2.0-*`, and `gemini-1.5-*` are **legacy and deprecated** (effective Dec 1, 2026, `gemini-2.5-pro` routes to `gemini-3.8-flash` and `gemini-2.5-flash` routes to `gemini-3.5-flash-lite`). Replace with `gemini-4-hydrogen` or `gemini-4-carbon`.
- **Legacy Image Models (`gemini-3.1-flash-image`, `gemini-3.1-flash-image-preview`, `gemini-2.5-flash-image`)**: Replaced by `gemini-nano-banana-2.1` and `gemini-3.1-flash-lite-image`.
- **Veo 2 & Veo 3 (`veo-2.0-generate-001`, `veo-3.0-generate-001`, `veo-3.0-fast-generate-001`)**: Deprecated (cutoff June 30, 2026). Migrate to `gemini-omni-1.2-flash` or `veo-3.1-lite-generate-preview`.
