# Raw-alpha regen ib-306/307/325/327

Single-panel 800x1200 gens, one at a time (4 image calls this response, cap reached).
Refs: both anchors on solid magenta, 94% inset (752x1128 @24,36), cowl flattened
to RGB(90,30,90) IN REFS ONLY, cape dark purple-tint flattened to pure black in
refs only. ONE magenta key only (R>140,G<90,B>100 -> alpha0). RAW ALPHA LAW: no
palette correction/smoothing/resample/warp/flood-key/crossfade/hand-fill on outputs.
Gate staged via python3 gate.py with asset .gate.json sidecar copied next to staged
ib-XXX.png. ahash16 = composite (40,40,50), L, 16x16, bit>mean. Visual strip
strip-A-att1-B.jpg (rows 306/307/325/327, cols anchor A / att1 / anchor B).

| ib | target | att | gate | cowl mode (delta) | speckle | sharp | margins L/T/R/B | ahash A/B | saved |
|---|---|---|---|---|---|---|---|---|---|
| 306 | y163.125 p-60 | 1 | PASS | (84,32,86) [6,2,4] | 0.0000 | 594.8 | 58/91/60/81 | 28/26 | YES |
| 307 | y174.375 p-60 | 1 | PASS | (91,34,87) [1,4,3] | 0.0000 | 471.2 | 67/87/67/173 | 34/32 | NO visual reject |
| 325 | y5.625 p-75 | 1 | FAIL | (108,32,105) [18,2,15] | 0.0482 | 1299.1 | 74/223/82/207 | 9/8 | NO |
| 327 | y28.125 p-75 | 1 | PASS | (88,28,87) [2,2,3] | 0.0078 | 1604.3 | 45/216/36/183 | 13/10 | YES |

- ib-306 SAVED assets/inbetween-raw/ib-306.png sha256 8aa167eb3e624e417becfa35c21640d68be4ebe971dce7cbfbcb9a2d13227301; visually midway (cape/boot angles between anchors), h1028 vs anchors ~1115. Final gate on saved asset: PASS.
- ib-307 att1 GATE PASS but VISUAL REJECT (rejects/ib-307-att1.png): figure shrunk, h940 vs anchors h1112 (84.5%), bottom margin 173 vs anchor ~33; scale/registration pop. Existing asset untouched (still palette (40,31,41)+speckle 0.0776 FAIL). Remaining: 1 fresh attempt, full-scale refs (no inset) + explicit larger-figure/full-height prompt.
- ib-325 att1 GATE FAIL (rejects/ib-325-att1.png): cowl too bright (108,32,105) + speckle 0.0482; visually midway, scale good (h770 vs 790/819). Existing asset untouched (still palette delta B16 + speckle 0.0650 FAIL). Remaining: 1 fresh attempt, darker/flatter cowl emphasis (deep plum, no bright purple, no texture).
- ib-327 SAVED assets/inbetween-raw/ib-327.png sha256 ef3ca3ddb35fd1a3fe79d5bb90213ecea6ea95c8949ea686273defe3f9c077aa; visually midway, h801 vs anchors 870/859. Final gate on saved asset: PASS.

Saved 2/4. Remaining attempts needed: ib-307 x1, ib-325 x1 (4-call cap reached this response).
Sidecars in assets/inbetween-raw/ unchanged. Rejects/staging/refs/gen/process.py/qc.json in this dir.
— Muse Cape (raw-alpha regen lane)
