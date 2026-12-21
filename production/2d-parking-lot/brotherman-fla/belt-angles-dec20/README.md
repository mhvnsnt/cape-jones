# BROTHERMAN belt front fix + other direction + back + all angles (owner Dec 20 2026 23:41 CST)

NOT APPROVED pending owner verdict. Approved v16 front and v8 side base
(back-of-right-fist) unchanged as bases; this pack supersedes the belt
area of the side rig only.

## Named defect, root cause measured
Owner: championship belt front cropped/not sitting clean at the side.
Root cause: pelvis piece belt front plate rendered front edge x850 while
torso front edge x886 on the rig canvas, so the torso covered the plate
and only a cropped tip showed; torso piece bottom also carried a
square-cut belt sliver. Source square crop cut, exactly as owner said.

## Fix, no shortcuts
- Fresh generated exploded FLA sheet (sheets/), eye-checked standalone
  BEFORE attach (proof/eye-check-belt-pieces.jpg): side torso teal tank
  strap/armhole bare deltoid, shaped curved hem ending above waist, NO
  belt fragment; side pelvis with wide black championship belt, FULL
  gold front plate complete and uncropped at the front standing proud
  of the stomach, gold side plate, tie-dye pants shaped leg openings.
- Clean shaped alpha extraction, border alpha 0, padded margin.
- Similarity fit measured landmarks, pelvis z32 over tank hem, belt
  front proud of stomach in rest/guard/jab/guard2/flex.
- Pre-render gate: assert_gate() PASS on all 5 key poses BEFORE any
  frame rendered (proof/gate-belt-angles.json), negative controls FAIL
  as required. Wrist overlap 3847px, junction background 0, elbow
  forward, dorsal back fist kept, tank/tape/knees kept.

## Other direction, back, all angles
- 07 side-left other direction = baked vertical-axis mirror of the
  corrected side-right (near/far swap, dorsal fist becomes LEFT dorsal
  fist thumb hidden pinky bottom), belt front full facing left.
- 05 back from universal-8dir-v2 clean whole figure, belt strap clean
  around waist, no front plate from back (correct).
- All 8 directions sheet + turntable: front v16, 3Q front right,
  side right belt fixed, 3Q back right, back, 3Q back left, side left
  other direction, 3Q front left (chest text readable).
Proof: proof/belt-side-poses.jpg, proof/belt-front-zoom.jpg,
proof/brotherman-all-angles-belt-fixed.jpg,
proof/brotherman-other-direction-back.jpg,
renders/brotherman-belt-side-fight-proof.mp4,
renders/brotherman-all-angles-turntable.mp4.
Builder build_belt_angles.py + fix_sheet.py, pieces pieces/.
Honest: side pelvis pants leg-opening flap reads as shaped overlap over
thigh; front/3Q/back directions are the v2 whole-figure references,
side directions are the articulated gated rig.
