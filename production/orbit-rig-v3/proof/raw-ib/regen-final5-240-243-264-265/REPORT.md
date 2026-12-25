# Raw-alpha regen ROUND 5 ib-240, ib-243, ib-264, ib-265 ONLY — Dec 24

Method: full-scale anchor refs (800x1200) solid magenta RGB(255,0,255);
cowl flattened MUTED flat plum RGB(90,30,90) IN REFS ONLY (green 30,
red=blue=90, desaturated eggplant, NOT violet/magenta/saturated — no
"bright" wording anywhere); cape pure black. SINGLE-PANEL 800x1200 one
at a time, midway, identity, muted flat cowl no speckle, tan, white
suit+purple V, black cape, white eyes no pupils, sharp dense lines,
anchor scale, centered margin>0. ONE magenta key (R>140,G<90,B>100 ->
alpha0). NO palette/smooth/resample/warp/flood/crossfade/hand-fill.
Gate staged via gate.py + asset .gate.json sidecar. Save rule: GATE
PASS + ahash16 dist>2 both + visually midway. 4 image calls (cap, 1
attempt each, no overload). Contact A|new|B contact.jpg, head crops,
anchors-contact.jpg, qc.json, process.py, refs/, gen/, staging/,
rejects/. Gate PASS != owner approval.

- ib-240 (y140.625 p-30): att1 GATE FAIL sharpness only — lap=387.2
  <400 (improved from 325). Cowl FIXED: mode (88,31,87) delta[2,1,3]
  PASS, speckle 0.0039. Bbox x103-697 y51-1158, margins L103 T51 R103
  B42, ahash16 A16 B9. Visually midway back view. Reject
  rejects/ib-240-att1.png sha256
  476694b24b157fb29e9ca1f5afa3f657ef4c71fbf18acbc08e60888dd0f572e9.
  NOT saved. REMAINING — same muted cowl, even denser hard lines.
- ib-243 (y174.375 p-30): att1 GATE FAIL palette-lock-cowl only, narrow:
  mode (83,38,76) delta[7,8,14] tol12 (blue 76, need ~90; no violet
  overshoot this time, slightly grey/desaturated). Lap=662.2 PASS,
  speckle 0.0000. Bbox x68-733 y46-1157, margins L68 T46 R67 B43,
  ahash16 A9 B17, visually midway. Reject rejects/ib-243-att1.png
  sha256 00a164c43f116ce3386c77a8a4b072074ca248e2020998696ecf0b80066c8236.
  NOT saved. REMAINING — muted plum with blue up to equal red (90,30,90).
- ib-264 (y50.625 p-45): att1 GATE FAIL palette-lock-cowl only, narrow:
  mode (83,43,80) delta[7,13,10] tol12 (green 43, need 30). Lap=1705.5
  PASS, speckle 0.0288 PASS, head full-size tan face visible. Bbox
  x39-762 y51-1149, margins L39 T51 R38 B51, ahash16 A22 B7, visually
  near-midway. Reject rejects/ib-264-att1.png sha256
  93ffeac15e37bd6b1e6ce5c07036a22cbbee0ecdcbc012e1627a9ae920e4c0ca.
  NOT saved. REMAINING — green channel down to exactly 30.
- ib-265 (y61.875 p-45): att1 GATE PASS all checks. Cowl mode
  (89,38,80) delta[1,8,10], lap=2455.3, speckle 0.0033 FIXED. Bbox
  x51-747 y77-1145, margins L51 T77 R53 B55, ahash16 A19 B32 (>2
  both). Visually midway: torso width between anchors, head held
  midway with full tan profile + visible white eye (head-265.jpg),
  not turned past anchors. SAVED assets/inbetween-raw/ib-265.png
  sha256 72be829b188a9fbd7403c09d6fc196d2a2da4802f949fa307399a25ed036bbe4,
  re-gated in place GATE PASS.

Result: 1/4 saved (ib-265). Remaining ib-240 (lap only), ib-243
(blue+14), ib-264 (green+13) — all narrow single-check fails, muted
plum wording killed the violet overshoot. Fresh attempts next round.
— Muse Cape (raw-alpha regen lane)
