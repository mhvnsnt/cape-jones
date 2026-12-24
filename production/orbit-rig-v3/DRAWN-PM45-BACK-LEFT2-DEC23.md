# Drawn p-45 back-left2 in-betweens (Dec 23)

Pitch-interpolation row: y202.5 / y213.75 / y225 at p-45, generated
ONE AT A TIME serially (3 separate sequential generations, viewed after
each, no redraw), newly drawn, identity-locked to the SAME-YAW p-30 and
p-60 neighbors passed each call, pitch halfway between them.
y225 neighbors are the spherical anchors
(assets/cells354-spherical/cells/cell-y225_0_p-30.png / _p-60.png);
y202.5/y213.75 neighbors are cells354-drawn pm30-back-left / pm60-back-left.
NO warp / composite / transform / clean sheet / git.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22
(cowl target (90,30,90)), no face/pupils (back view).
Raw generations 1280x1920, resized once (LANCZOS, declared in gate
sidecars) to 800x1200 before key. Enclosed magenta pockets keyed
(y202.5: 548 px, y213.75: 253 px, y225: 215 px).

Scale-interp lock (alpha bbox h vs mean of same-yaw p-30/p-60):
y202.5 h1104 vs target 1109 (-0.5%), y213.75 h1095 vs 1102 (-0.6%),
y225 h1100 vs 1119 (-1.7%). No registration needed.

Strip viewed: yaw monotonic back -> back-left diagonal (right arm
increasingly prominent, cape point sweeping further down-left);
y225 NEW reads pitch-halfway (medium soles, medium cowl).
Honest flags: (1) y202.5 and y213.75 NEW read toward the steep p-60
neighbor (large soles, small cowl top) — ahash16 vs p-60 only 2 / 6,
vs p-30 56 / 39; pitch step from p-60 is small, owner may reject/redraw;
(2) y225 cape right-edge lining was purple-ish in raw (mode (46,35,48),
6118 px), measured-corrected to cape black (20,18,22) in process script
(cowl-only component selection; dark speckled lining texture remains).
Owner verdict.

- y202.5 p-45 — halfway back to back-left, right arm prominent,
  cape diagonal down-left, large soles, -45 low angle (steep-leaning)
- y213.75 p-45 — three-quarters toward back-left diagonal, right arm
  prominent, cape long point down-left, -45 (steep-leaning)
- y225 p-45 — exact back-left diagonal 3/4 back, right arm/hand
  prominent, cape sweeping down-left, medium soles, -45 low angle

Cells: assets/cells354-drawn/pm45-back-left2/ (800x1200 RGBA)
Strip: proof/drawn-pm45-back-left2/strip-pm45-back-left2-pitch-neighbors.png
(per yaw: p-30 | p-45 NEW yellow | p-60)
Individual proofs: proof/drawn-pm45-back-left2/proof-cell-y*_p-45.png
Audit: proof/drawn-pm45-back-left2/audit-pm45-back-left2.json
ahash16 pitch-neighbor distances (p-30 vs p-45 / p-45 vs p-60):
y202.5 56/2, y213.75 39/6, y225 24/47 — 0 identical.
p-45 yaw-neighbor distances: 37 / 37.
Palette: generated cowl modes (83,28,88)/(91,25,91)/(100,30,126),
measured correction to (90,30,90), after modes
(90,30,90)/(89,31,89)/(90,30,90), cowl-alpha-interior 0 semi-transparent px
(proof/drawn-pm45-back-left2/process_pm45_back_left2.py).
Mild unsharp finishing RGB-only percent 60 x3 documented, same as prior.
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0, --lane drawn-pm45-back-left2;
cell sharpness lap 2972.0/2838.2/2124.4, floor 400).

— Muse Cape
