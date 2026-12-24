# Drawn p-60 back-left fills — y191.25 / y202.5 / y213.75 (Dec 23)

Gap: y180 straight back → y225 back-left 3/4, extreme worm's-eye
(p-60, camera far below). Anchors: `assets/cells354/cells/cell-y180_0_p-60.png`
+ `cell-y225_0_p-60.png`. Generated one at a time, identity-locked to both
anchors, purple cowl dome / white suit / black cape / gray soles, full body
on magenta. No warp/composite/transform, no sheet, no git.
Orientation: near side is image-RIGHT per the p-60 anchors — no side-flip.

## Generation (y191.25 landed on retry — 3/3)
- y191.25: first lane failed service-overloaded twice. Retry Dec 23 late:
  two both-anchor calls (`fe091dd0`, `b9df4d83`) overshot to a y202.5-like
  read (full image-right arm, strongly asymmetric soles) — rejected; one
  call lost to service restart (no file); accepted `961f04e0` drawn from
  the y180 anchor alone with a tiny-turn spec (both-anchor refs quantized
  to y202.5) — nearly straight back, both soles near-symmetric (right
  slightly larger), both arm slivers (right slightly wider), cape
  near-symmetric, image-left point slightly lower.
- y202.5: `d9d1e79a` accepted — halfway back→back-left, image-right arm
  prominent, image-left sliver, cape asymmetric image-left point low,
  soles asymmetric (right larger).
- y213.75: `91968418` accepted — nearly back-left, image-right arm fully
  prominent, image-left sole narrower/angled, cape diagonal stronger,
  still a step short of y225 anchor.

## Process
`process_pm60_back_left.py`, adapted from
`proof/drawn-pm30-back-left/process_pm30_back_left.py` (pm30 low-angle
gate adaptations): raw 1280×1920 resized once (LANCZOS) to 800×1200,
magenta-dominance flood key + enclosed-pocket key (30px y191.25, 212px
y202.5, 287px y213.75), despill cap g+30/dilation-3, unsharp RGB-only radius2/percent60
×3 BEFORE palette correction, cowl component = largest purple component
above row160 bounded rows<160, measured correction to (90,30,90) with
alpha restore, non-cowl purple spill neutralized r=b=g (1053/776/1433px).
Palette after: modes (90,30,90) all three, semi-transparent purple px = 0.
See `palette-correction.json`.
Scale lock: y191.25 alpha bbox [35,58,765,1165] = 731×1108 vs y180 anchor
737×1113 and y202.5 739×1112 (≤0.8%); other fills heights 1112/1106 vs
anchors 1112/1120 (≤1.3%) — no extra resample applied. Re-running the
process script reproduced y202.5/y213.75 byte-identical (sha unchanged).

## Cells
- `assets/cells354-drawn/pm60-back-left/cell-y191_25_p-60.png`
  (sha256 c95b0c0b…)
- `assets/cells354-drawn/pm60-back-left/cell-y202_5_p-60.png`
- `assets/cells354-drawn/pm60-back-left/cell-y213_75_p-60.png`
(each with `.gate.json` sidecar)

## Proof / audit
- Strip: `strip-pm60-back-to-back-left.png` (y180 anchor → y191.25 →
  y202.5 → y213.75 → y225 anchor, all slots filled)
- Individual proofs: `proof-cell-y191_25_p-60.png`,
  `proof-cell-y202_5_p-60.png`, `proof-cell-y213_75_p-60.png`
- Audit: `audit-pm60-back-left.json` — ahash16 neighbor dist
  [9, 28, 31, 22], neighbor_identical 0.
- Strip viewed: monotonic turn back → back-left, no side-flip, identity
  and palette consistent, no magenta residue/halo. Honest flags: the
  y180→y191.25 step is small (correct for 11.25° near straight back; right
  arm sliver/sole slightly larger, cape left point slightly lower), the
  y191.25→y202.5 step reads larger, the y202.5→y213.75 step reads small,
  and the fills' capes run wider than the y225 anchor — owner verdict on
  angle reads.

## Gate
`python3 gate.py` on 3 cells + strip + 3 proofs: **GATE PASS** (all
checks, incl. palette-lock-cowl delta 0 all three, clean alpha, sharpness
921/1230/1286 cells, 2520 strip vs floor 400).

No sheet, no git (per lane direction). Gap complete 3/3 pending owner
verdict.

— Muse Cape
