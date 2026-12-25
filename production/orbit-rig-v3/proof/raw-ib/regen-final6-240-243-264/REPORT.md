# Raw-alpha regen ROUND 6 ib-240, ib-243, ib-264 ONLY — Dec 24

Method: full-scale anchor refs (800x1200, no inset/resize) on solid
magenta RGB(255,0,255); cowl flattened muted flat plum RGB(90,30,90)
IN REFS ONLY (no "bright" wording); cape pure black in refs + prompt.
SINGLE-PANEL 800x1200 one at a time, midway, identity, tan, white
suit+purple V, black cape, white eyes no pupils, anchor scale,
centered margin>0. ONE magenta key (R>140,G<90,B>100 -> alpha0).
NO palette/smooth/resample/warp/flood/crossfade/hand-fill.
Gate staged gate.py + asset .gate.json sidecar. Save rule: GATE PASS
+ ahash16 dist>2 both + visually midway. 4 image calls (cap; extra
attempt went to ib-240, first to fail save rule; no overload).
Contact A|new|B contact.jpg (240 att2 / 243 att1 / 264 att1 rows),
head-240/243/264.jpg, anchors-contact.jpg, qc.json, process.py,
refs/, gen/, staging/, rejects/. Gate PASS != owner approval.

- ib-240 (y140.625 p-30) att1: GATE PASS all — sharpness FIXED by
  denser hard ink/fold/panel detail, lap=635.3 (was 387.2), cowl
  (83,35,83) delta[7,5,7], speckle 0.0020. Bbox x98-701 y50-1163,
  margins L98 T50 R98 B36. ahash16 A17 B2 — B not >2, REJECT
  (visually near B). sha256
  3de73c3017837635685fcc7dad7b150e00cc98edcbad649b1f390173aa4fa236.
- ib-240 att2 (extra): GATE FAIL palette-lock-cowl (73,23,77)
  delta[17,7,13] tol12 + speckle 0.0625>0.035. Lap=598.0 PASS.
  Bbox x104-696 y50-1152, margins L104 T50 R103 B47, ahash16 A12 B15.
  Visually midway hem/foot, but cowl too dark/speckled. REJECT sha256
  28a5443e3baeb031dc30e1b08f5451ec6d84990c1810386586f59f28739e2b1f.
  NOT saved. Next: att1 density + att2 halfway silhouette, cowl
  held at (90,30,90) flat.
- ib-243 (y174.375 p-30) att1: cowl FIXED (88,33,88) delta[2,3,2]
  (blue up = red, green down), speckle 0.0084. GATE FAIL sharpness
  only lap=363.5<400. Bbox x111-694 y49-1166, margins L111 T49 R105
  B33, ahash16 A16 B2 (B not >2). Visually midway back view. REJECT
  sha256 a5da4aa9deb5dae37b43dc76207122fc4b3b83f93087bb8bfe769b327998b639.
  NOT saved. Next: 240-style dense fold/panel detail + halfway
  silhouette shift off B.
- ib-264 (y50.625 p-45) att1: GATE PASS all — cowl (87,39,82)
  delta[3,9,8] (green down from 43, within tol), lap=2257.6,
  speckle 0.0004. Bbox x42-756 y52-1157, margins L42 T52 R43 B42,
  ahash16 A22 B3 (>2 both). BUT visually NOT midway: head turned
  past B, tan face nearly hidden (small chin sliver only) while both
  anchors show full tan face + white eye (head-264.jpg). Identity/
  midway fail. REJECT sha256
  766066aeeb2c104d696f9af014919fe3ed5fe0918fe86fc7527548a38e1506c8.
  NOT saved. Next: lock full tan face visible midway, head not past B.

Result: 0/3 saved. No asset files overwritten. All 4 attempts in
rejects/. Remaining: ib-240, ib-243, ib-264 — each now has a proven
half (240 density/cowl, 243 cowl, 264 gate/ahash) but none met all
three save conditions in one frame.
— Muse Cape (raw-alpha regen lane)
