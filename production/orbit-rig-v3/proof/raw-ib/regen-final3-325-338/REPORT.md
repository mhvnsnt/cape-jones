# Raw-alpha regen FINAL3 ib-325 / ib-338

Single-panel 800x1200 gens, up to 2 attempts each. Refs: both anchors on
solid magenta, cowl flattened RGB(90,30,90) IN REFS ONLY, cape pure black
in refs only; 325 full-scale refs, 338 att1 94% inset refs then att2
full-scale refs. ONE magenta key only (R>140,G<90,B>100 -> alpha0).
RAW ALPHA LAW: no palette/smooth/resample/warp/flood/crossfade/hand-fill.
Gate staged via python3 gate.py with asset .gate.json sidecar; final gate
re-run on saved assets: PASS both. ahash16 composite (40,40,50), 16x16.

| ib | target | att | gate | cowl mode (delta) | speckle | sharp | margins L/T/R/B | height vs anchors | ahash A/B | saved |
|---|---|---|---|---|---|---|---|---|---|---|
| 325 | y5.625 p-75 | 1 | PASS | (89,33,86) [1,3,4] | 0.0321 | 1280.8 | 58/210/58/214 | 776 vs 790/819 | 20/15 | YES |
| 338 | y140.625 p-75 | 1 | FAIL palette+sharp | (103,48,96) [13,18,6] | 0.0132 | 347.5 | 85/157/47/98 | 945 vs 1009/1004 | 29/21 | NO |
| 338 | y140.625 p-75 | 2 | PASS | (86,37,83) [4,7,7] | 0.0302 | 777.3 | 43/133/46/62 | 1005 vs 1009/1004 | 27/19 | YES |

- ib-325 att1 SAVED assets/inbetween-raw/ib-325.png sha256
  fd0b9a9965bdf37fb1fbf246bb45547a9991f7d679e83e730bec7f44a6d64cce.
  Muted flat-plum prompt (red=blue, green=30, one uniform screen-print
  fill, no speckle/texture/shading) landed palette + speckle under gate.
  Visually midway (strip-325-att1.jpg: boot size/head turn between
  y0 and y11.25 anchors), centered, margins all >=58.
- ib-338 att1 (varied prompt, 94% inset refs) GATE FAIL: cowl too
  light/pink (103,48,96) delta [13,18,6], sharpness 347.5 < 400;
  margins/speckle/ahash fine, visually midway. Reject rejects/ib-338-att1.png.
- ib-338 att2 (full-scale refs, deep muted plum + razor-sharp ink prompt)
  SAVED assets/inbetween-raw/ib-338.png sha256
  4b795eb181b1b6ae12d0390a149c0263ac6e023a19e37af188d545f9f425df53.
  Height 1005 vs anchors 1009/1004, margins >=43 all sides (no edge
  touch), visually midway (strip-338-att2.jpg: cape point/arm visibility/
  boot spacing between y135 and y146.25 anchors).

Saved 2/2. Sidecars in assets/inbetween-raw/ unchanged.
Rejects/staging/refs/gen/process.py/qc.json/strips in this dir.
Gate PASS != owner approval.
— Muse Cape (raw-alpha regen lane)
