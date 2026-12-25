# Drawn keys replacing transform cells — Dec 22 (lane A: drawn-keys)

Method: identity-locked image-model sheets (8 panels each, magenta #FF00FF),
magenta-keyed clean alpha (0 opaque magenta px, halo <0.3% per cell), panels
registered to the prior transform cell's measured bbox (height/top/centre,
800x1200 canvas), ONE LANCZOS resample per installed cell. Default eyes
all-white, NO pupils (visual audit of sheet); stern closed mouth, no pink
lips (lip v2 standard untouched — no mouth pieces edited). Proofs never
inputs; frozen masters untouched (gate hash PASS). Transform versions
archived in `assets/superseded-do-not-use/transform-cells-dec22/cells{354,266,178,144}/` (66 files).
Raw sheets + processor + install report: `assets/generated-drawn/drawn-keys-dec22/`.
Test sheet: `proof/drawn-keys-dec22-sheet.png` — `gate.py --lane drawn-keys` **GATE PASS** (sharpness lap 2762).

## Installed: 22 unique drawn keys
- Diagonal yaw level p0 (7/8): y22.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5
- Pitch +75 main yaw (7/7 new; y0 already drawn): y45, 90, 135, 180, 225, 270, 315
- Pitch ±45 front diagonals (8): y22.5/67.5/292.5/337.5 at p+45 and p-45

## Per-grid provenance (manifests updated, counts recomputed)
- cells354: 22 replaced → 26 generated-drawn-key, 40 source-art, 288 transform-derived (was 310)
- cells266: 7 replaced (p+75 main only; diagonals not in 15° grid) → 11 drawn, 40 source, 215 transform
- cells178: 22 replaced → 26 drawn, 40 source, 112 transform
- cells144: 15 replaced (no p75 row) → 15 drawn, 40 source, 89 transform

## Honest flags / owed
- y67.5 p0 REJECTED, not installed: generated panel has oversized round eye
  lens (identity drift); transform cell kept. Owed redraw.
- Pitch -75 main yaw (y45..315, 7 cells) OWED: generation call failed
  "service overloaded" and was not retried per runtime instruction.
- Remaining ±45 back diagonals (y112.5/157.5/202.5/247.5 at ±45) and all
  other transform cells (288 in 354) still transform-derived.
- Angle accuracy is approximate: some panels read ~10-20° off nominal
  (e.g. y157.5 p0 near-full back, y292.5 p0 near profile; ±45 panels read
  steeper, ~60°). Cape billows sideways in p+75 profiles. Owner verdict
  pending on sheet before treating as final masters.

— Muse Cape (lane drawn-keys)
