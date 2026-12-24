# Drawn p+15 right y67.5 / y78.75 / y90 (Dec 23)

Generated ONE AT A TIME (3 slots + 1 reject redraw), newly drawn,
identity-locked to same-yaw p+30/p0 anchors passed each call
(y67.5/y78.75: drawn p30-right/p0-right cells; y90: spherical anchors).
NO warp / composite / transform. Magenta flood key, clean alpha,
palette-locked PALETTE-LOCK-DEC22, cowl target (90,30,90).
Raw native 800x1200, 0 resamples. Scale lock ~92% frame height:
alpha bbox h 1104 / 1114 / 1114 vs anchors h 1099-1119.
Enclosed magenta pockets keyed 874 / 16 / 4 px.

Honest reads: y67.5 halfway 3/4-to-side, one eye, emblem sliver —
pitch reads closer to p+30 than midpoint (ahash16 dist to p+30 = 0,
to p0 = 19; file/sha distinct, head-top/feet visibly less angled
than p+30). y78.75 near-profile, narrower torso (w267 vs anchors
337/301), small cowl-top point flag. y90 right profile, emblem
sliver matching the y90 anchors themselves; first attempt kept
(scale h1114/w286), redraw 0ff9a91a rejected unused (same sliver,
h1127). Owner verdict on pitch reads.

Cells: assets/cells354-drawn/p15-right/ (800x1200 RGBA)
Strip: proof/drawn-p15-right/strip-p15-right.png
(rows=yaw, cols=p+30 anchor / p+15 NEW yellow / p0 anchor)
Individual proofs: proof/drawn-p15-right/proof-cell-*.png
Audit: proof/drawn-p15-right/audit-p15-right.json
Palette: before modes (93,29,89)/(91,32,88)/(101,34,123),
after (90,30,90) all three, semi-transparent purple 0 px
(proof/drawn-p15-right/process_p15_right.py,
palette-correction.json). Mild unsharp RGB-only percent 60 x3.
ahash16: same-yaw p+30/p+15/p0 dists y67.5 0/19, y78.75 17/12,
y90 1/3 (anchors p+30-vs-p0 = 4); p+15 yaw neighbors 16/15.
GATE PASS all 3 cells + strip + 3 proofs (gate.py exit 0;
cell sharpness lap 3258.7/2772.5/1785.1, floor 400).
NO clean sheet/manifest, NO git (parent integrates).

— Muse Cape
