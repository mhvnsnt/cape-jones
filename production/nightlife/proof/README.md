# Wave 4 — Chowder moving-texture proof (Dec 18, 2026)

User direction 21:31 CST: Chowder-style moving/screen-space texture — pattern
stays fixed to screen/world while the shape moves through it. Warmth/comfort,
especially sensual moments. Uses: 2D club hangout (original only), curtains
Jones walks through, dancer patterns, fancy suits, sparkly diamond jewelry/
watches. New character JEROME (Black, grill, watch, glasses, fancy clothes,
many moving textures). This is the small finished proof video; concept art +
rig at Brotherman level still owed as its own wave.

## Deliverable
- `proof/chowder-texture-proof.mp4` — 9.67s, 1280x720, 24fps, 232 frames, 2.92 MB
- `proof/frame1-curtains-jones.png`, `frame2-jerome.png`, `frame3-dancers.png`
- `source/build_chowder.py` — regenerates everything (frames/ deleted after
  encode, regenerable). No credits spent, no GitHub push (parent lands).

## How the screen-space texture works (the real technique, not faked)
Every pattern (damask, paisley, cape stars, diamond sparkle, gold grill,
cheetah/tiger/snow) is a full-frame 1280x720 image generated ONCE.
Each frame only the shape mask moves; pattern pixels are sampled in screen
coordinates through the mask (`fill_pattern` crops pattern and mask at the
same screen box). Twinkle stars have fixed screen positions, only alpha
breathes. Curtain fold shading is a translucent overlay that moves with the
cloth, over the fixed damask. Numeric check: curtain pixel (120,300) =
pattern pixel (122,18,74) at t=1.2, shading-dimmed (115,17,71) at t=2.6 —
same pattern underneath while the curtain shape moved.

## Beats
1. 0–3.2s "THE VELVET MOON" purple club: damask velvet curtains + bead
   strands part, caped Jones figure walks through toward camera; curtain
   damask and cape stars stay screen-fixed. Beads part around him.
2. 3.2–6.8s JEROME waist-up: plum paisley suit, gold grill in laughing
   mouth, diamond chain + pendant, oversized diamond watch on raised
   gesturing wrist, gold glasses with glint, diamond studs, pink tie.
   Head bobs/tilts, mouth laughs, hand waves — every pattern screen-fixed.
3. 6.8–9.7s Velvet/Roxie/Sable as animal-print silhouettes (existing
   wave3 `dancers.py` rig, silhouette mode + `dance_pose`, Velvet bang fix
   untouched) dancing through cheetah/tiger/snow prints fixed to screen.

## Percentages (proof scope)
- Screen-space technique: 100% (all 8 patterns, verified by construction + pixel check)
- Curtains/Jones beat: 85% · Jerome beat: 85% · Dancers beat: 90%
- Character finish vs Brotherman/concept level: 45% (proof figures, not rigs)

## Defects named (eye-checked all 3 frames + mid-motion frame)
- Jones is a simple proof figure: stiff straight arms, legs merge at neutral
  step phase, flat hair cap. Not the Cape rig.
- Jerome: flat-top hair polygon, pointed beard chin, mitten hands with short
  fingers, watch deliberately oversized. Needs concept art + cut rig wave.
- Dancers: print covers whole silhouette incl. hair/face (silhouette choice
  for this proof; suit-only print needs suit-mask split from the rig).
  Cheetah/snow rosettes read slightly spotty; Roxie hair merges into body.
- Edges are PIL-aliased (no supersampling); captions are proof labels.
- No audio.

## Next ranked
1. Jerome concept art (free route, locked reference) + cut-from-concept rig
   with screen-space pattern layers as rig materials.
2. Wire pattern-mask material into dancers.py suit layer only (skin/hair
   solid, suit print screen-fixed) for the sensual hangout scenes.
3. Club hangout scene proper: booths, bar, more patrons with patterned
   suits/dresses, Jones + Jerome + dancers in one shot.
