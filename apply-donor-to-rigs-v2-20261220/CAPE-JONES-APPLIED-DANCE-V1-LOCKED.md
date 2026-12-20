# Cape Jones Applied Dance v1 — LOCKED (2026-12-20)

Mars: "save and name that dancing movement, he likes that dance, it's cool"
and "very good rig, almost perfect except mouth black outline oval."

- Movement: `pose()` in build_applied_clip.py / build_v2_v3.py — UNCHANGED
  in v2/v3. 24-frame beat, sway twist, held accent last 2 of 12 frames,
  bob, mouth swap every 12 frames. Timing description from Gumball
  Sc057/Sc059 audit, Cape Jones pieces only.
- Timing preset: timing-preset-gumball-description-20261220.json
- Peg order: peg-hierarchy-template-20261220.json
  (cape_back < legs/shins < upper arms < pelvis/collar/torso/belt
  < lower arms in snap slot < neck < head < mouth)
- Builders: build_applied_clip.py (v1), build_v2_v3.py (clean mouth)
- Reuse exactly: import pose() — do not re-time or re-pose without
  Mars saying so. New versions get new dated filenames.

## Mouth rule (standing, Mars 2026-12-20)
NEVER put a black outline, crop box, or oval around a swapped mouth.
Mouth piece = clean cutout, transparent background, only the mouth art
itself. No extra line, no extra shape on him. Sliced mouth pieces are
skin oval patches with a black ring — extract inner mouth only
(clean_mouths.py -> mouths-clean/*_Clean.png). Cover the baked mouth
line with feathered face-skin tone, no outline.

## Versions
- v1 cape-jones-applied-donor-systems-test-20261220.mp4 — black oval bug, kept
- v2 cape-jones-applied-dance-v1-clean-mouth-v2-20261220.mp4 — same dance, clean mouth
- v3 cape-jones-applied-dance-v1-clean-mouth-v3-20261220.mp4 — v2 + eye
  substitution/blink + cape noodle stretch (SpongeBob structure)
Approval 0/1. Originals untouched. No donor art.

## Name (Mars, 2026-12-20)
This dance is called **"Motorcycle Version 1"**. That is the locked preset
name. Old name/filename "Cape Jones Applied Dance v1" /
CAPE-JONES-APPLIED-DANCE-V1-LOCKED.md kept as alias, not deleted.

## Eye/blink gate (Mars, 2026-12-20, v3 REJECTED)
v3 rejected: extra Eye_White pieces pasted at guessed offsets gave four
eyes. GATE: substitution pieces REPLACE, never add extra features. No
guessed placement — use existing approved placement systems only.
Blink/eyes use the approved Robin-eyes refit placement (approved perfect
2026-10-31): exact eye interiors from Head_Front (119x172) left 108px
bbox x25-45 y72-80, right 105px bbox x73-92 y72-80, clip to mask, zero
overflow. Blink modifies only inside those interiors (half = top half
cowl purple, closed = whole interior cowl purple, outline untouched).
Two eyes in every frame. Donor systems add timing/structure only, with
our working placement systems — never guessed offsets.
- v3 cape-jones-applied-dance-v1-clean-mouth-v3-20261220.mp4 — REJECTED
  by Mars (four eyes), kept, do not use.
- v4 motorcycle-version-1-clean-mouth-blink-v4-20261220.mp4 — same dance/
  mouth/cape as v2 perfect, blink inside exact eye interiors only.
  Eye-zoom verified f20 open / f21 half / f22 closed / f23 half / f24
  open; white eye components 2/2/0/2/2. Approval 0/1.
