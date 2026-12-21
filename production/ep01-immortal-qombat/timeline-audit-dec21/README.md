# EP01 timeline audit + cut correction — Dec 21 09:49 CST

Owner correction, verbatim intent: the BEFORE cut (both characters 3D in the
3D arena with health bars) IS Episode 1. The AFTER cut (2D rig Cape Jones vs
Pantera) is NOT part of Episode 1, was not made for the episode, and must not
be treated as the episode base. It stays only as a Tekken-move reference.

Status: correction recorded. Episode verdict still owed on V18/V19/V20.

## Answer: where is the timeline, ffmpeg or Blender?

Both, and neither is a saved editor timeline you can open:

- **Blender** renders the 3D pieces: GLB characters (3D Cape Jones, 3D
  Pantera), arena, animation clips, camera. Headless Python scripts
  (`bpy`), Workbench/Eevee. There is NO saved `.blend` episode timeline in
  the repo — scenes are rebuilt by builder scripts each render.
- **Python builders** (PIL/rig-as-data + frame compositing) assemble the
  2D scenes (cold open, dancers, title card) frame by frame.
- **ffmpeg** is the final assembly/mux: concat segments, place owner vocal
  at 27.0s title-card fade, duck episode audio, announcer cues, echo tail,
  encode 1280x720. The fight-upgrade proof itself was literally
  `before.mp4` + `after.mp4` concatenated by ffmpeg — that pairing is what
  caused the confusion. The after half is not episode material.

## Honest gap found in this audit

`production/ep01-immortal-qombat/landing-v18|v19|v20/` on main contain ONLY
chunked mp4 parts + MANIFEST/SHA256 (v18 also scenes-v18-README). The v19
manifest promises `build_v19_scream_echo.py` and `scenes-v19-README.md`;
they are NOT in the folder. No builder script for v18/v19/v20 is in the
repo, so the episode timeline currently lives only in the other agent's
workspace. That is work held hostage by accident: builders must land with
every version so any agent can re-render/fix a beat without rebuilding the
whole episode from the mp4.

## Which cut is the episode

- Episode line: EP01 PARTIAL scenes v17 -> v18 (134.88s, vocal at 27s) ->
  v19 (echo on boss death scream 2:02) -> v20 (cold open exact, echo
  2:02-end, post fly/wormhole/fight). Fight = 3D Cape vs 3D Pantera,
  temple arena, health bars/timer HUD. Upgrade work (arena plate, paired
  grapples, knockdown, cape colliders) applies to THIS fight.
- NOT episode: fight-v2 2D Jones vs 3D Pantera (the "after" in
  fight-upgrade-dec21 proof). Move-reference only. Do not build Ep1 on it,
  do not present it as an episode upgrade path again.
- Note vs Dec 19 dimension casting: owner Dec 21 direction for the Ep1
  fight is both-3D as in V18. The 2D Jones rig remains show material for
  2D scenes; the episode fight base is the 3D arena cut.

## Proof
- proof/v18-fight-contact.jpg — V18 frames 100s/110s/120s/130s: both 3D,
  arena, CAPE/PANTERA health bars, timer. Eye-checked Dec 21.

## Next, ranked
1. Land v18/v19/v20 builder scripts + scene READMEs into their landing
   folders (other agent), so the timeline is in the repo, not a workspace.
2. Upgrade the 3D arena fight piece by piece on the V20 base: arena
   plate/mesh, Western Heart paired grapples on 3D Pantera, Cape 3D moves
   + knockdown/getup, cape colliders, continuous HUD state.
3. Save a real Blender scene (.blend) for the arena fight with the builder,
   so camera/lighting/animation timeline is openable, not script-only.
