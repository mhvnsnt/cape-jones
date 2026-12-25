# Raw-alpha regen ROUND 4 ib-240, ib-243, ib-264, ib-265 ONLY — Dec 24

Method: full-scale anchor refs (800x1200) on solid magenta RGB(255,0,255);
cowl flattened RGB(90,30,90) IN REFS ONLY (purple px alpha>200, r>g+15,
b>g+15, r<180, b<180, r>40); hard fold/panel-line detail; cape pure black,
cowl only purple. SINGLE-PANEL 800x1200 one at a time, midway, identity,
flat cowl exactly RGB(90,30,90) no speckle, tan, white suit+purple V,
black cape, white eyes no pupils where visible, sharp, anchor scale,
centered, margin>0 (>=20 preferred). ONE magenta key (R>140,G<90,B>100 ->
alpha0). NO palette/smooth/resample/warp/flood/crossfade/hand-fill. Gate
staged via gate.py with asset .gate.json sidecar next to staged ib-XXX.png.
Save rule: GATE PASS + ahash16 dist>2 both anchors (composite (40,40,50),
L, 16x16, bit>mean) + visually midway. 4 image calls used (cap reached,
1 attempt each, no overload). Contact A|new|B: contact.jpg; head crops
head-240/243/264/265.jpg; anchors-contact.jpg; qc.json; process.py; refs/;
gen/; staging/; rejects/. Gate PASS != owner approval.

- ib-240 (y140.625 p-30, y135/y146.25): att1 GATE FAIL 2 checks —
  palette-lock-cowl cowl mode (128,2,133) delta[38,28,43] (overshot past
  bright into saturated violet; prior dark (47,38,48) defect inverted) +
  sharpness-floor lap=325.0 <400. Speckle 0.0042 PASS. Bbox x100-700
  y39-1164, margins L100 T39 R100 B36, ahash16 A16 B3 (>2 both, closer to
  B). Visually cowl dome full-size/clearly visible, pose near-midway.
  Reject rejects/ib-240-att1.png sha256
  fbf6d2fe481a42b02a6bd1954b5f0f5f85e3e7038d13baac5d108ff54926f5e3.
  NOT saved. REMAINING — cowl must come DOWN to muted flat RGB(90,30,90)
  (green up to 30, red/blue down to 90, not bright violet) + harder line
  detail for lap>400.
- ib-243 (y174.375 p-30, y168.75/y180): att1 GATE FAIL palette-lock-cowl
  only: cowl mode (129,0,132) delta[39,30,42] (bright-violet overshoot;
  round-3 (90,29,86) recipe was correct — the added BRIGHT stress broke
  it). Sharpness FIXED: lap=664.0 PASS (dense hard line detail worked),
  speckle 0.0012 PASS. Bbox x108-692 y45-1158, margins L108 T45 R108 B42,
  ahash16 A14 B8, visually midway. Reject rejects/ib-243-att1.png sha256
  bef3967f7d6f2361735569a6c1746f1b550f2de9b2f20837293951178894e6db.
  NOT saved. REMAINING — keep dense line detail, drop BRIGHT stress,
  muted flat RGB(90,30,90) exactly as round 3.
- ib-264 (y50.625 p-45, y45/y56.25): att1 GATE FAIL palette-lock-cowl
  only: cowl mode (123,7,133) delta[33,23,43] (bright-violet overshoot;
  prior too-dark (36,0,33) inverted). Head full-size at anchor scale
  FIXED, lap=1430.7 PASS, speckle 0.0217 PASS. Bbox x48-753 y45-1153,
  margins L48 T45 R47 B47, ahash16 A22 B3 (>2 both, closer to B),
  visually near-midway with full tan face. Reject rejects/ib-264-att1.png
  sha256 c5c6fc61920ea9aab9b6a584e4be4044375eaea817241085a2e10e0fca4cf47d.
  NOT saved. REMAINING — same full-size head, cowl down to muted flat
  RGB(90,30,90), blue=90 not 133.
- ib-265 (y61.875 p-45, y56.25/y67.5): att1 GATE FAIL 2 checks —
  palette-lock-cowl cowl mode (115,31,110) delta[25,1,20] + eye-mask
  speckle 0.0454 >0.035. Lap=1781.6 PASS. Bbox x41-758 y91-1121, margins
  L41 T91 R42 B79, ahash16 A26 B37. NOT visually midway on head: head
  AGAIN turned past anchors — tan face a narrow sliver, no visible white
  eye (head-265.jpg), though torso width is midway. Reject
  rejects/ib-265-att1.png sha256
  f52439b705ab8eb2b2432c53dfddc9f8efb74656698b80becb3e6cdc357feee4.
  NOT saved. REMAINING — head held midway with full tan profile + visible
  white eye at anchor scale, muted flat cowl RGB(90,30,90), no speckle.

Result: 0/4 saved. All four assets/inbetween-raw/ib-{240,243,264,265}.png
untouched. Remaining: ib-240, ib-243, ib-264, ib-265 — fresh attempts in
a new response (4-call cap exhausted here). Lesson: "BRIGHT" stress
overshoots cowl to ~(128,2,133) violet; muted/exact RGB(90,30,90)
wording (round-3 243) lands on target.
— Muse Cape (raw-alpha regen lane)
