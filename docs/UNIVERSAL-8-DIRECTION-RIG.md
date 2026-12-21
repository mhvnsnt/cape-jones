# Universal 8-Direction Rig System — Cape Jones cast

Status: NOT APPROVED pending owner verdict (system + Cape Jones pack).
Already-approved source rigs keep their approval; nothing here supersedes them.
Owner order Dec 20 2026 19:25 CST (verbatim in AGENT_COMMS entry this date):
BROTHERMAN side v8 approved perfect; same rig facing other direction
(mirror across vertical axis), back rig, approved front, both sides,
3/4 front/back both directions = 8 directions on ONE universal rig like
Gumball/Foster's, for BROTHERMAN, Cape Jones and all other characters,
industry mapping/targeting, automatic computing, Grease Pencil,
accurate first time, push approved.

## Directions (one rig, 8 slots)
front, 3q-front-right, side-right, 3q-back-right, back, 3q-back-left,
side-left, 3q-front-left. Suffix = direction the character faces/turns
toward on screen. Turntable order is that list, clockwise from front.

## Mirror rule (permanent)
- Opposite direction = BAKE mirrored pieces across the vertical axis into
  new piece files. NEVER runtime negative scale (breaks hand anatomy,
  text/emblems, layer order, GP strokes).
- Near/far swap on mirror: near arm/leg becomes far and vice versa;
  layer order re-authored, arms-front law still applies (arms in front of
  torso/cape unless an authored reason puts them behind).
- Hand anatomy re-eye-checked after every mirror: thumb side, palm vs
  back of hand, fist knuckle order. A mirrored palm-side hand shown as
  back-of-hand (or vice versa) is a FAIL, regenerate/replace that hand
  piece, do not ship.
- Asymmetric costume details (emblem, chain, hair part, straps) are
  re-placed on the correct body side after mirroring, not left mirrored.

## Pieces
- Generated FLA pieces only for missing directions, generated from the
  APPROVED front reference of that character. No procedural pill shapes,
  no redrawn lower-quality substitutes, existing approved material first.
- Clean alpha, border alpha = 0 on every piece/assembly, no square crop,
  no invisible window/clip rect. Padding follows the figure bbox.
- Measured landmark similarity-fit: every direction normalized to the
  approved front figure height, feet baseline and body centre anchored;
  landmarks (head/neck/shoulders/elbows/wrists/hips/knees/ankles) stored
  per direction in the registry/gate JSON; automatic mapping/targeting
  reads landmarks, never guessed fractions per scene.
- Grease Pencil dual overlays per direction: skeleton-only, full-linework
  -only, and combined, as separate files (grease-pencil/ in each pack).

## Gate per direction (all must pass before "done")
1. Border alpha max = 0. 2. Both feet correct/visible where anatomy
shows them, toes pointing the facing direction. 3. Hands anatomically
correct (thumb/palm/back). 4. Arms-front layer law. 5. Costume exact
(colours sampled vs approved front; drift flagged, not hidden).
6. Height/baseline match front within 1px after normalization.
7. Eye-check every direction at contact-sheet size before landing.
Failures are named in the registry `defects` list; a direction with a
named defect is a filled slot for proof, NOT an approved direction.

## Cape Jones pack (this landing)
production/universal-rig-8dir/cape-jones/
- front: approved 2D rig assembly (duet sliced pieces, cj_sit_rig lineage)
- side-right / 3q-front-left / back / 3q-back-right: generated FLA sheets
  from approved front reference, magenta-key clean alpha, measured
  normalization to front height 1057px.
- side-left / 3q-front-right / 3q-back-left: baked mirrors.
- proof contact sheet + turntable video + gate-8dir.json + GP overlays.
Known defects (honest): 3q-back sheets returned near-straight back with
cape tucked behind body (angle ~15deg not 45deg, cape not over back) —
regenerate; generated cowl is near-black vs approved purple (77,34,93) —
colour drift; back sheet belt plate drawn on cape was cleaned to cape
black (29,232px measured fill, seam kept), fists on back read grey.
Front/side/3q-front eye-check PASS (feet, fists, cape, arms-front).

## Cast direction status (registry JSON is canonical)
See docs/universal-8dir-registry.json. Summary Dec 20 2026:
- BROTHERMAN: front v16 APPROVED, side v8 APPROVED PERFECT (owner
  Dec20 19:25); remaining directions in parent lane, not this pack.
- Cape Jones: 8 slots filled this pack, NOT APPROVED, defects above.
- Velvet / Roxie / Sable: golden FRONT rigs APPROVED PERFECT only;
  side/3q/back MISSING (7 directions each to generate from golden front).
- AfroBeatz v7: APPROVED front only; 7 directions missing.
- Jerome v3: front only, rig NOT APPROVED pending verdict; 7 missing,
  generate only after front verdict so we do not multiply an unapproved base.
