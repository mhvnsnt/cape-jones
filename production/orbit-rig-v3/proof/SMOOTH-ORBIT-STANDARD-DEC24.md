# Smooth Orbit Standard — Dec 24 (owner direction)

Owner verdict: serpentine `drone-orbit-360.mp4` too jumpy; smooth like the
first video, with the correct fixed 360 cells. Three versions delivered:
16 / 24 / 48 fps. — Muse Cape

## Why the first video was smooth (measured)
- `drone-orbit-354.mp4`: 16 fps, 272 frames, 17 s, continuous yaw,
  bilinear-blend in-betweens, 3.75°/frame, 60°/s.
- Serpentine 360: 360 frames/24 fps, **12 yaw direction reversals**,
  max single-frame jump **120° yaw / 15° pitch**, mean |Δyaw| 12.66°/frame.
  Row reversals + big jumps = jumpy. Diagnosis, not taste.

## This cut (in the render)
- One continuous spiral descent: top pole → all 11 pitch rows → bottom
  pole, yaw **monotonic increasing, zero reversals**, near-pole cells
  interleaved in yaw order, then swept spiral back up to front level
  (Mob swept-camera standard, MOB-PSYCHO-INSPIRATION-DEC24.md).
- **All 360 fixed cells shown exact as keyframes** (incl. redrawn
  y315/y67.5/y78.75 p+15, y0/y120/y240 p+82.5); every other frame is a
  labelled transition in the frame-order manifest, never counted as a cell.
- Constant angular velocity (gimbal): no smoothstep velocity pops;
  3.75°/frame at 16 fps, scaling to 2.5°/frame at 24, 1.25°/frame at 48,
  same path and duration (true ones at each rate).
- Registration-locked in-betweens: both keys warped to the interpolated
  alpha-bbox registration before blending, so silhouettes align
  mid-transition (motion read, reduced crossfade ghosting). Exact keys
  are never warped. Residual ghosting flag: blend is still a blend —
  see owed items.
- Comp polish: cells downscaled once from 800×1200 masters (one-resample law),
  grounding shadow tracking pitch, parallax dot-grid background,
  subtle vignette, palette lock untouched, crf19 encode
  (grain/supersample comp owed — CPU/file-size limits this cut).
- Old serpentine video kept, marked superseded in manifest + here.

## FPS floor proposal (owner: 48 is for the show, test later)
- **48 fps master timeline** for orbit/action work (on-ones, halved
  deg/frame vs 24); broadcast/streaming deliverable derived at
  23.976/24 from the master, never the other way.
- Gate floor proposal: orbit/action proofs declare fps, deg/frame max,
  yaw reversals (must be 0 for orbit), and honest drawn-cell vs
  transition-frame counts. This cut is the 48 fps test file.

## Owed / next level (not in this cut, not claimed)
- Finer **drawn** in-between keys (5.625° yaw steps) to replace blended
  transitions with real drawings — the true network-studio answer.
- Layered-piece interpolation (head/torso/cape/limbs move on their own
  arcs) instead of whole-image registration blend.
- In-engine spherical camera (Godot/Three) with sprite-swap thresholds
  + Foster's skew between cells; exposure-sheet timing chart per shot.
- Arc/spacing timing chart + ease-in/out at segment level (this cut:
  constant velocity throughout; segment eases owed).
- Rim-light pass in comp (shadow/parallax/vignette/grain are in; rim owed).

— Muse Cape (smooth video lane)
