# p-30 front-left → front drawn fills (y326.25 / y337.5 / y348.75)

Gap y315 front-left 3/4 → y0 front, LOW camera looking up 30°.
Generated ONE AT A TIME (1280x1920, magenta), identity-locked to anchors
cell-y315_0_p-30 + cell-y0_0_p-30 each call. Large arm image-LEFT
consistent with y315 p-30 anchor, shrinking toward equal at y0; no side
flip. Purple cowl, tan jaw, solid white eyes no pupils, white suit +
emblem, black cape, full body fills height. Magenta flood key incl.
enclosed pockets (signature mean r>120 g<12; y348.75 pocket 2px),
palette correction to cowl (90,30,90), alpha restore, scale lock,
unsharp RGB 60x3. Process adapted from proof/drawn-p0-front
(process_pm30_front.py, build_proofs.py). NO warp/composite/transform.
No sheet, no git.

## Takes
- y326.25: 9cadddfe kept (front-left 3/4 toward front, far-eye tiny
  sliver, emblem right of center, large arm image-left).
- y337.5: 9778952a kept (halfway, both eyes visible far smaller,
  emblem right of center closer to center, large arm image-left,
  NOT shrunk — raw bbox h1140, widest of the three).
- y348.75: eb360458 REJECTED (read ~y337.5, near-duplicate/too turned);
  retake 1a33d7e9 kept (nearly front, both eyes wide solid white,
  emblem almost dead center, arms almost equal, large arm image-left
  slightly).

## Scale lock (alpha bbox height, lock 1090-1120; anchors h1120 top48)
- y326.25: h1117 top53 — in lock, no registration
- y337.5: h1140 → registered uniform scale 0.9693 to h1105 top52
- y348.75: h1124 → registered uniform scale 0.9831 to h1105 top52

## Palette deviations (documented in process_pm30_front.py)
- Correct ALL purple components, not p0-front top-2 (y326.25 cowl split
  >2 comps; uncorrected comp became mode (109,38,108), gate FAIL).
- Compression 0.25 not 0.5 (y326.25 src mode dark (69,25,88); 0.5 left
  bright cowl cluster mode delta 19). Final gate cowl modes:
  (99,34,99) delta [9,4,9] / (89,30,89) delta [1,0,1] / (90,30,90) delta 0.

## Strip check / honest flags
- Side progression monotonic correct: large arm image-LEFT at
  y315 → 326.25 → 337.5 → 348.75, shrinking toward equal at y0.
  No flip, eyes solid white throughout, y337.5 not shrunk.
- FLAG angle quantization at start: neighbor ahash16 315→326.25 = 3
  (silhouette close to anchor; head far-eye sliver + wider chest read
  in strip). Owner verdict owed before counting y326.25 clean unique.
- FLAG y348.75 eyes rounder than anchors' angular slits; angle/identity
  otherwise nearly-front correct. Owner verdict.

## Neighbor ahash16 distances
315→326.25: 3 · 326.25→337.5: 19 · 337.5→348.75: 29 · 348.75→0: 15
(see audit-pm30-front.json)

## Gate
gate.py PASS (exit 0) on all 3 cells + proofs + strip: palette delta
above, semi-transparent purple 0/416/291, sharpness
3667.4 / 3982.1 / 3932.7, halo 0/1201px/1263px.

Cells: assets/cells354-drawn/pm30-front/ · Strip/proofs/audit/doc:
proof/drawn-pm30-front/

— Muse Cape
