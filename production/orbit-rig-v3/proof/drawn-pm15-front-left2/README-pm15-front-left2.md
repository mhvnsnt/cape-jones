# Drawn p-15 front-left2 y303.75 / y315 / y326.25 (Dec 23)

Generated ONE AT A TIME serially (4 calls, 3 kept + 1 rejected), newly
drawn, identity-locked to same-yaw p0/p-30 anchors passed each call
(y303.75 drawn p0/pm30-front-left; y315 spherical anchors; y326.25 drawn
p0/pm30-front; edit-first-image p0 phrasing). NO warp/composite/transform/
sheet/git. Magenta flood key incl. enclosed pockets (0 px all), clean
alpha, cowl corrected to (90,30,90) mode exact all three, all-white eyes
no pupils, semi-transparent purple 0, unsharp RGB 60x3. Raw 1280x1920,
uniform scale registration single resample to interp height/top/center-x.

## Scale lock (interp of same-yaw p0/p-30 bbox)
- y303.75: target h1113/top52/cx396.3 (interp w454); raw drift +0.29%,
  scale 0.9971, final bbox (125,52,667,1164) h1113 w543.
- y315: target h1120/top48/cx399.3 (interp w524); drift +1.40%,
  scale 0.9862, final (104,47,694,1166) h1120 w591.
- y326.25: target h1119/top51/cx389 (interp w561); drift +0.59%,
  scale 0.9941, final (86,50,691,1168) h1119 w606.
FLAG widths run +90/+68/+45 over interp (cape spread, low angle);
heights locked exact. Owner verdict.

## Rejected (raw/rejected/, not used)
y326.25 0c98c07d yaw overshoot, near-duplicate of y315.
Kept: y303.75 8ce72dda, y315 d26ab10b, y326.25 a61b6283.

## Strip check / flags
Strip viewed (cols y303.75/y315/y326.25, rows p0 / p-15 NEW / p-30):
middle row low-angle between anchors, yaw progression near-profile ->
three-quarter -> broader front-left, no flip in new row.
FLAG all three p-30 anchors are side-flipped vs their p0 anchors (near
side viewer-left vs viewer-right); new cells keep p0 turn direction
(near viewer-right, face viewer-left), p-30 used for pitch only, so
they do not match the p-30 anchors' side. Owner verdict / anchor fix
owed upstream. FLAG y315 yaw a step past 45 (far-eye sliver) and pitch
leans low on y303.75/y315.
ahash16 pitch: y303.75 p0-vs-new 32, new-vs-p-30 40 (anchors 40);
y315 36/43 (53); y326.25 38/58 (48). Yaw pairs 23/23/24. 0 identical.

Cells: assets/cells354-drawn/pm15-front-left2/ (800x1200 RGBA + sidecars)
Strip/proofs/audit/scripts: proof/drawn-pm15-front-left2/
GATE PASS all 3 cells + strip + 3 proofs (gate.py exit 0; cowl delta
[0,0,0] all, sharpness lap 4494.9/2999.7/4643.1, halo 0).
No overloads; 3/3 landed, nothing missing, pending owner verdict.

— Muse Cape
