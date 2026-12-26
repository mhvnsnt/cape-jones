# Side rig near wrist flush computed (2026-12-25)

Owner: back far fist is fine; front close fist still too far left.

Measured (neutral, canvas 800x1200, alpha masks):
- forearm_near visual wrist centre frac x0.671 (alpha x48-93/105 @y0.95,
  centre 70.5) vs old end_fraction x0.59 = 8.5px left of visual wrist
- Gauntlet junction row y609: x383-417, centre 400
- Hand cuff row y610: x374-414, centre 394 (6px left of junction centre)

Fix: forearm_near end_fraction x 0.59 -> 0.671. Near fist moved right
8.5px neutral in forearm local axis, so flush holds through walk swing.
No up/down, no scale, piece bytes exact. Far fist/forearm_far untouched
exact (hand_far sha 38029512... unchanged, farthest layer kept).

Proof: proof/side-rig-aligned/closeup-wrist-near.jpg (full + isolated),
neutral-pose.jpg, walk.mp4 (72f, 800x1200, 24fps).

Status: VERDICT OWED — not approved, not baked.

— Muse Cape (near wrist flush lane)
