# EP01 openable timeline (V18 base) — Dec 21 2026

Built after the owner correction: both-3D temple fight = Episode 1,
2D-rig cut is not episode material and is not in here.

- `EP01-V18-timeline.blend` — Blender Video Sequencer timeline, 24fps,
  1280x720. Picture split at measured cuts (0 / 17.04 / 19.04 / 81.04 /
  130.04 / 134.88s): cold open house, mask, purple room, both-3D fight
  with health bars, IMMORTAL QOMBAT title. Echo vocal strip at 27.0s
  (dry to 2:02, echo to end). V18 baked audio muted reference strip.
  Markers: vocal in, fight in, echo in, title card.
- `build_ep01_timeline.py` — rebuilds the .blend from the V18 mp4 and
  the landed echo master. Media is referenced, not packed; relink if
  the source files move.
- `contact.jpg` — eye-check frames at 2/18/25/40/70/85/100/115/125/132s.

Still owed (from the Dec 21 audit): v18/v19/v20 builder scripts landed
in the repo, and a saved .blend of the 3D arena fight scene itself.
This timeline is the edit, not the 3D scene.
