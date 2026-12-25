# Unique drawn finish batch — pitch +45 (28) + pitch +60 (16) (lane unique-finish-top, Dec 22)

Method: 4 identity-locked image-model sheets (14+14+8+8 = 44 panels,
magenta #FF00FF), referenced to
`assets/master/MASTER-figure-front-nopupils-native.png` (frozen master,
read-only) + one anchor cell per sheet. Magenta-keyed clean alpha
(0 opaque magenta px in all installed cells, halo ≤0.313% of opaque),
sliced by connected components (exact 14/14/8/8), registered 800×1200 to
the prior transform cell bbox, ONE LANCZOS resample per installed cell.
All-white eyes NO pupils (visual audit of all 4 sheets), purple cowl /
white suit / black cape, stern closed mouth, muted tan-rose lips.
Installed into `assets/cells354/` ONLY, pitch +45/+60 transform cells
only; pre-existing source-art / generated-drawn-key / generated-drawn-unique
cells kept, not overwritten. Replaced transforms archived (43 files):
`assets/superseded-do-not-use/transform-cells-unique-finish-top/cells354/`.
Manifest `assets/cells354/manifest.json` provenance
`generated-drawn-unique` per cell (`unique_finish_top`: sheet, panel,
placed/target bbox, archived file, sha256, magenta/halo audit) +
`unique_finish_top_dec22` summary. Raw sheets + processor + install
report: `assets/generated-drawn/unique-finish-top/`.
Lane claimed in `lane-claims.json` as `unique-finish-top`.

## Honest count
Owed at start: 44 transform cells (p+45: 28, p+60: 16). Panels drawn: 44.
**Installed: 43** (p+45: 27, p+60: 16), 43 distinct sha256, no duplicates,
no warps/mirrors used to fake uniqueness.
- p+45 row: 31/32 unique (27 generated-drawn-unique this lane + 4
  pre-existing generated-drawn-key), **1 transform left** (reject below).
- p+60 row: **32/32 unique** (16 this lane + 8 earlier unique + 8 source-art),
  0 transform left.
- Global cells354 after batch: generated-drawn-unique 206,
  generated-drawn-key 88, source-art 33, transform-derived 27 (other rows
  + the 1 reject here), total 354.

## Rejected (not installed, redraw owed)
- y56.25 p+45: round oval eye lens (identity drift; angular white lens
  required — same precedent as y303.75 p+75 / y292.5+y303.75 p+30 rejects).
  Transform cell kept, labelled REJ on the row sheet.

## Gate
`python3 gate.py proof/sheets354-unique/p+45.png proof/sheets354-unique/p+60.png --lane unique-finish-top`
→ **GATE PASS** (sharpness lap 1711.1 / 1749.6, frozen masters hash ok,
flat-fill 1/0 px, halo 0%, lane ownership ok). Row sheets label
UNI/GEN/SRC/REJ per cell (32 yaw each).

## Honest flags
- Angle accuracy approximate: p+45 sheet B (y180–348.75) pitch reads
  shallower than nominal +45 (front-return panels nearer eye level);
  p+60 return yaw compressed toward front (y292.5 reads ~315, y337.5/y348.75
  both near front). Each panel is a genuinely unique drawing, not a repeat.
- Figure scale varies across yaw (registered to prior transform bboxes,
  inherited placement, same as prior lanes; pre-existing GEN keys read larger).
- Back-view capes are large flat black shapes with legs mostly covered,
  matching the p+60 back anchor.
- Owner verdict pending before treating as final masters.

— Muse Cape (lane unique-finish-top)
