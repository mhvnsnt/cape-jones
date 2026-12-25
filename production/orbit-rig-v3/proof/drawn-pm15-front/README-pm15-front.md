# Drawn p-15 front y0 / y11.25 / y22.5 (Dec 23)

Generated ONE AT A TIME serially (8 calls, 3 kept + 5 rejected), newly
drawn, identity-locked to same-yaw p0/p-30 anchors passed each call
(y0 spherical anchors; y11.25/y22.5 drawn p0-front-right +
pm30-front-right cells; kept y11.25/y22.5 used edit-first-image p0
phrasing). NO warp/composite/transform/sheet/git. Magenta flood key
incl. enclosed pockets (0 px all), clean alpha, cowl corrected to
(90,30,90) mode exact all three, all-white eyes no pupils,
semi-transparent purple 0, unsharp RGB 60x3. Raw 1280x1920, uniform
scale registration single resample to interp height/top/center-x.

## Scale lock (interp of same-yaw p0/p-30 bbox)
- y0: target h1120/top48/cx400 (interp w586); raw drift +0.22%,
  scale 0.9978, final bbox (78,48,721,1167) h1120 w644.
- y11.25: target h1105/top55/cx399.8 (interp w578); drift -0.23%,
  scale 1.0023, final (109,55,690,1159) h1105 w582.
- y22.5: target h1107/top53/cx387.3 (interp w549); drift +3.15%,
  scale 0.9695, final (85,53,689,1159) h1107 w605.
FLAG widths y0/y22.5 run +58/+56 over interp (cape spread); heights
locked exact. Owner verdict.

## Rejected (raw/rejected/, not used)
y0 2380af12 p-30-like; y11.25 36a22fa1 + 59bf2cd0 yaw overshoot;
y22.5 5345f348 p0-like + b208a89c yaw overshoot.
Kept: y0 9610eb5a, y11.25 5db59560, y22.5 79ddf2b3.

## Strip check / flags
Strip viewed (cols y0/y11.25/y22.5, rows p0 / p-15 NEW / p-30):
middle row reads halfway in feet/head/cape spread at every yaw;
yaw progression symmetric -> slight -> clear turn, no flip in new row.
FLAG y22.5 p-30 anchor itself is side-flipped vs its p0 anchor
(near side viewer-right vs viewer-left); new y22.5 keeps p0 turn
direction (near viewer-left), so it does not match the p-30 anchor's
side. Owner verdict / anchor fix owed upstream.
ahash16 pitch: y0 p0-vs-new 41, new-vs-p-30 27 (anchors 64);
y11.25 31/40 (65); y22.5 39/33 (52). Yaw pairs 16/27/25. 0 identical.

Cells: assets/cells354-drawn/pm15-front/ (800x1200 RGBA + sidecars)
Strip/proofs/audit/scripts: proof/drawn-pm15-front/
GATE PASS all 3 cells + strip + 3 proofs (gate.py exit 0; cowl delta
[0,0,0] all, sharpness lap 3465.1/5089.5/4844.1, halo 0).
No overloads; 3/3 landed, nothing missing, pending owner verdict.

— Muse Cape
