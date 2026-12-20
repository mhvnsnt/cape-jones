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
