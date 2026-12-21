# BROTHERMAN side rig v8 BACK-OF-FIST (owner Dec 20 2026 19:17 CST)

NOT APPROVED pending owner verdict. Approved v16 front unchanged/default.
Angles-right-hand-v7 superseded: owner caught near hand STILL palm-side —
inner palm + curled finger fronts facing camera = a LEFT hand, even with
thumb on top and pinky on bottom. Thumb position alone never made it a
right hand; the surface facing camera was wrong.

## Fix — eye-check the piece BEFORE attach
- Fresh generated FLA piece (sheets/), inspected standalone first
  (proof/hand-near-piece-eye-check.jpg): DORSAL BACK of the RIGHT fist,
  wrist left, knuckles right, smooth back of hand with tendon lines,
  knuckle bumps index-top to pinky-bottom, fingers curled away/underneath.
- NO palm, NO inner hand, NO curled finger fronts, NO fingernails.
  Thumb hidden behind the top edge, not visible at all. Pinky side bottom.
- Clean-alpha flood-fill extraction, border alpha 0, tone-matched to
  forearm skin, similarity-fit wrist (180,447) -> fist_end (1150,400),
  hand under white wrist tape flush, canonical scale (no baby hand).
- Everything else kept from v7: connected thigh-knee-shin both legs,
  tank strap/armhole bare shoulder, white tape, elbow-forward gated,
  head seated, near RIGHT arm z64-66 above head z60 above far LEFT arm
  z13-16, measured fit, no procedural pieces, no square crop/window.

## Gate
proof/gate-side-v8.json PASS: border alpha 0 all 7 poses, junction disc
coverage 1.0 wrist/knee/shin/boot both sides (head 0.91), layer_order
near>head>far asserted, hand_anatomy dorsal recorded. Zoom eye-checked
rest/punch/flex/arm_up wrist: back of fist + tendon lines, no palm.

Proof: renders/brotherman-side-v8-back-fist-proof.mp4,
proof/side-v8-poses.jpg, proof/zoom-joints-v8.jpg,
proof/side-v8-pieces.jpg, proof/hand-near-piece-eye-check.jpg,
grease-pencil/side-v8-overlays.jpg.
Builder build_v8.py, pieces pieces/side/, source pieces pieces-v8/side/.
