# Side rig far wrist flush computed (2026-12-25)

Owner: far fist close but not fully close/flush; compute the rest of the way.

Measured (neutral, canvas 800x1200, alpha masks):
- Forearm gauntlet junction row y609: x345-396, width 52, centre 370.5
- Hand cuff row y619: x345-392, width 48, centre 368.5
- Centre offset 1.5px; per-column gap forearm bottom -> hand top
  max +7px (right side), mean -4.4px. Background gap on right of cuff.

Computed fix (search dx/dy/scale on masks, score = max gap + centre
offset + edge width diff):
- Scale hand 90 -> 93 only (cuff width 48 -> 50 vs junction 52, diff
  4 -> 2px; matching full gauntlet mouth 61 would need 1.27x and an
  oversize fist, rejected)
- Shift right 1px (centre offset 1.5 -> 0.5px), up 6px (cuff tucked
  flush under gauntlet)
- Implemented via hand_far pivot fraction (0.525,0.95) -> (0.537,0.8855),
  target_height 93, so offset is in forearm local axis and flush holds
  through walk swing. Piece bytes exact (puppet #5), farthest layer kept.

Result: max cuff gap 0px across cuff columns x346-392, overlap hidden
behind gauntlet. All other pieces/pivots/belt lock/head no-pupils exact.

Proof: proof/side-rig-aligned/closeup-wrist-far.jpg (full + isolated,
measurements), neutral-pose.jpg, walk.mp4 (72f, 800x1200, 24fps).

Status: VERDICT OWED — not approved, not baked.

— Muse Cape (far wrist flush lane)
