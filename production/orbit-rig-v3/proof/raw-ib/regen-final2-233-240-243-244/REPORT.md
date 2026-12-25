# Raw-alpha regen ROUND 2 ib-233, ib-240, ib-243, ib-244 — Dec 24

Method: WINNING RECIPE — FULL-SCALE anchor refs (800x1200, no inset shrink) on
solid magenta RGB(255,0,255); cowl flattened to RGB(90,30,90) IN REFS ONLY
(purple px: alpha>200, r>g+15, b>g+15, r<180, b<180, r>40). SINGLE-PANEL
800x1200 each, one at a time, midway yaw/pitch, same identity, flat solid cowl
exactly RGB(90,30,90) no speckle, tan, white suit+purple V, cape neutral pure
black no purple tint / cowl only purple, white eyes no pupils where visible,
hard fold/panel-line detail prompted for sharpness, anchor scale/registration,
centered, no edge touch. ONE magenta key only (R>140,G<90,B>100 -> alpha0).
RAW ALPHA LAW: no palette correction/smoothing/resample/warp/flood-key/
crossfade/hand-fill on outputs. Gate staged via python3 gate.py with asset
.gate.json sidecar copied next to staging/ib-XXX.png. Save rule: GATE PASS +
ahash16 dist>2 both anchors (composite (40,40,50), L, 16x16, bit>mean) +
visually midway. 4 image calls used (cap hit: 1 attempt each, no retries left
this response). Sharpness fixed across the board (laps 447-1185, all >400
floor; prior round 315/341/396) — remaining failures are cowl color/copying.
Gate PASS != owner approval.

- ib-233 (y61.875 p-30, y56.25/y67.5): att1 GATE PASS lap=1184.7, cowl mode
  (91,28,97) delta[1,2,7], speckle 0.0101. Bbox x140-657 y52-1156, margins
  L140 T52 R142 B43. BUT ahash16 dist A33 B0 — model copied anchor B
  (y67.5) silhouette, NOT visually midway. REJECTED on ahash/midway rule,
  rejects/ib-233-att1.png sha256
  a52e375f26b506cc1cd98b0f493ee59d6553b8e6447e524e16633285867cd097.
  NOT saved; existing asset untouched. REMAINING — next attempt needs
  explicit intermediate torso width / far-leg visibility between anchors.
- ib-240 (y140.625 p-30, y135/y146.25): att1 GATE FAIL lap=447.5 PASS,
  cowl mode (74,17,86) delta[16,13,4] too dark, speckle 0.0398>0.035.
  Bbox x98-700 y50-1162, margins L98 T50 R99 B37, ahash16 dist A15 B8,
  visually midway/distinct. Reject rejects/ib-240-att1.png sha256
  8d7cad5f9534c94eaeecb540cf15dba9b8dcbbdef116f80bccae54947414c45c.
  NOT saved. REMAINING — cowl must be brighter/flatter, no cowl shading.
- ib-243 (y174.375 p-30, y168.75/y180): att1 GATE FAIL lap=548.5 PASS,
  cowl mode (99,28,116) delta[9,2,26] too blue, speckle 0.0029 PASS.
  Bbox x41-764 y49-1166, margins L41 T49 R35 B33, ahash16 dist A30 B12,
  distinct (cape flare near anchor A width, hem shape differs).
  Reject rejects/ib-243-att1.png sha256
  da4031c675b5910718f9355cb4cffa8b0fd0f5309d199de101584be540a0842a.
  NOT saved. REMAINING — stress red=blue magenta-leaning cowl (worked on 244).
- ib-244 (y185.625 p-30, y180/y191.25): att1 GATE PASS lap=516.4, cowl mode
  (89,28,92) delta[1,2,2], speckle 0.0000. Bbox x101-699 y46-1160, margins
  L101 T46 R100 B39, ahash16 dist A13 B7, visually midway (right arm more
  visible than left, right boot beginning to turn out). SAVED to
  assets/inbetween-raw/ib-244.png (sidecar unchanged), gate re-run on saved
  asset PASS, sha256
  d2c8967a3b001529bb1dfc323e7627419fdf391b0c61b705e23a864aa36e3b8d.

Result: 1/4 saved (ib-244). Remaining: ib-233 (anti-copy), ib-240 (bright
flat cowl), ib-243 (red=blue cowl) — each needs a fresh attempt in a new
response (4-call cap exhausted here).
— Muse Cape (raw-alpha regen lane)
