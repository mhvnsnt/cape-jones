# Raw-alpha regen ROUND 7 ib-240, ib-243, ib-264 ONLY — Dec 24

Method: ONE anchor ref only (A) per generation, full-scale 800x1200 on
solid magenta RGB(255,0,255); cowl flattened muted flat plum
RGB(90,30,90) green=30 IN REFS ONLY (no "bright" wording); cape pure
black in refs + prompt. Prompt rotates exactly 5.6deg halfway toward B
described geometrically (cape symmetrizing / far-arm sliver / feet to
parallel for 240+243; torso rotation with full tan face + white eye
locked for 264) to break B-copying. SINGLE-PANEL 800x1200, identity
tan, white suit+purple V, black cape, white eyes no pupils, anchor
scale, centered margin>0, dense hard ink lines. ONE magenta key
(R>140,G<90,B>100 -> alpha0). NO palette/smooth/resample/warp/flood/
crossfade/hand-fill. Gate staged gate.py + asset .gate.json sidecar.
Save rule: GATE PASS + ahash16 dist>2 both + visually midway.
4 image calls (cap; extra attempt to ib-240, only sharpness fail with
midway/ahash/cowl ok; no overload). Contact A|new|B contact.jpg
(240 att2 / 243 att1 / 264 att1 rows), head-240/243/264.jpg,
anchors-contact.jpg, qc.json, process.py, refs/ (A only), gen/,
staging/, rejects/. Gate PASS != owner approval.

- ib-240 (y140.625 p-30) att1: GATE FAIL sharpness only lap=263.9<400,
  cowl (91,38,88) delta[1,8,2], speckle 0.0005. Bbox x114-681
  y45-1153, margins L114 T45 R118 B46, ahash16 A23 B12 (>2 both —
  B-copy broken). Visually midway. REJECT sha256
  4b9ab6f3f4a2488cfc474fbc218a3e5b59fb97ab3399b5df0dde639cd3f7f6ec.
- ib-240 att2 (extra, denser fold/panel ink): GATE PASS all lap=605.8,
  cowl (89,30,84) delta[1,0,6], speckle 0.0014. Bbox x133-667
  y48-1150, margins L133 T48 R132 B49, ahash16 A27 B18. BUT width
  535 vs anchors 603/601 and legs closed together vs wide stance in
  both anchors — not anchor scale / not midway stance. REJECT
  sha256 43f8de7a58e13455434febaddd1fcfe395f992493933aa587565b3adb90d9c18.
  NOT saved. Next: att1 silhouette/scale + att2 ink density, lock
  wide leg stance + cape width ~600.
- ib-243 (y174.375 p-30) att1: GATE PASS all lap=458.7 (sharpness
  fixed), cowl mode (88,38,92) delta[2,8,2], speckle
  0.0213. Bbox x97-702 y47-1160, margins L97 T47 R97 B39, ahash16
  A10 B14 (>2 both — B-copy broken). Visually midway: cape
  width/flare/hem between A (730w, flared) and B (581w, straight),
  symmetric arm slivers, feet toward parallel. SAVED to
  assets/inbetween-raw/ib-243.png, gate re-verified PASS on asset
  path, sha256
  60d0a5723ad4fc1604dcddc880f62185f920e3b75963b0541a710d84ec549fa0.
- ib-264 (y50.625 p-45) att1: full tan face + white eye lock HELD
  (face fully visible, head not past B — round6 defect fixed), lap=
  2013.7, speckle 0.0153. BUT GATE FAIL palette-lock-cowl
  (113,58,101) delta[23,28,11] and ahash16 A0 B21 (A-copy silhouette,
  bbox x65-735 y100-1167 = A bbox), margins L65 T100 R64 B32.
  REJECT sha256
  267be38ab4c34d5c173c100b1f3152aed592629d71fb49423b902eb630f5894a.
  NOT saved. Next: keep face lock, force torso rotation off A
  (chest V narrower, cape shift) + cowl held dark (90,30,90).

Result: 1/3 saved (ib-243). Rejects (240 att1+att2, 264 att1) in
rejects/. Remaining: ib-240, ib-264.
— Muse Cape (raw-alpha regen lane)
