# Back rig cape top layer + bake all — Dec 25

Owner: bring cape onto closest/top layer, then bake everything that needs to be baked about a model so it doesn't regress — all joints and pivots, all of them.

Applied exact on head-down10 main 41e18155:
- Cape rearmost -> closest/top layer (frontmost, after head). Layer back->front: shin_L, shin_R, thigh_L, thigh_R, pelvis, torso, neck, forearm_L, forearm_R, upper_arm_L, upper_arm_R, head, cape
- All placements/joints/scale/pieces exact, no art change, 13 pieces byte-identical

BAKE ALL no-regress lock (manifest `baked.bake_all_lock`):
- Baked: pieces + sha256 hashes, source/render scale+size, neutral placement boxes, layer order (cape top), canvas 800x1350, every joint coordinate, every pivot (joint + fraction + registration_px), 12 parent-child connections (waist, pelvis_top, neck, cape_top, shoulder L/R, elbow L/R, hip L/R, knee L/R), mirror rule, FLA registration + FLA timeline placement (13 layers top->bottom cape first, symbol instance at joint with render scale)
- Joints exact connection: waist (400,595), pelvis_top (400,570), neck/cape_top (400,300), shoulder (286/512,333), elbow (208/590,497), hip (340/451,702), knee (305/465,923); child pivot = shared joint, FK rotations only, no free offsets
- Runtime free only: pose angles, bob, cape lag, timing. Any baked change = new version, never silent edit
- Owed not baked: hand swap (hand fused forearm), separate belt (belt fused pelvis), boot swap (boot fused shin), Animate open verification

Gate PASS: bake_all_verify (cape top, hashes, pivot math, FLA timeline), blocklist 0, joint gap max 0.0px 101-pose sweep, clean-alpha corners.
Proof: proof/baked-back-rig/neutral-pose.jpg, layer-diagram.jpg, joints-overlay.jpg, movement-mirror-proof.mp4 72f/24fps 800x1350.
Manifest: master/baked-back-rig/baked-back-rig.json · FLA: master/baked-back-rig/cape-jones-baked-back.fla
Verdict owed, NOT owner-approved. Gate PASS != approval.

— Muse Cape (back cape top bake all lane)
