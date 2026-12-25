# Raw-alpha regen distinct-midway — ib-123, ib-248, ib-081, ib-103

Method: single-panel 800x1200, one at a time; one-anchor halfway-rotation refs first, both-refs explicit intermediate geometry where copying/scale persisted. Refs on magenta, cowl flattened to RGB(90,30,90) in refs only. ONE magenta key (R>140,G<90,B>100 -> alpha0). NO palette/smooth/resample/warp/flood/crossfade/hand-fill. Gate staged with sidecar; promoted exact bytes only on GATE PASS + ahash16 (alpha, BOX 16x16) dist>2 to BOTH anchors + visually midway vs A|new|B strip.

## Accepted (saved assets/inbetween-raw/)
| ib | att | yaw/pitch | bbox | margins LTRB | w/h (interp) | ahash16 da/db (AB) | cowl mode | gate |
|---|---|---|---|---|---|---|---|---|
| 123 | 6 | 264.375/+30 | 254,58-545,1146 | 254,58,255,54 | 291/1088 (288/1111) | 8/12 (6) | 90,31,87 | PASS lap952.5 |
| 248 | 5 | 230.625/-30 | 61,52-665,1157 | 61,52,135,43 | 604/1105 (579/1113) | 14/11 (21) | 91,32,86 | PASS lap683.6 |
| 081 | 2 | 151.875/+45 | 109,68-697,1133 | 109,68,103,67 | 588/1065 (548/1071) | 21/30 (35) | 87,32,89 | PASS lap1394.5 |
| 103 | 4 | 39.375/+30 | 187,59-637,1168 | 187,59,163,32 | 450/1109 (429/1117) | 4/4 (0) | 90,30,89 | PASS lap1232.3 |

Final gate on promoted assets: GATE PASS all 4 (see qc.json for per-attempt metrics; contact-accepted.jpg A|new|B).

## Attempts / rejects (rejects/, staging/, qc.json)
- 123: att1 gate FAIL sharpness190 (ahash7/7); att2 PASS but cape billow w367 not midway; att3 FAIL cowl(92,38,76)+small; att4 PASS perfect scale/cowl but da1 A-copy; att5 PASS 5/9 but slim/short; att6 ACCEPTED.
- 248: att1 FAIL sharpness167 w476 narrow; att2 FAIL sharpness169; att3 PASS 35/16 but off-center cx337; att4 FAIL sharpness313 near-A da3; att5 ACCEPTED (cx363 vs interp392, noted); att6 FAIL cowl(104,39,88).
- 081: att1 PASS 34/3 but visually near-B; att2 ACCEPTED (from A anchor).
- 103: att1 PASS 27/27 w518 frontal/wide; att2 PASS 17/17 w359 slim; att3 PASS 28/28 w569 wide; att4 ACCEPTED (both refs). One generation call errored on service restart with no file, retried varied.

Gate PASS != owner approval.
— Muse Cape (raw-alpha regen lane)
