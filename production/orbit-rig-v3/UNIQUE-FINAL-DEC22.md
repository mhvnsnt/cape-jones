# Unique drawn FINAL batch — last 16 transform cells (lane unique-final, Dec 22)

Scope: remaining transform cells in `assets/cells354` — pitch +45:1, +30:1,
+15:3, 0:2, -15:2, -45:7 = 16. Claim: `lane-claims.json` `unique-final`
(cells + manifest entries for those 16 only, generated dir, archive, the 6
affected row sheets, final-16 sheet, this doc).

Method: identity-locked `media.image_gen` magenta #FF00FF sheets, master ref
`assets/master/MASTER-figure-front-nopupils-native.png` (frozen, read-only)
+ drawn/source anchors (y225 p+30 back-quadrant anchor first for the p-45
redraw; y45 p+45 / y281.25 p+30 / y0 p-45 for front panels). Back quadrant
prompted explicitly per UNIQUE-FINISH-REST handoff: white arm on image-RIGHT,
cape on image-LEFT — all installed back panels obey it, no mirrored quadrant.
3 installed sheets (3x3 back +15/0/-15 with 2 anchor panels not installed,
3x2 p-45 redraw, 3x1 front) + 1 rejected sheet. Magenta-keyed clean alpha
(0 opaque magenta px all 16, halo ≤0.196%), sliced by connected components
(exact 9/6/3), registered 800x1200 to prior transform bbox, ONE LANCZOS
resample per cell. All-white eyes NO pupils (visual audit; angular slits on
front/profile panels), purple cowl / white suit / black cape, stern closed
mouth, muted tan-rose lips. Replaced transforms archived (16):
`assets/superseded-do-not-use/unique-final/cells354/`. Manifest
`assets/cells354/manifest.json` provenance `generated-drawn-unique` per cell
(`unique_final`: sheet, panel, placed/target bbox, archived file, sha256,
magenta/halo audit) + `unique_final_dec22` summary. Raw sheets + processor
+ install report: `assets/generated-drawn/unique-final/`.

## Honest count: installed 16/16, rejected 0 kept transform
- y56.25 p+45; y292.5 p+30; y213.75/225/236.25 p+15; y213.75/236.25 p0;
  y225/236.25 p-15; y11.25 + y202.5/213.75/225/236.25/247.5/258.75 p-45.
  16 distinct sha256, no duplicates, no warps/mirrors.
- Global cells354 after batch: **generated-drawn-unique 233,
  generated-drawn-key 88, source-art 33, transform-derived 0, total 354.**
  Every cell is now source or unique drawn; zero transform cells remain.
- Rows: p+45 28 UNI + 4 GEN; p+30 2 UNI + 22 GEN + 8 SRC; p+15 3 UNI +
  29 GEN; p0 3 UNI + 21 GEN + 8 SRC; p-15 32 UNI; p-45 31 UNI + 1 GEN.

## Rejected (not installed)
- First p-45 sheet (…14f0bc5f….webp) rejected wholesale: yaw progression
  shifted/compressed (y202.5 straight back, y236-258 full profile), giant
  boot soles. Redraw (…ddbf6e7c….webp) installed instead.
- Sheet A anchor panels y225 p0 / y213.75 p-15 drawn but NOT installed
  (already source/unique).

## Gate
`python3 gate.py proof/sheets354-unique/p+45.png row-p+30.png row-p+15.png
row-p+0.png row-p-15.png row-p-45.png final-16.png --lane unique-final`
→ **GATE PASS** (sharpness lap 1361.5–1672.4, frozen masters hash ok,
flat-fill ≤1 px, halo 0%, lane ownership ok). Row sheets 8x4, 32 yaw each,
UNI/GEN/SRC + NEW labels; `final-16.png` shows the 16 installed.

## Honest flags
- Angle accuracy approximate: back-quadrant yaw progression compressed
  (y213.75 panels read nearer straight back ~195–205, p-45 top row
  y202.5/213.75/225 all read ~220–230, y247.5/258.75 near profile);
  p-45 pitch reads shallower than nominal -45 in back panels.
- y11.25 p-45 reads near-front (yaw ~0) with small head; eyes small
  all-white, no pupils. Each panel is a genuinely unique drawing.
- Figure scale varies across yaw (registered to prior transform bboxes,
  inherited placement, same as prior lanes).
- Owner verdict pending before treating as final masters. Local workspace
  only — batched repo push is parent lane's call (no hostage work).

— Muse Cape (lane unique-final)
