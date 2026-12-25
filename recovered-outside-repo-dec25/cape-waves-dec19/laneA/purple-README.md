# Wave 3 — Dojo stage reskinned to Cape Jones purple-lot night

One small finished piece: the held dojo stage (`landing/production/stages/dojo/stage.glb`,
wave-1 landing) reskinned to the purple-lot night grade, with the existing
Cape Jones Tripo character performing his baked wave inside it.
Existing material only, no redraws, 3D is 3D. Pantera rigs/walk clips untouched.

## Proof

- `dojo-purple-lot-proof.mp4` — 8.21 s, 1280x720, 24 fps, H.264, 1,574,168 bytes
  (sha256 b0268f001d7ee7c5db2d879ab37a5998dff2ea4f76fbd4b1b6e16a570a683217)
- `dojo-purple-lot-frame.png` — frame 60 of the render, 1280x720
- `stage-purple-lot.glb` — reskinned stage only (all 545 materials remapped,
  flat base colours carry into glTF), 15 MB, for repo landing next to the
  original dojo stage
- `reskin_dojo_purple_lot.py` — reproducible reskin + scene + bake script
- `rasterize_purple_lot.c` — fast proof renderer (see "How" for why)

## What was reskinned, how

- Stage scaled 0.01 (authored in cm-like units, bbox ~1618x1619x482 ->
  ~16 m across), floor found by raycast (z=0.002), Cape placed at centre.
- All 545/545 stage materials remapped: keep 30% of the original colour,
  pull 70% onto an indigo -> purple -> magenta -> pink ramp by luminance
  (palette from the dancers purple-lot proof), roughness 0.95 flat = ink/toon
  feel. The 1 originally-brightest material gets magenta emission.
  Source stage has no textures (0 images), so this is a pure colour reskin.
- Character: `cape-jones-tripo-rigged-round5.glb` read-only, baked action
  `wave_r5_capepush_Character` (96-frame loop; NOT the campy walk), standing
  in the stage centre. Camera arcs -34..+28 degrees with a push-in
  (radius 6.9 -> 5.2 m, height 2.7 -> 2.0 m).
- Lighting in the proof render: indigo ambient, pink key, magenta rim,
  violet fill, depth fog to deep purple, gradient night background,
  neutral hero key on Cape so the white suit/black cape/purple cowl read,
  soft contact ellipse under him, ffmpeg vignette + slight saturation.

## How it was rendered (honest route)

Eevee/Workbench on this VM's software GL took 20-100+ s/frame under heavy
multi-crew contention (and Blender vanished in a mid-task VM restart and had
to be reinstalled from the apt cache). So the proof frames come from:
Blender bakes evaluated geometry (`WAVE3_BAKE=1`: stage tris with bucket
colours, character topology + per-frame skinned positions, textures), then
`rasterize_purple_lot.c` (z-buffer, flat shading, texture sampling,
near-plane clipping) renders 1280x720 frames. The Blender script also
contains the Eevee scene (`WAVE3_EEVEE=1`) for a beauty re-render on a
quieter machine. Bake timed out at frame 116/192 under contention, so the
116 baked frames (4.83 s at 24 fps) were stretched to 8.21 s with
blend interpolation — the wave plays at ~60% speed.

Reproduce:
```
WAVE3_BAKE=1 blender -b --python reskin_dojo_purple_lot.py   # bake to /tmp/wave3bake
gcc -O3 -o rasterize_purple_lot rasterize_purple_lot.c -lm
./rasterize_purple_lot /tmp/wave3bake                        # PPM frames
ffmpeg -framerate 24 -i frames/f%04d.ppm -vf "setpts=1.656*PTS,minterpolate=fps=24:mi_mode=blend,vignette=PI/5,eq=saturation=1.08" -c:v libx264 -pix_fmt yuv420p dojo-purple-lot-proof.mp4
```
Note: bake textures must be the base-colour images (script fixed to follow
the Principled Base Color link; an earlier bake grabbed the normal map and
turned Cape violet-blue — caught by eye-check, fixed).

## Eye-check (frames 10, 60, 110 viewed full-size)

Good: Cape reads clearly (white suit, black cape, purple cowl, face visible),
wave pose changes across frames, purple/magenta night grade is unmistakable,
wall panels of the dojo visible behind, rocks/floor facets give depth.

Defects, named:
1. Floor is still saturated flat magenta — source stage is untextured, so
   there is no surface detail to grade; it reads more "purple lot" than dojo.
2. Big black pit in the right foreground is the source stage's broken-floor
   hole, unlit; it dominates the lower right.
3. Dojo architecture is only hinted (back wall panels); the broken terrain
   bowl fills most of the frame at this camera height.
4. Flat-shaded facets everywhere, no real shadows (contact ellipse only,
   and the ellipse edge is visible), no bloom/glow on the emissive material.
5. Wave is slowed to ~60% with blend interpolation; slight ghosting possible
   on fast arm moves. Eyes action could not be assigned (rooted-path error),
   so no blink layer.
6. He stands on a small pale block/prop at stage centre (source geometry at
   the origin), feet slightly above the surrounding floor plane.

## Percentages (with denominators)

- Stages reskinned: 1/21 held stages (stg01-stg21 per dojo README) — dojo done
- Stage materials reskinned: 545/545 (100%)
- Render buckets for proof: 12 palette materials from the 545
- Cape actions shown in-stage: 1 (wave) of the round-5 baked set
- Proof frames baked: 116/192 planned (bake timeout under contention)

Next: beauty re-render in Eevee when the VM is quiet, camera lower/closer to
show dojo structure over terrain, then reskin wave continues stage by stage.
