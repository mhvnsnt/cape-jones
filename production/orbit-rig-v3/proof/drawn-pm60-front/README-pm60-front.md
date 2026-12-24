# p-60 front-left → front drawn fills (y326.25 / y337.5 / y348.75)

Gap y315 front-left 3/4 → y0 front, EXTREME LOW camera looking up 60°
(huge boot soles foreground, head small/far). Generated ONE AT A TIME
(1280x1920, magenta), identity-locked to anchors
cell-y315_0_p-60 + cell-y0_0_p-60 each call. Large arm + huge sole
image-LEFT consistent with y315 p-60 anchor, shrinking toward equal at
y0; no side flip. Purple cowl, tan jaw, solid white eyes no pupils,
white suit + emblem, black cape. Magenta flood key incl. enclosed
pockets (signature mean r>120 g<12; pocket px 3558/28/100 — y326.25
pocket is the enclosed cape/leg magenta region), palette correction to
cowl (90,30,90), alpha restore, scale lock (below), unsharp RGB 60x3.
Process adapted from proof/drawn-pm30-front (process_pm60_front.py,
build_proofs.py). NO warp/composite/transform. No sheet, no git.

## Takes
- y326.25: 9bd6475f kept (3/4 toward front, far-eye tiny sliver, far
  arm emerging, right boot still profile, large arm/sole image-left).
- y337.5: a55f5dd0 kept (halfway, both eyes visible far smaller,
  right sole diagonal oval, large arm/sole image-left, NOT shrunk).
- y348.75: ce087f07 REJECTED (read ~y337.5, near-duplicate/too
  turned; kept raw/rejected/); retake 312934d9 kept (nearly front,
  both soles frontal, arms almost equal, large arm/sole image-left
  slightly).

## Scale lock (ADAPTED from pm30 — anchors differ)
p-60 anchors share width/bottom but not height: y315 bbox
(32,153,768,1168) h1015 w736; y0 (32,236,768,1168) h932 w736. Lock =
width 720-752 + bottom 1155-1180 (NOT pm30 height 1090-1120);
uniform registration to w736/bottom1168 only if outside, no upscale
>1.02 (reject instead). Results:
- y326.25: h1044 w748 top117 bottom1161 — in lock, no registration
- y337.5: h1108 w772 → registered uniform 0.9534 to h1056 w736
  top112 bottom1168
- y348.75: h923 w731 top235 bottom1158 — in lock, no registration;
  height matches y0 anchor h932 (correct near-front foreshortening,
  NOT shrink: width full 731 vs anchor 736)

## Strip check / honest flags
- Side progression monotonic correct: large arm + huge sole
  image-LEFT at y315 → 326.25 → 337.5 → 348.75, equalizing at y0.
  No flip, eyes solid white throughout, no cell shrunk by width.
- FLAG angle quantization at end: neighbor ahash16 348.75→0 = 3
  (silhouette very close to y0 anchor; sole splay/cape/buckle differ
  in strip). Owner verdict owed before counting y348.75 clean unique.
- FLAG height step 337.5 (h1056 top112) → 348.75 (h923 top235)
  mirrors the anchors' own h1015→932 drop but lands in one step.
- FLAG y326.25 step from anchor is large (ahash16 44; chest already
  fairly frontal, head/right boot still 3/4/profile). Owner verdict.

## Neighbor ahash16 distances
315→326.25: 44 · 326.25→337.5: 24 · 337.5→348.75: 35 · 348.75→0: 3
(see audit-pm60-front.json; 0 identical)

## Gate
gate.py PASS (exit 0) on all 3 cells + proofs + strip: cowl mode
(90,30,90) delta [0,0,0] all three, semi-transparent purple
0/496/0, sharpness 2588.8 / 5051.9 / 4007.3, halo 0/1263px/0.

Cells: assets/cells354-drawn/pm60-front/ · Strip/proofs/audit/doc:
proof/drawn-pm60-front/

— Muse Cape
