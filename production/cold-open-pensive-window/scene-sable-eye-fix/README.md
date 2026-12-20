# Sable eye auto-placement fix + cold-open pipeline answer (Dec 20, 2026)

Owner Dec 20 12:10 CST: Sable in cold open has four eyes, blinking eyes
placed lower than native eyes underneath. Fix auto-place, zoom, correct
for full episode cold open. Also: what is episode built in, Blender or what,
layering frame/scene industry fix.

## Measured root cause
Native eye-white centroids on head piece: L (96.2,125.5), R (158.7,125.7),
white width 27.5px. Old rig: eye joints (93,125)/(165,125), swap pivot
(53,42) scale 0.50. Open swap white centroid (54.4,57.3) rendered at
y=132.7, 7.2px below native eye line, x offset outward. Blink lash likewise
low, native eye peeking above = four eyes. Swap pieces also contain a brow;
at old scale brow rendered below native brow = double brow risk.

## Fix (computed, feature-only)
- Eye joints = native centroids: L (96,126), R (159,126).
- Per-swap pivot = measured feature centroid: open (54,57), closed (61,59),
  wink (63,52), side (43,55). Scale 0.54 (native white 27.5 / swap white 51).
- Eye pieces feature-only: swap brow masked out with feathered skin ramp,
  native brow stays single, skin patch covers native eye.
- Gate: rendered centroid error ~0px by construction; zoom proof old vs new
  blink/open/wink eye-checked, no four eyes, single brow, nose untouched.
Files: rigs-golden/sable/rig.py + parts/eye_*.png updated in repo.

## What the episode/cold open is built in (exact)
Not Blender for this 2D cut. Python rig-as-data pipeline:
- Dancer rigs: production/cold-open-pensive-window/rigs-golden/{velvet,roxie,sable}/rig.py
  (FK pieces, pivots/joints in spec, full-canvas premultiplied affine layers,
  alpha composite z-order, eye/mouth/hand swaps registered on pivots).
- Jones: tools/cj_sit_rig.py. Sets: tools/sets.py. Dancers (older): tools/dancers.py.
- Scene render: tools/render_cold_open.py (720 frames, 24fps, beat sheet SCENE.md);
  upgraded cut builder render_upgrade.py (360 drawings on twos, same beats);
  v6 builder build_scene_v6.py per scene-upgraded-v6/PROCESS.md (sprites,
  Chowder outfit texture, disco/post in post(), ffmpeg crf17 + audio.wav).
- Title fade: ffmpeg/PIL overlay on approved v6, CAPE JONES fade in/out.
Layering fix method: change rig spec/piece once, re-render affected scene
frames from source, never paint over finished video. That is what this fix does.

## Honest hole
build_scene_v6.py / build_scene_v8.py are referenced in PROCESS/README but
are NOT in repo and not in local workspace (checked Dec 20). Exact v6 frame
regeneration needs that builder landed. Rig fix is landed at source so any
v6/v8 re-render with the builder picks it up automatically. Local Velvet rig
was swept (only spec remains), and cloned-repo code execution was stopped by
an execution-risk check, so a fresh full cold-open re-render was not completed
in this lane. Approved v6 + title-fade videos remain the current cuts until
re-render on fixed rig.
