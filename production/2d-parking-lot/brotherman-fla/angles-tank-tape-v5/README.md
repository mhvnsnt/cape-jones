# BROTHERMAN side rig v5 TANK + TAPE (owner Dec 20 2026 18:27 CST)

NOT APPROVED pending owner verdict. Approved v16 front rig unchanged/default.
Angles-measured-v4 side rig superseded: tank top covered shoulder too much
(generated torso piece was a full teal chest shell, no strap/armhole), wrist
tape was a broken white/black shard at the wrist, head piece strap removal
left a square patch at the neck. Owner: he wears a TANK TOP, white wrist
tape is supposed to be there, work from concept art, no creative extras.

## Fix, concept-exact dress
- Fresh generated exploded FLA sheet from turnaround concept (sheets/):
  side torso with narrow tank strap over trapezius, deep armhole, bare
  deltoid/shoulder skin inside armhole, front chest + back panel, skin
  side-torso inside armhole; upper arm bare; forearm ending in wide clean
  WHITE wrist tape band; fist. No procedural/painted pieces.
- Torso piece cut along sensed strap contour (first teal per column), head
  piece from same sheet, bottom shaped along strap contour, no square patch,
  no duplicated strap. Head/torso same scale 0.844 so strap aligns.
- Similarity-fit sensed landmarks to measured skeleton (v4 method kept):
  elbow flexion NEGATIVE forward gated -145..+10, wrist pivot at tape
  centre, hand under tape flush, head pivot neck base seated.
- Dual Grease Pencil overlays, zoom joint sheet rest/flex/punch/arm_up/
  ear_cup shoulder/elbow/wrist/neck.

## Gate
proof/gate-side-v5.json PASS: border alpha 0 all 7 poses, junction disc
coverage >=0.985, parent/child overlap gated, joint limits asserted.
Zoom eye-check: strap over trap with deltoid skin bare inside armhole,
white tape band full width flush forearm-to-fist in flex/punch, neck
seated no square patch.

Proof: renders/brotherman-side-v5-tank-tape-proof.mp4,
proof/side-v5-poses.jpg, proof/zoom-joints-v5.jpg,
grease-pencil/side-v5-overlays.jpg. Builder build_v5.py, pieces pieces/side/.
