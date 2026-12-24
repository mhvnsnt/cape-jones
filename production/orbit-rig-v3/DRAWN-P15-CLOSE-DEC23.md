# p+15 intermediate row close — clean 258 → 290 (Dec 23)

Intermediate slight-high-angle row (pitch halfway between p+30 and
p0) integrated in yaw order, batches of 3 (final batch 2), via
`proof/integrate_clean.py` with spec `proof/integrate-p15-spec.json`.
All 32 drawn cells verified present (800×1200 RGBA, each with
`.gate.json` sidecar, distinct sha256) in
`assets/cells354-drawn/p15-*/cell-y*_p+15.png` before integrating,
yaw 0–348.75 in 11.25 steps, no gaps. Unlike the anchor rows, p+15
had no pre-existing cells in clean-258: the whole 32-yaw row is new,
inserted as entries 130–161 between y348.75 p+30 (entry 129) and
y0 p+0 (entry 162). Clean count 258 → 290/354. No other rows
touched. **Pending owner verdict on all 32** — integration/gate PASS
is not approval, and the flags below are owed his eye. In particular
the ahash-0 pitch-quantization cells below should not be counted as
clean unique pitch steps until redrawn/verdicted.

## Batches / sheets / gate

| Batch (p+15 yaw) | Sheet | gate.py |
|---|---|---|
| y0 / 11.25 / 22.5 | proof/clean-261-sheet.png | PASS (lap 5295.3) |
| y33.75 / 45 / 56.25 | proof/clean-264-sheet.png | PASS (lap 5374.8) |
| y67.5 / 78.75 / 90 | proof/clean-267-sheet.png | PASS (lap 5278.6) |
| y101.25 / 112.5 / 123.75 | proof/clean-270-sheet.png | PASS (lap 5339.6) |
| y135 / 146.25 / 157.5 | proof/clean-273-sheet.png | PASS (lap 5228.6) |
| y168.75 / 180 / 191.25 | proof/clean-276-sheet.png | PASS (lap 5262.6) |
| y202.5 / 213.75 / 225 | proof/clean-279-sheet.png | PASS (lap 5312.4) |
| y236.25 / 247.5 / 258.75 | proof/clean-282-sheet.png | PASS (lap 5217.4) |
| y270 / 281.25 / 292.5 | proof/clean-285-sheet.png | PASS (lap 5283.8) |
| y303.75 / 315 / 326.25 | proof/clean-288-sheet.png | PASS (lap 5360.9) |
| y337.5 / 348.75 | proof/clean-290-sheet.png | PASS (lap 5268.9) |

Each batch was integrated and gated before the next (stop-on-FAIL;
none failed). Each with `clean-<n>-manifest.json` + sheet
`.gate.json`; NEW labels mark only the latest batch. Final clean-290
sheet viewed: p+15 row (entries 130–161) turns front → right
profile → back → left profile → front, no side-flip,
identity/palette consistent at sheet scale, slight-high-angle read
sits between the p+30 row above it and the p0 row below it.
Manifest check: 290 entries, no duplicate labels or files, p+15
entries exactly 32, pole-bottom last.

All cells: generated one at a time, identity-locked to same-yaw
p+30/p0 neighbors, magenta key, palette-locked cowl target
(90,30,90), scale-interp lock, no warp/composite/transform, each
lane gate PASS on cells+strip+proofs (see per-lane docs in
`proof/drawn-p15-*/` and root `DRAWN-P15-*.md`).

## Honest flags by lane (from proof/drawn-p15-*/ + root DRAWN-P15-*.md)

- **Front y0/11.25/22.5** (`drawn-p15-front/`): y0 reads halfway
  (ahash 37 vs p+30 / 35 vs p0). y11.25 pitch reads closer to p+30
  (19/28; big dome, sloping shoulders, down-pointed feet; kept
  because both retries yaw-overshot, this one holds true 11.25
  yaw). y22.5 reads closer to p0 in silhouette (34/11, w439 vs
  interp 470, long neck, head turn strong ~22.5–30). Rejects
  archived (y0 p0-like and p+30-like takes, y11.25 yaw overshoots,
  y22.5 p0-like/yaw-strong and p+30-like).
- **Front-right y33.75/45/56.25** (`drawn-p15-front-right/`):
  **pitch quantization — y56.25 ahash16 identical to its p+30
  neighbor (dist 0; pixels differ), y33.75 dist 6**; both read
  steep/close to p+30 (head large, feet pointing down). y45 reads
  true halfway (14/19). y56.25 shallower redraw rejected (yaw
  overshoot to near-profile); first take kept for correct yaw.
  Redraw of y56.25 (and possibly y33.75) owed; do not count y56.25
  as a clean unique pitch step until redrawn/verdicted.
- **Right y67.5/78.75/90** (`drawn-p15-right/`,
  `DRAWN-P15-RIGHT-DEC23.md`): **pitch quantization — y67.5
  ahash16 dist 0 to p+30** (19 to p0; file/sha distinct, head-top/
  feet visibly less angled than p+30, but pitch reads closer to
  p+30 than midpoint). y78.75 narrower torso (w267 vs anchors
  337/301), small cowl-top point. y90 profile pitch separation
  subtle (1/3, anchors only 4 apart); emblem sliver matches the
  y90 anchors themselves.
- **Back-right y101.25/112.5/123.75** (`drawn-p15-back-right/`):
  **pitch quantization on all three — ahash16 dist 0 vs one anchor
  each** (y101.25 vs p0, alpha IoU 0.989; y112.5 vs p+30, IoU
  0.992; y123.75 vs p0, IoU 0.995). Interiors newly drawn
  (opaque-union pixel diff 15.0%/13.4%/10.0% vs the near anchor),
  not copies, but the 15° pitch step reads subtle. **Mirrored
  neighbors at y123.75**: p0 near arm right / cape left vs p+30
  near arm left / cape center-right; p+15 follows p0, so the
  p+15 → p+30 step is large (ahash 75).
- **Back y135/146.25/157.5** (`drawn-p15-back/`): **pitch
  quantization — y146.25 ahash16 0 vs p+30, y157.5 dist 3 vs
  p+30** (interiors newly drawn, pixel diff 7.14%/6.89% vs p+30,
  alpha IoU 0.9922/0.971). **Anchor inconsistency at y135**:
  p0 cape left / right arm exposed vs p+30 cape center / left arm
  prominent; p+15 follows p0, p+15 → p+30 step large (ahash 72).
  y135 scale −1.96% vs anchor mean (within 3% lock).
- **Back-left y168.75/180/191.25** (`drawn-p15-back-left/`): no
  silhouette quantization to an anchor (ahash 12/16, 5/7, 9/21 —
  0 zero pairs; pixel diff vs anchors 18.0–30.5%), but pitch step
  reads subtle at back view. y180 scale −2.23% vs anchor mean.
- **Back-left2 y202.5/213.75/225** (`drawn-p15-back-left2/`,
  `DRAWN-P15-BACK-LEFT2-DEC23.md`): **all three p+30 neighbors are
  mirrored vs p0** (prominent arm/cape/cheek sides swapped, same
  flaw flagged in p+45 back-left2); NEW cells follow p0 yaw
  orientation, so p+30-vs-p+15 ahash distances run large (48/70/79)
  while p+15-vs-p0 are 19/17/27. y202.5 cape sweeps wider/further
  right than its p0 neighbor. Scale −0.9%/−1.2%/−0.7% vs interp.
- **Left y236.25/247.5/258.75** (`drawn-p15-left/`,
  `DRAWN-P15-LEFT-DEC23.md`): y236.25 cape wider than both anchors
  (w496 vs p+30 390 / p0 455). y258.75 near-anchor pitch distances
  small (4/6, anchors 10 apart). Pitch reads subtle intermediate
  in all three.
- **Front-left y270/281.25/292.5** (`drawn-p15-front-left/`,
  `DRAWN-P15-FRONT-LEFT-DEC23.md`): y270 exact profile, pitch
  separation subtle (ahash 1 vs p+30 / 5 vs p0, anchors 4 apart).
  y281.25 mid pitch (7/6). y292.5 pitch closer to p0 than midpoint
  (20/7), ~19px tall vs p0 anchor; first attempt rejected (too
  top-down/small).
- **Front-left2 y303.75/315/326.25** (`drawn-p15-front-left2/`,
  `DRAWN-P15-FRONT-LEFT2-DEC23.md`): y303.75 pitch midway, slight
  p0 lean (23/19). y315/y326.25 pitch-lean p+30 (ahash 2/27 and
  11/20) and yaw a step left — redraw candidates if strict
  midpoint. y303.75 first attempt hit `service_overloaded`,
  retried serially.
- **Front2 y337.5/348.75** (`drawn-p15-front2/`,
  `DRAWN-P15-FRONT2-DEC23.md`): y337.5 pitch halfway-to-slightly-
  high (ahash 17/16); y348.75 near-front yaw correct, both elbow
  pads frontal with extra side sphere on viewer-right elbow, pitch
  midway (30/18). Rejects archived (y337.5 p+30-like, y348.75 yaw
  overshoot toward y337.5).

Row-wide: the main owner-verdict items are the **six ahash-0
pitch-quantization cells (y56.25 and y67.5 vs p+30; y101.25 and
y123.75 vs p0; y112.5 and y146.25 vs p+30)**, the near-anchor cells
(y33.75 dist 6, y90 1/3, y157.5 dist 3, y258.75 4/6, y270 1/5,
y315 dist 2), the **mirrored/inconsistent p+30 back neighbors**
(y123.75, y135, and all of y202.5/213.75/225 — NEW cells follow p0
orientation, so those pitch steps read large), and the mixed
shallow/steep pitch leans per cell above rather than a uniformly
halfway read. No cell is a warp/composite/transform or a pixel copy
of a neighbor (rejects for near-duplicates/pitch misses are
archived in lane `raw/`, not landed).

— Muse Cape
