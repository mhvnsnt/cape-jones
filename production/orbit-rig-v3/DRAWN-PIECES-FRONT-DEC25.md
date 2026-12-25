# Cape Jones drawn pieces front proof — Dec 25

Owner correction: square cuts from turnaround sheet are the problem.
Partition piece-out superseded as rig method (kept labelled, not rig source).

## Method plainly
Front key y0 p0 rebuilt from 14 DRAWN separate symbols, not sliced:
cape, head_cowl, face, torso, arm_L/R, hand_L/R, pelvis, leg_L/R, boots
generated individually identity/palette-locked to approved front, each a
complete shape with occluded completion (full limb under torso, full cape
behind body, full pelvis under torso), solid magenta, ONE magenta key to
tight clean alpha, raw alpha otherwise untouched. Eyes/mouth = approved
drawn banks. No square crops, windows, or partition cuts anywhere.
Assembled on pivots/layers (puppet-rig/drawn_pieces_front.py).

## Proof
- proof/drawn-pieces-front/exploded-sheet.jpg — 12 generated pieces clean alpha
- proof/drawn-pieces-front/assembled-vs-approved.jpg — assembled vs approved
  front: mean RGB diff 73.4, alpha IoU 0.775 (generated pieces not
  pixel-registered; visual diff reported, not hidden)
- proof/drawn-pieces-front/articulation.gif — arm_L rotates on shoulder
  pivot, completed limb reveals, no square edge
- Gate puppet-rig/gate_drawn_pieces.py PASS 14/14: transparent corners,
  fill <0.92, no straight partition edge, 0 blocklisted

## Honest flags
Head cowl generation has black jaw band covering much of face piece;
cape collar taller than reference; pelvis/boots proportions differ;
assembled likeness below approved front. Owner verdict owed.
Gate PASS is not approval.

## Owed if approved
Rollout drawn pieces to remaining 359 keys (14 x 360), per-angle
expression pieces, registration refinement, FLA symbols from drawn pieces.

— Muse Cape (drawn pieces lane)

## Owner verdict 2026-12-25
All pieces approved/keepable as FLA pieces EXCEPT crotch/pelvis piece
UNAPPROVED and mask/cowl (head_cowl) piece UNAPPROVED — both deleted
(incl. gen variants, 6 files), hashes UNUSED blocklisted
(5,531 -> 5,537 unique). Mouth with skin tone approved.
Kept 12 owner-approved pieces labelled in
assets/drawn-pieces-front/MANIFEST.json. Assembly proof above predates
verdict and includes deleted pieces; do not use as rig source.

— Muse Cape (piece verdict lane)
