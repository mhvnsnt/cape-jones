# Cape Jones shoulder girdle / biceps / hands fix + animation reel
Owner Dec 19 21:12-21:15 CST. Pending owner verdict.

## Root cause (measured in GLB)
Original cameo dance rotated ONLY LeftArm(111)/RightArm(133) + forearms.
LeftShoulder(113)/RightShoulder(135) clavicle-scapula, LeftShoulderHelper(112)/
RightShoulderHelper(134) deltoid-trapezius helpers, Spine2(136), Neck(116) never
moved, so shoulders stayed stuck in world space while arms lifted all the way up.
Fingers/thumbs existed as joints but were never posed, reading as mittens.

## Fix wired (pose_fix.py, render_reel.py)
- Scapulohumeral rhythm per arm elevation: clavicle/scapula 30%, deltoid helper
  20%, humerus 50%. Shoulder origin now travels with the arm.
- Trapezius/deltoid corrective scale on helper with lift; biceps bulge scale on
  upper arm + forearm with flex; spine side-flex toward raised side, neck counter.
- Individual finger joints (index/middle/ring 3 joints, pinky 2) curl per joint,
  thumb opposition rotation, fist close/open gate.
- Missing-system audit: no separate scapula/trapezius/deltoid bones in GLB;
  Shoulder+Helper are the girdle bones held, now driven. No bone colliders in
  GLB skin; corrective scale is the held-route substitute, named honestly.
  IK/FK: FK pose solver here; walk_default_ik/idle_default_ik clips exist in GLB.

## Every animation in reel, file name, source exact
Model/clips file: cape-jones-spawn-walkmasc-capecloth-frontfix.glb
(held Cape Jones Spawn walk-masc cape-cloth frontfix GLB, in god-molecule-ep1/cameo/)
1. walk_default_masc - held GLB clip (new default walk)
2. talk_gesture - held GLB clip + viseme/blink morphs (nodes 140/142)
3. Mochi Chao dance AKA/AO/MAZETARA/MURASAKI/MIDORI/TWIST - authored keys in
   render_reel.py over idle_default_masc held GLB clip, shoulder fix applied.
   2D reference: reference-2d/dance-clip-combined-20261031.mp4 (Cape Jones repo material)
4. Shoulder gate L/R/both overhead extremes - authored pose_fix.py solver
5. DX crotch chop - authored keys, WWE-style taunt reference only.
   No WWE 2K26 file held or used in this reel.
6. X-Pac taunt jump + crotch chop - authored keys, WWE-style reference only.
7. Finger gate curl/close/open + thumb opposition, fist - authored pose_fix.py
8. stance_jojo_point_r7 - held GLB clip
9. wave - held GLB clip
10. run - held GLB clip
GTA VI / Tekken 7 animation files: none held/used in this reel, never claimed.
Tekken 7 held material exists elsewhere (cape-tekken-bankB-dec19, Lucky Chloe
dcyt_s3_kamae_dnc) but was not retargeted into this reel.

## Render route
CPU rasterizer on real skinned GLB (render_lib_fix.py), 960x540, 12fps, 30s.
Kaggle GPU / Unreal: not verified wired on this machine, not claimed.
Blender 5.3.1 + Godot 4.7.2 held per render registry; this reel used the
fastest verified route for this GLB. Registry: god-molecule-render-speed/.

## Repo landing
Scripts + report in workspace/cape-arm-shoulder-fix-dec19/. Local god-molecule
clone sits on stale wave4b branch, so landing to main is parent PR route,
not claimed landed here.
