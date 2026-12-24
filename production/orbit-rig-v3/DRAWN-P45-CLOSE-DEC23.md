# p+45 intermediate row close — clean 226 → 258 (Dec 23)

Intermediate high-angle row (pitch halfway between p+60 and p+30)
integrated in yaw order, batches of 3 (final batch 2), via
`proof/integrate_clean.py` with spec `proof/integrate-p45-spec.json`.
All 32 drawn cells verified present (800×1200 RGBA, each with
`.gate.json` sidecar) in `assets/cells354-drawn/p45-*/cell-y*_p+45.png`
before integrating. Unlike the anchor rows, p+45 had no pre-existing
cells in clean-226: the whole 32-yaw row is new, inserted as entries
66–97 between y348.75 p+60 (entry 65) and y0 p+30 (entry 98).
Clean count 226 → 258/354. No other rows touched. **Pending owner
verdict on all 32** — integration/gate PASS is not approval, and the
flags below are owed his eye.

Naming normalized: `p45-back/cell-y135_p+45.png` →
`cell-y135_0_p+45.png` (matching every other integer-yaw cell), with
its sidecar, the `proof/drawn-p45-back/proof-cell-y135_0_p+45.png`
proof + sidecar, and references in that lane's audit /
palette-correction / process script / strip sidecar updated.
`proof/integrate_clean.py` minimally extended (`n += len(cells)`
instead of hardcoded `n += 3`, documented in-script) so the final
2-cell batch lands as clean-258, not clean-259.

## Batches / sheets / gate

| Batch (p+45 yaw) | Sheet | gate.py |
|---|---|---|
| y0 / 11.25 / 22.5 | proof/clean-229-sheet.png | PASS (lap 5242.0) |
| y33.75 / 45 / 56.25 | proof/clean-232-sheet.png | PASS (lap 5343.2) |
| y67.5 / 78.75 / 90 | proof/clean-235-sheet.png | PASS (lap 5231.4) |
| y101.25 / 112.5 / 123.75 | proof/clean-238-sheet.png | PASS (lap 5287.5) |
| y135 / 146.25 / 157.5 | proof/clean-241-sheet.png | PASS (lap 5155.6) |
| y168.75 / 180 / 191.25 | proof/clean-244-sheet.png | PASS (lap 5200.7) |
| y202.5 / 213.75 / 225 | proof/clean-247-sheet.png | PASS (lap 5250.1) |
| y236.25 / 247.5 / 258.75 | proof/clean-250-sheet.png | PASS (lap 5141.7) |
| y270 / 281.25 / 292.5 | proof/clean-253-sheet.png | PASS (lap 5212.3) |
| y303.75 / 315 / 326.25 | proof/clean-256-sheet.png | PASS (lap 5300.0) |
| y337.5 / 348.75 | proof/clean-258-sheet.png | PASS (lap 5206.6) |

Each batch was integrated and gated before the next (stop-on-FAIL;
none failed). Each with `clean-<n>-manifest.json` + sheet
`.gate.json`; NEW labels mark only the latest batch. Final clean-258
sheet viewed: p+45 row (entries 66–97) turns front → right profile →
back → left profile → front, no side-flip, identity/palette
consistent at sheet scale, high-angle read sits between the p+60 row
above it and the p+30 row below it. Manifest check: 258 entries, no
duplicate labels or files, p+45 entries exactly 32, pole-bottom last.

All cells: generated one at a time, identity-locked to same-yaw
p+60/p+30 neighbors, magenta key, palette-locked cowl target
(90,30,90), scale-interp lock, no warp/composite/transform, each
lane gate PASS on cells+strip+proofs (see per-lane docs in
`proof/drawn-p45-*/` and root `DRAWN-P45-*.md`).

## Honest flags by lane (from proof/drawn-p45-*/ + root DRAWN-P45-*.md)

- **Front y0/11.25/22.5** (`drawn-p45-front/`): shoulder/cape widths
  after registration (563/575/552 vs interp 648/642/571) read closer
  to the p+30 row than halfway, ahash confirms nearer p+30
  (y0 59 vs p+60 / 19 vs p+30; y11.25 56/28), while cowl dome/leg
  foreshortening read halfway — pitch read is the owner's call.
  y22.5 interp height is tall because its p+60 neighbor (h1090) is
  taller than the p+60 row norm; y22.5 yaw reads strong, maybe
  22.5–30. Rejects archived (y0 p+30-like and p+60-like takes,
  y11.25 yaw overshoot).
- **Front-right y33.75/45/56.25** (`drawn-p45-front-right/`):
  y45 pitch reads slightly shallow of halfway (width −10.9% vs
  interp, ahash 59 vs p+60 / 28 vs p+30); y56.25 reads slightly
  steep (ahash 11 vs p+60 / 27 vs p+30, head large) though
  width/height on interp. y56.25 first take rejected (yaw overshoot
  to near-profile).
- **Right y67.5/78.75/90** (`drawn-p45-right/`): y67.5 first take
  rejected (too steep/wide, closer to p+60); kept redraw pitch
  halfway but yaw a touch narrow (~70–75). y78.75 small cowl-top
  point. y90 pure profile, pitch slightly shallow of halfway.
- **Back-right y101.25/112.5/123.75** (`drawn-p45-back-right/`):
  pitch reads halfway, yaw monotonic; y123.75 vs p+30 ahash distance
  large (62) because the p+30 neighbor is mirrored (arm/cape sides
  swapped vs p+60/p+45) — neighbor flaw, flagged.
- **Back y135/146.25/157.5** (`drawn-p45-back/`): y135 scale
  −5.9% vs interp target (bbox h1053 vs target h1119; y146.25
  −1.3%, y157.5 −1.6%). y135 first draw rejected (ahash 2 vs p+30,
  near-duplicate); kept redraw steeper, arm-left matching the p+30
  anchor while the p+60 anchor is arm-right (anchors inconsistent).
  y146.25 reads steep.
- **Back-left y168.75/180/191.25** (`drawn-p45-back-left/`,
  `DRAWN-P45-BACK-LEFT-DEC23.md`): y168.75 first draw rejected
  (near p+30); redraw biases steep (ahash 35 vs p+60 / 63 vs p+30,
  head as large as p+60 neighbor). y180 cowl top has a drawn
  circular seam line not in neighbors.
- **Back-left2 y202.5/213.75/225** (`drawn-p45-back-left2/`,
  `DRAWN-P45-BACK-LEFT2-DEC23.md`): y202.5 sits very close to its
  p+60 neighbor (ahash16 distance 3) — pitch step down is small.
  All three p+30 neighbors are mirrored vs p+60 (prominent arm/cape
  sides swapped); NEW cells follow p+60 orientation, so p+45 vs
  p+30 ahash distances run large (72/73/70). Yaw step
  y213.75→y225 small (ahash 9).
- **Left y236.25/247.5/258.75** (`drawn-p45-left/`,
  `DRAWN-P45-LEFT-DEC23.md`): first y258.75 rejected (ahash 3 vs
  p+30, too close); redraw pitch halfway, yaw monotonic.
- **Front-left y270/281.25/292.5** (`drawn-p45-front-left/`):
  y270/y281.25 read nearer the p+30 neighbor in leg length, dome
  intermediate; y292.5 balanced halfway.
- **Front-left2 y303.75/315/326.25** (`drawn-p45-front-left2/`):
  widths 642/532/501 vs neighbor-mean 563/552/575 — neighbor widths
  swing wide between p+60 cape spread and p+30, width interp weak.
  y326.25 yaw reads between its neighbors; ahash nearer p+30
  (19 vs 69 to p+60).
- **Front2 y337.5/348.75** (`drawn-p45-front2/`): neighbor yaw
  inconsistency inherited — y348.75 p+60 neighbor reads ~337.5 turn
  while p+30 reads near-front; NEW y348.75 follows the p+60 turn, so
  the y337.5→y348.75 yaw step is small. Widths 500/562 vs interp
  559/613.

Row-wide: pitch reads are mixed shallow/steep per cell above rather
than uniformly halfway — that spread, the mirrored p+30 back
neighbors, and the y202.5 ahash-3-to-p+60 cell are the main owner
verdict items. No cell is a warp/composite/transform or a repeat of
a neighbor (rejects for near-duplicates are archived in lane `raw/`).

— Muse Cape
