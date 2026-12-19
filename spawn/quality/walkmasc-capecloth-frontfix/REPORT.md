# Front vice-grip crush fix — Dec 19 14:58 CST owner verdict

Owner: side walk good, front arms/waist crushed inward toward spine like a
vice grip. Audit and fix.

## Root cause (measured)
`build_masc.py` applied arm abduction with the wrong sign:
`Rz(abd*(-sgn))`. LeftArm sits at x=-0.313; Rz(+7deg) moves a downward
hand toward +X, i.e. INTO the spine. It cancelled the base pose's natural
8deg outward hang instead of adding to it. Cape colliders and torso were
not crushing anything: shoulder joint width 0.612 m and hip width 0.196 m
were unchanged in every clip; the crush was arm adduction only.

Before (walk_default_masc): upper-arm abduction mean 1.4deg, min -1.0deg
(adducted inward), elbow width 0.622 m, wrist width 0.646 m. Skinned
silhouette at waist band: arms 0.726 m / body 0.721 m vs walk_default_r7
0.833 / 0.829 m — 13% narrower front silhouette. That is the vice grip.

## Fix
Sign corrected to `Rz(abd*sgn)` (outward), abduction delta 5deg walk /
4deg idle on top of base 8deg, forearm factor 0.5, elbow bend reduced
20+-9 -> 14+-7deg. Legs, floor tracking, hips, spine, cape guide
unchanged. Cape cloth re-baked for idle/walk with arms out; other clips
keep their previous baked deltas (unchanged poses).

After: walk upper-arm abduction mean 13.4deg min 11.5deg (never inward),
elbow width 0.706 m (1.026x r7), wrist width 0.757 m (1.033x r7); idle
abduction 12.0deg, elbow 0.701 m (1.043x), wrist 0.750 m (1.058x).
Waist-band silhouette arms 0.831 m / body 0.829 m, restored to r7 level.
Front-width gate PASS (gate_front.py, ratios >=0.98 vs r7, abduction
min >=5deg). Floor-tracking gate re-run PASS. Cape free penetration
walk 5.15% -> 0.028%, idle 23.84% -> 0.42%.

GLB: cape-jones-spawn-walkmasc-capecloth-frontfix.glb, 48,276,016 B,
sha256 1674299887f8eb84dd81cdcac9a885766fc2049ba8d326523d9b6e76e9cf4acd.
Default walk/idle = walk_default_masc/idle_default_masc (front-fixed),
campy hunched option only. Savi swaps this GLB in as Jones model, actor
speed 1.12 m/s. Spawn play-test remains owner/Savi.
