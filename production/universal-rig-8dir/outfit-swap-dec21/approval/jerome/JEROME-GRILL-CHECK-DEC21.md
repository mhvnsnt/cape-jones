# Jerome grill check — Dec 21, 2026

## Approval boundary (plain)
- **Jerome 40-cell chart APPROVED Dec 21 23:06 CST** — owner, replying to the
  chart: "Yeah I approve that." Chart: `jerome-40cell-chart.jpg`
  (`~/workspace/cape-spherical-all-dec20/cast2/jerome/proof/jerome-40cell-chart.jpg`).
- That approval covers **the 40-cell chart only**. It does **not** approve
  sheet v3, rig v3, any grill fix, or voice v3 — no separate verdicts for
  those are on record, so they stay **NOT APPROVED pending verdict** below.

## What "grill visibility" means (plain)
Jerome's canon is a diamond grill (top + bottom teeth, sparkle). The defect
named in the full-rig inventory (main `b6a5f959c8bb`, "grill visibility
defect in source cells") is: **in the actual cells/rig you mostly cannot see
it.** His mouth is closed in the front/3Q/side cells, so there are no teeth
to put a grill on; the grill only shows where a grin was drawn (sheet
close-up) or swapped in (rig talk/laugh). At full-body/cell size the diamond
detail also shrinks to plain white teeth.

## Eye-checked proof (this lane, Dec 21)
- `proof/jerome-face-zoom.jpg` — labeled composite, eye-checked.
- `proof/jerome-sheet-v3-full.jpg`, `proof/cell-front-face.jpg`,
  `proof/cell-3q-face.jpg`, `proof/cell-side-face.jpg`,
  `proof/mouth-grill-piece.jpg`, `proof/expr-grin.jpg`, `proof/rig-poses-v3.jpg`,
  `proof/rig-head.jpg`.

## Where it reads / where it vanishes
| Place | Grill? | What I saw |
|---|---|---|
| Sheet v3 head close-up + DIAMOND GRILL DETAIL callout | **Reads clearly** | Big grin, top+bottom diamond teeth, sparkle. This is the canon look. |
| Sheet v3 FRONT full body | Vanishes | Mouth closed, no teeth shown. |
| 40-cell front / 3Q-front / side (level row) | Vanishes | Lips closed at every turned angle checked; nothing to read even zoomed. Back cells: no face. Wrong-yaw pitch-60 back cell shows front chest/cross (separate named defect). |
| Rig v3 head piece / idle / walk / arms-up | Vanishes | Closed lips, same as cells. |
| Rig v3 talk / laugh / raise poses | Reads as white teeth | `mouth_grill` swap (existing head-close-up art, ellipse feather, canonical width 54) pasted in; at full-body size in `poses-v3-nocrop.jpg` it reads bright white teeth — diamond facets/sparkle lost at that size. Zoomed piece itself (`mouth-grill-piece.jpg`) still shows diamond texture + sparkle, but also skin/lips inside the ellipse feather. |
| Expression library grin (`expr-grin.png`) | No diamond | Plain white cartoon teeth, different style from sheet grill. Smirk head also has duplicate sunglasses (named defect). |

Canon check otherwise on sheet/cells: Florida wicks, sunglasses, tattoos,
open leopard jacket, black/gold cross pendant (J retired) all present.
Watch/fancy-clothes variants are not on sheet v3 (black pants/loafers front).

## Status / paths
- Sheet v3 NOT APPROVED: `~/workspace/cape-waves-dec19/laneC/jerome-locked-sheet-v3.png`
  (2560x1440) + `.md`; composite of existing canon art only, no new generation.
- Rig v3 NOT APPROVED: `~/workspace/cape-jerome-rig-v3-dec20/`
  (`renders/jerome-rig-v3-nocrop-proof.mp4`, `proof/poses-v3-nocrop.jpg`,
  gate PASS no-crop/wrist standard), repo `production/characters/jerome/rig-v3/`
  commit `9a22561a62ee`. Wrists praised flush/cleanest Dec 20 10:14 CST.
- 40 cells: `~/workspace/cape-spherical-all-dec20/cast2/jerome/cells/` 40/40,
  FLA 640/640 + clean-alpha 600/600 in clean packs. Chart APPROVED (above).

## Fix owed (no fix applied here — held material does not support one cleanly)
No new art generated, no likeness change made. The existing `mouth_grill`
piece is front-view grin art with skin/lips in an ellipse feather; pasting it
onto closed-mouth front/3Q/side cells would change his expression/likeness
and would not turn correctly at 3Q/side. Exact owed fix, owner verdict first:
1. Decide: grill visible only when he grins/talks (current rig behavior), or
   grin/grill as his default mouth in front/3Q cells.
2. If default: identity-locked grin versions of front + 3Q cells (sheet
   close-up as reference), eye-checked before cutting; side/back stay closed
   (grill naturally hidden in profile).
3. Replace expression-library grin plain teeth with the sheet diamond grill
   style; fix smirk duplicate sunglasses in same pass.
4. Re-gate: grill reads at cell size (not just zoom), sparkle kept, no
   ellipse skin patch visible at mouth swap edges.
