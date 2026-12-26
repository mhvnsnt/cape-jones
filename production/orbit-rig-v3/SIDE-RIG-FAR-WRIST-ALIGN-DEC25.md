# Side rig far wrist alignment + farthest layer (2026-12-25)

Owner: far fist on farthest layer; align hand wrist with forearm wrist
on horizontal axis, move right; no up/down, scale maybe tiny / maybe fine.

- Layer: `hand_far` now rendered FIRST — farthest back layer, under far
  upper arm/forearm, far leg, cape, pelvis, torso, near arm. Layer order:
  far hand fist > far arm > far leg+hip_far > cape > pelvis > near leg >
  torso > head > near arm (back to front).
- Measured horizontal misalignment: forearm_far visual wrist centre
  alpha frac x0.673 (span x66-125/142 at y0.95) vs old end-fraction 0.59
  = 8.3px right rendered; hand_far cuff centre frac x0.525
  (span x80-151/220 at y0.95) vs old pivot 0.50 = 2.0px. Total hand
  moved right ~10.3px in neutral, in forearm local axis so it holds
  through walk swing.
- Fix: forearm_far end_fraction x 0.59 -> 0.673; hand_far pivot_fraction
  x 0.50 -> 0.525. Y fractions unchanged (no up/down), target heights
  unchanged (hand 90, forearm 150 — no scale change; cuff reads fine).
- Piece bytes exact unchanged (puppet #5 hand-fist-pump sha256
  38029512..., original forearms exact); all other pieces/pivots/
  belt lock/head all-white no pupils exact.
- Proof: proof/side-rig-aligned/closeup-wrist-far.jpg (full + isolated
  far-arm panel, wrist centre marker), closeup-hands.jpg, neutral-pose.jpg,
  layer-diagram.jpg, walk.mp4 (72f, 800x1200, 24fps, exact frames,
  no crossfade). Note far fist is largely occluded in neutral by near
  leg/forearm — direct consequence of farthest layer, isolated panel
  shows alignment.
- Status: VERDICT OWED — not approved, not baked.

— Muse Cape (far wrist align lane)
