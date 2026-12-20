# BROTHERMAN joints fixed — knee/shin floating (Mars, 2026-12-20 15:49 CST)

Mars: BROTHERMAN v16 top rig, knee-shin joint where knee connects shin
floating away, limbs disconnected, joint limits/rotation wrong. Clarified:
not arm joint — knee-shin joint.

## Root cause
Pose mapping in the v16 parking-lot remake drove joints past approved v16
pose combinations: upper 78 + fore 135, thigh spread 28 + shin 24 with boot
counter-rotation only -15. Contour pieces rotated open at knee/elbow and
boots tilted ~36 degrees off the ground (feet floating). Per-frame bbox
crop + rescale also popped scale/position and cut arms at the frame edge.

## Fix (animation on top of approved v16, placements/pegs untouched)
- Approved-combo joint limits: upper <= 58, fore <= 110 (flex combo only),
  thigh spread <= 14.
- Shin counter-rotates thigh x0.75 (shin near vertical, knee-shin overlap
  kept, gap 0 at shared FK pivot).
- Boot counter-rotates thigh+shin (boot total angle 0, flat, grounded).
- rig.validate_pose() gate asserted every frame.
- Fixed crop window + fixed scale/anchor every frame: no bbox rescale pop,
  no square-crop/window crop, clean alpha, full characters in scene,
  arms/feet inside frame edges (eye-checked).
- Clean mouth, exactly two eyes, no burn-in labels.
- Duplicate copy fade beats kept at 6.5s and 9.0s, exact source audio,
  720x1280, 10.958s.

Clip: `cape-brotherman-joints-fixed-parkinglot-20261220.mp4`
Builder: `build_brotherman_joints_fixed.py`
Approval: 0/1, Mars verdict owed.
