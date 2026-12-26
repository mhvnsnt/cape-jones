# 3Q Rig Computed From Baked Front + Side — Dec 25

Owner: use front + side rigs to compute 3Q piece placement/scale. Candidate, verdict owed, NOT baked.

Method: front baked joints normalized 1100x1500->800x1200, averaged t=0.5 with baked side skeleton, far shoulder/hip pulled centre-ward for depth. Computed skeleton/target heights/layering in `assets/3q-rig-computed/3q-rig-computed.json`, builder `build_3q_computed.py`.

Pieces reused existing only: drawn 3qR torso/pelvis/arms/hands/legs/cape + baked front head/collar. Excluded: 3qR boots (duplicate, legs include feet), 3qR head_cowl (pupils baked + mask hole; no-pupils default), face/eyes swaps not needed with front head. Blocklist clean.

Proof: `proof/3q-rig-computed/` neutral/mirror/contact/exploded + movement-mirror mp4 72f/24fps exact frames no crossfade. Mirror exact flip.

Honest defects: head front-facing interim (true 3Q head redraw owed), whole limbs shoulder/hip only (elbow/knee split owed), far arm mostly occluded, cape cropped left, knee caps large. Approved pieces bake in like front/side; flawed redraw golden law.

— Muse Cape (3Q compute lane)
