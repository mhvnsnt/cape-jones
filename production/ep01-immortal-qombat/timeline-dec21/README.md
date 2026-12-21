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

## Landed Dec 21 2026 (owner yes 10:51 CST)

Repo home: `production/ep01-immortal-qombat/timeline-dec21/` on cape-jones main.
`EP01-V18-timeline.blend` sha256 `fa05c2b4013b956966e67b5b0ce3c0e81308ecbce36a1feb77f33489a8348c30`.
Hashes for every file: `SHA256.txt` in this folder.
Re-land / verify: `land.py` in this folder.

Media is referenced, not packed. Repo sources to relink from:
- Picture: `production/ep01-immortal-qombat/landing-v18/`
  (chunked parts, reassemble per its SHA256.txt)
- Echo vocal: `production/ep01-immortal-qombat/owner-vocal-echo-dec21/`
  single-file mp3, vocal t=0 at title-card fade 27.0s, dry to
  episode 2:02, echo to end.
`build_ep01_timeline.py` paths point at the local workspace copies;
edit PICTURE/ECHO/OUT at the top before rebuilding elsewhere.

NOT APPROVED pending owner verdict. This is the edit timeline for
the both-3D Episode 1 cut, not the 3D arena scene .blend (still owed,
with the v18/v19/v20 builders).
