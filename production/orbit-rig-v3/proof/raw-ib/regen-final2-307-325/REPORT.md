# Raw-alpha regen ROUND 2 ib-307 / ib-325

Single-panel 800x1200 gens. Refs: both anchors FULL-SCALE non-inset (native
800x1200 pasted at 0,0 on solid magenta, no resize), cowl flattened to
RGB(90,30,90) IN REFS ONLY, cape flattened to pure black in refs only.
ONE magenta key only (R>140,G<90,B>100 -> alpha0). RAW ALPHA LAW: no
palette correction/smoothing/resample/warp/flood-key/crossfade/hand-fill.
Gate staged via python3 gate.py with asset .gate.json sidecar.
ahash16 = composite (40,40,50), L, 16x16, bit>mean.

| ib | target | att | gate | cowl mode (delta) | speckle | sharp | margins L/T/R/B | height vs anchors | ahash A/B | saved |
|---|---|---|---|---|---|---|---|---|---|---|
| 307 | y174.375 p-60 | 1 | PASS | (89,26,93) [1,4,3] | 0.0000 | 847.9 | 36/56/35/36 | 1108 vs 1112/1112 | 22/16 | YES |
| 325 | y5.625 p-75 | 1 | FAIL palette | (76,30,77) [14,0,13] | 0.0008 | 1226.2 | 58/210/66/207 | 783 vs 790/819 | 9/8 | NO |
| 325 | y5.625 p-75 | 2 | FAIL speckle | (99,30,89) [9,0,1] | 0.0840 | 2434.2 | 66/204/66/194 | 802 vs 790/819 | 10/3 | NO |

- ib-307 att1 SAVED assets/inbetween-raw/ib-307.png sha256
  8cfa041377904c01db39b8622b2455c112553a2a6876bdbf9584c9d2d47c6632.
  Full-scale refs + explicit full-height prompt fixed the round-1 scale pop:
  h1108 vs anchors h1112 (was h940), margins 36/56/35/36 all >0, centered.
  Visually midway (strip-A-att1-B.jpg top row: cape flare/boot angles between
  y168.75 and y180 anchors). Final gate on saved asset: PASS.
- ib-325 att1 GATE FAIL palette: darker/flatter emphasis overshot — cowl
  (76,30,77) too dark, delta [14,0,13] > tol 12 (speckle fixed: 0.0008).
  Visually midway, scale good. Reject rejects/ib-325-att1.png.
- ib-325 att2 GATE FAIL speckle: cowl (99,30,89) delta [9,0,1] palette PASS,
  scale h802, ahash 10/3, visually midway (strip-325-A-att2-B.jpg), but cowl
  speckle 0.0840 > 0.035. Reject rejects/ib-325-att2.png. 2-attempt cap
  reached; existing ib-325 asset untouched.
- Remaining: ib-325 needs a fresh attempt in a later round (palette landed
  in range on att2; flat/no-speckle cowl is the remaining blocker).

Saved 1/2. Sidecars in assets/inbetween-raw/ unchanged.
Rejects/staging/refs/gen/process.py/qc.json/strips in this dir.
— Muse Cape (raw-alpha regen lane)
