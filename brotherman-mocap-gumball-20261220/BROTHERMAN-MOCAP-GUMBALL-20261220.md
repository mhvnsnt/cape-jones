# BROTHERMAN + Cape mocap dance, Gumball layered lot (Mars, 2026-12-20 16:22 CST)

Mars: mocap the source video dance/play so they are placed in an actual
space, not weird-placed; procedural background card is a regress — use the
approved parking-lot/house card and the Gumball layered-background method
from the repo (parallax layers, lighting, real room you can move around in)
on all backgrounds.

## What was used (no regress)
- Source: @jeddenboggle TikTok 7720750617639128359 (CapCut WWE template,
  11s), downloaded free way (tikwm), exact audio kept.
- Mocap: MediaPipe Pose, both dancers tracked separately
  (BROTHERMAN/Big Show side 330/330 frames, Cape/Khali side 329/330),
  joint angles + hip/ankle placement retargeted ON TOP of approved rigs.
  Placement in frame comes from mocap hip x and ankle y, not guessed.
- BROTHERMAN: full-GP **v16 approved highest** rig
  (`production/2d-parking-lot/brotherman-fla/full-gp-v16/`), placements/
  pegs untouched, knee-shin gap 0, shin counter-rotates, boot flat
  grounded, validate_pose gate every frame. v17 not approved, not used.
- Cape Jones: approved v7c/Motorcycle pieces/placement, clean mouth
  (inner art only, no outline/oval), exactly two eyes.
- Background: approved **purple-lot-layered-v2**
  (`production/2d-parking-lot/purple-lot-layered-v2/`) Gumball multiplane
  method — background-complete plate, car rows / blue car / car shadows /
  stop sign / street lamps as separate alpha layers, purple light / lamp
  glow / light pool / dusty air / vignette light layers. Slow camera drift,
  each layer parallaxes at its depth rate (plate 0.35, mid 0.65,
  characters 0.85, foreground lamp 1.15), contact shadows ground them.
  No procedural card, no burn-in labels, no window/square crop — clean
  alphas, full bodies in scene.
- Duplicate copy fade at the source duplicate beats (~5.2s, ~6.8s):
  BROTHERMAN ghost into BROTHERMAN, Cape ghost into Cape.

Clip: `cape-brotherman-mocap-gumball-lot-20261220.mp4`
Builder: `build_brotherman_mocap_gumball.py`
Approval: 0/1, Mars verdict owed.
