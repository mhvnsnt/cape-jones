# Drawn p+45 front-left in-betweens (Dec 23)

Pitch-interpolation row: y270 / y281.25 / y292.5 at p+45, generated
ONE AT A TIME serially (3 separate sequential generations, no overload,
no redraw), newly drawn, identity-locked to the SAME-YAW p+60 and p+30
neighbors passed each call, pitch halfway between them.
y270 neighbors are spherical base keys
(assets/cells354-spherical/cells/cell-y270_0_p+60|p+30; no drawn
p+60/p+30 exists at y270, p45-front y0 precedent); y281.25/y292.5
neighbors are drawn p60-front-left / p30-front-left cells.
NO warp / composite / transform / clean sheet / git.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22
(cowl target (90,30,90)), all-white eye, no pupils.
Raw generations 1280x1920, resized once (LANCZOS, declared in gate
sidecars) to 800x1200 before key. Enclosed magenta pockets keyed
(y270: 528 px, y281.25: 70 px, y292.5: 177 px).

Scale-interp lock (alpha bbox h vs mean of same-yaw p+60/p+30):
y270 h1109 vs target 1120 (-1.0%), y281.25 h1105 vs 1113 (-0.7%),
y292.5 h1093 vs 1105 (-1.1%).

Strip viewed: yaw monotonic left profile -> front-left; each NEW cell's
cowl dome/head size sits between its steep p+60 and slight p+30
neighbors. Honest flag: y270 and y281.25 read nearer the p+30 neighbor
in leg length (ahash below), dome intermediate; y292.5 reads balanced
halfway. Owner verdict.

- y270 p+45 — exact left profile facing left, one all-white eye,
  cape behind right, +45 high angle
- y281.25 p+45 — just past left profile toward front-left, slight
  turn to viewer, emblem sliver, +45 high angle
- y292.5 p+45 — halfway profile to front-left 3/4, chest/emblem
  widening, far hand shows, +45 high angle

Cells: assets/cells354-drawn/p45-front-left/ (800x1200 RGBA)
Strip: proof/drawn-p45-front-left/strip-p45-front-left-pitch-neighbors.png
(per yaw: p+60 | p+45 NEW yellow | p+30)
Individual proofs: proof/drawn-p45-front-left/proof-cell-y*_p+45.png
Audit: proof/drawn-p45-front-left/audit-p45-front-left.json
ahash16 pitch-neighbor distances (p+60 vs p+45 / p+45 vs p+30):
y270 30/12, y281.25 23/12, y292.5 17/19 — 0 identical.
p+45 yaw-neighbor distances: 10 / 21.
Palette: generated cowl modes (114,27,125)/(88,31,87)/(90,28,88),
measured correction to (90,30,90), after modes (90,30,90) all three,
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-p45-front-left/process_p45_front_left.py).
Mild unsharp finishing RGB-only percent 60 x3 documented, same as prior.
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0; cell sharpness lap 1066.5/3377.9/4286.8, floor 400).

— Muse Cape
