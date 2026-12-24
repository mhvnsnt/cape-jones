# Drawn p+45 back-left2 in-betweens (Dec 23)

Pitch-interpolation row: y202.5 / y213.75 / y225 at p+45, generated
ONE AT A TIME serially (3 separate sequential generations, no overload,
no redraw), newly drawn, identity-locked to the SAME-YAW p+60 and p+30
neighbors passed each call, pitch halfway between them.
y225 neighbors are the spherical anchors
(assets/cells354-spherical/cells/cell-y225_0_p+60.png / _p+30.png);
y202.5/y213.75 neighbors are cells354-drawn p60-back-left / p30-back-left.
NO warp / composite / transform / clean sheet / git.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22
(cowl target (90,30,90)), no pupils (cheek sliver only).
Raw generations 1280x1920, resized once (LANCZOS, declared in gate
sidecars) to 800x1200 before key. Enclosed magenta pockets keyed
(y202.5: 383 px, y213.75: 315 px, y225: 434 px).

Scale-interp lock (alpha bbox h vs mean of same-yaw p+60/p+30):
y202.5 h1098 vs target 1098.5 (-0.0%), y213.75 h1100 vs 1101.5 (-0.1%),
y225 h1078 vs 1120 (-3.8%).

Strip viewed: y213.75 and y225 NEW read pitch-halfway between their
steep p+60 and slight p+30 neighbors (head size / top-of-cowl / leg and
foot foreshortening intermediate), yaw monotonic back -> back-left.
Honest flags: (1) y202.5 p+45 sits very close to its p+60 neighbor
(ahash16 distance 3) — pitch step down is small; (2) all three p+30
neighbors are MIRRORED vs p+60 (prominent arm/cape sides swapped), NEW
cells follow p+60 yaw orientation, so p+45 vs p+30 distances run large
(72/73/70); (3) p+45 yaw step y213.75->y225 is small (ahash 9).
Owner verdict.

- y202.5 p+45 — halfway back to back-left, tiny cheek sliver left,
  left arm prominent, cape to right, +45 high angle
- y213.75 p+45 — three-quarters toward back-left diagonal, small cheek
  sliver left, left arm/leg prominent, cape diagonal right, +45
- y225 p+45 — exact back-left diagonal 3/4 back, cheek/profile sliver
  left, left arm prominent, cape sweeping right, +45 high angle

Cells: assets/cells354-drawn/p45-back-left2/ (800x1200 RGBA)
Strip: proof/drawn-p45-back-left2/strip-p45-back-left2-pitch-neighbors.png
(per yaw: p+60 | p+45 NEW yellow | p+30)
Individual proofs: proof/drawn-p45-back-left2/proof-cell-y*_p+45.png
Audit: proof/drawn-p45-back-left2/audit-p45-back-left2.json
ahash16 pitch-neighbor distances (p+60 vs p+45 / p+45 vs p+30):
y202.5 3/72, y213.75 25/73, y225 28/70 — 0 identical.
p+45 yaw-neighbor distances: 42 / 9.
Palette: generated cowl modes (94,24,89)/(89,29,88)/(101,26,120),
measured correction to (90,30,90), after modes
(90,30,90)/(90,30,90)/(90,30,89), cowl-alpha-interior 0 semi-transparent px
(proof/drawn-p45-back-left2/process_p45_back_left2.py).
Mild unsharp finishing RGB-only percent 60 x3 documented, same as prior.
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0; cell sharpness lap 2225.7/1777.7/876.2, floor 400).

— Muse Cape
