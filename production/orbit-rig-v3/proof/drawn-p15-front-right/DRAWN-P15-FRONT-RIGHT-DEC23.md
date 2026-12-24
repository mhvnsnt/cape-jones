# p+15 front-right drawn cells (y33.75 / y45 / y56.25)

Pitch halfway between same-yaw p+30/p0 neighbors, generated ONE AT A
TIME serially (1280x1920, magenta), identity-locked to both same-yaw
neighbors each call: y33.75 ← drawn p30-front-right + p0-front-right;
y45 ← spherical anchors cell-y45_0_p+30 + cell-y45_0_p+0;
y56.25 ← drawn p30-right + p0-right. Purple cowl (90,30,90), tan jaw,
solid all-white eyes no pupils, white suit + purple emblem, black cape.
Magenta flood key incl. enclosed pockets (34/85/125 px), palette
correction to cowl (90,30,90), alpha restore, scale interp lock,
unsharp RGB 60x3. Process adapted from drawn-p45-front-right
(process_p15_front_right.py, build_proofs.py).
NO warp/composite/transform. No sheet, no git. No overloads.

## Takes (4 calls)
- y33.75: 3267131a kept first take.
- y45: 05940f2f kept first take.
- y56.25: 867d0836 kept first take (see flag); redraw 5ff84b98
  prompted shallower (refs reversed p0 first) REJECTED — yaw overshoot
  to near-profile; raw/rejected/. First take kept for correct yaw.

## Scale interp lock (target = midpoint same-yaw p+30/p0 bbox)
- y33.75: interp h1116 w434 (p30 h1114 w427 / p0 h1118 w440);
  result h1114 w448 top48 bottom1162, height dev −0.18%, no registration.
- y45: interp h1120 w435 (p30 h1120 w432 / p0 h1120 w438);
  result h1129 w433 top41 bottom1170, height dev +0.80%, no registration.
- y56.25: interp h1095 w390 (p30 h1089 w368 / p0 h1101 w411);
  result h1088 w369 top59 bottom1147, height dev −0.64%, no registration.
Lock = height within ±3% of interp; all in lock, none registered,
no upscale.

## Strip check / honest flags
- Pitch-column strip viewed (3 yaw × p+30|p+15 NEW|p0, true scale):
  y45 reads true halfway (head/legs between neighbors). FLAG y33.75
  and y56.25 pitch reads steep, close to p+30 (head large, feet
  pointing down); yaw strip y33.75 → y45 → y56.25 narrows
  monotonically, no flip, eyes solid white throughout.
- FLAG y56.25 ahash16 identical to its p+30 neighbor (dist 0; pixels
  differ) and y33.75 dist 6 — angle quantization toward p+30.
  Redraw of y56.25 (and possibly y33.75) owed in a later batch;
  owner verdict. Do not count y56.25 as a clean unique pitch step
  until redrawn/verdicted.

## Neighbor ahash16 distances
Pitch (p+30→p+15 / p+15→p0): y33.75 6/24 · y45 14/19 · y56.25 0/19.
Yaw (new cells): y33.75→y45 8 · y45→y56.25 26.
neighbor_identical (ahash pairs) = 1 (audit-p15-front-right.json).

## Gate
gate.py PASS (exit 0) on all 3 cells + both strips + 3 proofs:
cowl mode (90,30,90) delta [0,0,0] all three, semi-transparent purple
0/0/0, sharpness lap 3952.2 / 3289.5 / 3468.0 (floor 400), halo 0.

Cells: assets/cells354-drawn/p15-front-right/ (800x1200 RGBA) ·
Strips/proofs/audit/doc: proof/drawn-p15-front-right/

— Muse Cape
