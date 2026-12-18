# Purple Lot, 3D (round 1, Dec 18)

The 3D version of the approved 2D Purple Lot cut: same seven boards
(production/2d-parking-lot/boards/BOARD-LIST.md), same timing, same click at
f196 and lamp stutter at f206, same line ("oh yeah that's better", Marq's own
recording) at 15.8 s, and the same purple floor the 2D v4 cut set.

## What it is made from

- **Character:** Marq's Tripo Cape Jones, rigged on the full 140-bone skeleton
  (3d-assets/cape-jones-tripo/blend/cape-jones-tripo-rigged.blend): 52 body
  bones in the Mixamo/Unreal-style hierarchy, helper bones, jaw, blink shape
  keys and 88 cape cloth bones.
- **World:** the M Spawn world's lot (mspawn-world/objects/*.yaml): ground,
  stripes, curb, stoop, fence, dumpster, the two cars, the streetlight and the
  far buildings, at the same positions and colours as the Spawn game. The
  yaml is Y-up; Blender is Z-up, so (x, y, z) becomes (x, z, y).
- **Sound:** the v5 track (production/2d-parking-lot/clean-rig-cut/deliverables/
  purple-lot-track.wav): the approved v4 bed with his line mixed and mastered
  at -14 LUFS.

## How it is made (the process)

1. `build_purple_lot_3d.py <out.blend>` (Blender 5.x Python) builds the whole
   shot from the rigged file:
   - **Base motion:** the rig's own idle motion capture, resampled from 30 to
     24 fps, so he breathes and shifts all the way through.
   - **Acting on top, per frame, in world space:** right hand reaches to the
     remote at his belt (two-bone IK, f73-100), the arm rises with the remote
     (f121-150) while the collarbone takes 35% of the lift (shoulder rhythm),
     the chest twists toward the arm, the spine leans away and the hips
     counter-turn, so shoulders, spine and hips all move, never elbow-only.
     The fist closes on the remote (each finger joint curls on the axis that
     actually closes it, found from the rest pose), and the thumb is aimed
     onto the button and presses it at f192-200. He looks up at the lamp when
     it comes on, looks around at the fixed light, nods during his line.
   - **Jaw:** driven by the loudness of his own recording, placed so the first
     syllable lands at 15.8 s with a one-frame lead, max 15 degrees.
   - **Blinks** on the blink_L/blink_R shape keys.
   - **Cloth cape:** the rig's Verlet cloth (11 x 9 grid, body capsules and
     4,000 samples of his posed back and legs) run once over all 480 frames,
     with a 2 s settle, a breeze, the cape-first gust before the arm rises
     (f112-150) and a puff when the lamp kicks on (f206), baked into the 88
     cape bones.
   - **Remote:** a small black remote with a purple LED, bone-parented to the
     right hand from f104 (and to the hips at his belt before that). The LED
     flashes on the press.
   - **Light:** the streetlight is a spot under the lamp head. Before the
     click it is the sputtering sodium lamp; from f206 it stutters on purple
     on the 2D cut's exact timing (color_key.lamp_level), and a ground bounce,
     the moon fill, the sky and the lamp lens all go purple with it. The
     close-up (f169-205) adds a small sodium kicker so the hand and the remote
     read, as in any insert shot.
   - **Cameras:** one per board, matching the 2D cut: wide, medium, medium,
     close on the hand (face at frame edge, f/2 depth of field), wide hero,
     medium, medium close.
   - Writes build_report.json (jaw frames, cape hem range).
2. `render_purple_lot_3d.py <blend> <dir> 1 480 20` renders Cycles frames
   (CPU, 20 samples, denoised, AgX). It skips frames already on disk, so a
   stopped render picks up where it left off. f469-480 are written black.
3. `grade_purple_lot_3d.py <render_dir> <graded_dir>` applies the repo's own
   colour key (production/2d-parking-lot/clean-rig-cut/color_key.py): the
   warm-lamp LUT before the click, then the measured purple key ramp, the
   purple LUT and the Level 5 bloom after it.
4. ffmpeg muxes the graded frames with the v5 track:
   `ffmpeg -framerate 24 -i graded/f%04d.png -i purple-lot-track.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest purple-lot-3d-r1.mp4`
5. `gate_purple_lot_3d.py <blend> <mp4>` is the floor (APPROVED-FLOOR-3D-r1.json).

## The floor (never regress past it)

`gate_purple_lot_3d.py` fails the cut if any of these drop:

- collarbone, upper arm, chest, hips and neck each turn past a minimum while
  the remote is up (not elbow-only)
- the cape hem swings through at least 25 degrees
- the jaw opens only inside his line, on at least 20 frames
- purple share after the click and sodium share before it, 1280x720, 24 fps,
  480 frames, loudness -15.5 to -13.5 LUFS, true peak at or under -1.0 dBTP

## Known gaps (round 1)

- The model is gloved, so the 2D cut's bare-hand glove gag in the close-up is
  not in 3D yet (it needs a bare-hand mesh swap on the wrist).
- The model's eyes are white with no pupils, so the fourth-wall pupils at the
  end are not in 3D yet.
- The repo has no car models, so the cars are the M Spawn world's box cars
  with bevels and light trims.
