# Drawn p-75 back fills — y146.25 / y157.5 / y168.75 (Dec 23)

Gap: y135 back-right 3/4 → y180 straight back, worm's-eye (p-75, camera far below).
Anchors: `assets/cells354-spherical/cells/cell-y135_0_p-75.png` +
`cell-y180_0_p-75.png`. Generated ONE AT A TIME, identity-locked to both anchors,
tiny purple cowl cap / white suit / black cape / huge boot soles, full body on
magenta. No warp/composite/transform, no clean sheet, no git.

## Anchor flag (read first)
Anchors y135 vs y180 are near-duplicates: ahash16 dist **5**, both read
near-symmetric straight-back (y225 anchor likewise). There is no strong turn in
the y135 anchor to interpolate from. Fills below are drawn to true decreasing
turn (monotonic among fills → y180), so the strip step y135 anchor → y146.25
appears to *gain* turn. That is the anchor's flaw, flagged for owner verdict —
a redrawn true-turn y135 anchor would sit beyond y146.25.

## Generation (4 calls, 3 used, 1 reject)
- y146.25 first draw (`44c3a860`) REJECTED on strip view — near-symmetric
  near-repeat of anchors, cowl cap much smaller, no readable turn; kept unused
  in `raw/`.
- y146.25 regen (`920afecd`) accepted — clear back-right turn: viewer-left arm
  wide, viewer-right thin sliver, diagonal cape hem (viewer-right tip lower),
  left sole larger.
- y157.5 (`222033d2`) accepted — halfway, both arms open, viewer-left slightly
  larger, hem almost level, cowl anchor-size.
- y168.75 (`da73a525`) accepted — nearly straight back, equal arm slivers,
  symmetric level hem, cowl anchor-size.

## Process
`process_pm75_back.py`, adapted from `proof/drawn-pm60-back/process_pm60_back.py`:
raw 1280×1920, magenta-dominance flood key + enclosed-pocket key, despill cap
g+30 dilation-3, unsharp RGB-only radius2/percent60 ×3 BEFORE palette correction,
measured cowl correction to (90,30,90) with alpha restore, non-cowl purple spill
neutralized r=b=g. p-75 adaptation: cowl component bounded rows<220/tops<190.
Cowl modes (90,30,90)/(90,30,89)/(90,30,89), semi-transparent purple px = 0.
See `palette-correction.json`.
Scale-lock: anchors bbox h1009/1001, tops y129/137, widths 712/696. Measured
per-cell single-resample normalization (resize size/offset onto 800×1200 canvas,
paste/crop is not a resample) → heights 1004/1006/1005, tops y134/133/133,
widths 690/696/698.
Honest drift: y146.25 cowl cap runs smaller than anchors/other fills
(corrected cowl px 1077 vs 2578/2484); y157.5→y168.75 step is small
(ahash16 neighbor dist 4, both near-symmetric as geometry dictates);
owner verdict on angle reads.

## Cells
- `assets/cells354-drawn/pm75-back/cell-y146_25_p-75.png`
- `assets/cells354-drawn/pm75-back/cell-y157_5_p-75.png`
- `assets/cells354-drawn/pm75-back/cell-y168_75_p-75.png`
(each with `.gate.json` sidecar, 800×1200 RGBA)

## Proof / audit
- Strip: `strip-pm75-back-right-to-back.png` (y135 anchor → 3 fills → y180 anchor)
- Individual proofs: `proof-cell-y*_p-75.png`
- Audit: `audit-pm75-back.json` — ahash16 neighbor dist [24, 22, 4, 3],
  neighbor_identical 0, anchor-vs-anchor dist 5.
- Strip viewed: fills monotonic decreasing turn back-right → back
  (diagonal hem/wide left arm → both arms open → symmetric level hem),
  identity and palette consistent, scale consistent, no magenta fringe.
  First strip step non-monotonic only because y135 anchor itself reads
  straight-back (see anchor flag).

## Gate
`python3 gate.py` on 3 cells + strip + 3 proofs: **GATE PASS** (all checks,
incl. palette-lock-cowl delta ≤1, clean alpha, sharpness 762–1042 cells vs
floor 400).

No clean sheet, no git (per lane direction).

— Muse Cape
