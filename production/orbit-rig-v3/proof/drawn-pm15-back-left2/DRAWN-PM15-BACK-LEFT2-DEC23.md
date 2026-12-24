# Drawn p-15 back-left2 y202.5 / y213.75 / y225 — complete 3/3 (Dec 23)

Generated ONE AT A TIME serially, newly drawn, identity-locked to
same-yaw p0/p-30 anchors passed each call. NO warp / composite /
transform. Magenta flood key, clean alpha, palette-locked
PALETTE-LOCK-DEC22, cowl target (90,30,90). Raw native 800x1200,
0 resamples. Enclosed magenta pockets keyed 68 / 0 / 7 px.

y225 retry Dec 23 alone (first attempt service-overloaded): anchors
spherical cell-y225_0_p+0 / cell-y225_0_p-30, p-30 passed first for
pitch, p0 orientation followed, kept first take 29cf9c9e. Lane now
3/3 cells.

Takes: y202.5 kept first take (bc8997c3). y213.75 first take
34b48c65 REJECTED p0-like pitch (raw/rejected/); redraw 48f2968e
(refs reversed, p-30 first) kept. y225 kept first take 29cf9c9e.

Scale-interp lock (alpha bbox h vs mean of same-yaw p0/p-30):
y202.5 h1107 vs 1105.5 (+0.1%, bbox 145,52–711,1159),
y213.75 h1110 vs 1107.5 (+0.2%, bbox 132,51–745,1161),
y225 h1120 vs 1119 (+0.1%, bbox 144,43–741,1163; spherical anchors
both h1119).

Strip viewed: NEW cells read slight-low-angle between eye-level p0
and steep p-30 (head smaller, cape hem higher revealing both lower
legs, boots larger), yaw monotonic back → back-left diagonal, cheek
sliver growing on the left cowl edge. Honest flag: all p-30
neighbors are MIRRORED vs p0 (prominent arm/cape/cheek sides
swapped); NEW cells follow p0 yaw orientation (near arm viewer-left,
cape viewer-right), so p-15-vs-p-30 ahash distances run large.
Owner verdict.

- y202.5 p-15 — halfway back to back-left, tiny cheek sliver left,
  left arm prominent, cape to right, -15 slight low angle
- y213.75 p-15 — three-quarters toward back-left diagonal, small
  cheek sliver left, left arm/leg prominent, cape diagonal right, -15
- y225 p-15 — back-left diagonal, small cheek sliver left, left
  arm/leg prominent, cape diagonal right, -15 slight low angle

Cells: assets/cells354-drawn/pm15-back-left2/ (800x1200 RGBA, 3 cells)
Strip: proof/drawn-pm15-back-left2/strip-pm15-back-left2-pitch-neighbors.png
(per yaw: p0 | p-15 NEW yellow | p-30; 9 panels)
Individual proofs: proof/drawn-pm15-back-left2/proof-cell-y*_p-15.png
Audit: proof/drawn-pm15-back-left2/audit-pm15-back-left2.json
Palette: before modes (90,27,92)/(89,29,88)/(103,32,119), after
(90,30,90) all three, semi-transparent purple 0 px
(proof/drawn-pm15-back-left2/process_pm15_back_left2.py,
palette-correction.json). Mild unsharp RGB-only percent 60 x3.
ahash16 pitch-neighbor distances (p0 vs p-15 / p-15 vs p-30):
y202.5 36/35, y213.75 24/56, y225 27/70 — 0 identical.
p-15 yaw-neighbor distances: 33, 20.
GATE PASS all 3 cells + strip + 3 proofs (gate.py exit 0;
cell sharpness lap 1968.0/2849.5/2213.7, floor 400;
cowl delta [0,0,0] all).
NO clean sheet/manifest, NO git (parent integrates).

— Muse Cape
