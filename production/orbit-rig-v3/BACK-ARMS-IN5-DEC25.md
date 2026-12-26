# Back rig arms in5 + bake all — Dec 25

Owner: bring everything about the right arm and the left arm in about 5px closer to the body, then bake all after arms in.

Applied exact on cape-top bake-all main db06afcd:
- Left arm everything +5px toward body: upper_arm_L box x 170->175, forearm_L (hand fused) x 125->130, shoulder_L (286,333)->(291,333), elbow_L (208,497)->(213,497)
- Right arm everything -5px toward body: upper_arm_R box x 502->497, forearm_R (hand fused) x 569->564, shoulder_R (512,333)->(507,333), elbow_R (590,497)->(585,497)
- All other pieces/placements/layers/scale exact, no art change, 13 pieces byte-identical, cape closest/top layer kept

BAKE ALL after arms in (manifest `baked.bake_all_lock`, rebaked with new arm joints):
- Baked: pieces + sha256 hashes, source/render scale+size, neutral placement boxes, layer order (cape top), canvas 800x1350, every joint coordinate, every pivot (joint + fraction + registration_px), 12 parent-child connections, mirror rule, FLA registration + FLA timeline placement (13 layers, cape first/top in Animate list, symbol instance at joint with render scale)
- Joints exact connection: waist (400,595), pelvis_top (400,570), neck/cape_top (400,300), shoulder (291/507,333), elbow (213/585,497), hip (340/451,702), knee (305/465,923); child pivot = shared joint, FK rotations only, no free offsets. Arm box+joint moved same 5px delta, pivot fractions unchanged
- Runtime free only: pose angles, bob, cape lag, timing. Any baked change = new version
- Owed not baked: hand swap (hand fused forearm), separate belt (belt fused pelvis), boot swap (boot fused shin), Animate open verification

Gate PASS: bake_all_verify (cape top, hashes, pivot math, FLA timeline), blocklist 0, joint gap max 0.0px 101-pose sweep, clean-alpha corners.
Proof: proof/baked-back-rig/neutral-pose.jpg, closeup-shoulder-elbow.jpg, joints-overlay.jpg, layer-diagram.jpg, movement-mirror-proof.mp4 72f/24fps 800x1350.
Manifest: master/baked-back-rig/baked-back-rig.json · FLA: master/baked-back-rig/cape-jones-baked-back.fla
Verdict owed, NOT owner-approved. Gate PASS != approval.

— Muse Cape (back arms in5 lane)
