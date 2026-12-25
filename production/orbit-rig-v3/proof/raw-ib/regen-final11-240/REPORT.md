# Raw-alpha regen ROUND 11 ib-240 ONLY — Dec 24

Target y140.625 p-30 between y135 p-30 (A, 603w) and y146.25 p-30
(B, 601w). BOTH anchor refs this time, full-scale 800x1200 on solid
magenta; cowl flattened muted plum RGB(90,30,90) red=blue=90 green=30
IN REFS ONLY; cape pure black in refs. SINGLE-PANEL 800x1200, identity
tan, white suit+purple V, black cape, white eyes no pupils, centered
margin>0, wide stance ~600w, dense hard ink lap>400. ONE magenta key
(R>140,G<90,B>100 -> alpha0). NO palette/smooth/resample/warp/flood/
crossfade/hand-fill. Gate staged gate.py + sidecar; re-gated in place.
Save rule: GATE PASS + ahash16 dist>2 both + visually midway.
Gate PASS != owner approval.

Attempts (3/4 used, prompt varied each time):
- att1: GATE FAIL palette + blotch. lap=454.4, cowl (81,33,77)
  delta[9,3,13] blue low, speckle 0.0568. Bbox x114-683 y51-1155
  (570w), margins L114 T51 R116 B44, ahash A22 B17. Visually midway
  but narrow + speckled cowl. REJECT rejects/ib-240-att1.png.
- att2 (clean flat cowl dome, wider): GATE FAIL sharpness only.
  lap=394.6 (<400), cowl (85,32,82) delta[5,2,8] PASS, speckle 0.
  Bbox x99-699 y50-1163 (601w), margins L99 T50 R100 B36,
  ahash A17 B2 (B not >2). REJECT rejects/ib-240-att2.png.
- att3 (dense ink linework: armor seams, cape fold lines): GATE PASS.
  lap=1373.6, cowl (86,35,86) delta[4,5,4] red=blue, speckle 0.
  Bbox x105-695 y48-1163 (591w x 1116h vs anchors 603/601w),
  margins L105 T48 R104 B36, ahash16 A9 B14 (>2 both). Visually
  midway: hem tips balanced, left boot medium-long between A long /
  B short, tiny far-arm sliver at right cape edge, wide stance with
  magenta leg gap, cowl dome centered in turn. Extra ink detail on
  legs/cape folds vs anchors, identity held. SAVED
  assets/inbetween-raw/ib-240.png (+ .gate.json sidecar), re-gated
  in place GATE PASS, sha256
  d8bf1d5004bd958ead18fa6aa5042e4f092d9c58df576c93278b74409c4ff2e2.

Result: 1/1 saved. Remaining: none for ib-240.
Files: contact.jpg / contact-att1..3.jpg (A|att|B), anchors-contact.jpg,
qc.json, process.py, refs/ (A+B), gen/, staging/, rejects/ (att1, att2).
— Muse Cape (raw-alpha regen lane)
