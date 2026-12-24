# p+45 front intermediate pitch row (Dec 23)

New lane proof/drawn-p45-front/. Intermediate pitch row, no anchors in row:
y0 / y11.25 / y22.5 at p+45 drawn ONE AT A TIME serially, identity-locked to
same-yaw neighbors above/below (p+60 / p+30). y0 neighbors are anchors
(assets/cells354-spherical/cells/cell-y0_0_p+60|p+30); y11.25/y22.5 neighbors
are drawn assets/cells354-drawn/p60-front-right + p30-front-right cells.
Cells: assets/cells354-drawn/p45-front/cell-y*_p+45.png, 800x1200 + sidecars.
Magenta generation, flood key incl. enclosed pockets (0 px), cowl corrected
to (90,30,90) mode exact all three, all-white eyes no pupils, semi-transparent
purple 0, unsharp RGB 60x3. Scripts adapted from proof/drawn-p60-front/
(process_p45_front.py, build_proofs.py). NO warp/composite/sheet/git.
No overloads; nothing missing (3/3), pending owner verdict.

## Scale lock (interp of same-yaw p+60/p+30 bbox height/top)
- y0: neighbors h968/top200 + h1120/top48 -> target h1044/top124.
  Kept raw h1080 (+3.45%) -> uniform registration 0.9667, final bbox
  (118,124,680,1167) h1044 w563.
- y11.25: h962/top208 + h1112/top53 -> h1037/top131. Raw h1052 (+1.49%)
  -> 0.9853, final (112,131,686,1166) h1036 w575.
- y22.5: h1090/top57 + h1115/top52 -> h1103/top55. Raw h1126 (+2.05%)
  -> 0.9799, final (120,55,671,1157) h1103 w552.
Registration = uniform downscale only in the single raw resample, placed at
interp top/center-x (pm75-front precedent).

## Rejected (raw/rejected/, not used)
- y0 b4bf102f: read p+30-like, h1112 (+6.5% > 3%).
- y0 aed17070: read p+60-like, h810 (registration upscale 1.29 > 1.02 cap).
- y11.25 3cbd7292: yaw overshoot toward 22.5, h1113 (+7.3%).

## Strip + ahash16 vs neighbors (viewed)
proof/drawn-p45-front/strip-p45-front-pitch.png (columns y0/y11.25/y22.5,
rows p+60 -> p+45 NEW -> p+30) + individual proofs. Pitch reads halfway in
cowl dome, face wedge and leg foreshortening in all three columns.
ahash16: y0 p60-vs-p45 59, p45-vs-p30 19 (p60-vs-p30 70); y11.25 56/28 (72);
y22.5 32/31 (53). Yaw pairs: y0-y11.25 14, y0-y22.5 30, y11.25-y22.5 34.
0 identical.

## Flags (owner verdict)
- Widths 563/575/552 vs interp 648/642/571: shoulder/cape spread reads
  closer to the p+30 row than interp (ahash confirms p45 nearer p30 at
  y0/y11.25); dome/legs read halfway.
- y0 vs y11.25 ahash 14: yaw step small (both near-front, as neighbors are).
- y22.5 interp h1103 is tall because its p+60 neighbor h1090/top57 exceeds
  p+60 row norm (~965/top~205); y22.5 yaw reads strong, maybe 22.5-30.

GATE PASS cells + strip + proofs (gate.py exit 0).

— Muse Cape
