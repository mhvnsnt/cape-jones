# Drawn p+45 back-right in-betweens (Dec 23)

Pitch-interpolation row: y101.25 / y112.5 / y123.75 at p+45, generated
ONE AT A TIME serially (3 separate sequential generations, no overload,
no redraw), newly drawn, identity-locked to the SAME-YAW p+60 and p+30
neighbors passed each call, pitch halfway between them.
NO warp / composite / transform / clean sheet / git.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22
(cowl target (90,30,90)), all-white eye, no pupils.
Raw generations 1280x1920, resized once (LANCZOS, declared in gate
sidecars) to 800x1200 before key. Enclosed magenta pockets keyed
(y101.25: 2244 px, y112.5: 48 px, y123.75: 7 px).

Scale-interp lock (alpha bbox h vs mean of same-yaw p+60/p+30):
y101.25 h1095 vs target 1109 (-1.3%), y112.5 h1046 vs 1029 (+1.7%),
y123.75 h1074 vs 1074 (0.0%).

Strip viewed: each NEW cell reads pitch-halfway between its steep p+60
and slight p+30 neighbors (head size / top-of-cowl / foot foreshortening
intermediate), yaw monotonic profile -> back-right. Honest flag:
y123.75 p+45 vs p+30 ahash distance is large (62) because the p+30
neighbor shows the arm on the left/cape right while p+60 and the new
p+45 show arm right/cape left; owner verdict.

- y101.25 p+45 — just past right profile toward back-right, profile
  eye/jaw sliver, cape widening left, +45 high angle
- y112.5 p+45 — halfway profile-to-back-right, tiny cheek/eye sliver,
  cape covering much of back, +45 high angle
- y123.75 p+45 — nearly back-right 3/4, face almost gone, wide cape
  covering back, near arm prominent, +45 high angle

Cells: assets/cells354-drawn/p45-back-right/ (800x1200 RGBA)
Strip: proof/drawn-p45-back-right/strip-p45-back-right-pitch-neighbors.png
(per yaw: p+60 | p+45 NEW yellow | p+30)
Individual proofs: proof/drawn-p45-back-right/proof-cell-y*_p+45.png
Audit: proof/drawn-p45-back-right/audit-p45-back-right.json
ahash16 pitch-neighbor distances (p+60 vs p+45 / p+45 vs p+30):
y101.25 24/17, y112.5 21/22, y123.75 28/62 — 0 identical.
p+45 yaw-neighbor distances: 16 / 32.
Palette: generated cowl modes (92,25,89)/(91,29,89)/(89,27,89),
measured correction to (90,30,90), after modes (90,30,90) all three,
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-p45-back-right/process_p45_back_right.py).
Mild unsharp finishing RGB-only percent 60 x3 documented, same as prior.
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0; cell sharpness lap 2684.6/2105.8/1425.7, floor 400).

— Muse Cape
