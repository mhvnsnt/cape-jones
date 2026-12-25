# Regen ib-270, ib-273, ib-277, ib-278 — single-panel 800x1200 raw-alpha

Method: both anchors as refs on solid magenta, refs inset-padded (0.94) with
cowl flattened to RGB(90,30,90) IN REFS ONLY (ib-273 att2 used full-scale
refs); one generation at a time; ONE magenta key only (R>140,G<90,B>100 ->
alpha 0); no palette/smooth/resample/warp/flood/crossfade/hand-fill.
Gate staged via `python3 gate.py` with asset .gate.json sidecar copied next
to staged file. ahash16 = composite (40,40,50), L, 16x16, bit>mean.

## Results (3/4 saved)

- ib-270 (yaw 118.125 p-45, y112.5/y123.75): att1 GATE PASS. Cowl mode
  (87,32,87) delta 3/2/3, speckle 0.0026 (was 0.0368), sharpness 1027.0.
  Margins L89 T82 R80 B86, center 404.5,598. ahash16 dist A16/B36.
  Visually midway/distinct. SAVED assets/inbetween-raw/ib-270.png
  sha256 7b50d86249b48d3a94de1e981ed7b46367fd2df153e213e003553895cbb7f426
- ib-273 (yaw 151.875 p-45, y146.25/y157.5): att1 REJECT cowl (133,24,159)
  too magenta + shrunk (margins 62/142/30/132, ahash 32/24); att2 REJECT
  cowl (41,32,42) too dark (margins 21/50/11/42, ahash 7/29); att3 GATE
  PASS cowl (88,28,87) delta 2/2/3, speckle 0.0179, sharpness 730.1.
  Margins L58 T79 R60 B62, center 399,608.5. ahash16 dist A9/B31.
  Visually midway/distinct. SAVED assets/inbetween-raw/ib-273.png
  sha256 a884ec919448da598b28c4f3799cfeff551154b6c6354e84794a697ce1cf0cfa
- ib-277 (yaw 196.875 p-45, y191.25/y202.5): att1 GATE PASS. Cowl mode
  (89,32,90) delta 1/2/0, speckle 0.0033 (was 0.0471), sharpness 961.7.
  Margins L39 T84 R39 B78, center 400,603. ahash16 dist A30/B12.
  Visually midway/distinct. SAVED assets/inbetween-raw/ib-277.png
  sha256 738025d7b40eb44bed9b96d2dcef383bdbd340e74546d7573f73d9c1c22f2910
- ib-278 (yaw 208.125 p-45, y202.5/y213.75): att1 REJECT cowl (132,43,128)
  too bright (margins 48/83/38/78, ahash 13/29, speckle 0.0000); att2 REJECT
  cowl (76,27,78) delta 14/3/12, just too dark (margins 52/93/50/75,
  ahash 42/14, speckle 0.0010); att3 generation FAILED service_overloaded,
  no image, not retried per lane rule. NOT saved; existing
  assets/inbetween-raw/ib-278.png untouched (still prior GATE FAIL,
  palette blue delta14).

Rejects: proof/raw-ib/regen-final-270-273-277-278/rejects/
(ib-273-att1/att2, ib-278-att1/att2 + sidecars). Strips strip-270/273/277.png,
refs/, raw/, staging/, process-270-273-277-278.py in same dir.
Final verification: gate.py on saved ib-270+273+277 = GATE PASS.
Remaining: ib-278 one fresh attempt (medium-plum formula that passed
273 att3 / 277 att1) once generation service recovers.
— Muse Cape (raw-alpha regen lane)
