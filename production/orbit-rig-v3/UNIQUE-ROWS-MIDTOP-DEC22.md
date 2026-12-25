# Unique drawn cells batch 2 — pitch rows +30/+15/0 (lane unique-rows-midtop)

Method: 4 identity-locked image-model sheets (24 panels each = 8 yaw × pitch
+30/+15/0, magenta #FF00FF), reference
`assets/master/MASTER-figure-front-nopupils-native.png` (frozen master,
read-only). Magenta-keyed clean alpha (0 opaque magenta px in all installed
cells, halo ≤0.49% of opaque), panels registered to the prior cell's measured
bbox on 800×1200 canvas, ONE LANCZOS resample per installed cell. Default eyes
all-white, NO pupils (visual audit of all 4 sheets); stern closed mouth, no
pink lips (max old-rose pink px per cell = 9, report-only; lip v2 standard
untouched, no mouth pieces edited). No warp/mirror repeats: 65 installed
cells, 65 distinct sha256. Proofs never inputs; frozen masters untouched.
Raw sheets + processor + install report: `assets/generated-drawn/unique-rows-midtop/`.
Replaced transform cells archived (65 files):
`assets/superseded-do-not-use/unique-rows-midtop-replaced/cells354/`.
Row sheets: `proof/sheets354-unique/row-p+30.png`, `row-p+15.png`, `row-p+0.png`
(32 yaw each, labelled UNIQUE / SRC/GEN / REJ-KEPT) —
`gate.py --lane unique-rows-midtop` **GATE PASS** (sharpness lap 3357–3572).
Installed into `assets/cells354/` ONLY, pitch rows +30/+15/0 only; manifest
provenance per cell (`unique_drawn_dec22`: sheet, panel, placed/target bbox,
archived file, sha256, audit) + `unique_rows_midtop_dec22` summary.

## Honest counts (96 cells in rows)
- **65 unique drawn installed this lane** (p+30: 22, p+15: 29, p+0: 14) —
  every transform-derived cell in the rows except the 8 rejects below.
- **23 pre-existing unique kept, not overwritten** (source-art 16 +
  earlier generated-drawn-key 7; batch-1 precedent / masters law).
- **88/96 unique total. 8 transform cells still owed redraw:**
  - y292.5 p+30, y303.75 p+30 — oversized round eye lens (identity drift,
    same reject as y67.5 p0 Dec22)
  - y213.75/y225/y236.25 p+15 — front three-quarter drawn instead of back
    three-quarter (yaw flip)
  - y213.75/y236.25 p+0 — front view with open screaming mouth instead of
    back three-quarter
  - y303.75 p+0 — straight front instead of front three-quarter (~56° off)
  - (Panels for y225/y315/y292.5 p+0 also rejected, but those cells were
    already source-art/drawn-key unique, so nothing owed there.)

## Honest flags
- Angle accuracy approximate: yaw steps compressed toward three-quarter/front
  in places (e.g. y11.25 reads ~30°), pitch separation between +30/+15/0 rows
  is subtle (top-of-head/shoulder cues, not a strong 30° down-look), back-row
  cape shapes vary. Owner verdict pending on row sheets before treating as
  final masters.
- Parallel lanes were installing other rows concurrently; global cells354
  manifest counts are a moving target — row counts above are this lane's.
  Manifest was re-read fresh before each write and only +30/+15/0 rows touched.

— Muse Cape (lane unique-rows-midtop)
