# Drawn p+0 back fills — y146.25 / y157.5 / y168.75 (Dec 23)

Gap: y135 back-right 3/4 → y180 straight back, eye level (p+0).
Anchors: `assets/cells354/cells/cell-y135_0_p+0.png` + `cell-y180_0_p+0.png`.
Generated one at a time, identity-locked to both anchors, purple cowl / white suit /
black cape, full body on magenta. No warp/composite/transform, no sheet.

## Generation (5 calls, 2 rejects)
- y146.25: 1 call accepted (`819684ed`) — back-right, tiny tan cheek sliver,
  right arm prominent, right thigh/belt visible, cape left-of-center.
- y157.5: first call (`9512ea94`) REJECTED near-dup of y146.25; regen
  (`d78ee991`) accepted — halfway, no face, cape covers thighs, both arms
  visible, right larger.
- y168.75: first call (`e7c7a30f`) REJECTED near-dup of y157.5 (ahash16
  neighbor dist 3); regen (`e4ebe24d`) accepted — nearly straight back,
  near-symmetric cape/arms, hem raised toward y180 anchor.
Rejected raws kept in `raw/` for provenance, not used in cells.

## Process
`process_p0_back.py`, adapted exactly from `proof/drawn-p30-back/`: raw
1280×1920 resized once (LANCZOS) to 800×1200, magenta-dominance flood key +
enclosed-pocket key, despill, measured cowl correction to (90,30,90) with
alpha restore, RGB-only unsharp radius2/percent60 ×3.
Palette after: modes (90,30,90)/(90,30,90)/(90,30,89), semi-transparent
purple px = 0 all. See `palette-correction.json`.
Scale lock: fill alpha-bbox heights 1105/1105/1103 vs anchors 1119 (≤1.5%),
tops y55–57 vs anchor y48 — no extra resample applied.

## Cells
- `assets/cells354-drawn/p0-back/cell-y146_25_p+0.png`
- `assets/cells354-drawn/p0-back/cell-y157_5_p+0.png`
- `assets/cells354-drawn/p0-back/cell-y168_75_p+0.png`
(each with `.gate.json` sidecar)

## Proof / audit
- Strip: `strip-p0-back-right-to-back.png` (y135 anchor → 3 fills → y180 anchor)
- Individual proofs: `proof-cell-y*_p+0.png`
- Audit: `audit-p0-back.json` — ahash16 neighbor dist [23, 16, 10, 19],
  neighbor_identical 0, dist from y135 anchor [23, 37, 39, 48].
- Strip viewed: monotonic turn back-right → back, no near-dup, identity
  consistent. Honest drift note: y146.25/y157.5 cape hems run longer than
  the y180 anchor hem; owner verdict on angle reads + hem.

## Gate
`python3 gate.py` on 3 cells + strip + 3 proofs: **GATE PASS** (all checks,
incl. palette-lock-cowl delta ≤1, clean alpha, sharpness 990–1311 vs floor 400).

No sheet, no git (per lane direction).

— Muse Cape
