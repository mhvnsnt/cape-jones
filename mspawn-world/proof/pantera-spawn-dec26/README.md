# Pantera spawn eye-check — Dec 26, Muse Fringe

Pantera now spawns in the 3D world (`mspawn-world/objects/pantera.yaml` +
`scripts/objects/pantera.js`, added to `world.yaml`): his classic show-rig GLB
(`characters/pantera/show-rig/glb/classic.glb`, native 1.75 m, never rescaled)
at the Wave 3 placed body (lot stand x1.2 z11.4 at night, back fence after
midnight, hidden when the schedule has him elsewhere). 3D view only; the 2D
view stays the 2D rig on 2D plates. No labels burned into any frame.

## Defects found in take 1, fixed same session
`FAILED-take1-floating-idle-front.png` is the failed proof, kept named.
1. Floating/displaced: the GLB's `Idle` clip is a traveling show clip — it arcs
   0.35 m off the ground and drifts ~1 m (measured on skinned vertices:
   feet y -0.20..+0.35). Standing on it floats. Fix: stand on `neutral`
   (grounded fighting stance, feet y 0.00±0.03).
2. `Walk`/`Run` in the GLB are static T-poses. Fix: lowercase `walk` is the
   real walk clip.
3. `walk` root travels sideways (+X local, 0.58 m per 0.33 s cycle) while the
   stride faces +Z, so looped raw he slides sideways and snaps back. Fix: both
   clips made in-place at spawn (Hips horizontal pinned, bob kept), node
   carries travel at 1.3 m/s, clip rate matched from its own root speed
   (1.74 m/s). Facing == velocity by construction (`atan2` before moving).
4. Sodium grade crushed purple tights/black mask to near-black. Fix: same
   color-key rim Cape Jones uses (Lighting Level 2), base color untouched.
   The lot grade itself is canon and still turns purple toward red under the
   sodium light — see `pantera-three-quarter.png` (graded, as played) vs
   `pantera-three-quarter-ungraded.png` (attire as shipped: purple tights,
   black panther mask, red/black boots and gloves, thigh tattoo).

## Proof (headless Chromium, real world engine, normal speed, no slow-mo)
- `pantera-front/side/back/three-quarter.png` — 1280x720 graded stills at the
  lot stand; mask ears/snout/teeth, PANTERA belt, boots read; no clipping,
  no floating (skinned feet y -0.008..0.001 at the stand), Cape Jones in the
  back/lot-wide shots for scale (he is 0.925 m native, Pantera 1.75 m).
- `pantera-head-closeup.png`, `pantera-feet-closeup.png` — zoomed checks.
- `pantera-idle-walk.mp4` — 960x540, 30 fps, 6.53 s, 196 frames: 2 s neutral
  idle, walk across the lot to (-2.6, 15.2) facing travel, settle. Frame
  diffs: idle moves (mean 3.1/5 frames; frame 0 = frame 30 is the 1 s neutral
  loop point), walk mean 7.5-10.9. Away from the streetlight he goes dark —
  that is the world's night lighting, not a material defect.

## Gates
- `node src/chimera-wave3/tests/pantera-spawn.test.mjs` PASS (new).
- Wave 1/2/3 tests PASS unchanged.
- Not run: `tools/capture.mjs`/`check_world.mjs` headless-gl path (native `gl`
  does not build on this VM's Node 24); capture used headless Chromium WebGL2
  running the same `engine/runtime.js` the page runs.

## Owner-only remains
Jerome rig approval, Pantera/Jerome dialogue lines (hooks wired, lines empty),
attire-swap trigger, owner play-test/eye verdict on the sodium grade look.
— Muse Fringe
