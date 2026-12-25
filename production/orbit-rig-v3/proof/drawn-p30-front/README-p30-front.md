# p+30 front-left → front drawn fills (y326.25 / y337.5 / y348.75)

Side-flip redraw Dec 23: y326.25 + y348.75 regenerated ONE AT A TIME
(1280x1920), identity-locked to y315/y0 p+30 anchors + correct y337.5
neighbor + approved front y0 p+0 each call, prompt explicit: large
muscular arm image RIGHT, smaller arm image left, turned slightly to
his left toward camera, emblem slightly left of center. Flipped
originals archived `assets/superseded-do-not-use/side-flip-p30-front/`.
y337.5 correct, untouched. Magenta flood key incl. enclosed pockets
(signature mean r>120 g<12), palette correction to cowl (90,30,90),
alpha restore, 800x1200, unsharp RGB 60x3. NO warp/composite/transform.
Scripts: process_p30_front.py, build_proofs.py. No sheet, no git.

## Takes
- y326.25: 561dd8fc kept (front-left 3/4 toward front, large arm
  image-right, emblem left of center).
- y348.75: 0d583cbd rejected (too turned), aa96e6a3 rejected (too
  turned + eye marks), 2db63ef9 kept (both eyes wide solid white,
  large arm image-right).

## Scale lock (alpha bbox height, lock 1090-1120; anchors h1120 top48)
- y326.25: h1116 top49 — in lock, no registration
- y337.5: h1099 top56 — in lock, untouched
- y348.75: h1100 top56 — in lock, no registration

## Strip check / honest flags
- Side progression now MONOTONIC correct: large arm image-RIGHT at
  y315 → 326.25 → 337.5 → 348.75, shrinking toward equal at y0.
  No flip anywhere in strip.
- FLAG angle quantization: steps uneven. y326.25 close to y315
  (ahash16 neighbor dist 4); y348.75 body reads close to y337.5
  (ahash16 neighbor dist 0, head/eyes more frontal) and turn still
  stronger than ideal ~11° nearly-front, so 348.75→y0 jump is large
  (dist 33). Owner verdict / further y348.75 regen recommended before
  counting it a clean nearly-front cell.

## Neighbor ahash16 distances
315→326.25: 4 · 326.25→337.5: 11 · 337.5→348.75: 0 · 348.75→0: 33
(see audit-p30-front.json)

## Gate
gate.py PASS (exit 0) on all 3 cells + redrawn proofs + strip:
palette cowl mode (90,30,90) delta 0, semi-transparent purple 0,
sharpness 3079.9 / 3067.0 / 4318.3, halo 0.

— Muse Cape
