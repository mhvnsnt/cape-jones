# Drawn p+0 back-left fills — y191.25 / y202.5 / y213.75 (Dec 23)

Gap: y180 straight back → y225 back-left 3/4, eye level (p+0).
Anchors: `assets/cells354-spherical/cells/cell-y180_0_p+0.png` +
`cell-y225_0_p+0.png`. Generated one at a time, identity-locked to both
anchors, purple cowl / white suit / black cape, full body on magenta.
No warp/composite/transform, no sheet, no git.
Orientation: near side is image-LEFT per the p0 anchors (opposite the
p30 back-left strip) — no side-flip in any accepted cell.

## Generation (4 calls, 1 reject, no reassignment)
- y191.25: first call (`b156e4a6`) REJECTED overshoot — read ~y213.75
  (left arm fully prominent, thigh exposed); regen (`c3206753`) accepted
  — nearly straight back, no face/skin, both arms visible with image-left
  slightly larger, cape near-symmetric.
- y202.5: 1 call accepted (`19905bf2`) — halfway, tiny tan cheek sliver
  at image-left cowl edge, image-left arm clearly larger, narrow white
  thigh strip, cape asymmetric toward image-right.
- y213.75: 1 call accepted (`fa724bee`) — nearly back-left 3/4, small
  tan cheek sliver image-left, near arm prominent, white torso/belt/thigh
  exposed, far arm peeking, cape asymmetric.
Rejected raw kept in `raw/` for provenance, not used in cells.

## Process
`process_p0_back_left.py`, adapted exactly from
`proof/drawn-p30-back-left/process_p30_back_left.py`: raw 1280×1920
resized once (LANCZOS) to 800×1200, magenta-dominance flood key +
enclosed-pocket key, despill, measured cowl correction to (90,30,90)
with alpha restore, RGB-only unsharp radius2/percent60 ×3.
Palette after: modes (90,30,90) all three, semi-transparent purple
px = 0 all. See `palette-correction.json`.
Scale lock: fill alpha-bbox heights 1105/1105/1117 vs anchors 1120
(≤1.4%), tops y55/56/51 vs anchor y48 — no extra resample applied.

## Cells
- `assets/cells354-drawn/p0-back-left/cell-y191_25_p+0.png`
- `assets/cells354-drawn/p0-back-left/cell-y202_5_p+0.png`
- `assets/cells354-drawn/p0-back-left/cell-y213_75_p+0.png`
(each with `.gate.json` sidecar)

## Proof / audit
- Strip: `strip-p0-back-to-back-left.png` (y180 anchor → 3 fills → y225 anchor)
- Individual proofs: `proof-cell-y*_p+0.png`
- Audit: `audit-p0-back-left.json` — ahash16 neighbor dist [2, 28, 27, 3],
  neighbor_identical 0, dist from y180 anchor [2, 28, 47, 46].
- Strip viewed: monotonic turn back → back-left, no side-flip, identity
  consistent, no identical/near-duplicate cells. Honest step note: the
  end steps read smaller than the middle steps (y191.25 sits close to
  y180, y213.75 close to y225, per ahash dist 2/3) — owner verdict on
  angle reads.

## Gate
`python3 gate.py` on 3 cells + strip + 3 proofs: **GATE PASS** (all
checks, incl. palette-lock-cowl delta 0, clean alpha, sharpness
1182–1955 vs floor 400).

No sheet, no git (per lane direction).

— Muse Cape
