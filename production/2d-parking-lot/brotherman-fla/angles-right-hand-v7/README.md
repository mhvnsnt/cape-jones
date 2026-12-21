# BROTHERMAN side rig v7 RIGHT HAND thumb-top + arm layer (owner Dec 20 2026 18:55 CST)

NOT APPROVED pending owner verdict. Approved v16 front unchanged/default.
Angles-knee-hand-v6 superseded: near hand was STILL a left hand (thumb
protruding underneath/bottom of fist) and head z60 sat ABOVE near arm
z43-45, so arm_up put head on top layer over the near arm.

## Fix
- Fresh generated FLA piece (sheets/): back of RIGHT fist, wrist left,
  knuckles right, THUMB ALONG THE TOP of the fist across index/middle,
  pinky side at the BOTTOM, no thumb below. Thumb-underneath is a left
  hand and impossible for the near right hand in this side view.
  Clean-alpha extracted, tone-matched, similarity-fit wrist->fist_end,
  hand under white wrist tape flush.
- Layer order gated: far LEFT arm z13-16 BENEATH head z60 BENEATH near
  RIGHT arm chain z64-66 (upper 64, hand 65, forearm/tape 66). Arm
  raised above head: near arm top layer over head, far arm beneath head.
- Everything else kept from v6: connected thigh-knee-shin both legs,
  tank strap/armhole bare shoulder, white tape, elbow forward gated,
  head seated, measured fit, no procedural pieces, no square crop.

## Gate
proof/gate-side-v7.json PASS: border alpha 0 all 7 poses, junction disc
coverage 1.0 knee/shin/boot/wrist, layer_order near>head>far asserted,
hand_anatomy recorded. Zoom eye-checked arm_up neck (near arm over head,
far fist behind), rest/punch/flex/arm_up wrist thumb-top pinky-bottom.

Proof: renders/brotherman-side-v7-right-hand-proof.mp4,
proof/side-v7-poses.jpg, proof/zoom-joints-v7.jpg,
proof/side-v7-pieces.jpg, grease-pencil/side-v7-overlays.jpg.
Builder build_v7.py, pieces pieces/side/, source pieces pieces-v7/side/.
