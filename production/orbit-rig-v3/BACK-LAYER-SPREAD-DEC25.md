# Back rig layer/spread — Dec 25

Owner fixes on back rig fix `daf0ac6c`, verdict owed, gate PASS != approval:

- Calf/shin to further back layer: behind thigh, in front of cape
  (was in front of thigh).
- Both biceps/upper arms to closer top layer: in front of torso/neck,
  behind forearm (was behind pelvis/torso).
- Head down 10px more (box y 72.5 -> 82.5).
- Cape down 100px more (box y 170 -> 270, cape_top joint 200 -> 300),
  layer unchanged behind torso, hem ~949.
- Legs spread thighs+calves +10px space in middle: 5px/side outward,
  hip joints (340/441 -> 335/446,762), knee joints (305/455 ->
  300/460,983), thigh/shin boxes moved with joints, knee balls coincident.

Layer order back->front: cape, shin_L, shin_R, thigh_L, thigh_R,
pelvis, torso, neck, upper_arm_L, upper_arm_R, forearm_L, forearm_R, head.

Joints rebaked exact connection, FK rotations only. Gate: 13 pieces
byte-identical, blocklist 0, joint gap max 0.0px 101-pose sweep.
FLA rebuilt registration at baked pivots, Animate open owed.
Proof `proof/baked-back-rig/`: neutral, layer-diagram, joints-overlay,
contact sheet, mirror pair, closeups, movement-mirror 72f/24fps 800x1350.

Honest defects unchanged: primary cape contact-sheet-scale copy;
belt/hand/boot fused pieces, separate swaps owed.

— Muse Cape (back layer spread lane)
