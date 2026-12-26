# Side rig near fist right 5px (2026-12-25)

Owner: front/close fist move over about five more pixels right.
Scale, layer behind forearm, wrist flush kept. Far fist exact.

Fix:
- Pivot fraction x 0.29 -> 0.23 = +5.0px right rendered (83px wide),
  no up/down, no scale change (target_h 99, +10% kept).
- Render order upper_arm_near -> hand_near -> forearm_near kept;
  fist behind forearm, cuff overlapping flush under gauntlet.
- Piece bytes exact (hand_near sha 755eb630... unchanged);
  hand_far/forearm_far untouched exact (sha 38029512...,
  farthest layer kept).

Proof: proof/side-rig-aligned/closeup-wrist-near.jpg (full + isolated),
neutral-pose.jpg, walk.mp4 (72f, 800x1200, 24fps).

Status: VERDICT OWED — not approved, not baked.

— Muse Cape (near fist right5 lane)
