# BROTHERMAN angle + fighting FLA pack

Owner Dec 20 2026 14:48 CST: side, three-quarter, back and fighting angles,
fighting FLA pieces from all angles shaped/fitted/scaled to standard with the
overlay standard, 2D rig doing 3D animations (Endorphin, WWE 2K26) at
top-level industry standard, Hulk Hogan whole moveset on BROTHERMAN in 2D,
Pantera uses King's Tekken moves.

## What is here
- `pieces/{front,threequarter,side,back}/` clean-alpha FLA pieces (head,
  torso, pelvis, upper arm, forearm, hand, thigh, shin, boot; near/far on
  side), canonical height 1200px every angle, padded border alpha 0,
  tapered underlap hidden under overlap, pivots in `pieces/meta.json` only
  (never drawn on rig pieces). Approved v16 remains the front default;
  front pieces here are turnaround reference.
- `grease-pencil/` dual overlays per angle: skeleton, full linework, and
  combined, separate files (GUIDE only).
- `build_angles.py` FK renderer (single-axis camera-plane, child pieces
  inherit parent rotation, no crop window, no negative scale) + 12 fighting
  poses + proof video builder.
- `proof/` angles rest sheet, fighting poses sheet, per-angle FLA pieces
  sheets, contact sheet, `gate-angles.json`.
- `renders/brotherman-angles-hogan-moves-vs-pantera-king-proof.mp4`
  BROTHERMAN 2D angle rigs (Hulk Up, finger point, ear cup, punches,
  clothesline, Big Boot, back flex, body slam lift, Atomic Leg Drop) vs
  Pantera 3D held Tekken King-bank clips.
- `moveset-registry.json` Hogan full moveset + Pantera King moveset with
  honest per-move source status.

## Honest source status
No held Hulk Hogan WWE 2K26 paired clip was in this lane and none is claimed
as pulled. Hogan moves in the proof are authored FK on the 2D angle rigs by
named moveset. Owed source-exact step: paired attacker+receiver clips from
the Bannon/M-Endorphin bank and exact King Tekken bank clips via the lawful
mod-community decoded route, joint angles retargeted to these angle rigs,
facing/contact mapped from files, physics variance on top, gate before
showing. Broken exporters/extractors/importers banned; industry-standard
top-level only. Recorded in repo AGENTS.md/AGENT_COMMS so owner never
repeats it.

Status: NOT APPROVED pending owner verdict. Approved rigs unchanged
(BROTHERMAN v16 front, AfroBeatz v7, dancers golden, intro v5).
