# Pantera show rig (3D in the 2D show, the Gumball way)

Pantera appears in Cape Jones as his real 3D model and rig, composited into the
2D world beside the 2D cast, the way Gumball mixes media: each character keeps
its own medium, and lighting, outline and grade make them share one picture.
Cape Jones and the backgrounds stay 2D (2D rig, 2D plates, layer order in
`docs/2D-RIG-LAYER-ORDER.md`); only Pantera is 3D.

## Attires (default first)

| id | On-screen name | Look | Source (western-heart) |
|---|---|---|---|
| `classic` | Classic (default) | purple tights, black panther mask, red trunks | `game/assets/models/pantera-weights-v2.glb` |
| `leo_man` | Leo Man | lion mane, fur wraps, tail | `roster/pantera/attires/leomon/model.glb` |
| `leopard_king` | Leopard King | snow-leopard head and fur, spotted pants, tail | `roster/pantera/attires/leopard-king/model-refit.glb` |
| `snow_leopard` | Snow Leopard | white mask, blue tights, gold crest | `roster/pantera/attires/snow-leopard/pantera-snow-leopard-reweighted.glb` |
| `crimson_rage` | Crimson Rage | red tights, black mask, tail | `roster/pantera/attires/crimson-rage/pantera-attire5-crimson-rigged.glb` |
| `bronze` | Bronze | black tights, bronze trim, tail | `roster/pantera/attires/p2-wired/pantera-attire4-p2-rigged.glb` |

`pantera_attires.json` holds each source's commit, date, sha256 and the facts
the build needs. Swapping attire for a scene = pick another `id`; the default is
`classic` (Marq, 2026-12-18: "that's technically his default look").
Attire changes are a story device: he can turn up in a new scene or episode in
another outfit ("hey man, you look different" / "shit, I changed clothes").

### Where I looked (2026-12-18)

- cape-jones: every file and its history; `anims/show/pantera/` holds an older
  Leopard King show rig (53 joints) and two extracted clips.
- western-heart: HEAD file list (262,792 paths, 941 with "pantera"), history of
  `roster/pantera/attires/*` and `game/assets/models/pantera*`; latest Pantera
  model commit 963a9029 (2026-11-27); King show clips commit fb274a6c (2026-12-09).
- Bannon: `assets/characters/pantera/pantera_attire01-03.glb` + tail (2026-11-19,
  older imports of the same looks).
- Bannon-game: Pantera move clips only (`MADE_PANTERA_*`, `T5DW_PANTERA_*`), no models.

## How it is made (process)

1. **Import** the attire GLB in Blender (bpy 4.2). Leopard King's refit is
   meshopt-compressed: decode first with `npx @gltf-transform/cli copy`.
2. **Facing and sides.** The mesh faces -Y in Blender for every attire. The
   Classic family (Classic, Snow Leopard, Crimson Rage, Bronze) carries a skeleton
   whose `Left*` bones sit on his right side and whose toe bones sit at the heel;
   the build maps by side of the body, not by bone name, so his left arm moves
   his left arm.
3. **Skin-weight repair.** The Classic family ships with zero weight on both
   clavicles, the upper chest (Spine2) and the feet, so shrugs, chest turns and
   foot rolls would not move the mesh. `pantera_rig.py --fixweights` blends
   weight onto them with smooth falloffs: chest takes Spine1 weight above the
   Spine2 joint; each clavicle takes weight from chest/spine/neck near the
   clavicle segment and shares the top of the upper arm; each foot takes the shin
   weight below the ankle. Before/after counts are in `reports/<id>.json`.
4. **Retarget** the King show clips (wh-anim/1, 21-joint full body) onto each
   attire by world-space delta transfer: each source joint's world rotation
   change from rest is applied to the matching attire bone's rest, the middle
   spine bone takes half spine/half chest, hips translation is scaled by hip
   height. Legs are rest-aligned where the two rests differ by more than 8°;
   arms are not (Tripo refits put the wrist joint off the straight arm).
5. **Bake** all 29 clips at 24 fps as actions (`intro_a..c`, `win_a/b`,
   `neutral`, `walk` plus every move under its own name), save `.blend`, export
   `glb/<id>.glb`. Leopard King's 1.38M-vertex mesh is thinned to 20% for the
   show file only.
6. **Render** (`render_pantera.py`): Cycles, transparent film, orthographic
   camera at 4° down, 3/4 view facing screen-left; sodium key and hot rim from
   screen right (the lot's streetlight), cool sky fill from the left; writes
   `anchor.json` (where the ground under him lands in the picture).
7. **Composite** (`comp_pantera_test_shot.py`): the approved Purple Lot plate,
   Cape Jones from the 2D rig (`render_clean_rig_cut.figure()`), Pantera's frames
   graded into the night, a 2 px ink contour, a 2D contact shadow, both on twos.

## The Gumball way, and how this goes past it

What the show does (public behind-the-scenes material): mixed media per
character; every element keeps its native medium; the shared light, colour
grade, contact shadows and camera make them one world.

How this pipeline matches it and raises the bar, each step a gate:
1. One medium per character, never forced: 2D Jones from the 2D rig only; 3D
   Pantera from his full rig only.
2. Full industry-standard skeleton with full-body motion: hips, spine, chest,
   clavicles and arms must all turn in every show clip (gate floor).
3. No dead bones: every core deform bone must carry skin weight (gate floor).
4. Light matched to the plate: key and rim from the plate's light source,
   fill from the sky; grade pulls blacks to the lot's night blue.
5. Ink contour on the 3D figure so he reads in the drawn world.
6. Contact shadow in the same 2D style as the 2D cast.
7. On twos for both so the cadence matches.
8. Attire as data: every outfit is a manifest entry with its source sha256,
   swappable per scene, default Classic.
9. No banned names on screen (Alisa, Western Heart, Tekken), checked by the gate.

Next ceiling to reach: toon-shaded pass option (cel ramp + line art), per-shot
light rigs read from each plate's light layer, a cloth/secondary pass for tails
and manes, and lip/face controls for dialogue.


### Toon and ink (round 3)

1. Render with `render_pantera.py <rig.blend> <action> <out> --toon --light neutral`.
2. Tripo's all-metallic materials are flattened (metallic 0) so the albedo is his real colour.
3. Compositor: diffuse direct + indirect light, snapped to three cel bands (ColorRamp, constant), the light's hue kept at 45%, times the flat albedo, plus 6% gloss and emission.
4. Freestyle ink (2 px, silhouette + external contour; `--crease`, `--matlines`, `--borderlines` add more lines when a costume needs them).
5. In the comp, `color_key.key_figure()` lights him with the measured key the same way it lights Cape Jones, then the purple rim, a 2 px 2D ink outline and the Level 5 finish.

## Gate

`python3 tools/show/pantera/check_pantera_rig.py` (in `.mspawn/still_works.txt`).
