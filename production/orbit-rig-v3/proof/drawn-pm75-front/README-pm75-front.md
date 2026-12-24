# p-75 front-left → front drawn fills (y326.25 / y337.5 / y348.75)

Gap y315 front-left → y0 front, EXTREME worm's-eye camera below looking
up 75° (huge pale soles foreground, head small/far). Generated ONE AT A
TIME serially (1280x1920, magenta), identity-locked to anchors
cell-y315_0_p-75 + cell-y0_0_p-75 passed each call (kept takes used
edit-first-image y0 phrasing with y315 identity/scale ref,
pm75-front-right precedent). Near side image-LEFT, shrinking toward
equal at y0; no side flip. Purple cowl, tan jaw, solid all-white eyes
no pupils, white suit + subtle emblem, black cape. Magenta flood key
incl. enclosed pockets (signature mean r>120 g<12; pocket px 1/1/0),
palette correction to cowl (90,30,90), alpha restore, scale lock
(below), unsharp RGB 60x3. Process adapted from proof/drawn-pm60-front
(process_pm75_front.py, build_proofs.py). NO warp/composite/transform.
No sheet, no git. No overloads; nothing missing (3/3).

## Takes
- y326.25: 4565d19d + 4e485fb3 REJECTED (snapped leaning full 3/4,
  head pushed right, emblem exaggerated; raw/rejected/); 509ef858 kept
  (upright, near arm+sole image-LEFT larger, far sole diagonal oval,
  far eye smaller, emblem right of center).
- y337.5: b24d4c37 REJECTED (turn too close to y326.25); 58b43826 kept
  (mostly frontal, both soles broad, image-left slightly larger).
- y348.75: dfbf93cf REJECTED (read more turned than y337.5);
  3edad142 kept (nearly straight front, faint turn, soles near-equal).

## Scale lock (ADAPTED — anchors vary in every dimension)
y315 bbox (21,235,779,1125) h890 w758; y0 (72,205,727,995) h790 w655.
Interpolated targets t=.25/.5/.75: h865/840/815, w732/707/681,
bottom 1093/1060/1028. Lock = height within ±3% of interp; uniform
registration to target height/bottom/centered only if outside, no
upscale >1.02. Results:
- y326.25: h876 w759 top254 bottom1130 (+1.27% h) — in lock, no reg.
- y337.5: h941 w763 (+12.02%) → registered uniform 0.8927 to
  h840 w681 top220 bottom1060.
- y348.75: h792 w744 top204 bottom996 (−2.82% h) — in lock, no reg.

## Strip check / honest flags
- Strip viewed: turn progression y326.25 (near-left, far sole
  diagonal) → y337.5 (mostly frontal) → y348.75 (near-front) → y0
  front; heights 890→876→840→792→790 and bottoms
  1125→1130→1060→996→995 descend/rise monotonic (326 bottom +5).
  No flip, eyes solid white throughout, no cell shrunk.
- FLAG anchor: y315 p-75 itself reads near-front (not 3/4) and large,
  so turn increases anchor→y326.25 before decreasing to front; fills
  are the true-yaw progression. Owner verdict.
- FLAG widths 758→759→681→744→655 non-monotonic: y348.75 cape spread
  w744 vs interp w681 (height in lock). Owner verdict.
- FLAG neighbor ahash16 348.75→0 = 5 (silhouette close to y0 anchor;
  cape/sole splay and scale differ in strip). Owner verdict before
  counting y348.75 clean unique.

## Neighbor ahash16 distances
315→326.25: 11 · 326.25→337.5: 15 · 337.5→348.75: 21 · 348.75→0: 5
(see audit-pm75-front.json; 0 identical; dist from y315: 11/20/35/36)

## Gate
First gate run FAIL y348.75 palette delta [9,5,13] (despill edge px
(66,6,66) dominated process mode; pm75-right precedent) — fixed by
measuring cowl mode on eroded interior, rerun from raw.
gate.py PASS (exit 0) on all 3 cells + proofs + strip: cowl mode
(90,30,90) delta [0,0,0] all three, semi-transparent purple
0/654/0, sharpness 4345.1 / 4495.0 / 3815.9, halo 0/890px/0.

Cells: assets/cells354-drawn/pm75-front/ · Strip/proofs/audit/doc:
proof/drawn-pm75-front/

— Muse Cape
