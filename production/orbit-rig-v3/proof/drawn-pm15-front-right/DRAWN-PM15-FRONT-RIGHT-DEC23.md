# p-15 front-right drawn cells (y33.75 / y45 / y56.25)

Pitch halfway between same-yaw p0/p-30 neighbors (camera below looking
up 15°), generated ONE AT A TIME serially (1280x1920, magenta),
identity-locked to both same-yaw neighbors each call: y33.75 ← drawn
p0-front-right + pm30-front-right; y45 ← spherical anchors
cell-y45_0_p+0 + cell-y45_0_p-30; y56.25 ← drawn p0-right +
pm30-right. Purple cowl (90,30,90), tan jaw, solid all-white eyes no
pupils, white suit + purple emblem, black cape. Magenta flood key
incl. enclosed pockets (4/109/208 px), palette correction to cowl
(90,30,90), alpha restore, scale interp lock, unsharp RGB 60x3.
Process adapted from drawn-p15-front-right
(process_pm15_front_right.py, build_proofs.py).
NO warp/composite/transform. No sheet, no git. No overloads.

## Takes (4 calls)
- y33.75: first take 39847a86 REJECTED (near-arm viewer-left, side-flip
  vs y45/y56.25; raw/rejected/); redraw 879fc055 (refs reversed p-30
  first, near-arm viewer-right) kept.
- y45: a45889c7 kept first take.
- y56.25: c36c3c20 kept first take.
Orientation locked near-arm viewer-right matching the p-30 row; p0
anchors are near-arm viewer-left, so the pitch strip flips at the p0
boundary — anchor convention mismatch, flagged for owner verdict.

## Scale interp lock (target = midpoint same-yaw p0/p-30 bbox)
- y33.75: interp h1117 w521 (p0 h1118 w440 / p-30 h1116 w602);
  result h1116 w604 top52 bottom1168, height dev −0.09%, no registration.
- y45: interp h1120 w524 (p0 h1120 w438 / p-30 h1120 w609);
  result h1110 w602 top56 bottom1166, height dev −0.89%, no registration.
- y56.25: interp h1103 w553 (p0 h1101 w411 / p-30 h1105 w695);
  result h1102 w694 top55 bottom1157, height dev −0.09%, no registration.
Lock = height within ±3% of interp; all in lock, none registered,
no upscale. Widths match p-30 widths (cape spread), reported not locked.

## Strip check / honest flags
- Pitch-column strip viewed (3 yaw × p0|p-15 NEW|p-30, true scale):
  identity/costume hold, eyes solid white, no flip within the new trio,
  yaw narrows y33.75 → y45 → y56.25.
- FLAG pitch quantization toward p-30: new cells read close to p-30
  (head small, boots large), not true halfway. ahash16 p-15 vs p-30
  dist 0/0/1 (y33.75/y45 identical ahash16, pixels differ); vs p0
  49/53/60 (inflated by anchor side-flip). Yaw dist y33.75→y45 = 1,
  y45→y56.25 = 19. Redraw owed in a later batch; owner verdict.
  Do not count as clean unique pitch steps until redrawn/verdicted.

## Neighbor ahash16 distances
Pitch (p0→p-15 / p-15→p-30): y33.75 49/0 · y45 53/0 · y56.25 60/1.
Yaw (new cells): y33.75→y45 1 · y45→y56.25 19.
neighbor_identical (ahash pairs) = 2 (audit-pm15-front-right.json).

## Gate
gate.py PASS (exit 0) on all 3 cells + both strips + 3 proofs:
cowl mode (90,30,90) delta [0,0,0] all three, semi-transparent purple
0/0/0, sharpness lap 4318.9 / 2406.6 / 4582.8 (floor 400), halo 0.
Palette before modes (89,29,86)/(73,23,88)/(103,27,101) → after
(90,30,90) all three (palette-correction.json).

Cells: assets/cells354-drawn/pm15-front-right/ (800x1200 RGBA) ·
Strips/proofs/audit/doc: proof/drawn-pm15-front-right/

— Muse Cape
