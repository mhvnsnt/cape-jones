# p+45 front-left2 intermediate pitch row (Dec 23)

y303.75 / y315 / y326.25 at p+45 drawn ONE AT A TIME serially (3 separate
sequential generations, no overload, no rejects, 3/3 first takes),
identity-locked to same-yaw p+60 / p+30 neighbors passed each call:
y303.75 drawn p60/p30-front-left, y315 spherical anchors, y326.25 drawn
p60/p30-front. Cells: assets/cells354-drawn/p45-front-left2/cell-y*_p+45.png,
800x1200 + sidecars. Magenta generation, flood key incl. enclosed pockets
(890/180/0 px) + strong-magenta key (0/173/39 px; y315 arm/torso pocket),
cowl corrected to (90,30,90) mode exact all three (before modes
(88,28,87)/(103,31,121)/(93,28,91)), all-white eyes no pupils,
semi-transparent purple 0, unsharp RGB 60x3. Scripts:
process_p45_front_left2.py, build_proofs.py (adapted drawn-p45-front).
NO warp/composite/sheet/git. Pending owner verdict.

## Scale lock (interp of same-yaw p+60/p+30 bbox height/top/center-x)
- y303.75: neighbors h1094/top53 + h1110/top52 -> target h1102/top53/cx417.8.
  Raw h1102.5 (+0.05%) -> scale 0.9995, final bbox (97,53,738,1154) h1102 w642.
- y315: h1120/top48 + h1120/top48 -> h1120/top48/cx399.5.
  Raw h1114.4 (-0.50%) -> scale 1.0050, final (134,48,665,1167) h1120 w532.
- y326.25: h1067/top68 + h1116/top49 -> h1092/top59/cx401.8.
  Raw h1105.6 (+1.25%) -> scale 0.9877, final (151,60,651,1150) h1091 w501.
Registration = uniform scale only in the single raw resample, placed at
interp top/center-x.

## Strip + ahash16 vs neighbors (viewed)
proof/drawn-p45-front-left2/strip-p45-front-left2-pitch.png (columns
y303.75/y315/y326.25, rows p+60 -> p+45 NEW -> p+30) + individual proofs.
Pitch reads halfway in cowl dome, face wedge and leg foreshortening in all
three columns; yaw monotonic front-left -> near-front.
ahash16: y303.75 p60-vs-p45 26, p45-vs-p30 20 (p60-vs-p30 44);
y315 47/34 (59); y326.25 69/19 (70). Yaw pairs: 303.75-315 14,
303.75-326.25 13, 315-326.25 23. 0 identical.

## Flags (owner verdict)
- Widths 642/532/501 vs neighbor-mean 563/552/575: neighbor widths swing
  wide (p+60 cape spread vs p+30), so width interp is weak; dome/legs
  read halfway.
- y326.25 ahash nearer p+30 (19 vs 69): its p+60 neighbor is unusually
  wide/top-down (w723) vs p+30 w426; new cell yaw reads between neighbors
  (p+60 both eyes wide, p+30 far eye sliver).
- y303.75 raw background was dark magenta (~135,0,116) vs bright magenta
  other two; keyed clean, ~429 scattered magenta-like rim px remain after
  unsharp (neighbors ~0-1) — visible only as faint rim, owner verdict.

GATE PASS cells + strip + proofs (gate.py exit 0; cell sharpness lap
4865.2/3205.7/4374.8, floor 400; cowl delta 0,0,0 all three).

— Muse Cape
