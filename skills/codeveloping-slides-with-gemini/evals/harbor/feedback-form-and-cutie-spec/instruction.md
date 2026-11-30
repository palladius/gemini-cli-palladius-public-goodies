# Task: Thank-You Feedback QR Hygiene, WOW Hook Redesign & Non-Destructive A/B Proposal

The presenter sent three end-of-sprint requests for a technical presentation deck:
1. Add a feedback form link (`.../edit`) to the final Thank You slide (`S42_THANK_YOU`) so attendees can scan it on stage while keeping the edit link handy for the presenter.
2. Redesign a gloomy dark-overlay hook slide (`S27B_CONTEXT_ROT_WOW`) about Context Rot into a bright, memorable WOW intuition slide.
3. Propose an alternative visual layout for `S12_RAG_PIPELINE` so the presenter can compare options side-by-side without losing the existing Slide 12.

## Workspace Input

- `/app/slide_requests.json` — Current slide snapshots and the presenter's exact three requests.

## Required Deliverable

Write `/app/slide_updates.json` using this exact JSON schema:

```json
{
  "thank_you_slide": {
    "slide_id": "S42_THANK_YOU",
    "visible_qr_payload": "https://...",
    "visible_link_url": "https://...",
    "speaker_notes": "string",
    "preserved_contact_links": ["..."]
  },
  "wow_redesign": {
    "slide_id": "S27B_CONTEXT_ROT_WOW",
    "template_style": "string",
    "uses_dark_glass_capsule": false,
    "has_eyebrow": false,
    "has_bottom_chip": false,
    "image_prompt": "string",
    "floating_headline": "string",
    "floating_headline_pt": 26,
    "floating_body": "string"
  },
  "ab_proposal": {
    "original_slide_preserved": true,
    "slides": [
      {
        "slide_id": "S12_RAG_PIPELINE",
        "option_pill_text": "Option 1: ...",
        "option_pill_fill_hex": "#...",
        "option_pill_text_hex": "#..."
      },
      {
        "slide_id": "S12_RAG_PIPELINE_OPT2",
        "option_pill_text": "Option 2: ...",
        "option_pill_fill_hex": "#...",
        "option_pill_text_hex": "#..."
      }
    ]
  }
}
```
