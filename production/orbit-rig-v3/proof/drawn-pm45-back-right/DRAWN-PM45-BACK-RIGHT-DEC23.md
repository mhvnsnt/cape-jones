# Drawn p-45 back-right in-betweens (Dec 23)

Pitch-interpolation row: y101.25 / y112.5 / y123.75 at p-45, generated
ONE AT A TIME serially, newly drawn, identity-locked to the SAME-YAW
p-30 and p-60 neighbors passed each call, pitch halfway between them.
NO warp / composite / transform / clean sheet / git.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22
(cowl target (90,30,90)), all-white eye, no pupils.
Raw generations 1280x1920, resized once (LANCZOS, declared in gate
sidecars) to 800x1200 before key. Enclosed magenta pockets keyed
(y101.25: 5 px, y112.5: 27 px, y123.75: 1487 px).

Scale-interp lock (alpha bbox h vs mean of same-yaw p-30/p-60):
y101.25 h1114 vs target 1112 (+0.2%), y112.5 h1097 vs 1124 (-2.4%),
y123.75 h1055 vs 1118 (-5.6%, FLAGGED, see below).

Generation honesty: 4 serial calls. y101.25 (c8f5ee80) and y112.5
(179e0349) kept first draws. y123.75 first raw (4e636605) read correct
-45 pitch but small in frame (h964, -13.8%); redraw (6ef63c8c) met
scale (h1129) but ahash16 vs same-yaw p-60 = 1, a near-duplicate /
angle-quantization repeat, REJECTED and not shipped. First raw used
instead with uniform registration, single resample from raw (scale
0.684, bbox centered, h1055, width 781): full registration to h1118
would make cape width 828 > 800 and crop the cape tips, so -5.6%
scale deviation is flagged for owner verdict rather than shipping a
p-60 repeat as p-45.

Strip viewed: each NEW cell reads pitch-halfway between its p-60 and
p-30 neighbors (sole size / head size / foreshortening intermediate),
yaw monotonic profile -> back-right, no identity/palette drift.

- y101.25 p-45 — just past right profile toward back-right, profile
  eye/jaw sliver, cape widening, sole intermediate, -45 low angle
- y112.5 p-45 — halfway profile-to-back-right, tiny cheek sliver,
  cape covering about half of back, both soles, -45 low angle
- y123.75 p-45 — nearly back-right 3/4, tiny cheek sliver, wide cape
  covering most of back, both soles intermediate, -45 low angle
  (registered, scale -5.6% flagged)

Cells: assets/cells354-drawn/pm45-back-right/ (800x1200 RGBA)
Strip: proof/drawn-pm45-back-right/strip-pm45-back-right-pitch-neighbors.png
(per yaw: p-60 | p-45 NEW yellow | p-30)
Individual proofs: proof/drawn-pm45-back-right/proof-cell-y*_p-45.png
Audit: proof/drawn-pm45-back-right/audit-pm45-back-right.json
ahash16 pitch-neighbor distances (p-60 vs p-45 / p-45 vs p-30):
y101.25 21/23, y112.5 31/37, y123.75 45/62 — 0 identical.
p-45 yaw-neighbor distances: 43 / 51.
Palette: generated cowl modes (93,34,90)/(92,27,88)/(89,30,84),
measured correction to (90,30,90), after modes (90,30,90) all three,
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-pm45-back-right/process_pm45_back_right.py).
Mild unsharp finishing RGB-only percent 60 x3 documented, same as prior.
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0; cell sharpness lap 3393.6/2851.1/2711.5, floor 400;
halo 0).

— Muse Cape
