# Drawn p-15 front2 y337.5 / y348.75 (Dec 23)

Generated ONE AT A TIME serially (2 calls, 2 kept first takes, 0 rejected),
newly drawn, identity-locked to same-yaw p0/p-30 anchors passed each call
(drawn p0-front + pm30-front cells; edit-first-image p0 phrasing).
NO warp/composite/transform/sheet/git. Magenta flood key incl. enclosed
pockets (0 px both), clean alpha, cowl corrected to (90,30,90) mode exact
both, all-white eyes no pupils, semi-transparent purple 0, unsharp RGB
60x3. Raw 1280x1920, uniform scale registration single resample to interp
height/top/center-x. (y337.5 correction aim overshoot (95,31,95) documented
in process script: first pass unsharp shifted mode to (85,29,85); re-run
from raw landed exact.)

## Scale lock (interp of same-yaw p0/p-30 bbox)
- y337.5: target h1105/top52/cx399 (interp w566); raw drift -1.41%,
  scale 1.0143, final bbox (72,52,726,1156) h1105 w655.
- y348.75: target h1104/top52/cx399.8 (interp w560.5); drift -1.95%,
  scale 1.0199, final (96,52,703,1155) h1104 w608.
FLAG widths run +89/+47.5 over interp (cape spread, y337.5 near p-30
width 669); heights locked exact. Owner verdict.

## Kept
y337.5 01bcdb2d, y348.75 93b2da48. No rejected takes.

## Strip check / flags
Strip viewed (cols y337.5/y348.75, rows p0 / p-15 NEW / p-30): middle
row reads halfway in feet/head/cape spread at both yaws; yaw progression
clear turn -> slight turn, no flip in new row.
FLAG both p-30 anchors are side-flipped vs their p0 anchors (near side
viewer-left vs viewer-right); new cells keep p0 turn direction (near
viewer-right), p-30 used as pitch reference only, so they do not match
the p-30 anchors' side. Owner verdict / anchor fix owed upstream.
ahash16 pitch: y337.5 p0-vs-new 38, new-vs-p-30 52 (anchors 52);
y348.75 38/36 (60). Yaw pair 23. 0 identical.

Cells: assets/cells354-drawn/pm15-front2/ (800x1200 RGBA + sidecars)
Strip/proofs/audit/scripts: proof/drawn-pm15-front2/
GATE PASS both cells + strip + 2 proofs (gate.py exit 0; cowl delta
[0,0,0] both, sharpness lap 4791.7/4819.5, halo 0).
No overloads; 2/2 landed, nothing missing, pending owner verdict.

— Muse Cape
