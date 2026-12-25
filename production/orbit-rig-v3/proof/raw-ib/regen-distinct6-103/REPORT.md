# Raw-alpha regen distinct6 — ib-103 ONLY (4 attempts, NO SAVE)

Target yaw39.375 p+30 between A y33.75 p+30
(assets/cells354-drawn/p30-front-right/cell-y33_75_p+30.png) and
B y45 p+30 (assets/cells354-spherical/cells/cell-y45_0_p+30.png).
Current assets/inbetween-raw/ib-103.png: GATE PASS lap1232.3, audit
ahash da1/db3 (near A), bbox 187,59-637,1168, margins 187/59/163/32.
Audit ahash exactly: composite over RGB(40,40,50), convert L,
resize 16x16, bit=pixel>mean, Hamming. Anchor AB audit dist=4.
Interp bbox 185.5,50-615,1167 (w429.5/h1117).

Method: both-anchor magenta refs (refs/, cowl flattened RGB(90,30,90),
cape pure black, refs only), landmark-midway prompt, dense hard ink,
muted plum cowl RGB(90,30,90) green=30, SINGLE-PANEL 800x1200,
tan/white+purple V/black cape/white eyes no pupils, centered margins>0.
ONE magenta key (R>140,G<90,B>100->alpha0). NO palette/smooth/resample/
warp/flood/crossfade/hand-fill. Gate staged gate.py+sidecar each attempt.

| att | bbox | margins LTRB | w/h | audit da/db | cowl mode | gate | verdict |
|---|---|---|---|---|---|---|---|
| 1 | 187,52-614,1166 | 187/52/186/34 | 427/1114 | 2/4 | 90,30,89 | PASS lap1217.3 | REJECT da=2, body near-A |
| 2 | 188,54-613,1163 | 188/54/187/37 | 425/1109 | 3/3 | 90,31,87 | PASS lap1168.2 | REJECT visual near-B head (far eye clipped tiny, tan face ~B width, not midway) |
| 3 | 185,56-619,1167 | 185/56/181/33 | 434/1111 | 1/3 | 90,30,89 | PASS lap1223.8 | REJECT da=1 (visually midway) |
| 4 | 187,52-614,1166 | 187/52/186/34 | 427/1114 | 2/4 | 87,40,76 | FAIL lap1137.0 palette-lock delta[3,10,14] | REJECT gate FAIL + da=2 |

Saved: NONE. No attempt met GATE PASS + audit dist>2 both + visually
midway together, so assets/inbetween-raw/ib-103.png and its sidecar are
UNCHANGED (sha256 7f01b65397e72bb13c3a808d243ef4d2302d857723c3aa70638aa1e86b9a04a1,
still da1/db3). Rejects in rejects/, staging+strips+qc.json alongside.
Gate PASS != owner approval.
— Muse Cape (raw-alpha regen lane)
