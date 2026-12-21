# EP01 TIMELINE — WHERE EVERYTHING LIVES (boss question 2026-12-21)
Plain answer: there is NO single editor timeline (no Premiere/Resolve/
Blender VSE project). The episode timeline IS the builder scripts +
segment files, assembled by ffmpeg. Rigs/layers live in Python (PIL)
and Blender files below. Any agent rebuilds the cut by running the
builders in order — that is the timeline, findable in repo landings.
## The cut, in order (v18 base -> v19 echo -> v20 post)
1. Cold open (finished, exact): production/cold-open-pensive-window/
   scene-upgraded-v12-eye-fix/ (build_scene_v12.py, sprites-v9, frames)
2. Room/TV/stand/walk/fly 2D rig scenes: scenes-v18/build_room_v18.py
   + scenes-v18/rig2d.py (articulated 2D rig, layers, chair graph,
   opposite-pendulum walk, seated toes-to-TV) -> segment mp4s
   00-cold-open .. 05-stand-walk-lunge-wormhole in scenes-v18/
3. Fight 3D: scenes-v18/build_fight_v18.py (ffmpeg/PIL composite,
   HUD, King Rolling Death Cradle staging) using Blender renders:
   scenes-v18/cape-fight-east/*.png (Cape east profile moves),
   scenes-v18/arena3d/ (jungle-outpost-3d-arena.blend + orbit plates,
   build_arena.py), Pantera King-move frames, Western Heart growls.
   Cape 3D rig: scenes-v18/cape-default-rig-v17-sourcepelvis.blend
4. Voice attach + lip sync: scenes-v18/attach_vo_v18.py (vocal at
   ep27.0 title card, sidechain duck, mouth chart from vocal envelope)
   -> scenes-v18/EP01-PARTIAL-scenes-v18-full.mp4 (135s, segment
   ORDER list inside attach_vo_v18.py = the edit decision list)
5. Scream echo: scenes-v19/build_v19_scream_echo.py
6. Post upgrade + echo 2:02->end full track:
   scenes-v20/build_v20_post_upgrade.py (ffmpeg filter graph: grade
   from t30 cold exact, speed lines/wormhole, fight lighting/shake,
   echo wet send ep122->end) -> scenes-v20/EP01-PARTIAL-scenes-v20-full.mp4
7. Echo Vocal dialogue track: echo-vocal-dec21/build_echo_vocal.py
## So: ffmpeg or Blender?
Both, split: Blender = 3D Cape rig/fight sprites + arena renders only.
Python+PIL = 2D rig/layers/compositing. ffmpeg = assembly, post,
audio mix/master/echo, encode. No .blend holds the episode timeline;
the scripts + segment ORDER are the timeline. Repo: landing-v13..v20
+ landing-echo-vocal in production/ep01-immortal-qombat/ on main.
