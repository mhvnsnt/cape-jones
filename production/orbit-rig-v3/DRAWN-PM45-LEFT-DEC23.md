# Drawn p-45 left in-betweens (Dec 23)

Pitch-interpolation row: y236.25 / y247.5 / y258.75 at p-45, generated
ONE AT A TIME serially (3 calls, no redraws), newly drawn, identity-locked
to the SAME-YAW p-60 and p-30 neighbors passed each call, pitch halfway
between them. NO warp / composite / transform / clean sheet / git.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22
(cowl target (90,30,90)), all-white eye, no pupils.
Raw generations 1280x1920, resized once (LANCZOS, declared in gate
sidecars) to 800x1200 before key. Enclosed magenta pockets keyed
(y236.25: 96 px, y247.5: 183 px, y258.75: 47 px).

Strip viewed: each NEW cell reads pitch-halfway between its steep p-60
and slight p-30 neighbors (head size / boot-sole size / foreshortening
intermediate), yaw monotonic back-left -> left profile. Honest note:
y247.5 sole is large and its ahash sits closer to p-60 than p-30, but
sole and head are visibly intermediate in the strip. Owner verdict.

Scale-interp lock (alpha bbox h vs mean of same-yaw p-60/p-30):
y236.25 h1128 vs target 1111 (+1.5%), y247.5 h1113 vs 1112 (+0.1%),
y258.75 h1091 vs 1110 (-1.7%).

- y236.25 p-45 — back-left turning to profile, narrow tan cheek sliver,
  no eye, cape covering back, boot soles mid-size, -45 low angle
- y247.5 p-45 — halfway back-left to profile, tan cheek/jaw band,
  cape narrower, boot sole large, -45 low angle
- y258.75 p-45 — near left profile, clear all-white eye no pupil,
  emblem sliver starting, narrow cape behind, -45 low angle

Cells: assets/cells354-drawn/pm45-left/ (800x1200 RGBA)
Strip: proof/drawn-pm45-left/strip-pm45-left-pitch-neighbors.png
(per yaw: p-60 | p-45 NEW yellow | p-30)
Individual proofs: proof/drawn-pm45-left/proof-cell-y*_p-45.png
Audit: proof/drawn-pm45-left/audit-pm45-left.json
ahash16 pitch-neighbor distances (p-60 vs p-45 / p-45 vs p-30):
y236.25 20/42, y247.5 17/55, y258.75 52/45 — 0 identical.
p-45 yaw-neighbor distances: 56 / 60.
Palette: generated cowl modes (88,24,86)/(93,28,91)/(89,29,88),
measured correction to (90,30,90), after modes (90,30,90) all three,
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-pm45-left/process_pm45_left.py).
Mild unsharp finishing RGB-only percent 60 x3 documented, same as prior.
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0; cell sharpness lap 2853.4/4153.1/3428.8, floor 400).

— Muse Cape
