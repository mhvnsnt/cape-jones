# Drawn p-45 front-left y270 / y281.25 / y292.5 (Dec 23)

Generated ONE AT A TIME serially (4 calls, 3 kept, 1 reject), newly
drawn, identity-locked to same-yaw p-30/p-60 anchors passed each call
(y270 spherical anchors; y281.25/y292.5 drawn pm30/pm60-front-left
cells; anchors face image-right, cape image-left, new cells match).
NO warp/composite/transform/sheet/git. Magenta flood key incl.
enclosed pockets (0 px all), clean alpha, semi-transparent purple 0,
halo 0, all-white eyes no pupils, stern closed mouth, unsharp RGB
60x3. Raw native 800x1200, uniform scale registration single
resample to interp height/top/center-x.
REJECT: y292.5 first take (727b750b) steep near-duplicate of p-60
(ahash 8), archived proof/drawn-pm45-front-left/raw/rejected/;
redraw (2b065019, edit-first-image p-30 phrasing) kept, balanced.

## Scale lock (interp of same-yaw p-30/p-60 bbox)
- y270: target h1120/top48/cx399.75; raw drift -0.36%, scale 1.0036,
  final bbox (69,48,731,1166) h1119 w663.
- y281.25: target h1104.5/top63/cx378; drift -1.22%, scale 1.0124,
  final (72,63,683,1167) h1105 w612.
- y292.5: target h1091/top75.5/cx383; drift +0.92%, scale 0.9909,
  final (97,76,669,1164) h1089 w573.
FLAG widths y270/y281.25 run +152/+118 over interp w (510.5/494)
and +47/+13 over the wider p-60 anchor — cape/boot spread, steep
bias (below); y292.5 w573 sits inside anchors (510..752), -58 vs
interp. Heights/tops locked within 2px. Owner verdict.

## Strip check / flags
Strip viewed (cols y270/y281.25/y292.5, rows p-30 / p-45 NEW /
p-60): yaw progression profile -> near-profile -> front-left
three-quarter, no flip. y292.5 NEW reads true halfway (head/sole
intermediate). FLAG y270/y281.25 NEW read steep, closer to p-60
than halfway (large sole, small head, wide cape) — owner verdict,
redraw owed if rejected.
ahash16 pitch (p-30-vs-new / new-vs-p-60, anchors): y270 33/13
(32); y281.25 33/10 (33); y292.5 31/32 (51). Yaw pairs 26/56/46.
0 identical. Kept raw: y270 1aecf287, y281.25 f2855a94,
y292.5 2b065019.
Cowl mode: y270 (90,30,90) exact, y281.25 (90,30,90) exact,
y292.5 (81,27,81) delta [9,3,9] within gate tol 12 (before mode
(90,28,88); measured correction applied, mode landed dark).

Cells: assets/cells354-drawn/pm45-front-left/ (800x1200 RGBA + sidecars)
Strip/proofs/audit/scripts: proof/drawn-pm45-front-left/
GATE PASS all 3 cells + strip + 3 proofs (gate.py --lane
drawn-pm45-front-left exit 0; sharpness lap 1184.5/2859.0/4382.9,
strip 3932.9, halo 0).
3/3 landed, nothing missing, pending owner verdict.

— Muse Cape
