# BROTHERMAN angle + fighting FLA pack v2 CLEAN

Owner Dec 20 2026 15:32 CST correction of the 14:48 angle pack: v1 pieces
were rectangular polygon bands, so torso/pelvis pieces contained static
cropped arm art and rotating the arm left a duplicate cropped arm pair at
every angle. Owner: clean up the alphas, FLA pieces for all angles, industry
standard, no shortcuts. v1 angles-fighting pack is SUPERSEDED by this pack.

## Method (industry cutout standard)
- Exclusive anatomical segmentation: every figure pixel assigned to exactly
  one piece by signed distance to its bone capsule (bone segment distance
  minus anatomical radius), seeded from measured joint landmarks per angle
  (front / threequarter / side / back). Torso = shirt/traps only, pelvis =
  belt/pants only. No arm art in any piece except the arm pieces.
- Shaped cuts along capsule bisectors at joints, never straight rectangle
  edges. Gate measures longest straight run on interior cut boundaries.
- Ball-socket caps on shoulder/elbow/hip/knee child pieces, filled by
  nearest-own-pixel colour extension, never copied neighbour art, so
  rotation opens no gap and duplicates no limb. Small underlap elsewhere,
  same fill rule.
- Clean shaped alpha, padded border alpha 0, canonical height 1200px every
  angle, pivots in `pieces/meta.json` only (never drawn on pieces), dual
  Grease Pencil overlays (skeleton + full linework separate and combined,
  GUIDE only), FK single-axis camera-plane, no crop window, no negative
  scale. Approved v16 front rig untouched and remains front default.

## Gate (`proof/gate-angles-clean.json`)
Base-mask overlap 0px, union equals figure alpha, torso/pelvis contain
0 arm pixels, piece border alpha 0, rest IoU vs turnaround, interior
straight-run limit, every pose border alpha 0. Arms-up no-stubs poses in
every angle are the duplicate-arm proof.

## Proof
- `proof/angles-rest-sheet.jpg`, `proof/fighting-poses-sheet.jpg`,
  per-angle `proof/*-fla-pieces-sheet.jpg`, `proof/contact-sheet.jpg`
- `renders/brotherman-angles-clean-hogan-vs-pantera-king-proof.mp4`
  Hogan moveset authored FK on the 2D angle rigs vs Pantera 3D held Tekken
  King-bank clips.

## Honest source status
No held Hulk Hogan WWE 2K26 paired clip was in this lane and none is claimed
as pulled. Owed source-exact step: paired attacker+receiver clips from the
Bannon/M-Endorphin bank plus exact King Tekken clips via lawful
mod-community decoded route, retargeted to these angle rigs, facing/contact
mapped from files, physics variance on top, gate before showing.
Industry-standard top-level exporters/extractors/importers only.

Status: NOT APPROVED pending owner verdict. Approved rigs unchanged
(BROTHERMAN v16 front, AfroBeatz v7, dancers golden, intro v5).

## Side torso CLEAN replacement (owner Dec 20 2026 16:47 CST)
Owner: side angle needs clean torso FLA pieces with arms removed, replace
the torso piece that has the second set of arms down his side, show it.
Root cause: side torso piece was only the chest crescent (dark hole-fill
smear where the arm occludes it, no back strap/side panel) and the far-arm
clone stayed at rest angle in every side pose, reading as a second brown
arm + hand hanging down his side when the near arm raised/fought.
Fix, side torso only: `pieces/side/torso.png` replaced with a complete
tank-top torso, arms removed (back strap + chest exact visible pixels,
occluded side panel painted shirt teal from the torso's own teal, cel
shaded, ink armhole seam, trap skin above seam, shaped clean alpha,
border alpha 0). Side poses pair far arm with near arm angles in
`build_clean.py` render(), never left hanging down the clean torso.
Gate `proof/gate-side-torso-clean.json` PASS: torso skin px below armhole
0, border alpha 0, rest IoU 0.9903. Proof
`proof/side-torso-clean-before-after.jpg`,
`proof/side-torso-clean-piece.jpg`,
`renders/brotherman-side-torso-clean-proof.mp4`.
Status: NOT APPROVED pending owner verdict. Approved v16 front unchanged.
Honest hole outside this fix: side pelvis piece still has a cap-fill hole
where the rest hand occluded it, visible at the hip in arm-raised poses;
next piece fix, not hidden.
