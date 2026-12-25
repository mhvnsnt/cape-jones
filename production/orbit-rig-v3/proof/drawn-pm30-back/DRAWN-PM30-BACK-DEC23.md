# Drawn p-30 back fills — y146.25 / y157.5 / y168.75 (Dec 23)

Gap: y135 back-right 3/4 → y180 straight back, low angle (p-30, camera below).
Anchors: `assets/cells354/cells/cell-y135_0_p-30.png` + `cell-y180_0_p-30.png`.
Generated one at a time, identity-locked to both anchors, purple cowl / white suit /
black cape, full body on magenta. No warp/composite/transform, no sheet.

## Generation (3 raws used, 1 failed call, 1 reassignment)
- y146.25: 1 call accepted (`bd4170e5`) — back-right, no face, viewer-left arm
  prominent, viewer-right arm just peeking, cape asymmetric diagonal hem.
- y157.5: direct call failed service-overloaded (no file produced, not repeated);
  the y168.75 call (`871dee67`) read halfway on view (right arm ~half the left,
  hem still asymmetric) and was honestly reassigned to y157.5.
- y168.75: regen (`faed48ab`, narrow arm slivers) accepted — nearly straight back,
  arm slivers viewer-left a touch wider, cape near symmetric, level hem.

## Process
`process_pm30_back.py`, adapted from `proof/drawn-p0-back/process_p0_back.py`:
raw 1280×1920 resized once (LANCZOS) to 800×1200, magenta-dominance flood key +
enclosed-pocket key (53px y157.5, 0 others), despill, measured cowl correction
to (90,30,90) with alpha restore, RGB-only unsharp radius2/percent60 ×3.
Gate-driven adaptations (documented in script, rerun from raw each time):
unsharp before palette correction (post-correction unsharp drifted the small
low-angle cowl mode to (105,41,104), gate FAIL); cowl component selected as
largest purple component above row160 (top-2/largest pulled in plum cape
lining, which saturated purple; gate mode counts all purple-ish px and
dark-plum cape shading outvoted cowl); stronger despill cap g+30/dilation-3;
non-cowl purple spill neutralized r=b=g (black-cape lock).
Palette after: cowl modes (90,30,90) all three, semi-transparent purple px = 0.
See `palette-correction.json`.
Scale lock: fill alpha-bbox heights 1114/1109/1116 vs anchors 1120 (≤1%),
tops y50/54/47 vs anchor y48 — no extra resample applied.
Honest drift: fill capes run wider than anchors (bbox widths 601/662/730 vs
596/609; y168.75 notably wider with lower hem points); owner verdict.

## Cells
- `assets/cells354-drawn/pm30-back/cell-y146_25_p-30.png`
- `assets/cells354-drawn/pm30-back/cell-y157_5_p-30.png`
- `assets/cells354-drawn/pm30-back/cell-y168_75_p-30.png`
(each with `.gate.json` sidecar)

## Proof / audit
- Strip: `strip-pm30-back-right-to-back.png` (y135 anchor → 3 fills → y180 anchor)
- Individual proofs: `proof-cell-y*_p-30.png`
- Audit: `audit-pm30-back.json` — ahash16 neighbor dist [10, 22, 14, 21],
  neighbor_identical 0.
- Strip viewed: monotonic turn back-right → back, no near-dup, identity and
  palette consistent, no purple lining/speckle after spill neutralization.

## Gate
`python3 gate.py` on 3 cells + strip + 3 proofs: **GATE PASS** (all checks,
incl. palette-lock-cowl delta 0, clean alpha, sharpness 519–705 vs floor 400).

No sheet, no git (per lane direction).

— Muse Cape
