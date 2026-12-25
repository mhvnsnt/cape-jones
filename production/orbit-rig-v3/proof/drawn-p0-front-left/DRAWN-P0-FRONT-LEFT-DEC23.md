# Cape Jones drawn p+0 front-left fills — y281.25 / y292.5 / y303.75

Gap: y270 left profile p+0 to y315 front-left three-quarter p+0 (eye-level).
Generated ONE AT A TIME, separate media.image_gen calls 1280x1920, identity-locked
passing both anchors cell-y270_0_p+0.png + cell-y315_0_p+0.png each call.
Purple cowl, tan jaw, all-white eyes no pupils, white suit + purple emblem,
black cape, solid magenta background. NO warp/composite/transform.
Process adapted from proof/drawn-p30-front-left/: magenta flood key
(0 enclosed pocket px keyed in all three), palette correction to cowl
target (90,30,90), alpha restore on cowl/emblem, 800x1200, unsharp RGB 60 x3.
Process: proof/drawn-p0-front-left/process_p0_front_left.py
Proofs/audit: proof/drawn-p0-front-left/build_proofs.py

## Generation / likeness lock
- y281.25 raw 2cc0e9fc: near left profile turned toward viewer, one eye,
  emblem sliver, far arm emerging. Accepted.
- y292.5 first raw 6bd75038: REJECTED — near-duplicate of y281.25
  (neighbor ahash16 dist 2 < 5). Redraw 6f8d4520: halfway, both pecs,
  foreshortened emblem, far-eye sliver, far arm/leg visible. Accepted.
- y303.75 raw da998c1f: nearly front-left 3/4, both eyes far narrow. Accepted.
  Redraw attempts rejected: d4bed305 near-duplicate of y315 anchor (dist 3 < 5);
  b33ebf71 regressed narrow (dist-from-y270 8).
- Strip viewed: identity/palette hold, no pupils, no drift; progression
  reads left-to-right profile -> 3/4.

## Scale lock (alpha bbox height 1090-1120; anchors h1120 top48)
- y281.25: bbox [263,56,551,1161], height 1105, top 56 — in lock, no registration.
- y292.5: bbox [198,53,601,1164], height 1111, top 53 — in lock, no registration.
- y303.75: bbox [220,54,581,1161], height 1107, top 54 — in lock, no registration.

## Audit (ahash16)
Neighbor distances y270->281.25->292.5->303.75->y315: 7, 22, 5, 17 — all >= 5,
no neighbor near-duplicate in final set.
FLAG: steps uneven (angle quantization); 292.5->303.75 step is small (5) and
dist-from-y270 7/29/26/41 is slightly non-monotonic at 292.5/303.75 —
owner verdict on whether the middle step reads distinct enough.

## Outputs
- assets/cells354-drawn/p0-front-left/cell-y281_25_p+0.png (+ .gate.json) sha 6b5384169dca…
- assets/cells354-drawn/p0-front-left/cell-y292_5_p+0.png (+ .gate.json) sha 063b3cc70779…
- assets/cells354-drawn/p0-front-left/cell-y303_75_p+0.png (+ .gate.json) sha c461c3202f29…
- proof/drawn-p0-front-left/strip-p0-left-to-front-left.png (+ .gate.json)
- proof/drawn-p0-front-left/proof-cell-y*_p+0.png individual proofs (+ sidecars)
- proof/drawn-p0-front-left/audit-p0-front-left.json
- proof/drawn-p0-front-left/palette-correction.json
No clean sheet, no git push per parent direction.

Gate: gate.py on 3 cells + strip + 3 proofs = GATE PASS (exit 0; cowl modes
(90,30,90) all three delta 0, cell sharpness 1888.6/2692.9/2609.1, strip 3320.4,
semi-transparent purple 0, halo 0).
— Muse Cape
