# TikTok Dance V2 Mocap — Joints Fixed — 2026-12-20

Mars 2026-12-20 15:02 CST: V2 joints/rigging/pegging messed up; map skeleton
correctly, keep approved rig joints attached exactly, animation on top,
never break approved rig. V1 locked untouched.

## Root cause (broken V2)
- Upper limbs rotated PIL `rotate(-angle)` (mirrored) while elbow/knee
  positions were computed for `rotate(+angle)` — forearms/shins detached.
- Both elbows used wrong shared centre (76,222); hand-made black ball caps.
- Split whole arm/leg pieces at joint line instead of approved cut pieces.

## Fix — approved joint-locked v7c rig, unchanged
- Pieces `cut-limbs-v7c` Upper/Lower/Cap; ball centres Arm_Front (60,222),
  Arm_Back (99,222), Leg_Front (95,314), Leg_Back (100,314).
- Anchors shoulder (76,30), hip L(77,40) R(84,40); shoulders L(430,445)
  R(670,445), hips L(470,740) R(615,740), scale 0.95, v7c body placement.
- Mocap absolute angle from straight-down = PIL rotation direction;
  applied rotation = mocap_abs − rest_abs(ball−anchor). Elbow/knee from
  same rot_vec as drawn upper limb — gap 0, caps at joint centres.
- Arm-front-snap rule: whole arm chain above torso only while forearm
  alpha overlaps torso alpha >1000px, per arm per frame.
- Peg order: cape-back < legs front of cape < pelvis/collar/torso/belt <
  snapped arms/lowers < neck/head. Baked clean mouth, two eyes, no
  burn-in labels, no square crop.

## Files
- `cape-jones-tiktok-dance-V2-mocap-joints-fixed-20261220.mp4`
  720x1280, 24fps, 7.92s, exact source audio (German Flow segment).
- Builder `build-tiktok-dance-v2-mocap-joints-fixed-20261220.py`.
- V1 LOCKED unchanged, md5 ab9ca708ec40acc8f56c0df2a20a21a4.
- Approval 0/1 — Mars verdict owed.
