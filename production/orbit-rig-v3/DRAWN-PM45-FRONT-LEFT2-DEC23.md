# Drawn p-45 front-left2 y303.75 / y315 / y326.25 (Dec 23)

Generated ONE AT A TIME serially (4 calls, 3 kept, 1 rejected), newly
drawn, identity-locked to same-yaw p-30/p-60 anchors passed each call
(y303.75 drawn pm30/pm60-front-left; y315 spherical pm30/pm60 — no drawn
cells at that yaw; y326.25 drawn pm30/pm60-front).
NO warp/composite/transform/sheet/git. Magenta flood key incl. enclosed
pockets (3995 / 0 / 4222 px), clean alpha, cowl corrected toward
(90,30,90): modes (89,29,90) delta [1,1,0] / (90,30,90) / (90,30,90),
all-white eyes no pupils, semi-transparent purple 0, halo 0,
unsharp RGB 60x3. Raw 1280x1920, uniform scale registration single
resample to interp height/top/center-x.

## Scale lock (interp of same-yaw p-30/p-60 alpha bbox)
- y303.75: target h1080/top89/cx396 (1119/50/392.5 + 1041/127/399.5);
  raw drift +1.85%, scale 0.9818, final bbox (61,89,731,1168) h1080 w671.
- y315: target h1068/top101/cx399.3 (1120/48/399 + 1015/153/399.5);
  drift -5.78%, scale 1.0614, final (14,102,783,1169) h1068 w770.
- y326.25: target h1081/top85/cx388.5 (1117/53/378.5 + 1044/117/398.5);
  drift -4.20%, scale 1.0438, final (2,85,775,1165) h1081 w774.
FLAG widths +56/+98/+83 over interp w (615/672.5/691) — cape/boot
spread, edges near frame; heights/tops locked exact. Owner verdict.

## Rejected (raw/rejected/, not used)
y315 e77b2eed: dark-purple bg (133,0,120) near cowl, profile-yaw
near-duplicate of y303.75, soft. Kept: y303.75 7f495de7,
y315 0b2abb10, y326.25 99ad8199.

## Strip check / flags
Strip viewed (cols y303.75/y315/y326.25, rows p-30 / p-45 NEW / p-60):
middle row intermediate low-angle at every yaw (head smaller than p-30,
larger than p-60; near boot sole large, smaller than p-60 giant sole);
yaw progression near-profile -> three-quarter -> broader front-left,
no flip. FLAG pitch steep-lean all three — sole/head closer to p-60
than halfway; y315 face profile-lean.
ahash16 pitch p-30-vs-new / new-vs-p-60 (anchors): y303.75 45/25 (46);
y315 37/11 (38); y326.25 43/12 (43). Yaw pairs 30/29/37. 0 identical.

Cells: assets/cells354-drawn/pm45-front-left2/ (800x1200 RGBA + sidecars)
Strip/proofs/audit/scripts/raw: proof/drawn-pm45-front-left2/
GATE PASS all 3 cells + strip + 3 proofs (gate.py --lane
drawn-pm45-front-left2 exit 0; sharpness lap 4686.8/1841.6/4448.2,
halo 0, cowl delta [1,1,0]/[0,0,0]/[0,0,0]).
3/3 landed, nothing missing, pending owner verdict.

— Muse Cape
