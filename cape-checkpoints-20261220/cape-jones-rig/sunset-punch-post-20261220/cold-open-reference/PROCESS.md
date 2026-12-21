# Pensive Window v6 — process (boss orders 2026-12-19 17:34 CST + adds)

Boss order (steeple/post): fingertips AND thumbs touch making the triangle
finger pillar; once inside the house, post-production lighting — colour
keying/grading, occlusion of that colour, high-level industry post from the
Cape Jones repo lighting/2D systems and universe language levels, fully
audited and wired.
Boss adds: Chowder outfit textures (perfect masking, generated exact-look
textures, moving screen-fixed texture underneath, line work + body shadows
preserved on top, fully replace outfit texture); disco ball sparkling
spinning refracting colours off walls/everything; girls' hip part TOP layer
default, upper legs/pelvis bikini line clean alpha attach all three, saved
as default.

## Repo systems audited and wired
- cape-jones-rig/COLOR-KEY-VFX-STACK-10.md — compositing order: background ->
  color key tint -> character -> hard shadow -> rim (environment colour) ->
  energy -> glow/bloom -> volumetric -> fog -> LUT -> delivery.
- cape-jones-rig/LIGHTING-LEVELS.md — Level 2 = LUT + shadows + outer rim +
  color bleed + color key bleed + color keying, NO god rays; Level 3 adds
  god rays/bloom/fog. Interior uses Level 2 + Level 3 bloom/disco spots.
- cape-jones-rig/LIGHTING-LEVELS-0-5.md — AO/shadow pass, rim 2-4px Add,
  bleed edge-band only, grade order (lift/gamma/gain before look).
- cape-jones-rig/COMPOSITING-LIGHTING-SPEC.md — rim environment colour,
  suit stays white, bleed on rim/glow only.
- cape-jones-rig/UNIVERSE-COLOR-LANGUAGE.md — Dialect 1 lighting-motivated:
  rim follows the key colour (pink party key); key drops in scratch/silence.
  No Dialect 2 shift triggered in this cut.
Implemented in build_scene_v6.py post() (builder nodes, not Natron/Blender;
no .cube LUT in the sparse tree, grade is lift/gamma/gain equivalent):
pink color-key grade -> AO crease darkening -> pink rim/bleed edge band ->
disco spots -> disco-ball refraction flecks + glints (spinning, twinkling,
frozen/dimmed in scratch) -> bloom -> saturation/contrast -> vignette.

## Steeple fix
Root cause: IK aim point hand_tip=(0.88,0.15) was empty space beside the
index finger; palms flat to camera, fingertips ~95 rig px apart, only
thumbs touching. Fix in tools/cj_sit_rig.py STEEPLE: hand_tip = measured
index fingertip (0.52,0.06), both tips solve to peak (703,392); thumb tips
meet below (~709/697,486). Triangle finger pillar. Fingertip-tap acting
(original) still parts/meets the tips on the beat.

## Chowder outfit texture
Golden rigs now return topmost-piece visibility (return_visible) so masking
is perfect: outfit colour mask, holes filled, intersected with visible
torso — arms/hair/straps/necklace over the outfit are never painted.
Generated exact-look print sampled in WORLD coordinates at paste time
(screen-fixed, body moves through it): Velvet yellow cheetah spots, Roxie
orange tiger stripes, Sable white snow-leopard broken rosettes. Fully
replaces baked print; blurred body shading + thin ink line work on top.
Silhouettes (exterior) unchanged.

## Hip layer default
rigs-golden/*/rig.py: lower_torso (hip/pelvis) z=43 saved default — top
layer over upper torso + upper legs, under arms/hands; bikini line clean
alpha attach all three girls.

## Build
Sprites: build_scene_v6.py sprites (156 + masks). Frames 192-647 rendered
v6; exterior 0-191/648-719 byte-identical v5 (unchanged setup/post).
Encode: ffmpeg frames + scene-upgraded-v2/audio.wav, libx264 crf17, AAC.
Run env: PYTHONPATH=$HOME/.cache/cape-pylibs (cairo/cv2).
