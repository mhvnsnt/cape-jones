# Side rig near fist scale/right/layer (2026-12-25)

Owner: move near fist a bit more right, scale up about 10%, one layer
back behind forearm. Far fist fine, exact unchanged.

Measured before (neutral): hand target_h 90, cuff centre x403,
gauntlet junction centre x406, wrist x403.9, hand bbox x378-453.

Fix:
- Scale target_h 90 -> 99 (+10%), piece bytes exact
  (hand_near sha 755eb630... unchanged).
- Pivot fraction x 0.35 -> 0.29: fist +5px right rendered.
  After: cuff centre x406.5-408 vs junction centre x406 (flush,
  overlapping under gauntlet), bbox x380-463, height 99.
- Layer: render order upper_arm_near -> hand_near -> forearm_near;
  near fist one layer back, behind forearm, cuff tucked under gauntlet.
- Far fist/forearm_far untouched exact (hand_far sha 38029512...,
  farthest layer kept).

Proof: proof/side-rig-aligned/closeup-wrist-near.jpg (full + isolated),
neutral-pose.jpg, walk.mp4 (72f, 800x1200, 24fps).

Status: VERDICT OWED — not approved, not baked.

— Muse Cape (near fist scale lane)
