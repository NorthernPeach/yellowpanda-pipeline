# YellowPanda — Character & Video-Gen Prompts

## Character lock: "Panda Laoshi" (host mascot)

A flat 2D cartoon panda, designed for consistency across many videos — simple
enough to redraw identically every time, distinctive enough to brand.

**Locked design spec:**
- **Species/base:** Round-bodied giant panda, standing upright on two legs (anthropomorphic, Duolingo-owl-style proportions — big head, small body, stubby limbs)
- **Palette:** Black-and-white panda markings, but with a signature **mustard-yellow** accessory (scarf OR round glasses frame OR backpack — pick one as the single branded color hit, tying to "YellowPanda")
- **Face:** Large round black eye-patches, simple dot-or-oval eyes, small friendly rounded mouth — neutral-to-warm default expression, capable of a short list of swappable expressions (happy, surprised, thinking, winking)
- **Accessory:** Round yellow glasses (recommended — reads as "teacher," distinctive silhouette, easy to animate blinking/adjusting)
- **Pose default:** Standing, slightly forward-leaning "explaining" posture, one paw gesturing
- **Line style:** Clean flat vector illustration, bold outlines, minimal shading/gradient (matches the reference channel's flat-animation style)
- **No background texture on the character itself** — character is always a clean cutout so it composites over any scene

This spec should be pasted into every character-sheet and scene-plate prompt so the
model regenerates the same panda every time.

---

## PROMPT 1 — Character turnaround sheet (lock the design once)

Use this once, in a flat-illustration/vector image generator, to produce a reference
sheet you can point back to for every future video.

```
Flat 2D vector illustration character sheet, single frame, 3x2 grid, thin white
gutters between panels. A friendly anthropomorphic giant panda standing upright,
round big head, small round body, stubby arms and legs, classic black-and-white
panda fur markings, wearing round mustard-yellow glasses as its single signature
color accent. Simple dot-oval eyes, small rounded friendly mouth, warm approachable
expression. Clean bold black outlines, minimal flat shading, no gradients, no
textures, flat solid color fills only, children's-educational-animation style,
similar in simplicity to a flash-animation explainer video character.

Panel 1 (top-left): front-facing neutral standing pose, one paw raised mid-gesture
as if explaining something.
Panel 2 (top-center): 3/4 turn, walking pose.
Panel 3 (top-right): back view, showing the glasses strap and rear silhouette.
Panel 4 (bottom-left): close-up of face only, neutral expression.
Panel 5 (bottom-center): close-up of face, surprised/excited expression, eyes wide,
mouth open in a small "oh!" shape.
Panel 6 (bottom-right): close-up of face, thinking expression, one paw on chin,
eyes looking upward.

Plain white background in every panel. Consistent character proportions, consistent
yellow glasses, consistent fur pattern across all six panels. Flat vector
illustration style throughout, no photorealism, no 3D rendering.
```

---

## PROMPT 2 — Scene plate template (reusable per-video)

Fill in the bracketed parts per script. This keeps every video's background in the
same flat-illustration world as the character.

```
Flat 2D vector illustration scene, [SETTING, e.g. "a cozy study room with a
wooden desk, a cup of tea, and a window showing a soft sunset"], clean simple
shapes, limited flat color palette, bold outlines, minimal gradients, matching a
children's-educational-animation / flash-explainer-video style.

In the scene: the signature panda character — round big head, small round body,
black-and-white panda markings, round mustard-yellow glasses as its one color
accent, [POSE/ACTION, e.g. "standing center-frame gesturing toward a floating
speech bubble"].

[OPTIONAL ON-SCREEN TEXT ELEMENT, e.g. "A large floating text bubble beside the
panda showing the Chinese characters '很' in bold, with small pinyin text
'hěn' underneath, in a clean sans-serif font, warm highlight-yellow color
matching the panda's glasses"].

Flat vector illustration style throughout, consistent with the character
reference sheet, no photorealism, no 3D rendering, clean and simple composition
suitable for mobile vertical video.
```

---

## PROMPT 3 — Example filled-in (Script 2, grammar video, line 6 "stiff" beat)

```
Flat 2D vector illustration scene, a minimal beige room with a single window
and a small potted plant, clean simple shapes, limited flat color palette, bold
outlines, minimal gradients, matching a children's-educational-animation /
flash-explainer-video style.

In the scene: the signature panda character — round big head, small round
body, black-and-white panda markings, round mustard-yellow glasses as its one
color accent, standing stiffly center-frame with arms locked straight at its
sides, body rigid, a small sweat-drop icon beside its head, exaggerated
"awkward robot" posture.

A large floating text bubble above the panda showing the Chinese characters
'我好' in bold black, with a red X icon overlapping it, in a clean sans-serif
font.

Flat vector illustration style throughout, consistent with the character
reference sheet, no photorealism, no 3D rendering, clean and simple composition
suitable for mobile vertical video.
```

---

## Notes on generating motion (not just stills)

Since the final output is video, not a still image, you have two paths:

1. **Image-to-video**: generate the still scene plates above, then animate them
   (simple parallax / character micro-motion / mouth-flap) with a tool like
   Kling, Runway, or Higgsfield's video pipeline.
2. **Direct text-to-video** with a flat-animation style prompt (Seedance or
   similar) — I can convert any of the scene prompts above into a seedance-style
   motion prompt (camera move, character action, timing) if you want to generate
   motion directly instead of stills. Say the word and I'll run it through the
   seedance-director skill.

Recommendation: start with stills + simple pipeline-side animation (cheaper,
more consistent, easier to batch) — see the automation pipeline next.
