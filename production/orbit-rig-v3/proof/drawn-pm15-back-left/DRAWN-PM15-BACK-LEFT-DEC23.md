# Drawn p-15 back-left y168.75 / y180 / y191.25 (Dec 23)

Generated ONE AT A TIME serially (3 separate sequential generations,
viewed after each, no rejects), newly drawn, identity-locked to
same-yaw p0/p-30 anchors passed each call (y168.75: p0-back/pm30-back;
y180: cells354 base p+0/p-30, no drawn y180 anchors — same as p+15
back-left lane; y191.25: p0-back-left/pm30-back-left).
NO warp / composite / transform. Magenta flood key, clean alpha,
palette-locked PALETTE-LOCK-DEC22, cowl target (90,30,90).
Raw native 800x1200, 0 resamples. Enclosed magenta pockets keyed
0 / 17 / 28 px.

Scale lock (alpha bbox h vs mean of same-yaw p0/p-30):
y168.75 h1088 vs 1110 (-1.98%), y180 h1118 vs 1120 (-0.18%),
y191.25 h1112 vs 1110 (+0.18%) — all within 3%, no registration.

Strip viewed: NEW cells read slight-low-angle between eye-level p0
and steep p-30 (head foreshortening, cape flare/hem, leg size all
intermediate), yaw monotonic nearly-back -> exact back -> past back.
Honest flag: cape flare on y168.75/y191.25 reads closer to p-30 than
to p0 (bbox widths 664/603 vs p0 414/446, p-30 730/603); head, arms
and legs are intermediate. Owner verdict.

- y168.75 p-15 — nearly straight back, tiny tan cheek sliver at
  right cowl edge, no eye, cape moderately flared, arms partly
  visible, medium legs, slight low angle
- y180 p-15 — exact straight back, symmetric, no face, cape
  moderately flared, arms partly visible equally, medium legs,
  slight low angle
- y191.25 p-15 — past straight back toward back-left, no face,
  frame-right arm prominent (p-30 orientation), cape moderately
  flared asymmetric, medium legs, slight low angle

Cells: assets/cells354-drawn/pm15-back-left/ (800x1200 RGBA)
Strip: proof/drawn-pm15-back-left/strip-pm15-back-left-pitch.png
(per yaw: p0 | p-15 NEW yellow | p-30)
Individual proofs: proof/drawn-pm15-back-left/proof-cell-y*_p-15.png
Audit: proof/drawn-pm15-back-left/audit-pm15-back-left.json
Palette: before modes (92,27,88)/(99,30,119)/(88,28,87),
after (90,30,90) all three, semi-transparent purple 0 px
(proof/drawn-pm15-back-left/process_pm15_back_left.py,
palette-correction.json). Mild unsharp RGB-only percent 60 x3.
ahash16 pitch-neighbor distances (p-15 vs p0 / p-15 vs p-30):
y168.75 43/35, y180 41/11, y191.25 47/18 — 0 identical.
p-15 yaw-neighbor distances: 19 / 22.
GATE PASS all 3 cells + strip + 3 proofs (gate.py exit 0;
cell sharpness lap 1687.3/680.1/1340.7, floor 400; halo 0).
NO clean sheet/manifest, NO git (parent integrates).

— Muse Cape
