# Drawn p-75 back-left fills — y191.25 / y202.5 / y213.75 (Dec 23)

Gap: y180 straight back → y225 back-left 3/4, extreme worm's-eye
(p-75, camera far below). Anchors:
`assets/cells354-spherical/cells/cell-y180_0_p-75.png` +
`cell-y225_0_p-75.png`. Generated ONE AT A TIME (serial), identity-locked
to both anchors, tiny purple cowl cap / white suit / black cape / huge
gray-blue boot soles, full body on magenta. No warp/composite/transform,
no sheet, no git.

## Anchor flag (read first)
Anchors y180 vs y225 are near-duplicates: ahash16 dist **3**, both read
near-symmetric straight-back (same flaw flagged in the pm75-back lane).
There is no true turn in the y225 anchor to interpolate toward. Fills are
drawn to TRUE turn geometry (near side image-RIGHT, per the pm60
back-left lane), monotonic y180 → y191.25 → y202.5 → y213.75, so the last
strip step y213.75 → y225 anchor appears to *lose* the turn and snap back
symmetric. That is the anchor's flaw, flagged for owner verdict — a
redrawn true-turn y225 anchor would sit one step beyond y213.75.

## Generation (3 calls, 3 used, 0 rejects, 0 overload)
- y191.25: `996297c5` accepted — barely turning: image-right arm sliver
  wider, image-right sole slightly larger, image-left cape point slightly
  lower, cowl slightly left of cape center.
- y202.5: `1217fa85` accepted — halfway back→back-left: image-right arm
  prominent, image-left thin sliver, cape diagonal (left point low),
  image-left sole narrower.
- y213.75: `15abcbda` accepted — three-quarters toward back-left:
  image-right arm fully prominent, image-left arm hidden, cape strongly
  diagonal, image-left sole narrow/angled/small, cowl far image-left.
  Raw background came dark magenta (mode (141,0,113); y202.5 (232,0,165))
  instead of #FF00FF — still magenta-dominant, flood-keyed clean, no
  residue in strip. Flagged, not hidden.

## Process
`process_pm75_back_left.py`, adapted from
`proof/drawn-pm60-back-left/process_pm60_back_left.py` with the pm75
adaptations proven in `proof/drawn-pm75-back/process_pm75_back.py`:
cowl component bounded rows<220/tops<190 (pm60 bound rows<160 cuts the
p-75 dome); measured scale-lock single-resample normalization to anchor
bbox (anchors h1001/1008, tops y137/129, widths 696/693) → all three
fills alpha bbox top y133, bottom y1137, h1005; widths 667/690/641
(narrowing as turn increases). Plain 800×1200 bboxes were h980/1023/981.
Magenta-dominance flood key + enclosed-pocket key (0 px all three),
despill cap g+30/dilation-3, unsharp RGB-only radius2/percent60 ×3
BEFORE palette correction, measured cowl correction to (90,30,90) with
alpha restore, non-cowl purple spill neutralized r=b=g
(1712/975/1152 px). Palette after: modes (90,30,90) all three,
semi-transparent purple px = 0. See `palette-correction.json`.
Re-running the process script reproduced all three cells byte-identical
(sha256 unchanged).

Honest drift: y202.5 cowl cap runs larger than anchors/other fills
(corrected cowl px 2923 vs 1645/1657) — owner verdict. Angle steps read
even among fills; the only non-monotonic step is into the flawed y225
anchor (see anchor flag).

## Cells
- `assets/cells354-drawn/pm75-back-left/cell-y191_25_p-75.png`
  (sha256 c6239cdd…)
- `assets/cells354-drawn/pm75-back-left/cell-y202_5_p-75.png`
  (sha256 5ea6f525…)
- `assets/cells354-drawn/pm75-back-left/cell-y213_75_p-75.png`
  (sha256 71979006…)
(each 800×1200 RGBA with `.gate.json` sidecar)

## Proof / audit
- Strip: `strip-pm75-back-to-back-left.png` (y180 anchor → y191.25 →
  y202.5 → y213.75 → y225 anchor, all slots filled)
- Individual proofs: `proof-cell-y191_25_p-75.png`,
  `proof-cell-y202_5_p-75.png`, `proof-cell-y213_75_p-75.png`
- Audit: `audit-pm75-back-left.json` — ahash16 neighbor dist
  [16, 28, 22, 35], neighbor_identical 0, anchor-vs-anchor dist 3.
- Strip viewed: monotonic true turn back → back-left among fills
  (slight asymmetry → prominent right arm/diagonal cape → strong
  diagonal, narrow left sole), identity/palette/scale consistent, no
  magenta residue/halo, no face/eyes. Last step snaps symmetric only
  because the y225 anchor itself is near-symmetric (anchor flag).

## Gate
`python3 gate.py` on 3 cells + strip + 3 proofs: **GATE PASS** (exit 0,
all checks; palette-lock-cowl delta [0,0,0] all three, clean alpha,
halo 0, semi-transparent purple 0, cell sharpness lap 875.7/1159.8/
1338.6, strip 2160.0 vs floor 400).

No sheet, no git (per lane direction). Gap complete 3/3 pending owner
verdict on angle reads + y202.5 cowl size + y225 anchor flaw.

— Muse Cape
