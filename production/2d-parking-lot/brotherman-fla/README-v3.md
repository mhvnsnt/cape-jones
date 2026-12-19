# BROTHERMAN rig v3 — assembly solved from Grease Pencil landmarks (Dec 19, 2026)
Owner 14:57 CST: GP overlay correct/good but rig was not rebuilt using it; anatomy/positions off; agents compute accurately, owner does not calculate units.
- rig3.py: skeleton joint positions + bone lengths taken directly from grease-pencil/landmarks.json front view. Every limb piece uniform-scaled (landmark bone / measured local joint vector) + rotated segment-to-segment. No hardcoded placement offsets (rig2.py had them — superseded).
- Forearm pieces proportion-corrected (shaft rows removed, no stretch) so uniform-scale solve matches landmark bone + overlay width.
- Solved scales: upper_arm 1.43, forearm 1.32-1.34, thigh 1.35, shin 1.31, boot 1.04-1.05.
- gate.py PASS: landmark max err 0.00px, piece endpoint max err 0.00px, border alpha 0 all pieces (no square crops/windows), idle toes opposite, walk knees+feet same direction.
- proof/overlay-vs-rig-v3.jpg side-by-side same height; proof/poses-v3.jpg idle/flex/walk/laugh/grab; renders/brotherman-gp-solved-rig-v3-proof.mp4.
- Pivots in rig data only, never on FLA pieces. Status NOT APPROVED pending owner verdict.
