# Round 4 lane 1 — Pantera 2D composite re-render (Dec 18, 2026)

## Deliverable
- `pantera-swap-scene-round4.mp4` — 1280x720, 24fps, 240 frames, 10.0s, h264
  (sha256 3cef872ba07661e8b24c7e45a0c7ab543e99c4d22ffe4b47e035c9033bdd9228)
- `contact-sheet.png` — 8 picks, full frame + Pantera crop, labelled (sheet only)
- `build.py` — regenerates everything (`python3 build.py`, ~5 min on this VM)
- `work/checks.json`, `work/plate_purple.png` — measured checks + clean plate
No GitHub push (coordinator lands). No paid generation. Round 3 untouched.

## Scene (swap gag kept)
1. Classic `intro_b` animated flex, struts in beside 2D Jones (48f).
2. Classic `neutral`; Jones bubble "hey man, you look different", mouth moves,
   head tilts toward Pantera (24f).
3. Swap pops (white-purple flash + scale bounce), each attire in a DIFFERENT
   real animated clip from its show GLB, 24f each:
   Leo Man `t3_heavy` (kick) -> Leopard King `win_a` (arm-raise win) ->
   Snow Leopard `t3_block` (guard crouch) -> Crimson Rage `t3_medium`
   (horizontal kick) -> Bronze `intro_c` (stance flex).
   Jones recoils/blinks at every swap.
4. Classic returns in `win_b` point pose; bubble "shit, I changed clothes";
   Jones blink + mouth reaction + small head shake (48f).

## Method
- Pantera rendered FROM the fixed show GLBs (`laneA/out/glb/*.glb`), not lineup
  cutouts: laneA numpy skinning (`render.Model`) + smooth-normal matte lighting
  (purple ambient / cool key / magenta rim, zero specular) + a small C z-buffer
  rasterizer compiled by build.py. Blender Eevee/Workbench measured ~40 s/frame
  on this software-GL VM; this route is ~0.3 s/frame at 880x880, downscaled on
  paste. Root-locked per clip (smoothed bbox centre, clip ground plane, so
  kicks/jumps keep airborne height). Leopard King vertex-cluster decimated
  375,604 -> 73,212 tris for render only (GLB untouched).
- Toon/ink pass on Pantera only: highlight rolloff (kills shiny 3D), purple
  shadow tint, soft 8-band posterize (55% blend), Sobel internal ink edges,
  dilated near-black-purple ink contour, Classic magenta pants -> deep purple.
- Clean plate: temporal median of 48 frames of the existing test-shot video +
  per-pixel temporal-mode clean of the ghost core (99,474 px recovered as real
  lot texture) + push-pull inpaint of only the never-revealed remainder
  (1,326 px) and dark-speckle remnants (3,364 px), ink texture restored from
  mirrored lot. The round-3 soft inpaint shadow patch is gone; parking lines
  and puddles run through where Pantera stands.
- Purple grade (user: orange lot is wrong, lot is purple): shadows/mids pushed
  purple, orange lamp pools desaturated toward mauve, Jones white suit and
  Jones bbox protected. Measured: lot mean RGB 43.7/45.4/56.6 -> 41.0/43.7/71.0;
  lamp-pool mean 150.4/89.0/58.6 -> 129.4/89.0/87.9.
- Jones stays flat 2D from the existing plate art — no 3D Jones. Reaction is
  his own art: head patch (mask+face) tilted/translated toward Pantera, recoil
  per swap, blink eyelids in mask purple over the eye slits (located by pixel
  scan: x450-460 / x464-473, y240-245), mouth opens while delivering his line
  and at the punchline.

## Measured checks
- ffprobe: h264 1280x720, 24/1 fps, 240 frames, 10.000s.
- Motion every segment: mean abs frame diff 1.732 overall, weakest segment
  1.045 (no held/static segment; round 3 swaps shared one pose).
- Eye-checked contact sheet + Jones face crops + plate; fixed in-round:
  plate dark speckle ghost, Jones blink/mouth coordinates (first pass merged
  eye detection with the white suit), head-patch halo, Classic intro clip
  (intro_a turns his back; switched to intro_b/win_b front poses), figure
  scale up to match Jones.

## Honest defects / remaining gaps
1. Jones reaction is head/blink/mouth only — body/cape stay in the plate pose;
   blink reads as a dark purple band at crop zoom. True body reaction needs
   Jones 2D rig frames, which do not exist in the assets.
2. Faint plate smudge remains at Pantera's feet where the source figure never
   revealed the lot (mostly under the contact shadow).
3. Classic `intro_b` mid-segment turns three-quarter back during the flex;
   it is the real clip, kept.
4. Dark attires (Bronze/Crimson pants) go near-black in shadow; rim light and
   ink contour keep them readable, but they are the darkest read in the scene.
5. Vertex-colour texture sampling (no per-pixel UV) softens fine texture
   detail (Leo mane, Leopard spots) at crop zoom vs a GPU render.
6. No audio; dialogue is bubbles only, as round 3.
