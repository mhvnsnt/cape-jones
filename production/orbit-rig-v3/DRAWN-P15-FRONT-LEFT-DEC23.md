# Drawn p+15 front-left y270 / y281.25 / y292.5 (Dec 23)

Generated ONE AT A TIME (3 slots + 1 reject redraw), newly drawn,
identity-locked to same-yaw p+30/p0 anchors passed each call
(y270: spherical anchors; y281.25/y292.5: drawn p30/p0 front-left cells).
NO warp / composite / transform. Magenta flood key, clean alpha,
palette-locked PALETTE-LOCK-DEC22, cowl target (90,30,90).
Raw native 800x1200, 0 resamples. Scale lock ~92% frame height:
alpha bbox h 1107 / 1105 / 1130 vs anchors h 1120/1120, 1114/1105,
1093/1111 (y292.5 ~19px tall vs p0 anchor, flagged).
Enclosed magenta pockets keyed 82 / 205 / 1 px.

Honest reads: y270 exact left profile facing left, one white eye,
emblem sliver (ahash16 dist to p+30 = 1, to p0 = 5; anchors 4 apart —
pitch separation at exact profile is subtle). y281.25 near-profile,
chest/far-fist sliver, mid pitch (dists 7/6). y292.5 front-left,
chest/emblem/both fists visible, pitch closer to p0 than midpoint
(dists 20/7); first attempt 60337d0a rejected unused (too top-down/
small), redraw 1045043a kept. Owner verdict on pitch reads.

Cells: assets/cells354-drawn/p15-front-left/ (800x1200 RGBA)
Strip: proof/drawn-p15-front-left/strip-p15-front-left.png
(rows=yaw, cols=p+30 anchor / p+15 NEW yellow / p0 anchor)
Individual proofs: proof/drawn-p15-front-left/proof-cell-*.png
Audit: proof/drawn-p15-front-left/audit-p15-front-left.json
Palette: before modes (102,34,121)/(90,24,90)/(90,28,88),
after (90,30,90) all three, semi-transparent purple 0 px
(proof/drawn-p15-front-left/process_p15_front_left.py,
palette-correction.json). Mild unsharp RGB-only percent 60 x3.
ahash16: same-yaw p+30/p+15/p0 dists y270 1/5, y281.25 7/6,
y292.5 20/7; p+15 yaw neighbors 10/27.
GATE PASS all 3 cells + strip + 3 proofs (gate.py exit 0;
cell sharpness lap 1858.6/3871.5/4484.5, floor 400).
NO clean sheet/manifest, NO git (parent integrates).

— Muse Cape
