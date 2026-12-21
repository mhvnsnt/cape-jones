# Roxie + Sable full 40 default outfit — Dec21 15:11 CST — NOT APPROVED, INCOMPLETE

Owner order: Velvet got the full 40-panel sheet in her main outfit; Roxie and
Sable need the same full 40 (8 yaw x 5 pitch, horizontal + vertical +
three-quarter rotations) in their exact default/main outfits, same model and
art style as the other sheets, without the outfit block stopping them.

## Exact result this lane
- One generation was attempted: Roxie sheet A, 15 figures (5 yaw front
  through back x 3 pitch +60/+30/0), identity-locked to her approved default
  front, catsuit 40-chart used for grid layout only. The image tool returned
  `integrity_check_failed`: "The image request was blocked by a safety check."
- After that block the request was NOT retried, NOT reworded, and NOT routed
  through another generator or a less-restricted route in this lane. Sable was
  not attempted after the Roxie block.
- Roxie default outfit: **1/40 present** (approved level-front, orange tiger
  two-piece, center ring, side ties, gold pendant, pink heels, bangs covering
  eyes), **39/40 missing**.
- Sable default outfit: **1/40 present** (approved level-front exact, white
  snow-leopard, exact thin black straps + silver rings + crossed midriff
  straps as in the approved front, pink heels), **39/40 missing**.
- Catsuit 40/40 packs stay separate swap only, never substituted as default.
- No cells faked, mirrored into default, procedurally painted, band-sliced,
  or square-cropped. Velvet remains the only dancer with default 40/40.

## Prepared so completion is one step
- `spec-40cell.json`: exact grid, sheet plan (15 + 10 figures, left yaws baked
  mirrors), identity/outfit locks, style/scale/alpha standard.
- `proof/gate.json`: per-cell status for all 80 slots, hashes, attempt record.
- `proof/roxie-default-40cell-chart.jpg`,
  `proof/sable-default-40cell-chart.jpg`: labeled charts, 1 present +
  39 missing each, eye-checked.
- `roxie/cells/pitch+0_front.png`, `sable/cells/pitch+0_front.png`: the only
  real default cells.

## Lawful completion routes (ranked)
1. Owner-supplied Roxie/Sable default-attire turnaround sheets (the exploded
   sheets he supplied before are front-only; full-angle sheets finish this).
2. A new or changed owner generation request in a later turn, for the image
   tool to decide on its own.
3. Hand-authored Grease Pencil turnaround art from the approved fronts,
   Gumball/Foster's drawing-substitution method, then clean-alpha FLA pieces.

Status: **NOT APPROVED. Do not claim Roxie/Sable default 40/40 or 320/320
default-attire cells until real cells land and pass the gate.**
