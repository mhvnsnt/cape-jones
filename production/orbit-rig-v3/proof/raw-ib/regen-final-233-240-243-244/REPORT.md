# Raw-alpha regen ib-233, ib-240, ib-243, ib-244 — Dec 24

Method: SINGLE-PANEL 800x1200 each, one at a time, both anchors as refs on solid
magenta RGB(255,0,255); cowl flattened to RGB(90,30,90) IN REFS ONLY (purple
pixels per gate definition; off-target anchor cowl ~RGB(98,36,121) thereby copied
to on-target color). 233/240/243 refs inset-padded (720x1080 centered);
244 refs full-scale (inset shrink hurt sharpness). Prompt: midway yaw/pitch,
same identity, flat solid cowl exactly RGB(90,30,90) no speckle/splotch/texture,
tan, white suit+purple V, black cape, white eyes no pupils where visible, sharp
clean line, anchor scale/registration, centered, no edge touch.
ONE magenta key only (R>140,G<90,B>100 -> alpha0). RAW ALPHA LAW: no palette
correction/smoothing/resample/warp/flood-key/crossfade/hand-fill on outputs.
Gate staged via python3 gate.py with asset .gate.json sidecar copied next to
staging/ib-XXX.png. Save rule: GATE PASS + ahash16 dist>2 both anchors
(composite (40,40,50), L, 16x16, bit>mean) + visually midway/distinct.
None met GATE PASS, so NOTHING saved to assets/inbetween-raw/; existing assets untouched.

- ib-233 (y61.875 p-30, y56.25/y67.5): attempt 1 generation OVERLOADED
  (service_overloaded, "busy right now"); exact request NOT retried per instruction.
  No candidate, no metrics. REMAINING.
- ib-240 (y140.625 p-30, y135/y146.25): att1 GATE FAIL lap=315.0<400,
  cowl mode (48,39,49) delta[42,9,41] (cape plum tint outvoted small cowl;
  cowl itself ~(86,28,89)), speckle 0.0003 PASS. Bbox x129-669 y105-1107,
  margins L129 T105 R130 B92, ahash16 dist A21 B18, visually midway/distinct.
  Reject rejects/ib-240-att1.png sha256 ea560cd1bcee57afd0bb9a3b5e681621988683acfc25b4b9c7722c9119772fac. NOT saved.
- ib-243 (y174.375 p-30, y168.75/y180): att1 GATE FAIL lap=341.1<400 only;
  cowl mode (90,30,89) delta[0,0,1], speckle 0.0007. Bbox x116-667 y102-1105,
  margins L116 T102 R132 B94, ahash16 dist A42 B32, visually midway/distinct.
  Reject rejects/ib-243-att1.png sha256 9820458141ef868e9a9fb8c567ca5eb9b19e398dfbff6b1df33f2975e993a9a0. NOT saved.
- ib-244 (y185.625 p-30, y180/y191.25): att1 GATE FAIL lap=395.9<400 only;
  cowl mode (89,33,86) delta[1,3,4], speckle 0.0000. Bbox x85-696 y46-1161,
  margins L85 T46 R103 B38, ahash16 dist A13 B7, visually midway/distinct.
  Reject rejects/ib-244-att1.png sha256 e23fdf48059967911c18bc4c3a49490f07b52a3d4507d66e22cb438df56330ac. NOT saved.

Lesson for next attempts: full-scale refs (no inset shrink) + "cape neutral pure
black, no purple tint, cowl only purple" fixed cowl/speckle and raised lap
315->396; repeat that recipe for 233/240/243/244, emphasizing hard fold/panel
lines for sharpness. Gate PASS != owner approval.
— Muse Cape (raw-alpha regen lane)
