# Drawn p-45 front y0 / y11.25 / y22.5 (Dec 23)

Generated ONE AT A TIME serially (8 calls, 3 kept + 5 rejected), newly
drawn, identity-locked to same-yaw p-30/p-60 anchors passed each call
(y0 spherical anchors; y11.25/y22.5 drawn pm30-front-right +
pm60-front-right cells). Kept y0/y11.25 also pitch-exemplared by the
kept y22.5 raw after p-60-lean rejects. NO warp/composite/transform/
sheet/git. Magenta flood key incl. enclosed pockets (0 px all), clean
alpha, cowl corrected to (90,30,90) mode exact all three, all-white
eyes no pupils, semi-transparent purple 0, unsharp RGB 60x3. Raw
1280x1920, uniform scale registration single resample to interp
height/bottom/center-x, width-capped 780 (cap not hit on kept takes).

## Scale lock (interp of same-yaw p-30/p-60 bbox)
- y0: target h1026/top142/cx399.5 (interp w704); raw drift -2.6%,
  scale 1.0266, final bbox (13,142,786,1167) h1026 w774.
- y11.25: target h1037/top126/cx403.8 (interp w689); drift +1.86%,
  scale 0.9818, final (51,126,756,1163) h1038 w706.
- y22.5: target h1039/top123/cx397.3 (interp w714); drift -2.25%,
  scale 1.0230, final (21,123,774,1161) h1039 w754.
FLAG widths run +70/+17/+40 over interp (cape spread, widest y0);
heights locked exact. Owner verdict.

## Rejected (raw/rejected/, not used)
y0 44e63d23 + 419fbb3d + 087ceade p-60-lean soles, 52efcdac
p-30-like; y11.25 a83d3d11 p-60-lean.
Kept: y0 3d180120, y11.25 613ffbfe, y22.5 e6b5f6f0.

## Strip check / flags
Strip viewed (cols y0/y11.25/y22.5, rows p-30 / p-45 NEW / p-60):
middle row reads halfway in sole size, head size and cape spread at
every yaw; yaw progression symmetric -> slight turn -> clear turn,
near side viewer-right, no flip. FLAG y11.25 turn reads a touch
strong for 11.25 (near arm/emblem offset) though clearly less than
y22.5; owner verdict.
ahash16 pitch: y0 p-30-vs-new 25, new-vs-p-60 31 (anchors 56);
y11.25 26/36 (54); y22.5 22/31 (41). Yaw pairs 16/30/24.
0 identical.

Cells: assets/cells354-drawn/pm45-front/ (800x1200 RGBA + sidecars)
Strip/proofs/audit/scripts: proof/drawn-pm45-front/
GATE PASS all 3 cells + strip + 3 proofs (gate.py exit 0; cowl delta
[0,0,0] all, sharpness lap 4642.8/5113.7/5393.7, halo 0).
No overloads; 3/3 landed, nothing missing, pending owner verdict.

— Muse Cape
