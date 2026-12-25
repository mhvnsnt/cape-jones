# Regen ib-278, ib-328, ib-329, ib-338 — single-panel 800x1200 raw-alpha

Method: both anchors as refs on solid magenta, refs inset 94% (752x1128 at
24,36) with cowl flattened to RGB(90,30,90) IN REFS ONLY; prompt: medium plum
cowl exactly RGB(90,30,90) flat/no speckle, cape pure black no purple tint,
centered, no edge touch; one generation at a time; ONE magenta key only
(R>140,G<90,B>100 -> alpha 0); RAW ALPHA LAW: no palette/smooth/resample/
warp/flood/crossfade/hand-fill on outputs. Gate staged via `python3 gate.py`
with asset .gate.json sidecar copied next to staged ib-XXX.png.
ahash16 = composite (40,40,50), L, 16x16, bit>mean.

## Results (3/4 saved, 4 image calls used incl. 1 overload)

- ib-278 (yaw 208.125 p-45, y202.5/y213.75): att1 GATE PASS. Cowl mode
  (86,27,84) delta 4/3/6 (was blue delta14), speckle 0.0161, sharpness 1077.1.
  Margins L53 T92 R50 B77, center 401.5,607.5. ahash16 dist A24/B24.
  Visually midway/distinct (strip-278-att1.png). SAVED
  assets/inbetween-raw/ib-278.png
  sha256 891df2e725c77a8fdbf1cd1c648b2aa8859666e15110a015b952b2ab9bba079e
- ib-328 (yaw 39.375 p-75, y33.75/y45): att1 GATE PASS. Cowl mode (95,19,90)
  delta 5/11/0, speckle 0.0082 (was 0.0728), sharpness 1503.3.
  Margins L21 T218 R41 B171, center 390,623.5. ahash16 dist A12/B31.
  Visually midway/distinct (strip-328-att1.png). SAVED
  assets/inbetween-raw/ib-328.png
  sha256 556b6e2f5929d3f179fa536c1aa2141e682ab7649e12f5579765e98a1a562a70
- ib-329 (yaw 50.625 p-75, y45/y56.25): att1 GATE PASS. Cowl mode (90,28,88)
  delta 0/2/2, speckle 0.0194 (was 0.0457), sharpness 1237.6.
  Margins L28 T244 R32 B115, center 398,664.5. ahash16 dist A20/B26.
  Visually midway/distinct (strip-329-att1.png). SAVED
  assets/inbetween-raw/ib-329.png
  sha256 1a2841d4629784c54fcb8ee3792610054a7f2c300dc7b17e6de9bd3fcdf8a969
- ib-338 (yaw 140.625 p-75, y135/y146.25): att1 generation FAILED
  service_overloaded, no image produced, NOT retried (lane rule + 4-call cap
  reached). NOT saved; existing assets/inbetween-raw/ib-338.png untouched,
  still GATE FAIL edge-touch x2-737 + speckle 0.1283,
  sha256 21c1a706bb85f47a404c7b4ffdd50904722da14e74efd29d344af5c19f538b03.
  Refs ready in refs/ib-338-{a,b}-magenta.png for one fresh attempt.

Rejects: none this run (rejects/ empty). Final verification: gate.py on saved
ib-278+328+329 = GATE PASS. Remaining: ib-338 one fresh attempt once
generation service recovers.
— Muse Cape (raw-alpha regen lane)
