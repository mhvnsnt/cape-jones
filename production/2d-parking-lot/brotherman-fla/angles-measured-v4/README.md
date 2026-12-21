# BROTHERMAN side rig v4 MEASURED (owner Dec 20 2026 18:10 CST)

NOT APPROVED pending owner verdict. Approved v16 front rig unchanged/default.
Angles-generated-v3 side rig superseded (elbow bent backwards in flex, pivots
not on joints, head floating).

## Owner defects fixed
- Elbow bent backwards: v3 flex forearm +125deg; in this FK sign convention
  positive rotates the down-vector backward. Elbow flexion is NEGATIVE
  (forward, character faces +x), gated -145..+10 hyperextension max.
- Arms/wrists not flush, wrong scale: v3 bbox-centred generated pieces into
  old canvases, pivots off sensed joints. V4 similarity-fits every generated
  FLA piece (uniform scale + rotation + translation, no distortion) mapping
  sensed proximal landmark -> skeleton joint, distal landmark -> next joint.
  Wrist pivot at sensed tape centre, hand under tape.
- Head floating off shoulders: head pivot at neck base (170,285 piece px),
  seated into torso trap/strap overlap, duplicated strap removed from head
  piece (torso owns strap).
- Grease Pencil: skeleton dots re-measured on source concept grid (old elbow
  dot was mid-upper-arm, wrist at tape top). Dual overlays skeleton + full
  linework separate + combined in grease-pencil/, GUIDE only, never on pieces.
- Compute/zoom/measure every limb: alpha-sensed landmarks per piece in gate
  JSON, zoom-joints sheet shoulder/elbow/wrist/neck in rest/flex/punch/
  arm_up/ear_cup, junction disc coverage + parent/child overlap gated.

## Gate
proof/gate-side-measured.json PASS: border alpha 0 all 7 poses, junction disc
coverage >=0.979, overlap >640px every checked joint, joint limits asserted
(elbow backwards fails build). No procedural pieces, no square crop, no crop
window. Sources declared per piece; far limbs shaded clones labelled derived.

## Honest remaining
- Generated forearm tape art is weak (grey/black in sheet, colour-corrected
  to source white tape); a fresh generated exploded sheet was attempted
  Dec 20 and image generation was busy, retry owed for tape/head-trap pieces.
- Figure reads thinner than source concept; segment lengths matched to
  generated piece proportions to keep uniform scale (no distortion).
- Front/threequarter/back angle packs owe same measured-landmark audit.
- Source-exact Hogan/King paired clip retarget still owed; moves authored FK.

Proof: renders/brotherman-side-measured-proof.mp4,
proof/side-measured-poses.jpg, proof/zoom-joints-measured.jpg,
grease-pencil/side-measured-overlays.jpg. Builder build_side_measured.py.
