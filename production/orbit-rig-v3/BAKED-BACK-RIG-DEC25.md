# Back fixed rig (Nov 1) completed + baked — Dec 25

Owner: back rig close but incomplete, use computing to get everything
scaled, measured and done correctly. Verdict owed, gate PASS != approval.

Base: `back-pack-base-20261101/` 13 pieces used byte-identical (head,
neck, torso, belt-pelvis, primary cape, upper arm L/R, forearm+hand L/R,
thigh L/R, shin+boot L/R). Secondary cape/drape not used. No new art,
no partition/square/band/crossfade. Computed candidate
`assets/back-rig-computed/` superseded (cape over torso, front fists).

Compute: Nov1 assembled placements (1400x1600) scaled x0.75 to
800x1200 centre 400. Cross-check baked front/side/seated: front
shoulder +-96 hip +-58 at x0.8; Nov back shoulder caps wider (+-158
joint) kept from back torso piece; segment render lengths upper arm
216, forearm+hand 276, thigh 218, shin+boot 271, head 233, torso 333,
pelvis 228, cape 679 (hem y824).

Baked hash-locked (`master/baked-back-rig/baked-back-rig.json`): pieces,
scales, neutral boxes, layer cape -> thighs -> shins -> upper arms ->
pelvis -> torso -> neck -> forearms -> head (cape BEHIND torso, back
torso/pelvis visible), FK joint graph waist->torso->neck/head,
waist->torso->shoulder->elbow->forearm, waist->pelvis->hip->thigh->
knee->shin, waist->cape_top->cape. Joints exact connection: waist
(400,595), neck (400,300), cape_top (400,175), shoulder (242/558,335),
elbow ball (218/582,518), hip (332/460,745), knee ball (328/456,938).
Child pivot = shared joint, rotations only, no free offsets.
FLA `cape-jones-baked-back.fla` XFL registration at baked pivots,
Animate open owed not claimed.

Runtime free: pose angles, bob, cape lag, timing.
Gate: 13 hashes, blocklist 0, clean-alpha corners, joint gap max
0.0px 101-pose sweep. Proof `proof/baked-back-rig/`: neutral,
joints-overlay, contact sheet, mirror pair, closeups shoulder-elbow /
hip-knee / neck-waist, movement-mirror 72f/24fps (mirror 48-71).

Honest defects: primary cape contact-sheet-scale copy (native
A08 Row4_1 not located Nov1), hem hip/thigh not feet; belt fused
pelvis, hand fused forearm, boot fused shin — separate swaps owed.

— Muse Cape (back rig complete lane)
