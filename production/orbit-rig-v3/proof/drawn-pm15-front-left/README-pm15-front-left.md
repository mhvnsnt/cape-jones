# Drawn p-15 front-left y270 / y281.25 / y292.5 (Dec 23)

Generated ONE AT A TIME serially (3 calls, 3 kept, 0 rejects), newly
drawn, identity-locked to same-yaw p0/p-30 anchors passed each call
(y270 spherical anchors; y281.25/y292.5 drawn p0-front-left +
pm30-front-left cells; edit-first-image p0 phrasing).
NO warp/composite/transform/sheet/git. Magenta flood key incl.
enclosed pockets (0 px all), clean alpha, cowl corrected to
(90,30,90) mode exact all three, all-white eyes no pupils,
semi-transparent purple 0, halo 0, unsharp RGB 60x3. Raw native
800x1200, uniform scale registration single resample to interp
height/top/center-x.

## Scale lock (interp of same-yaw p0/p-30 bbox, cx mirror-corrected)
FLAG: all three p-30 anchors are MIRRORED vs p0 (facing right, cape
left); new cells keep p0 left-facing yaw, p-30 used only for pitch
amount. Interp cx therefore flips p-30 cx (800-cx) before mean.
- y270: target h1120/top48/cx400.25; raw drift -0.09%, scale 1.0009,
  final bbox (190,48,611,1167) h1120 w422.
- y281.25: target h1110/top54/cx425.75; drift +0.45%, scale 0.9955,
  final (221,54,630,1163) h1110 w410.
- y292.5: target h1113/top52/cx416.25; drift +0.36%, scale 0.9964,
  final (149,52,683,1164) h1113 w535.
FLAG widths run +80/+71/+78 over interp w (341.5/338.5/456.5) and
+17/+21/+25 over the wider p-30 anchor — cape spreads wider in all
three new cells; heights/tops locked exact. Owner verdict.

## Strip check / flags
Strip viewed (cols y270/y281.25/y292.5, rows p0 / p-15 NEW / p-30):
middle row reads halfway low-angle at every yaw (head smaller/higher,
boots larger/flatter, cape wider than p0, less extreme than p-30);
yaw progression profile -> near-profile -> front-left, no flip in
new row. p-30 row is mirrored (see flag above), so p-15-vs-p-30
ahash distances run large; anchor fix owed upstream.
ahash16 pitch: y270 p0-vs-new 14, new-vs-p-30 50 (anchors 42);
y281.25 13/32 (29); y292.5 19/42 (33). Yaw pairs 12/38/30.
0 identical. Kept raw: y270 20bd80f9, y281.25 282669f2,
y292.5 13c70838.

Cells: assets/cells354-drawn/pm15-front-left/ (800x1200 RGBA + sidecars)
Strip/proofs/audit/scripts: proof/drawn-pm15-front-left/
GATE PASS all 3 cells + strip + 3 proofs (gate.py exit 0; cowl delta
[0,0,0] all, sharpness lap 1288.6/3182.4/4595.2, halo 0).
3/3 landed, nothing missing, pending owner verdict.

— Muse Cape
