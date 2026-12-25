# Drawn p-30 back-left fills — y191.25 / y202.5 / y213.75 (Dec 23)

Gap: y180 straight back → y225 back-left 3/4, low angle (p-30, camera below).
Anchors: `assets/cells354/cells/cell-y180_0_p-30.png` +
`cell-y225_0_p-30.png`. Generated one at a time, identity-locked to both
anchors, purple cowl / white suit / black cape, full body on magenta.
No warp/composite/transform, no sheet, no git.
Orientation: near side is image-RIGHT per the p-30 anchors — no side-flip
in any accepted cell.

## Generation (4 calls, 1 failed, honest reassignment)
- y191.25: first call (`da31cbfb`) overshot — right arm fully prominent,
  read ~y202.5; honestly reassigned to y202.5 (left arm strip still
  visible, cape wide, left hem point lower). Regen (`0e444f47`) accepted
  for y191.25 — nearly straight back, no face, both arms visible with
  image-right slightly wider, cape near-symmetric.
- y202.5: call (`6a8d79a4`) read nearly back-left (right arm fully
  prominent, left arm thin sliver, cape asymmetric) — honestly
  reassigned to y213.75.
- y213.75: direct call failed service-overloaded (no file produced,
  not repeated).

## Process
`process_pm30_back_left.py`, adapted from
`proof/drawn-p0-back-left/process_p0_back_left.py` with the pm30
low-angle gate adaptations proven in `proof/drawn-pm30-back/`:
raw 1280×1920 resized once (LANCZOS) to 800×1200, magenta-dominance
flood key + enclosed-pocket key, despill cap g+30/dilation-3,
unsharp RGB-only radius2/percent60 ×3 BEFORE palette correction,
cowl component = largest purple component above row160 bounded
rows<160, measured correction to (90,30,90) with alpha restore,
non-cowl purple spill neutralized r=b=g (black-cape lock).
Palette after: modes (90,30,90) all three, semi-transparent purple
px = 0 all. See `palette-correction.json`.
Scale lock: fill alpha-bbox heights 1114/1107/1099 vs anchors 1120
(≤1.9%), tops y47/51/59 vs anchor y48, widths 602/612/590 vs
anchors 609/603 — no extra resample applied.

## Cells
- `assets/cells354-drawn/pm30-back-left/cell-y191_25_p-30.png`
- `assets/cells354-drawn/pm30-back-left/cell-y202_5_p-30.png`
- `assets/cells354-drawn/pm30-back-left/cell-y213_75_p-30.png`
(each with `.gate.json` sidecar)

## Proof / audit
- Strip: `strip-pm30-back-to-back-left.png` (y180 anchor → 3 fills → y225 anchor)
- Individual proofs: `proof-cell-y*_p-30.png`
- Audit: `audit-pm30-back-left.json` — ahash16 neighbor dist
  [13, 18, 16, 2], neighbor_identical 0, dist from y180 anchor
  [13, 23, 35, 35].
- Strip viewed: monotonic turn back → back-left (left arm shrinks to
  sliver, right arm grows, cape hem diagonal increases, cowl shifts
  image-left), no side-flip, identity consistent, no identical cells.
  Honest step notes: y213.75 sits close to y225 (ahash dist 2, though
  visually distinct — left sliver remains, cape narrower) and the
  y191.25→y202.5 step reads larger than later steps — owner verdict
  on angle reads. Small dark-plum cape-underside at y191.25 hem points.

## Gate
`python3 gate.py` on 3 cells + strip + 3 proofs: **GATE PASS** (all
checks, incl. palette-lock-cowl delta 0, clean alpha, sharpness
500–540 cells / 1211 strip vs floor 400).

No sheet, no git (per lane direction).

— Muse Cape
