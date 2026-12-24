# Cape Jones drawn p-60 front-left fills — y281.25 / y292.5 / y303.75

Gap: y270 left profile p-60 to y315 front-left three-quarter p-60 (extreme
low angle, camera far below looking up 60°). Anchors face viewer-right with
cape viewer-left, huge foreground boot sole, small head — fills follow the
p-60 anchors, near arm viewer-left foreground, far arm emerging viewer-right.
Generated ONE AT A TIME, separate media.image_gen calls 1280x1920, identity-locked
passing both anchors cell-y270_0_p-60.png + cell-y315_0_p-60.png each call.
Purple cowl, tan jaw, all-white eyes no pupils, white suit, black cape,
solid magenta background. NO warp/composite/transform.
Process adapted from proof/drawn-pm30-front-left/: magenta flood key
(enclosed pocket px keyed 0 / 0 / 0, mean_g<12 guard), palette correction to
cowl target (90,30,90), alpha restore on cowl/emblem, unsharp RGB 60 x3.
DEVIATION documented: p-60 anchors differ in bbox height (y270 h1120 top48,
y315 h1015 top153, both bottom1168) vs pm30 flat lock, so key/palette run at
raw 1280x1920 and each cell gets ONE LANCZOS resample of the keyed crop to its
anchor-interpolated target height/top (1094/74, 1068/100, 1041/127), x-center
preserved from raw. Uniform scale registration only.
Process: proof/drawn-pm60-front-left/process_pm60_front_left.py
Proofs/audit: proof/drawn-pm60-front-left/build_proofs.py

## Generation / likeness lock
4 calls, 1 reject.
- y281.25 first raw 677bb9b5: REJECTED too turned — chest half-open, both knee
  pads, read ~y292.5 (near-duplicate risk vs halfway cell). Archived
  raw/rejected/reject-y281_25-too-turned-677bb9b5.webp, not used.
- y281.25 raw 36ab1809: near left profile facing viewer-right, chest edge-on
  sliver, one eye, far knee/boot toe peeking viewer-right, cape viewer-left.
  Accepted with flag: line softer than anchors (cell sharpness 1356.8 vs
  3768.4/3849.7 for the other fills, still above gate floor 400) and two small
  cowl-top points. Owner verdict.
- y292.5 raw becc85d6: halfway, chest half-open foreshortened, both
  legs/knee pads, far arm visible. Accepted.
- y303.75 raw 5eade8ca: nearly front-left 3/4, both eyes far narrow,
  emblem sliver. Accepted.
- Strip viewed: identity/palette hold, no pupils, no magenta residue;
  progression reads profile -> near-profile -> halfway -> nearly 3/4 -> anchor,
  cape viewer-left throughout. Honest flag: y281.25 sits close to the y270
  anchor and the jump to y292.5 is the big step (see audit); y292.5/y303.75
  are closer to each other in silhouette, distinguished by chest openness,
  eyes (one vs both), emblem sliver and boot/cape shape.

## Scale lock (anchor-interpolated; anchors y270 h1120 top48, y315 h1015 top153)
- y281.25: bbox [101,74,700,1168], height 1094, top 74.
- y292.5: bbox [23,100,775,1168], height 1068, top 100.
- y303.75: bbox [58,127,742,1168], height 1041, top 127.

## Audit (ahash16)
Neighbor distances y270->281.25->292.5->303.75->y315: 7, 60, 13, 18 — all >= 5,
no neighbor near-duplicate by ahash16. Dist-from-y270 7/65/64/68 NOT monotonic
(y292.5 silhouette already near y315 width) — flagged, owner verdict on angle read.

## Outputs
- assets/cells354-drawn/pm60-front-left/cell-y281_25_p-60.png (+ .gate.json) sha b985b346874a…
- assets/cells354-drawn/pm60-front-left/cell-y292_5_p-60.png (+ .gate.json) sha 8a94a0b295dc…
- assets/cells354-drawn/pm60-front-left/cell-y303_75_p-60.png (+ .gate.json) sha b03b58cc27ad…
- proof/drawn-pm60-front-left/strip-pm60-left-to-front-left.png (+ .gate.json)
- proof/drawn-pm60-front-left/proof-cell-y*_p-60.png individual proofs (+ sidecars)
- proof/drawn-pm60-front-left/audit-pm60-front-left.json
- proof/drawn-pm60-front-left/palette-correction.json
- proof/drawn-pm60-front-left/raw/ (3 accepted raw generations + rejected/)
No clean sheet, no git push per parent direction.

Gate: gate.py on 3 cells + strip + 3 proofs = GATE PASS (exit 0; cowl modes
(90,30,90) all three delta 0, cell sharpness 1356.8/3768.4/3849.7, strip 3667.9,
semi-transparent purple 991/1125/904 post-resize edge px, halo <=0.32%).
— Muse Cape
