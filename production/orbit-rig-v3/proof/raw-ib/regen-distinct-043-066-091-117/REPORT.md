# Raw-alpha regen distinct — ib-043, ib-066, ib-091, ib-117

Method: single-panel 800x1200, one at a time, ONE anchor ref only (the anchor
NOT previously copied: 43 B, 66 B, 91 A, 117 B) + geometric halfway rotation.
Magenta refs, cowl flattened RGB(90,30,90) + cape blacked in refs only.
ONE magenta key (R>140,G<90,B>100 -> alpha0). No palette/smooth/resample/
warp/flood/crossfade/hand-fill on outputs. Gate: staged gate.py + existing
asset sidecar. ahash16: composite (40,40,50), L, 16x16 default resize,
bit>mean. Save rule: GATE PASS + ahash dist>2 both anchors + visually midway
(A|new|B contact-final-A-new-B.jpg) + anchor scale.

## Saved to assets/inbetween-raw/
- ib-043 att2: GATE PASS lap576.2, da19 db21, margins LTRB 198/82/239/69,
  h1049 w363, cowl mode (89,35,85) delta[1,5,5], speckle 0.0008
- ib-066 att2: GATE PASS lap1784.6, da13 db8, margins 100/56/64/54,
  h1090 w636, cowl (90,30,89) delta[0,0,1], speckle 0.0000
- ib-091 att3: GATE PASS lap1700.9, da4 db16, margins 247/70/247/66,
  h1064 w306, cowl (90,30,89) delta[0,0,1], speckle 0.0008
- ib-117 att2: GATE PASS lap576.1, da21 db18, margins 182/59/181/52,
  h1089 w437, cowl (90,30,89) delta[0,0,1], speckle 0.0000
Re-ran gate.py on all four saved assets together: GATE PASS.
Previous ahash-identical state (43 da0, 66 da0, 91 db0, 117 da0) resolved.

## Rejects (this folder, staging/ + gen/)
- ib-043 att1: GATE FAIL sharpness lap175.0<400 (da18 db16, h1052)
- ib-066 att1: GATE PASS lap1235.9 da21 db22, rejected scale h1026
- ib-091 att1: GATE PASS lap1092.2 da17 db15, rejected scale h971/narrow
- ib-091 att2: GATE PASS lap1206.0 da8 db14, rejected scale h992
- ib-117 att1: GATE PASS lap510.2 da19 db18, rejected scale h1024
Scale fix that worked: full-scale (no-inset) magenta ref + same-scale prompt.
Full metrics: qc.json. GATE PASS != owner approval.

— Muse Cape (raw-alpha regen lane)
