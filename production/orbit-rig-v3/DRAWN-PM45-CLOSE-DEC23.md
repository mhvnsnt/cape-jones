# p-45 intermediate row close — clean 322 → 354 (Dec 23)

Intermediate low-angle row (pitch halfway between p-30 and p-60)
integrated in yaw order, batches of 3 (final batch 2), via
`proof/integrate_clean.py` with spec `proof/integrate-pm45-spec.json`.
All 32 drawn cells verified present before integrating
(800×1200 RGBA, each with `.gate.json` sidecar, distinct sha256) in
`assets/cells354-drawn/pm45-*/cell-y*_p-45.png`, yaw 0–348.75 in
11.25 steps, no gaps or duplicates. The row had no pre-existing cells
in clean-322: the whole 32-yaw row is new, inserted as entries
258–289 between y348.75 p-30 (entry 257) and y0 p-60 (entry 290
after insertion; entry 258 in clean-322). Clean count 322 → 354/354.
No other rows touched, no drawing/redrawing in this integration.
**Pending owner verdict on all 32** — integration/gate PASS is not
approval, and the flags below are owed his eye. In particular the
steep-lean / near-p-60 cells below should not be counted as clean
halfway pitch steps until verdict/redraw.

Note: root `DRAWN-PM45-BACK-LEFT-DEC23.md` still says y191.25
MISSING 2/3; that is superseded — the lane audit
(`proof/drawn-pm45-back-left/audit-pm45-back-left.json`) records
y191.25 retry2 landed 3/3, and the cell is on disk and integrated
here (ahash16 vs p-30 42 / vs p-60 36).

## Batches / sheets / gate

| Batch (p-45 yaw) | Sheet | gate.py |
|---|---|---|
| y0 / 11.25 / 22.5 | proof/clean-325-sheet.png | PASS (lap 5372.9) |
| y33.75 / 45 / 56.25 | proof/clean-328-sheet.png | PASS (lap 5436.0) |
| y67.5 / 78.75 / 90 | proof/clean-331-sheet.png | PASS (lap 5362.1) |
| y101.25 / 112.5 / 123.75 | proof/clean-334-sheet.png | PASS (lap 5404.0) |
| y135 / 146.25 / 157.5 | proof/clean-337-sheet.png | PASS (lap 5311.8) |
| y168.75 / 180 / 191.25 | proof/clean-340-sheet.png | PASS (lap 5350.8) |
| y202.5 / 213.75 / 225 | proof/clean-343-sheet.png | PASS (lap 5392.0) |
| y236.25 / 247.5 / 258.75 | proof/clean-346-sheet.png | PASS (lap 5314.0) |
| y270 / 281.25 / 292.5 | proof/clean-349-sheet.png | PASS (lap 5376.6) |
| y303.75 / 315 / 326.25 | proof/clean-352-sheet.png | PASS (lap 5446.2) |
| y337.5 / 348.75 | proof/clean-354-sheet.png | PASS (lap 5365.5) |

Each batch was integrated and gated before the next (stop-on-FAIL;
none failed). Each with `clean-<n>-manifest.json` + sheet
`.gate.json`; NEW labels mark only the latest batch. Final clean-354
sheet viewed (full sheet + entries 241–320 crop): p-45 row (entries
258–289) sits between the p-30 row above it and the p-60 row below
it, turns front → right profile → back → left profile → front with
no side-flip within the row, identity/palette consistent at sheet
scale, and the low-angle read (sole size / head size) is generally
intermediate between p-30 and p-60 — with the steep exceptions
flagged below visible at sheet scale (y202.5/y213.75, y270/y281.25
and y315/y326.25 soles read close to their p-60 neighbors).
Manifest check: 354 entries, no duplicate labels or files, p-45
entries exactly 32 at entries 258–289, pole-bottom last.

All cells: generated one at a time, identity-locked to same-yaw
p-30/p-60 neighbors, pitch halfway between them, magenta key,
palette-locked cowl target (90,30,90), scale-interp lock (alpha bbox
height vs mean/interp of same-yaw p-30/p-60, uniform registration
single resample where the lane applied it), no
warp/composite/transform, each lane gate PASS on cells+strip+proofs
(see per-lane docs in `proof/drawn-pm45-*/` and root
`DRAWN-PM45-*.md`). Rejects/near-duplicates are archived in lane
`raw/` (not landed), not shipped as cells.

## Honest flags by lane (from proof/drawn-pm45-*/ + root DRAWN-PM45-*.md)

- **Front y0/11.25/22.5** (`drawn-pm45-front/`,
  `DRAWN-PM45-FRONT-DEC23.md`): middle row reads halfway in sole
  size, head size and cape spread (ahash16 p-30-vs-new / new-vs-p-60:
  y0 25/31, y11.25 26/36, y22.5 22/31; 0 identical). Widths run
  +70/+17/+40 over interp (cape spread, widest y0); heights locked
  exact. y11.25 turn reads a touch strong for 11.25. Rejects archived
  (y0 p-60-lean ×3 + p-30-like, y11.25 p-60-lean).
- **Front-right y33.75/45/56.25** (`drawn-pm45-front-right/`):
  y33.75 width w780 at cap vs interp w690 (+13%, cape spread),
  ahash closer to p-60 (34) than p-30 (50) — slightly steep of
  halfway. y45 balanced (36/34, exact interp bbox). y56.25 ahash
  closer to p-30 (14) than p-60 (27) — slightly shallow. First takes
  rejected all three (y33.75/y45 p-60 snap/steep, y56.25 ahash16
  identical to p-60 neighbor).
- **Right y67.5/78.75/90** (`drawn-pm45-right/`): pitch-intermediate
  but y67.5/y78.75 boot soles run large, closer to p-60 read than
  exact halfway; y90 clean halfway. **y78.75 scale h1044 vs target
  1107 (-5.7%)**, no registration applied; y67.5 -2.9%, y90 -0.3%.
  ahash16 vs p-60 / vs p-30: 25/23, 19/32, 20/15; 0 identical.
- **Back-right y101.25/112.5/123.75** (`drawn-pm45-back-right/`):
  reads pitch-halfway, yaw monotonic (ahash16 vs p-60 / vs p-30:
  21/23, 31/37, 45/62; 0 identical). **y123.75 scale h1055 vs
  target 1118 (-5.6%)**: first raw read correct -45 pitch but small
  (h964, -13.8%); the scale-meeting redraw was ahash16 dist 1 vs
  same-yaw p-60, a near-duplicate, REJECTED and not shipped; the
  correct-pitch raw was uniform-registered single resample instead
  (width 781; full registration to h1118 would make cape width
  828 > 800 and crop cape tips). y112.5 -2.4%, y101.25 +0.2%.
- **Back y135/146.25/157.5** (`drawn-pm45-back/`): reads
  pitch-halfway (ahash16 vs p-60 / vs p-30: 42/28, 39/28, 48/41;
  0 identical), but cape widths run wide: **y135 w717 equals the
  p-60 anchor** (p-30 w603), y146.25 w727 equals its p-60 anchor
  (w726; p-30 w601) with soles on the larger side, **y157.5 w745
  wider than both anchors** (p-30 w662 / p-60 w729) with long hem
  points. Scale -1.43% / +1.08% / -2.43%, none registered. y135
  first draw rejected too steep; dark cape highlight band
  neutralized to black-cape grey (see lane doc).
- **Back-left y168.75/180/191.25** (`drawn-pm45-back-left/`,
  `DRAWN-PM45-BACK-LEFT-DEC23.md` + audit): y168.75 steep bias
  (ahash16 43 vs p-30 / 28 vs p-60), y180 balanced (45/40),
  y191.25 retry2 (42/36); 0 identical. Scale y168.75 -0.81%,
  y180 registered 1.0449 from -4.3% to h1116. Root lane doc's
  "y191.25 MISSING" is superseded by the audit (see note above).
- **Back-left2 y202.5/213.75/225** (`drawn-pm45-back-left2/`,
  `DRAWN-PM45-BACK-LEFT2-DEC23.md`): **steep-lean — y202.5 and
  y213.75 read toward the p-60 neighbor (large soles, small cowl
  top), ahash16 vs p-60 only 2 / 6** (vs p-30 56 / 39); pitch step
  from p-60 is small, owner may reject/redraw — do not count these
  as clean halfway steps until verdict. y225 reads pitch-halfway
  (24 vs p-30 / 47 vs p-60) but its cape right-edge lining was
  purple-ish in raw (mode (46,35,48), 6118 px), measured-corrected
  to cape black (20,18,22); dark speckled lining texture remains.
  Scale -0.5% / -0.6% / -1.7%, no registration.
- **Left y236.25/247.5/258.75** (`drawn-pm45-left/`,
  `DRAWN-PM45-LEFT-DEC23.md`): reads pitch-halfway, yaw monotonic
  (ahash16 vs p-60 / vs p-30: 20/42, 17/55, 52/45; 0 identical);
  y247.5 sole large, ahash closer to p-60 than p-30, though sole
  and head visibly intermediate in strip. Scale +1.5% / +0.1% /
  -1.7%.
- **Front-left y270/281.25/292.5** (`drawn-pm45-front-left/`,
  `DRAWN-PM45-FRONT-LEFT-DEC23.md`): **y270/y281.25 read steep,
  closer to p-60 than halfway** (large sole, small head, wide cape;
  ahash16 new-vs-p-60 13 / 10, p-30-vs-new 33 / 33); y292.5 true
  halfway (31/32) after its steep near-duplicate first take
  (ahash 8 vs p-60) was rejected. Widths y270/y281.25 +152/+118
  over interp and +47/+13 over the wider p-60 anchor; y292.5 -58
  vs interp. Heights/tops locked within 2px. y292.5 cowl mode
  (81,27,81) delta [9,3,9] within gate tol 12.
- **Front-left2 y303.75/315/326.25** (`drawn-pm45-front-left2/`,
  `DRAWN-PM45-FRONT-LEFT2-DEC23.md`): **pitch steep-lean all
  three** — sole/head closer to p-60 than halfway (ahash16
  new-vs-p-60 25 / 11 / 12, p-30-vs-new 45 / 37 / 43); y315 face
  profile-lean. Widths +56/+98/+83 over interp, edges near frame;
  heights/tops locked exact. y315 first take rejected (dark-purple
  bg, profile-yaw near-duplicate of y303.75).
- **Front2 y337.5/348.75** (`drawn-pm45-front2/`,
  `DRAWN-PM45-FRONT2-DEC23.md`): middle row reads halfway at both
  yaws (ahash16 p-30-vs-new / new-vs-p-60: 25/27, 31/37;
  0 identical). y337.5 width +50.5 over interp (cape spread);
  y348.75 width -18.5 under interp, raw drift +7.13% registration
  shrink single resample. Heights locked exact. y337.5 p-60-lean
  first take rejected.

Row-wide: the main owner-verdict items are the **steep-lean /
near-p-60 cells (y202.5 ahash 2 and y213.75 ahash 6 vs p-60 in
back-left2; y270 13, y281.25 10 in front-left; front-left2 all
steep, y315 11 / y326.25 12; plus milder steep bias y168.75,
y33.75, y67.5/y78.75 soles, y247.5)**, the **scale deviations
y123.75 -5.6% (width-capped registration, correct-pitch raw kept
over a near-duplicate redraw) and y78.75 -5.7% (unregistered)**,
cape widths at/over the p-60 anchor (y135 w717 = p-60, y146.25
w727 = p-60, y157.5 w745 > both anchors, y270/y281.25 over the
wider anchor) and widths over interp across the front rows
(front +70/+17/+40, front-right y33.75 +13% at cap, front-left2
+56/+98/+83, front2 y337.5 +50.5), the y225 cape-lining
correction, and the one shallow lean (y56.25). **Mirrored-anchor
convention:** no lane doc reports a p-30-vs-p-60 orientation
mismatch for this row — where stated, new cells match both anchors
(front-left anchors face image-right / cape image-left, front near
side viewer-right, front2 near side viewer-left) and no lane
reports a flip within the row; the row therefore inherits the
negative-pitch rows' orientation convention documented in the p-15
close (mirrored vs p0 in several sectors), so the owner's ruling on
which side the negative rows should carry applies to p-45 too. No
cell is a warp/composite/transform or a pixel copy of a neighbor
(rejects for near-duplicates/pitch misses are archived in lane
`raw/`, not landed).

— Muse Cape
