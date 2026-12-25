# Unique drawn cells batch 1 — pitch +75/+60/+45 (lane unique-rows-top, Dec 22)

Method: identity-locked image-model grid sheets (8 yaw/sheet, 4x2, magenta
#FF00FF), referenced to `assets/master/MASTER-figure-front-nopupils-native.png`
+ source/drawn anchor cells per quadrant. Magenta-keyed clean alpha
(0 opaque magenta px, halo <=0.172% per cell), sliced, registered 800x1200
to prior transform cell bbox, ONE LANCZOS resample. All-white eyes NO pupils
(visual audit), purple hood / white suit / black cape, stern closed mouth,
muted tan-rose lips (lip v2 standard, no pink). Replaced transforms archived
`assets/superseded-do-not-use/transform-cells-unique-rows-top/cells354/` (31).
Manifest `assets/cells354/manifest.json` provenance `generated-drawn-unique`
per cell (sheet/panel/bbox/sha256). Raw sheets, refs, processor, install
report: `assets/generated-drawn/unique-rows-top/`.

## Honest count
Rows total 96 cells (32 yaw x 3). Pre-existing unique kept, NOT overwritten:
20 (p+75: 8 generated-drawn-key; p+60: 8 source-art; p+45: 4 generated-drawn-key).
Transform cells owed at start: 76. This batch generated 32 panels in 4 sheets
(media cap 4 calls/response), installed 31, rejected 1.
- p+75: 23/24 owed installed → row 31/32 unique (8 GEN + 23 UNI), 1 TRF left
- p+60: 8/24 owed installed (y11.25–112.5 segment) → row 16/32 unique, 16 TRF left
- p+45: 0/28 owed this batch → row 4/32 unique, 28 TRF left
- OWED total: 45 transform cells (p+75 y303.75 redraw + p+60 16 + p+45 28)
  = 6 more 8-panel sheets next batches. No warps used to fake uniqueness.

## Rejected
- y303.75 p+75: oversized oval eye lens (identity drift), NOT installed,
  transform cell kept, redraw owed.

## Gate
`python3 gate.py proof/sheets354-unique/p+75.png proof/sheets354-unique/p+60.png
proof/sheets354-unique/p+45.png --lane unique-rows-top` → **GATE PASS**
(sharpness lap 1497/1436/1614, frozen masters hash ok, flat-fill 0/0/3,
halo 0%). Sheets label UNI/GEN/SRC/TRF per cell; TRF = still owed.

## Flags
- Angle accuracy approximate: several panels read ~10–20° off nominal
  (e.g. y22.5/y33.75 p+75 read stronger three-quarter; y123.75 reads nearer
  profile). Each is a genuinely unique drawing, not a repeat/warp.
- Registered heights follow prior transform bboxes, so figure scale varies
  somewhat across yaw (inherited placement, same as drawn-keys lane).
- Owner verdict pending before treating as final masters.

— Muse Cape (lane unique-rows-top)
