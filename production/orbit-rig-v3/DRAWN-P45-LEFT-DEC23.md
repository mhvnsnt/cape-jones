# Drawn p+45 left in-betweens (Dec 23)

Pitch-interpolation row: y236.25 / y247.5 / y258.75 at p+45, generated
ONE AT A TIME serially, newly drawn, identity-locked to the SAME-YAW
p+60 and p+30 neighbors passed each call, pitch halfway between them.
NO warp / composite / transform / clean sheet / git.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22
(cowl target (90,30,90)), all-white eye, no pupils.
Raw generations 1280x1920, resized once (LANCZOS, declared in gate
sidecars) to 800x1200 before key. Enclosed magenta pockets keyed
(y236.25: 21 px, y247.5: 67 px, y258.75: 190 px).

Honest generation note: first y258.75 read too close to its p+30
neighbor (ahash16 dist 3, tall upright proportions) and was REJECTED,
retained in proof/drawn-p45-left/raw/ (a51fa4f9); redrawn once with
stronger top-down cues (64f3ff99), redraw used. Strip viewed: each NEW
cell reads pitch-halfway between its steep p+60 and slight p+30
neighbors (head size / top-of-cowl / foreshortening intermediate),
yaw monotonic back-left -> left profile. Owner verdict.

Scale-interp lock (alpha bbox h vs mean of same-yaw p+60/p+30):
y236.25 h1072 vs target 1103 (-2.8%), y247.5 h1066 vs 1096 (-2.7%),
y258.75 h1066 vs 1103 (-3.4%).

- y236.25 p+45 — back-left turning to profile, narrow tan cheek sliver,
  no eye, cape covering back on frame-right, +45 high angle
- y247.5 p+45 — halfway back-left to profile, tan cheek/jaw band,
  tiny all-white eye sliver no pupil, cape narrower, +45 high angle
- y258.75 p+45 — near left profile, clear all-white eye no pupil,
  emblem sliver starting, narrow cape behind, +45 high angle

Cells: assets/cells354-drawn/p45-left/ (800x1200 RGBA)
Strip: proof/drawn-p45-left/strip-p45-left-pitch-neighbors.png
(per yaw: p+60 | p+45 NEW yellow | p+30)
Individual proofs: proof/drawn-p45-left/proof-cell-y*_p+45.png
Audit: proof/drawn-p45-left/audit-p45-left.json
ahash16 pitch-neighbor distances (p+60 vs p+45 / p+45 vs p+30):
y236.25 29/24, y247.5 27/29, y258.75 22/24 — 0 identical.
p+45 yaw-neighbor distances: 26 / 31.
Palette: generated cowl modes (90,31,87)/(88,28,87)/(92,28,86),
measured correction to (90,30,90), after modes (90,30,90) all three,
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-p45-left/process_p45_left.py).
Mild unsharp finishing RGB-only percent 60 x3 documented, same as prior.
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0; cell sharpness lap 1883.1/2596.8/2709.2, floor 400).

— Muse Cape
