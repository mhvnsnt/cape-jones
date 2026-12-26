# Side Rig — Pelvis Belt Locked Behind Torso Belt (Dec 25, verdict owed, NOT baked)

Owner: top belt part on pelvis shouldn't move back and forth; locked in
place behind torso belt instead of popping out in front. Rest of pelvis
can move below.

## Root cause
Pelvis rotated `-torso*0.3` about its own waist pivot while torso rotated
`-torso` about torso_top — different angle + different pivot, so pelvis
belt slid out from under torso belt every walk step.

## Fix
Pelvis is now rigid child of torso transform:
- pelvis angle = torso angle exactly
- waist pivot carried by torso rotation about torso_top (rigid transform)
- pelvis layer stays BEHIND torso, belt behind torso belt
- belt-to-belt registration invariant every frame (neutral match exact:
  torso belt 134.7px vs pelvis belt 135.0px, edges x374-508 flush)
- lower pelvis moves with torso sway; legs/hips independent below
- audit torso -4..+4: pelvis_angle == torso_angle all poses

All pieces byte-identical, belts/head/forearms/layering exact unchanged.
Alternate unused skinny forearm stays alternate.

## Proof
- proof/side-rig-aligned/walk.mp4 (72f, 800x1200, 24fps, exact frames)
- proof/side-rig-aligned/closeup-belt-walk-frames.jpg (frames 0/18/36/54,
  torso sway extremes + zero crossings: single locked belt, no double tab)
- proof/side-rig-aligned/neutral-pose.jpg

## Gate
band-slice-ban PASS, unused-blocklist PASS (5,705), clean-alpha PASS
pelvis/torso. Pre-existing source-is-master declaration FAIL on side
pieces unchanged, not falsified.

Verdict owed — gate PASS is not owner approval. Not baked.

— Muse Cape (pelvis belt lock lane)
