# Round 6 lane C — Pantera swap composite: Jones arm/leg reaction + clean plate (Dec 18, 2026)

## Deliverable
- `pantera-swap-scene-round6.mp4` — 1280x720, 24fps, 240 frames, 10.0s, h264 + AAC
  (sha256 f20ac7335cb195cb96d9ca22b8e3d87172009d91d586fba24ca83ccb878be75f)
- `contact-sheet.png`, `jones-strip.png` (f64/71/74/80/88/191/196/205),
  `plate-before-after.png` — all eye-checked
- `build.py` — regenerates everything (`python3 build.py`; `RESUME=1` reuses
  rendered frames in work/frames; plate temporal-mode result cached to
  work/plate_raw_cache.npy when present, delete to rebuild)
- `work/checks.json`, `work/plate_purple.png` (clean), `work/plate_before_clean.png`,
  `work/plate_nojones.png`
No GitHub push (coordinator lands). No paid generation. Round 5 untouched.
Timeline/Pantera render/audio/bubbles unchanged from round 5 (composite 93);
this lane only adds the two round-5 defects below. Owner's recorded voice
still placeholder: dialogue stays bubbles, existing SFX only, no generated voice.

## 1. Jones 2D arm/leg reaction — route labelled exactly
Search first: existing Jones rig-pose material DOES exist locally —
`purple-lot-clean-rig_2026-12-14.mp4` (arm-raise with remote, wide + medium),
boards `cj-pl-02/03`, inbetweens `ib-03a/03b` (raise), `cj-pl-05` (wide raise).
None match the plate Jones: different scale/framing/grade, cape collar much
larger, remote in the raised fist, arm proportions longer than the plate arm.
Transplanting those limbs would mismatch/regress, so the route used is
segmentation of the existing plate Jones art itself (2D stays 2D, no 3D
Jones, no redrawn substitute):
- Layers from the plate art: torso 10,606 px, cape 6,730 px, arms
  (upper 1,434/1,212 px, forearm+fist 2,176/2,536 px), legs
  (thigh 3,047/2,970 px, shin+foot 3,806/3,501 px). Ink outline rides in
  each layer; shoulder discs stay with the torso.
- Articulation: existing art rotated about shoulder/elbow/hip/knee pivots.
  Behind moved limbs, a cape backing panel (existing cape colour) + flat
  thigh fill fade in by displacement, so neutral frames are unchanged.
- Acting per swap: recoil fling (both arms out, brace step) at the swap
  instant -> point at Pantera + brace hold with pointing jab -> settle.
  Line delivery gets a gesturing arm. Punchline: both arms up
  (f196 rising, f205 full), then point, then settle. Round-5 lean/recoil,
  cape sway, head tilt, blink and mouth all retained on top.
- Measured ranges: armL shoulder +1..+132 deg, armR shoulder -132..-1 deg,
  elbows -36..-4 / +4..+36 deg, legL hip +2..+15 deg, legR hip -13..-2 deg,
  knees -9..-1 / +1..+4 deg. Screen-right foot brace step 42.0 px
  (dx +40.8, dy -10.1 at max). Pointing fist displacement 107.9 px from rest.

## 2. Clean lot plate (streak behind Pantera removed)
- Other lot shots checked as transplant sources (clean-rig video, boards
  cj-pl-01, Ep1 cut): all are generated variants with different geometry —
  overlay showed doubled buildings/lines/cars, so no transplant.
- Route: mirrored existing lot texture (left of the streak, flipped),
  colour-matched per row to clean edge profiles either side of the streak
  (preserves horizontal parking lines and the light-pool gradient), blended
  by a streak-residual alpha (darker + browner than fill) with a tapered
  core band; strong ink/puddle lines partly preserved. Zone x770-1020,
  y238-605. Plate before clean is pixel-identical to the round-5 plate
  (verified, mean diff 0.0), so nothing else in the plate changed.
- Measured streak residual (core box x855-965, y280-560; score = darkness +
  0.7*brownness vs clean fill): round-5-style 6.06 -> round 6 -0.07.
  Core alpha mean 0.712. Eye-checked before/after crop: ghost legs/shadow
  blob gone, parking lines continuous.

## Measured checks
- ffprobe: h264 1280x720 24fps 240 frames + AAC, 10.000s.
- Motion: mean abs frame diff 2.859 (round 5: 2.409; Jones limbs now move);
  weakest segment 1.229. No static segment.
- Frame diff vs round 5 (mp4 vs mp4, same timeline): mean 3.438,
  Jones crop 14.102, streak zone 6.145; sky corner 0.02 (no global change).
- Audio unchanged: peak -1.72 dB, RMS -30.94 dB, pops at 3/4/5/6/7/8s.
- Eye-checked contact sheet + Jones strip + plate before/after.

## Suggested composite: 95 (round 5: 93)
Both named round-5 defects are addressed on proof (arms/legs react at every
swap; streak residual 6.06 -> -0.07). Not higher: articulation is rigid
segment rotation of one plate pose, not true rig drawings.

## Honest defects / remaining gaps
1. Jones limbs are rigid rotated segments of the plate pose: fist stays a
   fist (gesture/point reads by arm direction, no finger point), forearm
   guard shows a flat flap edge at full point, elbow/knee joints are
   cartoon pivots. At large displacement the cape backing panel edges are
   straighter than the drawn cape and the thigh fill is flat.
2. Clean plate: faint vertical band edges remain at the blend boundary,
   the y~405 puddle is partly erased where the streak crossed it, and a
   soft dark smudge from the mirrored texture sits lower-right of the zone
   (mostly under Pantera + contact shadow in the video).
3. Small dark background remnants still ride the Jones cutout edges
   (round-5 carryover, dark-on-dark).
4. Audio ambience quiet (-31 dB RMS), pops are repurposed Ep1 clicks,
   no voice by design (owner voice placeholder).
5. Round-4/5 Pantera defects carry over (intro_b three-quarter turn, dark
   attires near-black in shadow, vertex-colour texture softness).
