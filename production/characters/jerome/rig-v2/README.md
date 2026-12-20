# Jerome rig v2 — NOT APPROVED
Concept locked sheet v3 NOT APPROVED (owner verdict pending). Rig v1
SUPERSEDED: owner Dec 20 00:02 CST, arms clipped, hand-tooled cropping.
Rig v2 NOT APPROVED pending owner verdict.
Canon: Florida wicks, sunglasses, tattoos, open leopard jacket, diamond
grill, black/gold cross pendant on gold chain (J retired).
Method (clean alpha, no clipping): whole-figure flood-fill mask from
locked sheet v3 FRONT existing art, partitioned at anatomical joints.
Region boundaries overshoot into background or sit in background gaps /
under overlaps, so every outer contour is the art's own ink contour,
never a polygon crop. Full arms both sides (sleeve/forearm/hand).
- 16 shaped clean-alpha pieces, padded border alpha 0.
- Dual Grease Pencil overlays separate + combined, GP landmarks
  (grease-pencil/landmarks.json).
- Canonical grill mouth swap 54px, baked L/R, single-axis Euler FK
  shoulder>elbow>wrist, hand under forearm, no pivot dots on art.
- Poses idle/talk/laugh/raise/walk_r/walk_l; idle feet opposite, walk
  knees+feet same direction.
- Gate proof/gate-v2.json PASS: border alpha 0, arm outer clip 0px,
  rest recomposite IoU 0.9792, navy fringe 0.
- Proof renders/jerome-rig-v2-proof.mp4, proof/poses-v2.jpg,
  proof/zoom-arms-v2.jpg.
Mesh skinning NOT opted in (default overlap auto-patch).
