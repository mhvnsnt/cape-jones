# p+45 front-right drawn cells (y33.75 / y45 / y56.25)

Pitch halfway between same-yaw p+60/p+30 neighbors, generated ONE AT A
TIME serially (1280x1920, magenta), identity-locked to both same-yaw
neighbors each call: y33.75 ← drawn p60-front-right + p30-front-right;
y45 ← spherical anchors cell-y45_0_p+60 + cell-y45_0_p+30;
y56.25 ← drawn p60-right + p30-right. Purple cowl (90,30,90), tan jaw,
solid all-white eyes no pupils, white suit + purple emblem, black cape.
Magenta flood key incl. enclosed pockets (449/857/914 px), palette
correction to cowl (90,30,90), alpha restore, scale interp lock,
unsharp RGB 60x3. Process adapted from drawn-p60-front-right via
drawn-pm75-front (process_p45_front_right.py, build_proofs.py).
NO warp/composite/transform. No sheet, no git. No overloads; 3/3 kept,
nothing missing.

## Takes
- y33.75: 25828a3b kept first take.
- y45: 2f4de1fc kept first take.
- y56.25: 4ecb0bf2 REJECTED (yaw overshoot to near-profile, narrow
  w372, emblem edge-on; raw/rejected/); f9c0d36d kept (wide jaw,
  emblem + far fist visible, three-quarter yaw matching neighbors).

## Scale interp lock (target = midpoint same-yaw p+60/p+30 bbox)
- y33.75: interp h1108 w544 (p60 h1102 w661 / p30 h1114 w427);
  result h1093 w526 top54 bottom1147, height dev −1.35%, no registration.
- y45: interp h1120 w552 (p60 h1120 w672 / p30 h1120 w432);
  result h1113 w492 top48 bottom1161, height dev −0.62%, no registration.
- y56.25: interp h1089 w419 (p60 h1088 w470 / p30 h1089 w368);
  result h1096 w441 top54 bottom1150, height dev +0.64%, no registration.
Lock = height within ±3% of interp; all in lock, none registered,
no upscale. Widths all between p+30 and p+60 widths.

## Strip check / honest flags
- Pitch-column strip viewed (3 yaw × p+60|p+45 NEW|p+30, true scale):
  head/shoulder size and top-down read descend p+60 → p+45 → p+30 and
  leg length ascends, monotonic in all three rows; yaw strip
  y33.75 → y45 → y56.25 narrows monotonically, no flip, eyes solid
  white throughout.
- FLAG y45 p+45 width w492 is −10.9% vs interp w552 and ahash sits
  closer to p+30 (28) than p+60 (59) — pitch reads slightly shallow
  of halfway. Owner verdict.
- FLAG y56.25 p+45 ahash closer to p+60 (11) than p+30 (27) — pitch
  reads slightly steep of halfway (head large), though width/height
  are on interp. Owner verdict.

## Neighbor ahash16 distances
Pitch (p+60→p+45 / p+45→p+30): y33.75 40/41 · y45 59/28 · y56.25 11/27.
Yaw (new cells): y33.75→y45 23 · y45→y56.25 23. 0 identical
(audit-p45-front-right.json).

## Gate
gate.py PASS (exit 0) on all 3 cells + both strips + 3 proofs:
cowl mode (90,30,90) delta [0,0,0] all three, semi-transparent purple
0/0/0, sharpness lap 3979.7 / 3653.5 / 3800.4 (floor 400), halo 0.

Cells: assets/cells354-drawn/p45-front-right/ (800x1200 RGBA) ·
Strips/proofs/audit/doc: proof/drawn-p45-front-right/

— Muse Cape
