# Cape Jones drawn p-30 front-left fills — y281.25 / y292.5 / y303.75

Gap: y270 left profile p-30 to y315 front-left three-quarter p-30 (low angle,
camera below looking up 30°). Anchors face viewer-right with cape viewer-left
(mirrored vs the p+0 row) — fills follow the p-30 anchors, near arm
viewer-left foreground, far arm emerging viewer-right.
Generated ONE AT A TIME, separate media.image_gen calls 1280x1920, identity-locked
passing both anchors cell-y270_0_p-30.png + cell-y315_0_p-30.png each call.
Purple cowl, tan jaw, all-white eyes no pupils, white suit, black cape,
solid magenta background. NO warp/composite/transform.
Process adapted from proof/drawn-p0-front-left/: magenta flood key
(enclosed pocket px keyed 0 / 4497 / 0; y292.5 pocket is enclosed background
between legs/cape, mean_g<12 guard), palette correction to cowl
target (90,30,90), alpha restore on cowl/emblem, 800x1200, unsharp RGB 60 x3.
Process: proof/drawn-pm30-front-left/process_pm30_front_left.py
Proofs/audit: proof/drawn-pm30-front-left/build_proofs.py

## Generation / likeness lock
3 calls, 0 rejects.
- y281.25 raw dfd509d2: near left profile facing viewer-right turned toward
  viewer, one eye, far arm/fist emerging viewer-right, far boot emerging. Accepted.
- y292.5 raw e4b02ff2: halfway, chest half-open foreshortened, far-eye sliver,
  both legs/knee pads, far arm visible. Accepted.
- y303.75 raw fc283c65: nearly front-left 3/4, both eyes far narrow,
  emblem sliver. Accepted.
- Strip viewed: identity/palette hold, no pupils, no magenta residue, no drift;
  progression reads left-to-right profile -> 3/4, cape viewer-left throughout.

## Scale lock (alpha bbox height 1090-1120; anchors h1120 top48)
- y281.25: bbox [161,52,550,1167], height 1115, top 52 — in lock, no registration.
- y292.5: bbox [112,51,622,1165], height 1114, top 51 — in lock, no registration.
- y303.75: bbox [120,50,666,1169], height 1119, top 50 — in lock, no registration.

## Audit (ahash16)
Neighbor distances y270->281.25->292.5->303.75->y315: 16, 12, 24, 16 — all >= 5,
no neighbor near-duplicate. Dist-from-y270 16/26/50/62 monotonic.
Owner verdict on angle read.

## Outputs
- assets/cells354-drawn/pm30-front-left/cell-y281_25_p-30.png (+ .gate.json) sha 7751129142f0…
- assets/cells354-drawn/pm30-front-left/cell-y292_5_p-30.png (+ .gate.json) sha f6d092753c06…
- assets/cells354-drawn/pm30-front-left/cell-y303_75_p-30.png (+ .gate.json) sha c31836789b7a…
- proof/drawn-pm30-front-left/strip-pm30-left-to-front-left.png (+ .gate.json)
- proof/drawn-pm30-front-left/proof-cell-y*_p-30.png individual proofs (+ sidecars)
- proof/drawn-pm30-front-left/audit-pm30-front-left.json
- proof/drawn-pm30-front-left/palette-correction.json
- proof/drawn-pm30-front-left/raw/ (3 raw generations)
No clean sheet, no git push per parent direction.

Gate: gate.py on 3 cells + strip + 3 proofs = GATE PASS (exit 0; cowl modes
(90,30,90) all three delta 0, cell sharpness 1379.6/1883.4/2791.4, strip 3406.8,
semi-transparent purple 0, halo 0).
— Muse Cape
