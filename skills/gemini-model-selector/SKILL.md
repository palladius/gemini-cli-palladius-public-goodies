---
name: gemini-model-selector
description: >-
  (💛) Provides current recommendations for Gemini, Nano Banana, Omni, Lyria, Transcribe and Live model selection, concise capability descriptions, deprecation alerts (Veo, Imagen, Argon, Lyria RealTime), and migration paths. Updated December 2026.
compatibility: Antigravity / Gemini CLI
metadata:
  version: 0.3.5
  tags: gemini, models, hydrogen, carbon, neon, decision, nano-banana-3, omni, genie, veo, lyria, transcribe, live
---

# 💛 Gemini Model Selector (December 2026)

This skill provides current, recommended model IDs for **Gemini 4 (Hydrogen, Neon & Carbon)**, **Gemini Decision 1**, **Nano Banana 3**, **Omni 1.2 Flash** (which replaces Veo in the Gemini API), **Lyria 3.5**, **Transcribe 1** and **Gemini 4 Live**, along with concise (`<=280` chars) `short_description` summaries of what each model actually does, API endpoint requirements (`client.interactions`, `client.decisions`, vs `generateContent`), and deprecation alerts.

*Last Updated: 15 December 2026*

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
| **Video Generation, Editing & 30s Extension (Default; replaces Veo)** | `gemini-omni-1.2-flash` | `2026-11-05` | **Omni 1.2 Flash** video+audio generator & editor: 3–15s clips (10s default), 3–10s keyframe transitions & extensions up to 30s total, up to 6 ref images, 30% lower output pricing (\$12/1M) & 2x rate limits via `client.interactions`. |
| **Studio Text-to-Speech & Voice Design** | `gemini-3.8-flash-tts` | `2026-09-22` | Expressive studio TTS: Voice Design from text prompts, Voice Remixing (`POST /v1beta/voices`), Voice Replication, dual-speaker podcasts, backchanneling (`\|mhm\|`, `\|yeah\|`) & vocal bursts (`<laugh>`, `<gasp>`). |
| **High-Volume Fast TTS** | `gemini-3.8-flash-lite-tts` | `2026-09-22` | Ultra-fast, low-cost TTS for high-volume voice agents, article reading, IVR, global dubbing, and accessibility screen readers. |
| **Speech-to-Text & Voice Editing (Static / Live)** | `gemini-transcribe-1` / `gemini-transcribe-live-1` | `2026-12-10` | Drop-in upgrades of the 3.5 transcribe models. `transcribe-1`: up to 8h audio, word timestamps, 8-speaker diarization, 1,000-term vocabulary, 93 languages, smart voice editing (`source_text`), 37% cheaper (~\$0.0032/min). `transcribe-live-1`: lower latency, better 8/16 kHz telephony, 88 languages. |
| **Live Bidi Audio & Video** | `gemini-4-live` | `2026-12-02` | One Live API endpoint for fast default dialogue (>3x faster first audio than 3.8 Live) and optional `LOW`/`MEDIUM`/`HIGH` thinking with async tools; 2,000+ voices, voice replication, Proactive Video, mid-session `send_context_update`. Replaces `gemini-3.8-live` and `-extended-thinking`. |
| **Music: full-length songs** | `lyria-3.5` | `2026-09-03` | GA. Full-length songs lasting a couple of minutes (set the duration in the prompt) with verses, choruses, bridges, natural vocals and timed lyrics; text **or image** input; 44.1 kHz stereo MP3. Replaces `lyria-3-pro-preview`. |
| **Music: 30-second clips** | `lyria-3-clip-preview` | `2026-03-25` | Always a 30s clip (loops, previews, jingles) with vocals/lyrics, 44.1 kHz stereo MP3. Still the recommended clip model. |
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

- **Gemini 4 Argon (`gemini-4-argon`)**: Deprecated Dec 1, 2026. Since **December 15, 2026** requests auto-route to `gemini-4-carbon` (\$4/\$20). Use `gemini-4-neon` for faster/cheaper turns.
- **Lyria RealTime (`lyria-realtime-exp`)**: Shut down **December 15, 2026** with **no reroute** (the Live Music API / `live.music.connect` retire too). Use `lyria-3.5` (songs) or `lyria-3-clip-preview` (30s clips).
- **Veo (all models)**: Gone from the Gemini API. `veo-3.1-generate-preview`, `veo-3.1-fast-generate-preview` and `veo-3.1-lite-generate-preview` shut down **October 22, 2026**; `veo-3.0-*` and `veo-2.0-*` on June 30, 2026. Use `gemini-omni-1.2-flash`, or Veo 3.1 GA on Gemini Enterprise Agent Platform.
- **Imagen 4 (`imagen-4.0-*`)**: Shut down **August 17, 2026**. Recommended replacement: `gemini-nano-banana-3`.
- **Gemini 3.5 Transcribe / Transcribe Live**: Superseded by `gemini-transcribe-1` / `gemini-transcribe-live-1` (Dec 10, 2026, drop-in).
- **Gemini 3.8 Live / Live Extended Thinking**: Superseded by `gemini-4-live` (Dec 2, 2026).
- **Gemini 4 prompt caching (effective January 12, 2027)**: Cache writes cost 1.25x the base input rate, in exchange for a default 5-minute TTL on the 95% read discount.
- **Gemini 3.8 / 3.7 / 3.6 / 3.5 Flash**: Superseded by **`gemini-4-hydrogen`** (released Nov 12, 2026) as the default 1M-ctx daily driver.
- **Gemini Omni 1.1 Flash (`gemini-omni-1.1-flash`)**: Deprecated. Since **December 10, 2026** requests route to `gemini-omni-1.2-flash`, and it is no longer selectable in AI Studio. `gemini-omni-flash-preview` shut down Oct 22, 2026.
- **Gemini Embedding 2 Preview (`gemini-embedding-2-preview`)**: Deprecated effective **November 6, 2026** (automatically routes to `gemini-embedding-2`).
- **Legacy Gemini 2.5 / 2.0 / 1.5**: Models like `gemini-2.5-*`, `gemini-2.0-*`, and `gemini-1.5-*` are **legacy and deprecated** (effective Dec 1, 2026, `gemini-2.5-pro` routes to `gemini-3.8-flash` and `gemini-2.5-flash` routes to `gemini-3.5-flash-lite`). Replace with `gemini-4-hydrogen` or `gemini-4-carbon`.
- **Legacy Image Models (`gemini-3.1-flash-image`, `gemini-3.1-flash-image-preview`, `gemini-2.5-flash-image`)**: Replaced by `gemini-nano-banana-3` (paid) or `gemini-nano-banana-2.1` / `gemini-3.1-flash-lite-image`.
