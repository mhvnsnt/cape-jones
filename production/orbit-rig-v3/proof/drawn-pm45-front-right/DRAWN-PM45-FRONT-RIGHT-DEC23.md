# p-45 front-right drawn cells (y33.75 / y45 / y56.25)

Pitch halfway between same-yaw p-30/p-60 neighbors, generated ONE AT A
TIME serially (1280x1920, magenta), identity-locked same-yaw:
y33.75 ← drawn pm30/pm60-front-right; y45 ← spherical anchors
cell-y45_0_p-30/p-60; y56.25 ← drawn pm30/pm60-right. Purple cowl
(90,30,90), tan jaw, solid all-white eyes no pupils, white suit +
purple emblem, black cape. Magenta flood key incl. enclosed pockets
(19/0/640 px), palette correction to cowl (90,30,90), alpha restore,
scale interp lock, unsharp RGB 60x3. Process adapted from
drawn-p45-front-right + drawn-pm60-front-right registration
(process_pm45_front_right.py, build_proofs.py).
NO warp/composite/transform. No sheet, no git. No overloads; 3/3 kept.

## Takes (6 calls)
- y33.75: 6e7f49d8 REJECTED (pitch snapped to p-60, huge sole;
  raw/rejected/); 9ebc1390 kept.
- y45: 2ebe6115 REJECTED (pitch steep toward p-60, cream suit;
  raw/rejected/); e535f8ae kept (redraw from p-30 anchor steepened).
- y56.25: 7d80249c REJECTED (ahash16 identical to p-60 neighbor;
  raw/rejected/); 98e51014 kept (redraw from p-30 anchor steepened).

## Scale interp lock (target = midpoint same-yaw p-30/p-60 bbox)
- y33.75: interp h1045 w690 top122 bottom1168 (p-30 h1116 w602 /
  p-60 h974 w779); result h1032 w780 top137 bottom1169, height dev
  −1.24%, single-resample-from-raw registration scale 1.0955,
  width capped 780, translation clamp no edge clipping.
- y45: interp h1068 w672 top100 bottom1168 (p-30 h1120 w609 /
  p-60 h1015 w736); result h1068 w672 top100 bottom1168, dev 0.00%,
  translation-only bottom/center alignment, no resample beyond raw.
- y56.25: interp h1105 w731 top52 bottom1158 (p-30 h1105 w695 /
  p-60 h1105 w767); result h1106 w715 top52 bottom1158, dev +0.09%,
  single-resample-from-raw registration scale 1.0564.
Lock = height within ±3% of interp; all in lock.

## Strip check / honest flags
- Pitch-column strip viewed (3 yaw × p-60|p-45 NEW|p-30, true scale):
  sole size and low-angle steepness descend p-60 → p-45 → p-30 and
  head size ascends, monotonic in all three rows; yaw strip
  y33.75 → y45 → y56.25 turns monotonically toward side, no flip,
  eyes solid white throughout.
- FLAG y33.75 width w780 at cap vs interp w690 (+13%, cape spread),
  ahash closer to p-60 (34) than p-30 (50) — pitch reads slightly
  steep of halfway. Owner verdict.
- FLAG y56.25 ahash closer to p-30 (14) than p-60 (27) — pitch
  reads slightly shallow of halfway, sole smaller. Owner verdict.
- y45 balanced: ahash 36/34, exact interp bbox.

## Neighbor ahash16 distances
Pitch (p-60→p-45 / p-45→p-30): y33.75 34/50 · y45 36/34 · y56.25 27/14.
Yaw (new cells): y33.75→y45 29 · y45→y56.25 24. 0 identical
(audit-pm45-front-right.json).

## Gate
gate.py PASS (exit 0) on all 3 cells + both strips + 3 proofs:
cowl modes (90,30,90)/(90,30,90)/(87,29,87) delta [0,0,0]/[0,0,0]/
[3,1,3], semi-transparent purple 0/0/0, sharpness lap
4700.8 / 3430.6 / 4748.2 (floor 400), halo 0.

Cells: assets/cells354-drawn/pm45-front-right/ (800x1200 RGBA) ·
Strips/proofs/audit/doc: proof/drawn-pm45-front-right/

— Muse Cape
