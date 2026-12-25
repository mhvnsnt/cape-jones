# Raw-alpha regen ib-290/291/292/300 — round 1 (4-image cap reached)

Single-panel 800x1200 gens, one at a time, both anchors as refs on solid magenta, inset-padded 94% (752x1128 at 24,36), cowl flattened to RGB(90,30,90) in refs only. Prompt: flat solid cowl exactly RGB(90,30,90), cape pure black no purple tint. ONE magenta key only (R>140,G<90,B>100 -> alpha0). RAW ALPHA LAW: no palette correction/smoothing/resample/warp/flood-key/crossfade/hand-fill on outputs. Gate staged via `python3 gate.py` with asset `.gate.json` sidecar copied next to staged `ib-XXX.png`.

| ib | att | gate | speckle | cowl mode (delta) | margins L/T/R/B | ahash16 A/B | saved | verdict |
|---|---|---|---|---|---|---|---|---|
| 290 | 1 | FAIL | 0.0381 (>0.035) | (86,29,83) [4,1,7] | 45/169/49/70 | 28/20 | no | visually midway, speckle only fail |
| 291 | 1 | PASS | 0.0000 | (84,27,82) [6,3,8] | 61/323/61/208 | 52/48 | no | visual reject: figure height 669px vs anchors 1014/932, scale/registration off |
| 292 | 1 | PASS | 0.0082 | (83,28,99) [7,2,9] | 59/270/60/87 | 18/24 | no | visual reject: purple star/sparkle chest emblem, not purple V (zoom-292-chest.jpg) |
| 300 | 1 | PASS | 0.0032 | (88,27,89) [2,3,1] | 100/79/112/71 | 26/6 | no | visual reject: essentially anchor-B angle, not midway |

Saved: NONE this round. Assets in `assets/inbetween-raw/` unchanged (still GATE FAIL as tasked). Rejects in `rejects/` (ib-290/291/292/300-att1.png + sidecars); strips `strip-XXX-att1.jpg` (A / att1 / B); metrics `qc.json`; refs/gen/staging/process.py in this folder.

Remaining (need next round, 4-image cap exhausted): all four.
Next-attempt notes: 290 retry same recipe (speckle marginal 0.0381; consider full-scale refs for sharpness); 291 add explicit frame-fill scale (~970px tall, head top ~y180, soles ~y1150, not small/distant — as done for 292/300 which landed closer); 292 explicitly "purple V emblem, NOT a star/sparkle"; 300 explicitly midway boot-sole/cape angle, do not copy second reference.

— Muse Cape (raw-alpha regen lane)
