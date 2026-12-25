# Cape Jones source-animation + cape cloth complete reel
Owner rejection Dec 19 21:33 CST addressed. Pending owner verdict. Complete only.

## What was wrong, named plainly
Prior reel DX/X-Pac segments were authored keys, not WWE source animations.
They are REMOVED from this reel. No hand-tooled segment is named as source.
DX/X-Pac return only when actual WWE 2K26 source clip files are pulled and
retargeted source-exact. Cape previously skinned solid, clipping/phasing.

## Source animations in this reel (exact file/source)
Tekken 7 dnc bank, held decoded, sha256
59fabb27077f2ce06222a6e6c68e941432a29b43ec0b067af8a6ac3bd56633f1
(dncrotsm.arc, cape-tekken-bankB-dec19, DNC-BANK-2026-12-19.md):
1. rotsm_34 vlc_round2co_co_01_a_f1_1p(DVD) intro, 90f@60, sampled 12fps
2. rotsm_586 ygcp_kamae1(DVD) / Dc_Direct, 124f@60
3. rotsm_129 dcto_kamae1(DVD) dance stance, 120f@60
Retarget: Blender world-delta bake (blender_bake_tekken.py, same proven
method as Pantera dnc proof), baked pose quats tekken_on_cape_baked.json,
applied to Cape rig. Source bones unaltered; helper girdle + fingers are
rig layer (source clips are 23-bone, no fingers).
Held GLB clips (cape-jones-spawn-walkmasc-capecloth-frontfix.glb):
walk_default_masc, run, wave, talk_gesture.
Authored solver segments, labelled AUTHORED on screen, never source:
shoulder gate extremes, finger/thumb/fist gate, Mochi Chao dance keys.

## Cape cloth physics (automatic collision law)
XPBD cloth on cape 11x8 bone grid (cloth_retarget.py): gravity, inertia,
damping, air, structural/shear/bend constraints (folding), top row pinned
to shoulder anchors, body capsule collision (torso/neck/head/arms/legs),
self-collision, ground collision. Gate measured every frame: max body
penetration and max structural stretch in gate.json. Shoulder girdle
(clavicle/scapula/trapezius/deltoid follow) and finger/thumb rig retained.

## Landing
Scripts/report/video in workspace/cape-source-cloth-dec19 + your_files.
Repo main landing via parent PR route (local clone not used).
