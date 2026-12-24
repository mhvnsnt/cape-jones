# p-15 intermediate row close — clean 290 → 322 (Dec 23)

Intermediate slight-low-angle row (pitch halfway between p0 and
p-30) integrated in yaw order, batches of 3 (final batch 2), via
`proof/integrate_clean.py` with spec `proof/integrate-pm15-spec.json`.
All 32 drawn cells verified present (800×1200 RGBA, each with
`.gate.json` sidecar, distinct sha256) in
`assets/cells354-drawn/pm15-*/cell-y*_p-15.png` before integrating,
yaw 0–348.75 in 11.25 steps, no gaps. Unlike the anchor rows, p-15
had no pre-existing cells in clean-290: the whole 32-yaw row is new,
inserted as entries 194–225 between y348.75 p+0 (entry 193) and
y0 p-30 (entry 226). Clean count 290 → 322/354. No other rows
touched. **Pending owner verdict on all 32** — integration/gate PASS
is not approval, and the flags below are owed his eye. In particular
the ahash-0 pitch-quantization cells below should not be counted as
clean unique pitch steps until redrawn/verdicted.

## Batches / sheets / gate

| Batch (p-15 yaw) | Sheet | gate.py |
|---|---|---|
| y0 / 11.25 / 22.5 | proof/clean-293-sheet.png | PASS (lap 5341.2) |
| y33.75 / 45 / 56.25 | proof/clean-296-sheet.png | PASS (lap 5417.0) |
| y67.5 / 78.75 / 90 | proof/clean-299-sheet.png | PASS (lap 5328.5) |
| y101.25 / 112.5 / 123.75 | proof/clean-302-sheet.png | PASS (lap 5376.2) |
| y135 / 146.25 / 157.5 | proof/clean-305-sheet.png | PASS (lap 5273.0) |
| y168.75 / 180 / 191.25 | proof/clean-308-sheet.png | PASS (lap 5302.5) |
| y202.5 / 213.75 / 225 | proof/clean-311-sheet.png | PASS (lap 5347.3) |
| y236.25 / 247.5 / 258.75 | proof/clean-314-sheet.png | PASS (lap 5267.6) |
| y270 / 281.25 / 292.5 | proof/clean-317-sheet.png | PASS (lap 5332.6) |
| y303.75 / 315 / 326.25 | proof/clean-320-sheet.png | PASS (lap 5397.5) |
| y337.5 / 348.75 | proof/clean-322-sheet.png | PASS (lap 5309.1) |

Each batch was integrated and gated before the next (stop-on-FAIL;
none failed). Each with `clean-<n>-manifest.json` + sheet
`.gate.json`; NEW labels mark only the latest batch. Final clean-322
sheet viewed: p-15 row (entries 194–225) turns front → right
profile → back → left profile → front, no side-flip within the row,
identity/palette consistent at sheet scale, slight-low-angle read
sits between the p0 row above it and the p-30 row below it.
Manifest check: 322 entries, no duplicate labels or files, p-15
entries exactly 32, pole-bottom last.

All cells: generated one at a time, identity-locked to same-yaw
p0/p-30 neighbors, magenta key, palette-locked cowl target
(90,30,90), scale-interp lock, no warp/composite/transform, each
lane gate PASS on cells+strip+proofs (see per-lane docs in
`proof/drawn-pm15-*/` and root `DRAWN-PM15-*.md`).

## Honest flags by lane (from proof/drawn-pm15-*/ + root DRAWN-PM15-*.md)

- **Front y0/11.25/22.5** (`drawn-pm15-front/`,
  `DRAWN-PM15-FRONT-DEC23.md`): middle row reads halfway in
  feet/head/cape spread (ahash16 p0/new/p-30: y0 41/27, y11.25
  31/40, y22.5 39/33; 0 identical). Widths y0/y22.5 run +58/+56
  over interp (cape spread); heights locked exact. **y22.5 p-30
  anchor is side-flipped vs its p0 anchor**; new cell keeps p0
  turn direction. Rejects archived (y0 p-30-like, y11.25 yaw
  overshoots ×2, y22.5 p0-like/yaw overshoot).
- **Front-right y33.75/45/56.25** (`drawn-pm15-front-right/`):
  **pitch quantization toward p-30 — ahash16 p-15 vs p-30 dist
  0/0/1 (y33.75 and y45 identical ahash16, pixels differ)**; all
  three read close to p-30 (head small, boots large), not true
  halfway. Yaw dist y33.75→y45 = 1. Widths match p-30 widths
  (cape spread). **Orientation follows p-30 (near-arm viewer-right)
  while p0 anchors are near-arm viewer-left**, so the pitch strip
  flips at the p0 boundary. Redraw owed; do not count y33.75/y45
  as clean unique pitch steps until redrawn/verdicted.
- **Right y67.5/78.75/90** (`drawn-pm15-right/`): pitch reads
  closer to p0 eye-level than exact midpoint (ahash16 to p0
  13/15/7, to p-30 37/31/44; 0 identical). y78.75 emblem sliver
  absent, yaw reads ~82; first take rejected (head shrink/jaw
  drift). y90 registered once 0.9831 into height band.
- **Back-right y101.25/112.5/123.75** (`drawn-pm15-back-right/`):
  **pitch quantization — y123.75 ahash16 dist 0 vs p-30** (kept
  redraw after first take also dist 0; silhouette identical at
  16×16, file/sha distinct, head visibly larger); y101.25 also
  leans p-30 (8 vs p-30); y112.5 reads true slight-low (33).
  **Mirrored anchors**: p0 cape image-left/arm image-right vs
  p-30 cape image-right/arm image-left; new cells follow p-30,
  so p0 → p-15 flips side, p-15 → p-30 does not. Do not count
  y123.75 as a clean unique pitch step until redrawn/verdicted.
- **Back y135/146.25/157.5** (`drawn-pm15-back/`,
  `DRAWN-PM15-BACK-DEC23.md`): slight-low read intermediate
  (ahash16 vs p0/p-30: 67/29, 56/30, 45/11; 0 identical).
  **p0 anchors mirrored vs p-30** (near arm image-right/cape
  image-left vs near arm image-left/cape image-right); new cells
  follow p-30 for negative-pitch continuity, so p0 → p-15 flips
  side and p-15-vs-p0 distances run large.
- **Back-left y168.75/180/191.25** (`drawn-pm15-back-left/`):
  slight-low intermediate, yaw monotonic (ahash16 vs p0/p-30:
  43/35, 41/11, 47/18; 0 identical), but cape flare on
  y168.75/y191.25 reads closer to p-30 than p0 (widths 664/603
  vs p0 414/446, p-30 730/603); head/arms/legs intermediate.
- **Back-left2 y202.5/213.75/225** (`drawn-pm15-back-left2/`):
  slight-low intermediate (ahash16 p0/new/p-30: 36/35, 24/56,
  27/70; 0 identical). **All three p-30 neighbors are mirrored
  vs p0**; new cells follow p0 yaw orientation, so p-15-vs-p-30
  distances run large. y213.75 first take rejected p0-like;
  y225 first attempt service-overloaded, retried alone.
- **Left y236.25/247.5/258.75** (`drawn-pm15-left/`): pitch reads
  closer to p0 than exact midpoint — mild low angle only
  (ahash16 vs p0/p-30: 30/59, 22/69, 9/48; 0 identical).
  **p-30 anchors mirrored vs p0** (y258.75 faces right); new
  cells keep p0 facing. y236.25 cape wider than both anchors
  (w595 vs p0 455 / p-30 555); y258.75 jaw longer/more pointed
  than p0 anchor.
- **Front-left y270/281.25/292.5** (`drawn-pm15-front-left/`,
  `DRAWN-PM15-FRONT-LEFT-DEC23.md`): middle row reads halfway
  low-angle (ahash16 p0/new/p-30: 14/50, 13/32, 19/42; 0
  identical). **All three p-30 anchors mirrored vs p0** (facing
  right); new cells keep p0 left-facing yaw. Widths +80/+71/+78
  over interp (cape spread); heights/tops locked exact.
- **Front-left2 y303.75/315/326.25** (`drawn-pm15-front-left2/`):
  low-angle between anchors (ahash16 p0/new/p-30: 32/40, 36/43,
  38/58; 0 identical). **All three p-30 anchors side-flipped vs
  p0**; new cells keep p0 turn direction. y315 yaw a step past
  45 (far-eye sliver), pitch leans low on y303.75/y315. Widths
  +90/+68/+45 over interp. y326.25 first take rejected (yaw
  overshoot, near-duplicate of y315).
- **Front2 y337.5/348.75** (`drawn-pm15-front2/`,
  `DRAWN-PM15-FRONT2-DEC23.md`): middle row reads halfway
  (ahash16 p0/new/p-30: 38/52, 38/36; 0 identical). **Both p-30
  anchors side-flipped vs p0**; new cells keep p0 turn direction.
  Widths +89/+47.5 over interp (cape spread); heights locked.

Row-wide: the main owner-verdict items are the **three ahash-0
pitch-quantization cells (y33.75 and y45 vs p-30 in front-right,
y123.75 vs p-30 in back-right)**, the near-anchor cells (y56.25
dist 1 vs p-30, y101.25 dist 8, y90 dist 7 vs p0, y258.75 dist 9
vs p0, yaw pair y33.75→y45 dist 1), the **mirrored p0/p-30 anchor
convention mismatch across most of the row** (front-right and
back/back-right new cells follow p-30 orientation; front y22.5,
back-left2, left, front-left, front-left2 and front2 follow p0 —
so pitch steps flip side at one boundary or the other, and the
row's own orientation convention is not uniform until the owner
rules on which side the negative rows should carry), and the mixed
shallow/steep pitch leans per cell above rather than a uniformly
halfway read. No cell is a warp/composite/transform or a pixel copy
of a neighbor (rejects for near-duplicates/pitch misses are
archived in lane `raw/`, not landed).

— Muse Cape
