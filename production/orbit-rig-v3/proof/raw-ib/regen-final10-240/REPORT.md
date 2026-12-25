# Raw-alpha regen ROUND 10 ib-240 ONLY — Dec 24

Method: ONE anchor ref only (A, y135 p-30), full-scale 800x1200 on solid
magenta RGB(255,0,255); cowl flattened muted plum RGB(90,30,90) green=30
IN REFS ONLY; cape pure black in refs + prompt. SINGLE-PANEL 800x1200,
identity tan, white suit+purple V, black cape, white eyes no pupils,
centered margin>0, wide stance ~600w. ONE magenta key
(R>140,G<90,B>100 -> alpha0). NO palette/smooth/resample/warp/flood/
crossfade/hand-fill. Gate staged gate.py + asset .gate.json sidecar.
Save rule: GATE PASS + ahash16 dist>2 both + visually midway.
Gate PASS != owner approval.

Attempts (4/4 used, prompt varied each time, no exact retry):
- att1: image service overloaded, NO image produced.
- att2: GATE FAIL sharpness + palette-lock-cowl. lap=358.6 (floor 400),
  cowl mode (108,44,100) delta[18,14,10] tol12 — blue 100 meets >=78
  but red/green too bright vs (90,30,90); speckle 0.0072. Bbox
  x95-722 y39-1166 (627w x 1127h vs anchors A 603w / B 601w), margins
  L95 T39 R78 B34, ahash16 A23 B18 (>2 both). Visually midway: hem tips
  balanced, far-arm sliver at cape right edge, left boot shorter/more
  parallel, wide stance magenta gap — but cape shading too soft
  (lap low) and scale slightly wide. REJECT rejects/ib-240-att2.png,
  sha256 3acd1d46d49aaf3158d017d6931b25f4b0215da3b65804a8439c3d7a5e583890.
- att3 (varied: dark muted plum + dense hard ink): overloaded, no image.
- att4 (varied: restructured scanned-inked cel prompt): overloaded,
  no image.

Result: 0/1 saved. Remaining: ib-240. Existing
assets/inbetween-raw/ib-240.png untouched (not overwritten).
Lesson for next dispatch: att2 proved blue >=78 is reachable and the
midway/stance read is right; cowl must land DARKER/muted at (90,30,90)
(red ~90 not 108, green ~30 not 44) with dense hard ink (lap>400),
width ~600 not 627. Round-9 att1 recipe (603w, lap800, cowl 80,30,74)
remains closest; only its blue was low.
Files: contact.jpg / contact-att2.jpg (A|att2|B), head-240.jpg,
anchors-contact.jpg, qc.json, process.py, refs/ (A only), gen/,
staging/, rejects/.
— Muse Cape (raw-alpha regen lane)
