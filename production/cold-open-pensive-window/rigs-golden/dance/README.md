# All-three dance proof (2026-12-19)

Velvet + Roxie + Sable, assembled characters only, purple club post grade,
24fps on twos (72 unique poses, 6s, 1920x1080).

- `dance.py` — shared choreography: Velvet golden keyframes, phase-offset
  and mirrored per dancer, wrist/ankle targets scaled by each rig's limb
  lengths. Planted heels via ankle aim, hands via pole-IK wrist targets.
  Roxie centre/front (necklace pendulum with lag, bangs bounce, eye line
  never uncovered), Velvet left, Sable right mirrored (blinks, side-eye,
  final wink, straps peg follows torso/pelvis with no shear).
  Unmoving Plaid spots are screen-space on the final canvas, masked to
  each outfit only. Velvet rig reused from `../velvet/` (landed c4072011).
- `all-three-dance.mp4` — the proof video.
- `dance-contact-sheet.png` — every 6th pose.
- Per-dancer rigs/gates: `../roxie/`, `../sable/`, `../velvet/`.
