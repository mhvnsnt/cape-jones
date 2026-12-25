# Raw-alpha regen ROUND 3 ib-291/292/300 (4 calls total, cap reached)

Single-panel 800x1200 gens. Ref order swapped (B first, A second) for 291/300 att1; 292 A,B with flat muted cowl RGB(90,30,90) green=30 + larger scale. Anchor refs solid magenta, cowl flattened RGB(90,30,90) refs only, cape pure black, full-scale. ONE magenta key (R>140,G<90,B>100 -> alpha0). RAW ALPHA LAW: no palette/smooth/resample/warp/flood/crossfade/hand-fill. Gate staged `python3 gate.py` + `.gate.json` sidecar. Save ONLY GATE PASS + ahash16 dist>2 both + visually midway + registration midway.

| ib | att | gate | speckle | cowl mode (delta) | height vs anchors | margins L/T/R/B | ahash16 A/B | saved | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 291 | 1 (B,A) | PASS | 0.0096 | (89,32,90) [1,2,0] | 1008 vs 1014/932, head y155 vs A143/B236 (mid ~190) | 38/155/66/37 | 21/29 | no | boots/head-size/torso intermediate, but registration overshot toward A (round 2 overshot to B); not registration-midway |
| 292 | 1 (A,B) | PASS | 0.0200 | (90,30,89) [0,0,1] | 920 vs 932/963, head y228 vs 236/198 | 50/228/44/52 | 12/18 | YES -> assets/inbetween-raw/ib-292.png (gate re-verified PASS on asset, sha a603584b) | visually midway, purple V not star, flat cowl fixed (was speckle 0.0645, delta13, h847) |
| 300 | 1 (B,A) | PASS | 0.0008 | (88,33,88) [2,3,2] | 1116 vs 1120/1117 | 82/46/94/38 | 22/0 | no | anchor-B copy again despite swap; ahash B=0, bbox = B |
| 300 | 2 (A,B, A-dominant) | PASS | 0.0031 | (88,38,92) [2,8,2] | 1120 vs 1120/1117 | 86/44/96/36 | 3/23 | no | swung to A-side: flat slipper sole/narrow cape ~1/4 toward B, not visually midway |

Saved: ib-292 only. ib-291/300 assets unchanged. Rejects in `rejects/` (png + sidecars); strips `strip-XXX-attN.jpg` (A / att / B); `zoom-292-chest.jpg`; metrics `qc.json`; refs/gen/staging/process.py in this folder.
Next round: 291 needs head ~y190/h~973 (between att1 A-overshoot and round2 B-overshoot); 300 copies whichever anchor geometry is emphasized — needs a tactic that forces true intermediate sole angle (~30deg) without naming either anchor as base. No overload; no exact retries.

— Muse Cape (raw-alpha regen lane)
