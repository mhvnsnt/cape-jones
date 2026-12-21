# Clean-alpha FLA rebuild, all characters (owner Dec20 23:12 CST)
NOT APPROVED pending owner verdict.

Owner caught triangle-cut FLA pieces (bone-distance segmentation) on
Cape Jones/BROTHERMAN exploded sheets and banned shortcuts permanently
unless he says "shortcut" verbatim. Law: `docs/NO-SHORTCUTS-LAW.md`.
Gate: `tools/rig/clean_alpha_gate.py` (FAIL on old triangle builder and
old pieces, PASS on this rebuild) + `tools/rig/no_shortcuts_gate.py`.

## Method (industry Foster's/Gumball/Smiling Friends/Giga)
Whole-figure generated cell per spherical angle (8 yaw x 5 pitch = 40),
DWPose landmarks computed, measured anatomical socket cuts: limb capsule
at anatomical radius from torso length, boundary snapped onto ink,
morphological spike removal, largest component only (no foreign
fragments), rounded socket underlap hidden under neighbour by z-order
(arms-front law), head/torso/pelvis joint planes, Cape Jones cape split
as own piece (top layer back angles), Cape default all-white eyes
(pupils expression only, pupils version separate), padded border
alpha 0, permanent pivots/offsets/z in each fla-registry.json.
No Voronoi/triangle partition, no bands/band slices, no square crops,
no procedural/painted/pill art, no duplicate whole-figure layers.

## Counts
- brotherman 40/40 cells 600 pieces owed 0 coverage min 0.981 mean 0.991
- cape-jones 40/40 cells 625 pieces owed 15 coverage min 0.978 mean 0.988
- velvet 40/40 cells 593 pieces owed 7 coverage min 0.994 mean 0.996
- roxie 40/40 cells 599 pieces owed 1 coverage min 0.992 mean 0.995
- sable 40/40 cells 600 pieces owed 0 coverage min 0.984 mean 0.992
- afrobeatz 40/40 cells 600 pieces owed 0 coverage min 0.995 mean 0.999
- jerome 40/40 cells 600 pieces owed 0 coverage min 0.988 mean 0.998
- pantera-2d 40/40 cells 600 pieces owed 0 coverage min 0.954 mean 0.994

## Honest defects / owed
- Reference-grade socket cuts from whole-figure cells, not artist-cleaned
  exploded-sheet FLA caps; generated exploded sheet per cell is the
  next quality wave where a cell reads wrong.
- Source-cell defects ride through: BROTHERMAN bandana missing some
  level cells, Jerome grill visibility, dancers Chowder pattern baked
  in source cells (screen-space separation owed), Roxie/Sable default
  attire rebuild is a parallel lane; rerun extractor on its cells when
  landed. Pantera 3D remains show default, 2D fun swap.
- Coverage <100% is cape/hair/shoulder fringe outside anatomical
  capsules, named per cell in registries; gate floor 90%.

Supersedes spherical-fla-pieces-dec20 triangle pieces. Approved rigs
(BROTHERMAN v16 front, v8 side, dancers golden/outfit, AfroBeatz v7,
Cape measured pupils version) unchanged and remain defaults.
