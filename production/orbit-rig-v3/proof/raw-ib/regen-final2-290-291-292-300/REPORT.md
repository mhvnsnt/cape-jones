# Raw-alpha regen ROUND 2 ib-290/291/292/300 (4-image cap reached, 1 attempt each)

Single-panel 800x1200 gens, one at a time, both anchors as FULL-SCALE refs on solid magenta, cowl flattened to RGB(90,30,90) in refs only, cape pure black in prompt. ONE magenta key only (R>140,G<90,B>100 -> alpha0). RAW ALPHA LAW: no palette/smooth/resample/warp/flood/crossfade/hand-fill on outputs. Gate staged via `python3 gate.py` with asset `.gate.json` sidecar. Save rule: GATE PASS + ahash16 dist>2 both anchors + visually midway + scale close to anchors.

| ib | att | gate | speckle | cowl mode (delta) | height vs anchors | margins L/T/R/B | ahash16 A/B | saved | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 290 | 1 | PASS | 0.0134 | (87,30,86) [3,0,4] | 1022 vs 1081/1014 | 24/138/26/40 | 39/25 | YES -> assets/inbetween-raw/ib-290.png (gate re-verified PASS on asset, sha 2c29602a) | visually midway, purple V, full-scale refs fixed speckle (was 0.0381) |
| 291 | 1 | PASS | 0.0088 | (89,27,85) [1,3,5] | 915 vs 1014/932 | 35/239/27/46 | 37/9 | no | visual reject: head y239 = anchor B y236, not target ~180; registration/boot size = B, not midway (scale fixed vs round1 h669, but overshot to B) |
| 292 | 1 | FAIL | 0.0645 (>0.035) | (98,23,103) [8,7,13] B>12 | 847 vs 932/963 | 55/241/10/112 | 22/24 | no | purple V correct now (zoom-292-chest.jpg, no star), midway-ish, but gate FAIL speckle+palette and scale small |
| 300 | 1 | PASS | 0.0000 | (87,29,90) [3,1,0] | 1116 vs 1120/1117 | 82/46/60/38 | 23/1 | no | visual+ahash reject: anchor-B copy again despite explicit midway/do-not-copy-B prompt; dist to B=1 fails >2 |

Saved: ib-290 only. ib-291/292/300 assets unchanged. Rejects in `rejects/` (att1 png + sidecars); strips `strip-XXX-att1.jpg` (A / att1 / B); metrics `qc.json`; refs/gen/staging/process.py in this folder.

Remaining (next round, cap exhausted): 291 (force head ~y180/intermediate boot size, maybe swap ref order so B is first), 292 (V prompt works; need flat-cowl/speckle + larger scale ~950), 300 (B-copy persistent; try ref-order swap / describe A-side features to retain).
No overload encountered; no exact retries.

— Muse Cape (raw-alpha regen lane)
