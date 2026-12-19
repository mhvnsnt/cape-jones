# Masculine default walk + floor tracking + cape bone colliders

Owner verdict Dec 19, 2026 13:28 CST: dojo walk had no floor tracking,
ankles bent up standing on heels, walk feminine; cape needs bone
colliders sensing legs/arms, top-level cloth collision, no clipping.

## Where the old walk came from (measured audit)
`walk` = CMU mocap 02_01 frames 104-236 @120fps -> walk_clean ->
walk_clean_r4 -> walk_default_r7 -> walk_default_ik. Never a Jones or
Tekken walk. Feminine traits measured: ankle separation mean 0.078 m
(feet on centerline, hips 0.196 apart), pelvis roll 15.4 deg pp, hand
swing 0.27 m. Heel-standing: stance sole pitch mean +32-34 deg toe-up,
tip 0.135 m above floor, heel sunk -0.064 m; idle pitch +41 deg. Root
cause: foot_ik.py flattened pitch about world X wrong-signed and
grounded the lowest toe joint.

Tekken male walk not usable from held banks: all 22 named walk clips in
held kin/dnc/common move table are 0x64 compressed; 0x64 pose path
needs game exe sampler, not held. Only decoded King clip is 0xC8 kamae
stance. Parametric masculine rebuild labelled in clip extras; pull
exe-sampler route later for real King walk through same gates.

## New default walk/idle (walk_default_masc / idle_default_masc)
Aliases walk/idle repointed. Ankle separation 0.23-0.24 m, pelvis roll
7.0 deg pp, hip sway 0.028 m pp, arm swing +/-26 deg opposite legs
(hand 0.356 m pp), upright, toe-out 6 deg, cycle 0.933 s at 1.12 m/s.
Idle wide stance +/-0.160 m, feet flat planted. Campy hunched kept
option only, untouched. Old ik clips retained.

Floor tracking gate PASS (480 walk / 240 idle samples): heel strike
+16 deg -> flat sole -> heel rise about planted ball -> toe-off -38
deg; sole contact |y| <= 0.0018 m all phases, flat pitch <= 0.012 deg,
skate error <= 0.013 m/s, swing toe clearance >= 0.032 m, sole sink
>= -0.0004 m, idle movement <= 0.000014 m, loop gap 0.

## Cape bone colliders / cloth collision
XPBD/PBD cape grid (11x8 bones, attachment row pinned 0.0 mm) vs 20
measured colliders: capsules thighs/shins/feet/arms/forearms/neck,
torso/hips ellipsoids, shoulder/hip/hand spheres; push-out + friction
mu 0.55, mesh-space correction. Baked cape-bone translations, no new
morphs (80), de-shared accessors (source cape accessors shared across
clip families). Runtime spec + three.js live version in laneB
(pair runtime with guide clips, not baked, to avoid double solve).

Free-cape penetration before -> after: walk 5.52% -> 0.029%,
idle 22.80% -> 0.42%, run 0.324% -> 0.007%, wave 0.029% -> 0.002%,
talk 0.228% -> 0.0%, campy 7.78% -> 0.35%, campy hunched 0% -> 0%.
p99 depth 0, mean <= 0.074 mm. Residual named: few dozen hem/inner
verts max depth 69-75 mm near capsule axes; shoulder attachment zone
inside neck/shoulder colliders by design (collar unchanged round 8).

## Proof / Savi
dojo-walk-masc-capecloth-proof.mp4: side walk, front walk, idle,
campy option. Swap GLB in as Jones model; actor speed match baked
1.12 m/s root. Play-test in Spawn remains Savi/owner.
