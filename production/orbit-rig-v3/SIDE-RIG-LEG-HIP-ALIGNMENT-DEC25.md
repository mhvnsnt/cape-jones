# Side Rig — Legs/Hips Aligned With Pelvis (Dec 25, verdict owed, NOT baked)

Owner: align legs and hips up with pelvis better; back leg sticking too
far back, needs more aligned with front leg.

## Root cause
hip_far skeleton (378,652) sat 34px behind hip_near (412,648). Far thigh
rendered canvas x314-441, sticking 34px behind pelvis left edge (348)
and behind near thigh — back leg read detached/sticking out back.

## Fix
- hip_far (378,652) -> (402,650): 24px forward, 2px up
- now only 10px behind hip_near (depth offset), hips flush under pelvis
- far thigh canvas x338-465, flush under pelvis (x348-509), 10px peek
- back leg aligned with front leg in neutral and walk
- belt lock, head all-white no pupils, original forearms, cape closer/
  lower, far limbs behind cape layering: all exact unchanged
- alternate unused skinny forearm stays alternate

## Proof
- proof/side-rig-aligned/neutral-pose.jpg
- proof/side-rig-aligned/closeup-legs-hips.jpg
- proof/side-rig-aligned/walk.mp4 (72f, 800x1200, 24fps, exact frames)

## Gate
band-slice-ban PASS, unused-blocklist PASS (5,705), clean-alpha PASS.
Pre-existing source-is-master declaration FAIL on side pieces unchanged,
not falsified.

Verdict owed — gate PASS is not owner approval. Not baked.

— Muse Cape (leg hip alignment lane)
