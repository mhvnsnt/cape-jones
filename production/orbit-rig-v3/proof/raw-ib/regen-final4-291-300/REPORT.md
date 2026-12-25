# Raw-alpha regen ROUND 4 ib-291/300 ONLY (2 attempts each, cap reached)

Single-panel 800x1200. Att1 tactic (a) ONE anchor A ref only + rotate exactly halfway toward described B. Att2 tactic (b) both refs, geometric intermediates only, no base named. Refs magenta, cowl flattened RGB(90,30,90) green=30 refs only, cape pure black. ONE magenta key (R>140,G<90,B>100 -> alpha0). RAW ALPHA LAW: no palette/smooth/resample/warp/flood/crossfade/hand-fill. Gate staged gate.py + sidecar. Save ONLY GATE PASS + ahash dist>2 both + visually midway registration.

| ib | att/tactic | gate | speckle | cowl (delta) | head-y / height | margins L/T/R/B | ahash A/B | saved | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 291 | 1 (a) | PASS | 0.0195 | (91,26,87) [1,4,3] | 218 / 887 (target ~190/~973; anchors 143/1014, 236/932) | 67/218/67/95 | 25/27 | no | true intermediate sole/cape/torso but figure shrunk: head too low, height below both anchors, feet y1105 |
| 300 | 1 (a) | FAIL sharpness lap131<400 | 0.0027 | (87,33,81) [3,3,9] | 48 / 1116, w672 (anchors w616/624) | 64/48/64/36 | 9/19 | no | sole ~20-25deg intermediate direction, but blurry + cape too wide |
| 291 | 2 (b) | PASS | 0.0026 | (90,29,86) [0,1,4] | 238 / 929 | 32/238/34/33 | 39/1 | no | anchor-B copy |
| 300 | 2 (b) | PASS | 0.0028 | (88,34,86) [2,4,4] | 46 / 1097, w702 | 47/46/51/57 | 29/7 | no | B-side sole ~50deg, cape too wide, not midway |

Saved: NONE. Assets ib-291/ib-300 unchanged. Rejects (png+sidecars) in rejects/, strips strip-XXX-attN.jpg (A/att/B), qc.json, refs/gen/staging/process.py here.
Learning: tactic (a) single-anchor DID break anchor-copying on both (intermediate geometry both att1) but drifted scale/sharpness; tactic (b) both-refs reverted to B-copy both times. Next round: stay single-anchor (a), counter-drift: 291 prompt figure LARGER/taller (head up to 190, feet down to 1163, height 973 — att1 was 887), 300 prompt razor-sharp + narrower cape w~620. No overload; no exact retries.

— Muse Cape (raw-alpha regen lane)
