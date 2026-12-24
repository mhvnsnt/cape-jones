# Drawn p+15 back-left2 y202.5 / y213.75 / y225 (Dec 23)

Generated ONE AT A TIME serially (3 separate sequential generations,
no redraw), newly drawn, identity-locked to same-yaw p+30/p0 anchors
passed each call (y202.5/y213.75: drawn p30-back-left/p0-back-left
cells; y225: spherical anchors). NO warp / composite / transform.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22,
cowl target (90,30,90). Raw native 800x1200, 0 resamples.
Enclosed magenta pockets keyed 464 / 2832 / 218 px.

Scale-interp lock (alpha bbox h vs mean of same-yaw p+30/p0):
y202.5 h1089 vs 1098.5 (-0.9%), y213.75 h1096 vs 1109.5 (-1.2%),
y225 h1112 vs 1120 (-0.7%).

Strip viewed: NEW cells read slight-high-angle between steep p+30
and eye-level p0, yaw monotonic back -> back-left diagonal, cheek
sliver growing on the left cowl edge. Honest flags: (1) all three
p+30 neighbors are MIRRORED vs p0 (prominent arm/cape/cheek sides
swapped, same as flagged in p+45 back-left2); NEW cells follow p0
yaw orientation, so p+30-vs-p+15 ahash distances run large
(48/70/79) while p+15-vs-p0 are 19/17/27; (2) y202.5 cape sweeps
wider/further right than its p0 neighbor. Owner verdict.

- y202.5 p+15 — halfway back to back-left, tiny cheek sliver left,
  left arm prominent, cape to right, +15 slight high angle
- y213.75 p+15 — three-quarters toward back-left diagonal, small
  cheek sliver left, left arm/leg prominent, cape diagonal right, +15
- y225 p+15 — exact back-left diagonal 3/4 back, cheek/profile
  sliver left, left arm prominent, cape sweeping right, +15

Cells: assets/cells354-drawn/p15-back-left2/ (800x1200 RGBA)
Strip: proof/drawn-p15-back-left2/strip-p15-back-left2-pitch-neighbors.png
(per yaw: p+30 | p+15 NEW yellow | p0)
Individual proofs: proof/drawn-p15-back-left2/proof-cell-y*_p+15.png
Audit: proof/drawn-p15-back-left2/audit-p15-back-left2.json
Palette: before modes (91,26,87)/(90,28,88)/(102,30,118),
after (90,30,90) all three, semi-transparent purple 0 px
(proof/drawn-p15-back-left2/process_p15_back_left2.py,
palette-correction.json). Mild unsharp RGB-only percent 60 x3.
ahash16 pitch-neighbor distances (p+30 vs p+15 / p+15 vs p0):
y202.5 48/19, y213.75 70/17, y225 79/27 — 0 identical.
p+15 yaw-neighbor distances: 31 / 15.
GATE PASS all 3 cells + strip + 3 proofs (gate.py exit 0;
cell sharpness lap 2215.2/3008.8/1624.3, floor 400).
NO clean sheet/manifest, NO git (parent integrates).

— Muse Cape
