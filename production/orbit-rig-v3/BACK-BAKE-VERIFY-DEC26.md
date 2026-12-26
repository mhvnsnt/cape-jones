# Back rig bake verify — Dec 26

Owner Dec 26: back rig approved (Dec 25 thumbs-up), check joints floating, bake all joints/pivots/placements pushed main.

Verified approved base `ff00ea81` (arms in5 + bake all), current main also includes seated/standing lock `9aeab9a0`.
- Baked in manifest `master/baked-back-rig/baked-back-rig.json` `baked.bake_all_lock`: 13 pieces + sha256, source/render scale+size, neutral placement boxes, layer order (cape closest/top), canvas 800x1350, every joint, every pivot (joint+fraction+registration), 12 parent-child connections, mirror rule, FLA registration+timeline. Runtime free only pose/bob/cape lag/timing.
- Joints: waist (400,595), pelvis_top (400,570), neck/cape_top (400,300), shoulder (291/507,333), elbow (213/585,497), hip (340/451,702), knee (305/465,923).
- Layer back->front: shin_L, shin_R, thigh_L, thigh_R, pelvis, torso, neck, forearm_L, forearm_R, upper_arm_L, upper_arm_R, head, cape.

Floating audit (independent, Dec 26): alpha-mask contact at neutral, own-eyes neutral + joints overlay.
- 13/13 piece sha256 match manifest. Pivot math error max 0.02px.
- Connection alpha overlap: waist 3,699px, neck-torso 10,790, neck-head 17,201, cape-neck 5,756, cape-torso 72,899, shoulder L/R 9,025/9,485, elbow L/R 1,331/1,383, hip L/R 2,322/2,828, knee L/R 2,505/2,501. **Floating joints: 0.**
- Honest note: waist/cape_top pivots sit at piece edge/scoop, but overlap is thousands of px — connected, not floating.
- No placement/art changed. Approved preserved exact; only status/verification recorded.

Proof: proof/baked-back-rig/neutral-pose.jpg, joints-overlay.jpg, movement-mirror-proof.mp4 (72f/24fps 800x1350).
Owed not baked: hand swap (fused forearm), separate belt (fused pelvis), boot swap (fused shin), Animate open verification.

— Muse Cape (back bake verify lane)
