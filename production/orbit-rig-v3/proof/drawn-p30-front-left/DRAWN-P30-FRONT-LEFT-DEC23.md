# Cape Jones drawn p+30 front-left fills — y281.25 / y292.5 / y303.75

Gap: y270 left profile p+30 to y315 front-left three-quarter p+30 (slightly high angle).
Generated ONE AT A TIME, separate media.image_gen calls 1280x1920, identity-locked
passing both anchors plus approved front cell-y0_0_p+0.png each call.
NO warp/composite/transform. Solid magenta background keyed by flood fill
(enclosed pockets: signature mean r>120, g<12; 0 pocket px keyed in all three —
flood reached enclosed areas), palette correction to cowl target (90,30,90),
alpha restore on cowl/emblem, 800x1200, unsharp RGB 60 x3.
Process: proof/drawn-p30-front-left/process_p30_front_left.py
(adapted from proof/drawn-p30-back-left/ scripts).
Proofs/audit: proof/drawn-p30-front-left/build_proofs.py

## Generation / likeness lock
- y281.25 raw b203d54d: near left profile just turning toward viewer, one eye. Accepted.
- y292.5 first raw a6ff6e91: REJECTED — overshot to full three-quarter, near y315 clone.
  Redraw 218b00e2: halfway profile-to-3/4, narrower, one eye, far arm peeking. Accepted.
- y303.75 raw 11249a25: nearly front-left 3/4, both eyes, far eye narrow. Accepted.
- Pre-existing raw files in raw/ from an earlier lane were not used.

## Scale lock (alpha bbox height 1090-1120; anchors h1120 top48)
- y281.25: bbox [257,57,542,1160], height 1103, top 57 — in lock, no registration.
- y292.5: bbox [240,54,595,1147], height 1093, top 54 — in lock, no registration.
- y303.75: bbox [187,52,686,1162], height 1110, top 52 — in lock, no registration.

## Audit (ahash16)
Neighbor distances y270->281.25->292.5->303.75->y315: 1, 23, 28, 2.
No neighbor-identical. FLAG: end steps are very close to anchors (dist 1 and 2)
while middle steps jump 23/28 — progression is monotonic in strip but uneven;
owner verdict on whether y281.25/y303.75 read distinct enough from anchors.
Magenta-like opaque fringe px after key/despill/unsharp: 303 / 106 / 680
(small edge components, largest 39/14/55 px; no enclosed pockets in strip).

## Outputs
- assets/cells354-drawn/p30-front-left/cell-y281_25_p+30.png (+ .gate.json)
- assets/cells354-drawn/p30-front-left/cell-y292_5_p+30.png (+ .gate.json)
- assets/cells354-drawn/p30-front-left/cell-y303_75_p+30.png (+ .gate.json)
- proof/drawn-p30-front-left/strip-p30-left-to-front-left.png (+ .gate.json)
- proof/drawn-p30-front-left/proof-cell-y*_p+30.png individual proofs (+ sidecars)
- proof/drawn-p30-front-left/audit-p30-front-left.json
- proof/drawn-p30-front-left/palette-correction.json
No clean sheet, no git push per parent direction.

— Muse Cape

Gate: gate.py on 3 cells + strip = GATE PASS (cowl modes (90,30,90)/(90,30,90)/(91,30,91),
sharpness 1636.8/2063.7/4134.8/strip 3719.7, semi-transparent purple 0, halo 0).
— Muse Cape

## y281.25 REDRAW (Dec 23, near-duplicate fix)
Prior y281.25 was ahash dist 1 from y270 profile anchor — archived to
assets/superseded-do-not-use/near-dup-y281_25-p30/ (cell + gate sidecar,
sha 57338358…). ONE new media.image_gen 1280x1920 (raw defaa272),
identity-locked to y270 anchor + y292.5 neighbor + approved front
cell-y0_0_p+0.png: left profile turned noticeably toward viewer,
halfway y270->y292.5, chest emblem sliver clearly visible, far
shoulder/arm just emerging, one all-white eye, tan jaw profile,
purple cowl / white suit / black cape, solid magenta bg, full body.
Process: proof/drawn-p30-front-left/process_redraw_y281_25.py —
magenta flood key (0 enclosed pocket px), palette correction to
(90,30,90) [after mode (89,29,89)], alpha bbox [249,50,588,1164]
h1114 top50 in scale lock 1090-1120, no registration, unsharp RGB 60 x3.
New cell sha256 8711a02c2a3e10e5d5332a1b4a2c22fe2340bb530419c5ed1510d83e7ddf7504.
Audit after rebuild: neighbor dist 12, 16, 28, 2 (y270->281.25 = 12 > 8
target, was 1); dist-from-y270 12/24/44/44 monotonic. y292.5/y303.75
unchanged; y303.75 still dist 2 from y315 (pre-existing, owner verdict).
Strip/proofs/audit rebuilt; gate.py on 3 cells + strip + y281 proof =
GATE PASS (y281 cowl (89,29,89), sharpness 3348.3, semi purple 0, halo 0).
No clean sheet, no git per parent direction. Owner verdict on angle read.
— Muse Cape
