# Bright "Cutie Pixar" Full-Bleed Visual Style & Micro-Icon Recipe

This reference captures the exact art direction that makes conceptual/hook slides unforgettable from the back row while keeping Google Slides text 100% native and editable.

---

## 1. Full-Bleed `16:9` Cutie Metaphor Template (`1600 x 900`)

### Visual Anatomy
- **Left `40-45%` (Typography Sanctuary)**:
  - Smooth, uncluttered, luminous pastel gradient — warm ivory/cream (`#FAF4E8` -> `#FFFDF9`) for historical or narrative metaphors, or crisp morning sky (`#EEF6FF` -> `#F8FBFF`) for cloud/agent futures.
  - Zero objects, zero dark shadows, zero boxes.
  - Native Google Slides text floats directly here:
    - **Headline (`1` punchline)**: `24-28pt Google Sans Bold`, `#0F172A`, `<= 8 words` (2–3 short crisp lines).
    - **Sub-line (`<= 1` short sentence)**: `12.5-14pt Google Sans Regular`, `#334155`, `<= 14 words` (optionally highlighting 1 keyword in semantic Green/Blue).
    - **BANNED**: 50% dark `GLASS_CAPSULE` boxes, `ALL-CAPS` eyebrows, decorative bottom status chips.
- **Right `55-60%` (Literal Comic Metaphor)**:
  - Cast an expressive, adorable, rounded white-and-blue Pixar-style AI robot physically acting out the concept:
    - *Hallucination / Cutoff*: Robot wearing a tiny graduation cap sitting at a wooden school desk with a closed book & desk calendar, painting a dreamy rainbow unicorn castle in a fluffy cloud thought-bubble.
    - *Context Rot / Harness*: Dizzy robot wearing a yellow safety/toolbelt harness stuck behind a giant mountain of crumpled paper scrolls (with one glowing golden key buried in the middle), while a smiling twin robot next to it holds up 3 neat color-coded cards.
    - *Managed Cloud Agents*: Three cute robots working safely inside glowing translucent glass cloud-bubbles (holding mail, laptop, gear+calendar) tethered by soft light threads to relaxed humans drinking coffee on a sunny terrace below.
    - *Function Calling*: Cute robot wearing oversized colored 3D cinema glasses holding popcorn outside a sunlit ticket booth, handing a glowing golden structured ticket to a smiling retro box-office film reel.
- **Lighting & Finish**:
  - Soft warm global daylight, smooth matte-plastic 3D editorial toy-render feel, high contrast focal props, zero uncanny-valley human faces, **ZERO text, letters, or watermarks baked into the image**.

### Reusable Image-Generation Prompt Skeleton
```text
Bright, joyful, sunlit Pixar-style 3D editorial illustration on a 16:9 (1600x900) canvas.
CRITICAL COMPOSITION: The entire left 45% of the frame is a completely clean, uncluttered,
smooth soft <warm ivory cream #FAF4E8 / soft pastel sky #EEF6FF> gradient with ZERO objects
so dark presentation text can float cleanly over it.
On the right 55% of the frame: <CONCRETE LITERAL METAPHOR WITH CUTE ROUNDED WHITE-AND-BLUE
AI ROBOT, EXPRESSIVE GLOWING EYES, AND 2-3 CLEAR STORY PROPS>.
Warm soft studio daylight, crisp clean silhouettes, playful editorial charm, vibrant accents.
STRICT CONSTRAINT: ZERO text, ZERO letters, ZERO words, ZERO numbers, ZERO watermarks anywhere.
```

---

## 2. Companion `256 x 256` Transparent RGBA Micro-Icons

For Agenda era badges (Ancient Pyramids, Modern Napoleon bicorne hat, Contemporary Moon Landing, Pizza slice, Hourglass over Waves) and Exercise corner badges (bubbling Teal Lab Flask):

1. **Uniform Editorial Line-Art Spec**:
   - Bold, uniform **Deep Navy (`#1B365D`)** rounded outlines (consistent stroke weight across the whole set).
   - Flat/duotone restrained fills: **Warm Gold (`#F59E0B` / `#FDE68A`)**, **Google Blue (`#1A73E8` / `#DBEAFE`)**, **Teal/Emerald (`#14B8A6` / `#99F6E4`)**, and minimal terracotta/crimson accents only where iconic.
   - **Zero text, zero photorealism, zero heavy drop shadows.**
2. **Exterior Flood-Fill Alpha Knockout (Not Global White Removal!)**:
   - Generate on pure solid `#FFFFFF`.
   - Run an **exterior BFS/DFS flood-fill from the 4 corners** with a gentle color tolerance (e.g. RGB > 242) + 1px anti-aliased edge feathering so the background becomes `alpha = 0` while **interior white highlights** (robot eyes, glass reflections, moon craters) stay `100%` opaque!
   - Always verify each icon rendered over **both** `#FFFFFF` and pastel card fills (`#FFF7ED` peach, `#F0FDFA` light teal) at `28px` and `48px` badge sizes to confirm zero white halo fringe.
