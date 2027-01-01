# Cape Ep1 V33 - transition fix + real 3D temple arena - Muse Fringe

Jan 1, 2027. Owner verdicts: V32 models broken/T-posing/crushed/floating
between animations; flat temple card does not look good with moving
fight/changing camera, build high-quality 3D replica, flat card saved
reference only (temple-plate-v24-REFERENCE-ONLY.jpg, not deleted).

## Root causes found (frame audit + clip measurement)
1. Pantera `Walk` clip is a T-pose: arm verticality 0.00, height identical
   to `TPose`. Real stepping clip is lowercase `walk` (0.33s, hips travel
   0.55m per loop = teleport on loop). Fix: `walk` in-place, hips locked
   to anchor, anchor moves smoothly, Idle upper-body overlay so no
   guard/fight arms in the cutscene.
2. Pantera `Idle` hips wander: feet minY -0.22..+0.34m = sinking/floating.
   Fix: hips XZ locked to anchor + ground clamp every frame.
3. Cape `talk_gesture` scale channels 0.82-1.18 squash/stretch, written
   into rig.rest_s and never reset = crushed after the talk shot.
   Fix: scale channels ignored in glb_anim.py, rest scale restored per pose.
4. V32 crossfade blended from the previous frame (recursive lag) and
   blended root translation = slide/float between shots. Fix: snapshot
   once at shot start, bone rotations only, root excluded, 8-frame ease,
   re-ground after blend.

## Gate (gate-v33.json, 764 frames, 1528 records)
- Ground minY 0.00 every frame. Height 1.65-1.89m (no crush). Max hips
  jump 0.058m/frame within shots (no teleport/float).
- 32 frames flagged both-arms-horizontal: all inside intro/talk gestures
  (arms spread/pointing, eye-checked proof-transitions-v33.jpg), zero
  rest T-pose frames, zero T-pose walking.
- Dark Awakens cutscene kept: no fight anims in cutscene, verbatim lines
  only, no combo counter, HUD pops at fight marks. Fight segment exact
  V31 (Lars Cape left, King Pantera right, cape cloth, King chain,
  Pantera wins). Single cut 51.8s.

## Real 3D temple arena
temple-arena-3d.glb (56,732 verts, 103,976 tris, plate texture embedded):
floor, 14-step narrowing staircase, cheek walls/platforms, 10 fluted
columns with plinths/capitals/tree canopy, glowing pink braziers, back
pillars, sky backdrop. Textured from exact approved plate crops, same
look/layout. Orbit proof temple-arena-3d-orbit-proof.mp4 (3s, fighters
at marks): parallax correct all angles, columns/stairs/braziers move
against each other and the fighters, no flat card.

Honest defects: painter vertex-color texture is smeary vs the plate
(GLB carries the real texture for engine use); V33 episode cut still
composites the flat plate in cutscene/fight, arena integration into the
full episode render is next; throat-slice/thumbs-down clip still not
held; no voice/announcer audio; painter not in-engine.

- Muse Fringe
