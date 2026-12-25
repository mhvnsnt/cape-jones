# Cape Jones drawn pieces 8 directions — Dec 25 (Lane A)

Golden Rig Method Law applied: pieces drawn separate/complete, raw clean
alpha (one magenta key from generation sheets), no partition/square
cut/crop/window, no crossfade, palette lock, eyes all-white default,
UNUSED blocklist 5,531 enforced by gate, approved 360+359 base untouched.
Gate PASS is not owner approval. Owner verdict owed per sheet.

## Owner correction applied — front rig already exists, NOT rebuilt
Existing front (exact front angle) inventoried and reused, 0 new front pieces:
- `assets/pieces-front/` 12 pieces + `body-pivots.json` (exact offsets,
  assembled IoU 0.9999, mean RGB diff 0.0 vs front reference)
- `assets/pieces-front-masked/` 11, `assets/pivots/cape-jones-pivots.json`
- `assets/banks/` eyes 37 / mouths 144 / brows 16 (front angle-correct)
- `assets/fla-pieces/` cape 10 / eyes 28 / hands 12 / mouths 12 / visemes 14
- `master/rig.json`, `master/fla/cape-jones-master.fla`, `index.html`
- `assets/drawn-pieces-front/` 14 (earlier drawn front proof, flags in
  DRAWN-PIECES-FRONT-DEC25.md; not duplicated here)
A front redraw generated before the correction was discarded, not shipped.

## Genuinely missing -> built (7 non-front directions)
`assets/drawn-pieces-8dir/<dir>/` drawn separate complete pieces from
4 generation sheets in `gen/` (identity/palette locked to direction refs):
- 3qR 21/21, 3qFL 21/21 (12 body + eyes/mouth/brows x3 variants each)
- sideR 20/21 (cape merged into torso piece), sideL 17/21 (cape merged
  into torso; brows x3 not drawn on sheet)
- back 21/21 (12 body + hand open/point/grip + cape billow/swept/wrapped)
- 3qBR 15/21, 3qBL 16/21 (cape-variant/hand-variant components merged on
  sheet, contaminated pieces removed and flagged missing in manifest)
- Per-angle expressions: visible dirs eyes default/angry/closed, mouth
  neutral/shout/smile (tan skin patch swap), brows neutral/angry/raised;
  back dirs N/A (face not visible). Front reuses banks above.
- Gate: 131/131 pieces PASS (clean alpha, transparent corners, fill<0.92,
  magenta fringe, 0 blocklisted) — `assets/drawn-pieces-8dir/manifest.json`

## Assembly / registration (translate+uniform scale only, no warp)
`proof/drawn-pieces-8dir/assembly-8dir.json`, assembled-<dir>.png:
front existing IoU 0.9999 diff 0.0; 3qR 0.638/61.6; sideR 0.695/48.7;
3qBR 0.796/50.9; back 0.805/37.7; 3qBL 0.701/68.4; sideL 0.728/73.4;
3qFL 0.629/54.4. Honest flags: 3q cape pieces are short shoulder capes,
leg pieces include boot feet (boots piece partly redundant), 3q-back
boots contain a hand component, face/mouth placement imperfect, side
cape not separate. Likeness below approved references; verdict owed.

## Occluded completion + in-between spots
- `proof/drawn-pieces-8dir/occluded-completion.json` + occlusion-<dir>.jpg
  (arm_near rotated -35/0/+35 on pivot, complete shape, no partition edge)
- `proof/drawn-pieces-8dir/inbetween-rig-spots.json`: 8 spots at 22.5deg
  between front/3qR/sideR/3qBR/back/3qBL/sideL/3qFL rigs, placement
  interpolated for pose/skew, drawn in-between pieces owed, no crossfade.
  Approved 360 keys + 359 in-betweens remain the angle reference.

## Verdict sheets (individual)
proof/drawn-pieces-8dir/verdict-front.jpg, verdict-3qR.jpg,
verdict-sideR.jpg, verdict-3qBR.jpg, verdict-back.jpg, verdict-3qBL.jpg,
verdict-sideL.jpg, verdict-3qFL.jpg

Scripts: assets/drawn-pieces-8dir/build_8dir.py, assemble_8dir.py, proof_8dir.py

— Muse Cape (complete rig lane A)
