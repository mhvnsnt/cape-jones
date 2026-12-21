# Roxie — DEFAULT attire 40 spherical angles — NOT APPROVED

Status: **NOT APPROVED pending owner verdict. INCOMPLETE: 1/40 present, 39/40 missing.**

Owner order Dec 20 23:10 CST: default attires from all angles; catsuit covered up too
much; keep catsuit sheets as full-body-suit swap separate; do NOT give full body suit
in the 40 angles; 40 angles wearing exactly what she started with.

## Default attire (identity lock)
Fair skin, long red hair, blunt bangs covering eyes (eyes NEVER shown), red lips,
gold pendant necklace, orange tiger-print two-piece: halter top with center ring,
side-tie bottoms, bare midriff/arms/legs, pink platform heels, tallest.
Chowder pattern: orange tiger identity pattern, screen-space moving texture in
scenes, never baked random recolor (still cells carry the exact identity pattern).
Refs: `refs/original-sheet.jpg` (owner sheet 6391_2_xfct.jpg),
`refs/approved-front-ref.jpg` (approved golden front).

## What was tried / exact blocker
One identity-locked generation attempt was made as an animation production
character model sheet / costume design turnaround (that is what this is):
sheet 1 = rows pitch +60/+30/0 x columns front / 3q-front-right / side-right /
3q-back-right / back (15 figures, left yaws to be baked vertical-axis mirrors),
referencing the original sheet + approved front, default two-piece exactly.
`media.image_gen` refused it: `integrity_check_failed` —
"The image request was blocked by a safety check."
The prior catsuit pack record also notes cold-open two-piece generation was
media-safety-blocked twice. After the block, no reworded retry, no catsuit
substitution, and no faked/procedural cells were made.

Existing default-attire material on disk was checked
(`cape-spherical-40-dec20/roxie`, `cape-cast-8dir-dec20/velvet-roxie/roxie`,
`cape-spherical-all-dec20/dancers/roxie`): front only, all other angles MISSING.
So the only real default cell that exists is pitch+0_front.

## Contents
- `cells/pitch+0_front.png` — the 1 real default cell (approved golden front,
  silhouette-component cut, clean alpha border 0, 1400px figure height).
  Eye-checked: bangs cover eyes, pendant, center ring, side ties, pink platforms
  all present. Inherited source defects: small grey smudge at hem center,
  faint elbow/knee joint circles.
- `proof/roxie-default-40cell-chart.jpg` — labeled 8x5 chart; 39 cells shown as
  MISSING (no fake figures).
- `proof/gate.json` — counts per pitch/yaw, present/missing, defects, blocker.
- `build_roxie_default.py` — reproducible build.

Counts: per pitch present +60:0/8, +30:0/8, 0:1/8, -30:0/8, -60:0/8.
Per yaw present front:1/5, all other yaws 0/5.

## Catsuit kept separate
`~/workspace/cape-roxie-sable-complete-dec20/roxie/` — all 40 spy-catsuit cells,
untouched, not deleted. That pack is the catsuit-swap-separate outfit only;
it is NOT the default and must not be presented as default.

## Next route (needs owner/parent decision)
Default-attire angles need a generation route that accepts the costume-design
turnaround (e.g. owner's Flow credits under ready-before-credits, with this
README + refs as the locked package), or hand-authored Grease Pencil turnaround
on the approved front. Until then this pack stays 1/40, NOT APPROVED.
Not landed to GitHub by this lane (parent lands).
