# Drawn p-60 back fills — y146.25 / y157.5 / y168.75 (Dec 23)

Gap: y135 back-right 3/4 → y180 straight back, extreme low angle (p-60, camera far below).
Anchors: `assets/cells354/cells/cell-y135_0_p-60.png` + `cell-y180_0_p-60.png`.
Generated one at a time, identity-locked to both anchors, tiny purple cowl cap /
white suit / black cape / huge boot soles, full body on magenta.
No warp/composite/transform, no sheet.

## Generation (4 calls, 3 used, 1 reject)
- y146.25: 1 call accepted (`ae07e94a`) — back-right, no face, viewer-left arm
  narrower than anchor, viewer-right arm thin sliver peeking, diagonal hem.
- y157.5: 1 call accepted (`1dadf978`) — halfway, both arms visible viewer-left
  larger; raw had purple shoulder blobs, spill-neutralized in process.
- y168.75: first call (`13c37d73`) REJECTED on view — read as the y135 anchor
  itself (wide viewer-left arm, strong diagonal hem); kept unused in `raw/`.
  Regen (`6b24da66`, straight-back anchor as base composition, slight turn)
  accepted — nearly straight back, narrow arm slivers viewer-left a touch
  wider, cape near symmetric, near-level hem.

## Process
`process_pm60_back.py`, adapted from `proof/drawn-pm30-back/process_pm30_back.py`:
raw 1280×1920 resized once (LANCZOS), magenta-dominance flood key +
enclosed-pocket key (60/122/3px), despill cap g+30 dilation-3, unsharp
RGB-only radius2/percent60 ×3 BEFORE palette correction, measured cowl
correction to (90,30,90) with alpha restore, non-cowl purple spill
neutralized r=b=g. Cowl modes (90,30,90) all three, semi-transparent
purple px = 0. See `palette-correction.json`.
Scale-lock adaptation: plain 800×1200 first pass gave bbox heights
1091/1106/1038 vs anchors 1120/1112 (y168.75 off-scale, lock band 1090–1120);
measured per-cell single-resample normalization (resize size/offset onto
800×1200 canvas, paste/crop is not a resample) → heights 1115/1116/1111,
tops y52/51/56 vs anchors y48/56, widths 725/728/698 vs anchors 718/736.
Honest drift: fill cowl caps run smaller than anchors; y146.25→y157.5 step is
small (ahash16 neighbor dist 14, similar hem/soles, right arm opens up);
owner verdict on angle reads.

## Cells
- `assets/cells354-drawn/pm60-back/cell-y146_25_p-60.png`
- `assets/cells354-drawn/pm60-back/cell-y157_5_p-60.png`
- `assets/cells354-drawn/pm60-back/cell-y168_75_p-60.png`
(each with `.gate.json` sidecar)

## Proof / audit
- Strip: `strip-pm60-back-right-to-back.png` (y135 anchor → 3 fills → y180 anchor)
- Individual proofs: `proof-cell-y*_p-60.png`
- Audit: `audit-pm60-back.json` — ahash16 neighbor dist [26, 14, 42, 30],
  neighbor_identical 0.
- Strip viewed: monotonic turn back-right → back, no near-dup, identity and
  palette consistent, no magenta fringe, purple shoulder blobs neutralized.

## Gate
`python3 gate.py` on 3 cells + strip + 3 proofs: **GATE PASS** (all checks,
incl. palette-lock-cowl delta 0, clean alpha, sharpness 1009–1183 cells vs
floor 400).

No sheet, no git (per lane direction).

— Muse Cape
