# Drawn p+45 back-left in-betweens (Dec 23)

Pitch-interpolation row: y168.75 / y180 / y191.25 at p+45, generated
ONE AT A TIME serially, newly drawn, identity-locked to the SAME-YAW
p+60 and p+30 neighbors passed each call, pitch halfway between them.
y168.75 neighbors: p60-back/p30-back drawn; y180 neighbors:
cells354-spherical anchors; y191.25 neighbors: p60/p30-back-left drawn.
NO warp / composite / transform / clean sheet / git.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22
(cowl target (90,30,90)), no face/eyes (back views).
Raw generations 1280x1920, resized once (LANCZOS, declared in gate
sidecars) to 800x1200 before key. Enclosed magenta pockets keyed
(y168.75: 11 px, y180: 172 px, y191.25: 955 px).

y168.75 first draw REJECTED (read near p+30: ahash16 14 vs p+30,
62 vs p+60; raw kept unused in proof/drawn-p45-back-left/raw/),
redrawn steeper. Redraw biases steep (35 vs p+60 / 63 vs p+30,
head as large as p+60 neighbor) — owner verdict.
FLAG y180: cowl top has a drawn circular seam line not in neighbors.

Scale-interp lock (alpha bbox h vs mean of same-yaw p+60/p+30):
y168.75 h1080 vs target 1098 (-1.6%), y180 h1109 vs 1120 (-1.0%),
y191.25 h1115 vs 1105 (+0.9%).

Strip viewed: y180/y191.25 NEW read pitch-halfway between steep p+60
and slight p+30 neighbors (head size / cape length-width / foot
foreshortening intermediate); y168.75 biases steep per flag above.
Yaw monotonic nearly-back -> straight back -> just past back.

- y168.75 p+45 — nearly straight back, no face, image-left arm a
  touch more visible, +45 high angle (steep bias flagged)
- y180 p+45 — straight back symmetric, no face, both arms equal,
  symmetric cape hem, +45 high angle (cowl seam flagged)
- y191.25 p+45 — nearly straight back just past back toward
  back-left, no face, image-right arm a touch more visible, cape
  hem slightly asymmetric, +45 high angle

Cells: assets/cells354-drawn/p45-back-left/ (800x1200 RGBA)
Strip: proof/drawn-p45-back-left/strip-p45-back-left-pitch-neighbors.png
(per yaw: p+60 | p+45 NEW yellow | p+30)
Individual proofs: proof/drawn-p45-back-left/proof-cell-y*_p+45.png
Audit: proof/drawn-p45-back-left/audit-p45-back-left.json
ahash16 pitch-neighbor distances (p+60 vs p+45 / p+45 vs p+30):
y168.75 35/63, y180 46/33, y191.25 46/32 — 0 identical.
p+45 yaw-neighbor distances: 30 / 22.
Palette: generated cowl modes (93,25,94)/(102,26,116)/(90,25,88),
measured correction to (90,30,90), after modes (90,30,90) all three,
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-p45-back-left/process_p45_back_left.py).
Mild unsharp finishing RGB-only percent 60 x3 documented, same as prior.
GATE PASS all three cells + strip + individual proofs
(gate.py --lane drawn-p45-back-left, exit 0; cell sharpness lap
2248.6/1359.2/1999.4, floor 400; halo 0 px).

— Muse Cape
