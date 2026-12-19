# Dojo stage reskinned to Cape Jones purple-lot night — GRADE FIX

Supersedes the failed first proof (landed a98c82ca: purple washed flat pink,
Cape white/grey, giant broken dark shadow, stage unreadable). Existing
material only, 3D is 3D, no square crops/windows.

## Proof

- `dojo-purple-lot-proof.mp4` — 8.0 s, 1280x720, 24 fps, 192 frames, H.264,
  3,800,519 bytes
  (sha256 05692c324446149c954bfa7eb34036cc43e52e001f16dd6cc6dfa5dc849f16b4)
- `dojo-purple-lot-frame.png` — frame 40 of the render, 1280x720
- `stage-purple-lot.glb` — reskinned stage only, 5,481,256 bytes, 146 meshes,
  44 family materials (sha256
  c1c48c9b19a7387eef2e052b7f7252dbd540553f0dcf9a4503568c3767c6832d)
- `reskin_dojo_purple_lot.py` — reskin + scene + bake/export script
- `rasterize_purple_lot.c` — CPU proof renderer (Eevee is 60-100+ s/frame on
  this VM's software GL; the Eevee scene is in the script for a beauty pass)

Cape Jones (existing Tripo rig, `cape-jones-tripo-rigged-walks.glb`,
`wave_Character` clip looped x2, materials untouched) performs in the dojo
centre on the floor emblem; camera arcs -26..+24 degrees with a push-in
(radius 5.9 -> 4.9 m, height 2.05 -> 1.75 m).

## Root causes of the failed proof, fixed

1. **Scale.** `production/stages/dojo/stage.glb` is already metres: dojo
   floor x -10..10, statue/back wall at +Y (Blender), sky/mountains/landscape
   are far environment. The first proof scaled everything 0.01, shrinking
   the whole dojo to a dollhouse prop at Cape's feet and turning the
   landscape into the floor — that was the flat pink terrain bowl and the
   giant dark "shadow" pit. Now: no scaling, Cape stands in the real dojo.
2. **Colour.** The source GLB has no textures, no vertex colours and
   placeholder debug base colours (0.9/0.3 combos), so remapping by
   luminance collapsed all 545 materials to one magenta. Now remapped by
   material-name family (floor/wood/woodpanel/wall/statue/stone/candle/
   bonfire/decor/accent/rock/landscape/mountain/sky) into a dark purple-lot
   palette with value separation and per-variant jitter: 443 material slots
   remapped into 47 palette materials, candle/bonfire keep warm amber glow.
3. **Helpers/duplicates never render:** shadowmodel, opacity-mask, broken
   (`brk`, keeping `nobrk`), damage (`_DM`), `_SH`, duplicate red sky, the
   centre Cube prop, and the character Icosphere helper dome (139 of 285
   stage meshes hidden as duplicates/helpers).
4. **Grade/render:** dark indigo ambient, violet moon key, magenta lot
   points with distance falloff, warm candle back-light, neutral-warm hero
   key on Cape only (white suit reads, not blown; purple cowl and skin keep
   colour; black cape separates via purple rim), deep fog, filmic soft-clip
   tonemap, feathered contact shadow under his feet only — no giant blob.

## Eye-check (frames 0, 40, 96, 180 + encoded mp4 at 5 s, full-size)

Defect list empty for the grade fix: purple-lot night is dark and readable
(not flat pink); floor emblem, plank floor, rubble, candle braziers and back
architecture all read; Cape's white suit/cowl/skin/cape read at every angle;
shadow is contact-only; wave pose changes across frames; feet planted on
the emblem. Iterated v1 (helper dome + neon floor) -> v2 (darkened) ->
v3 (emblem emissive tamed) before rendering the full clip.

Honest limits: flat-shaded untextured stage (source has no textures to
grade), no real cast shadows (contact ellipse only), background architecture
is silhouette-dark by design at night. Next: Eevee beauty re-render on a
quiet machine from the same script, then reskin wave continues stage by stage.

## Reproduce

```
# inputs beside the script: stage.glb (production/stages/dojo/stage.glb),
# cape-jones-tripo-rigged-walks.glb  (or STAGE_GLB / CHAR_GLB env)
MODE=bake OUT=bake blender -b --python reskin_dojo_purple_lot.py
for i in 0 1; do ffmpeg -i bake/tex_$i.png bake/tex_$i.ppm; done
gcc -O3 -o rasterize_purple_lot rasterize_purple_lot.c -lm
./rasterize_purple_lot bake
ffmpeg -framerate 24 -i bake/frames/f%04d.ppm -c:v libx264 -pix_fmt yuv420p \
  -crf 18 dojo-purple-lot-proof.mp4
MODE=export OUT=. blender -b --python reskin_dojo_purple_lot.py  # stage GLB
```

Percentages: stages reskinned 1/21 held (dojo); stage material slots
remapped 443/443 visible (139 helper/duplicate meshes hidden of 285);
proof frames 192/192 rendered at full speed (no slowdown/interpolation).
