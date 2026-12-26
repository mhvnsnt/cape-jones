# Seated 3Q — all joints baked parent-child, hip pivots locked onto pelvis (2026-12-25)

Owner: hip pivots weren't locked onto pelvis, drifted standing. Fix: FK joint
graph baked in manifest — every connection wrist-forearm-elbow ball-upper arm-
shoulder-torso, hip-thigh-knee ball-shin-ankle (ankle rigid in shin_boot
piece), neck-head, waist-pelvis. Child pivot world derived from parent
transform + baked seated local offset; stand rotations only, translations
computed FK at every t. No free per-piece offsets.

Audit t=0..1, 101 steps, max gap px: neck 0.0, neck-head 0.0, shoulderL/R
0.0, elbowL/R ball 0.0, elbow-forearm L/R 0.0, wristL/R 0.0, waist-pelvis
0.0, hipL/R 0.0, kneeL/R ball 0.0, knee-shin/ankle L/R 0.0.
Hip joints pelvis-local: thighL (-159,-30.5), thighR (25,9.5); pelvis pivot
seated (674,740.5), hips seated (515,710)/(699,750).

Gate PASS (19 pieces, hashes, blocklist 5705, seated diff vs approved V6 = 0,
breathing preset, FLA 40, videos). Proof: proof/baked-seated-3q-rig/
hip-pivot-lock-closeup.jpg (seated|stand), hip-pivot-lock-audit.json,
stand-straight.jpg, sit-to-stand-straight.mp4.
Honest defects unchanged: chair-bent thigh art rotated straight standing,
pelvis briefs visible, cape ends knees, knee balls prominent. Verdict owed,
gate PASS != approval.

— Muse Cape (hip pivot lock lane)
