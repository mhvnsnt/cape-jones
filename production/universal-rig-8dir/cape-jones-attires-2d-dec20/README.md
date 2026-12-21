# Cape Jones 3D attires made 2D — FLA 40 cells per attire (owner Dec 20 2026)
NOT APPROVED pending owner verdict.

## Attire inventory, exact from files (no invented names)
Searched workspace cape-* lanes + mhvnsnt/cape-jones tree (53,725 paths) +
mhvnsnt/western-heart tree (64,703 paths) + roster-attires.json.
Cape Jones = Cyborg X in Western Heart (display_name CAPE JONES).
Held Cape 3D attires:
1. **Attire 1 — Cape Jones (Tripo)** BUILT, DEFAULT.
   Source: western-heart `roster/cyborg-x/ATTIRE-SLOTS.md` slot 1,
   `game/assets/models/cape-jones.glb`, staged
   `roster/cyborg-x/attires/attire1/model-rigged.glb`; cape-jones
   `3d-assets/cape-jones-tripo/` round 8. Design: purple cowl, white suit,
   black V collar, purple chest diamond, white belt rect buckle, round
   elbow/knee pads, white forearm guards/fists, BLACK cape.
2. **Attire 2 — female-universe reskin** STAGED PIECES ONLY, NOT BUILT.
   Source: cape-jones `3d-assets/attire2-pieces/README.md` verbatim
   "STAGED — not built into an attire", 15 unfitted blank pieces,
   placeholder colors, fit onto Alisa's model owed. Eye-checked proof:
   grey/black placeholder blanks. There is no built 3D attire to convert,
   so 2D cells are honestly 0/40 missing, never faked from blanks.
No other Cape Jones 3D attire exists in either repo tree or workspace.

## Built
- Attire 1: **40/40 cells** labeled layman names (spherical-40-labels
  standard: 5 pitch rows top-down/high/level/low/bottom-up x 8 yaw),
  clean alpha border 0, no square crop/window, similarity normalization
  height 1400 / baseline 1460 / canvas 1100x1520 same pivot+scale,
  FLA band pieces per cell (head/torso/pelvis/legs, offsets in manifest),
  GP color overlay per cell (ink red, shadow blue, silhouette green),
  attire-swap-manifest.json, proof 40-cell sheet + GP sheet + turntable.
  Level row = measured no-pupils 8-dir; white eyes 90% default, pupils
  expression swap only. Back/3Q-back cape TOP layer covering back;
  front arms on top layer.
  Sources per cell in manifest: level measured; high/low/bottom-up
  generated identity-locked sheets Dec 20 eye-checked standalone;
  top-down held spherical pitch sheet row 1 + baked flips for left yaws.
- Attire 2: **0/40**, manifest with all 40 cells labeled missing + staged
  proof image. Next: fit/paint pieces onto Alisa model in 3D first,
  then this same 40-cell conversion.

## Honest defects
Pitch strength varies: high/low rows read mild pitch (generation
under-pitched; one high sheet generation was overloaded/failed, sheet A
prompted top-down came out high and was assigned to high row, top-down
filled from held pitch sheet). Bottom-up boots oversized by
foreshortening. FLA pieces are overlapping band slices, not authored
joint caps. Generated cells are reference-grade, not hand-cleaned FLA
line art. NOT APPROVED until owner verdict.

Reproduce: cape-measure venv python build.py (cv2 flood alpha).
Eye-check Dec 20: 40-cell sheet clean, cape top layer on back rows,
white eyes; tiny stray neighbour marks at feet in cells 3/7/11/34-38
named, cleanup owed. Gate 40/40 border alpha 0 height 1400.
