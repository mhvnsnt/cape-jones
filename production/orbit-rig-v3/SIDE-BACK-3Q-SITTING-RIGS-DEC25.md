# Side / Back / 3Q / Sitting Rigs — Dec 25

## Plain finding
No approved/baked side, back, 3Q, or sitting rig exists like the baked
front (Motorcycle dance, main ff80a94). Searched dance/episode rigs,
drawn 8dir pieces, inventory/existing-rigs docs:
- Direction sheets/pieces: pack NOT APPROVED pending verdict; band-sliced
  direction pieces deleted/banned Dec 25 (c552c4d).
- Drawn 8dir pieces (131 gate PASS): drawn separate, verdict owed,
  likeness below references (IoU sideR .695, back .805, 3qR .638).
- Sitting scene/rig: no reference found in repo docs/manifests.

## Built (candidate, verdict owed — NOT approved)
Baked placements/pivots/layering/hashes/mirror rule from drawn pieces:
`master/baked-rig-directions/baked-rig-directions.json` +
`bake_directions.py`. Mirror rule cx'=1-cx, pivot x'=800-x, rotation
sign flips, exact symmetric placement: mirror diff 0.0 all three.
Gate 40/40 (piece hashes not blocklisted, mirror diff).
- side (sideR, 12 pieces): proof/baked-rig-directions/side-rig-*
- back (12 pieces): back-rig-*
- 3Q (3qR, 13 pieces): 3q-rig-*
- sitting: pose candidate from 3Q (legs -72deg at baked hips, dy+210);
  whole-leg pieces cannot bend at knee, so seated bend is NOT proven.
Movement proofs: 72f/24fps each (48 movement + 24 mirror), arm/hand/
head/leg rotation on baked pivots, exact frames, no crossfade.

## Honest defects (owner eye will catch these)
- Side: double eye (eye in head_cowl + eyes_default swap), torso piece
  is fist/cape sliver so chest reads as arms, cape thin sliver.
- 3Q: face/eyes misplaced low, cape oversized/short, duplicate small
  boots piece at feet, leg tops square-ish.
- Back: cleanest of three; arms thin vs reference, boots merged look.
- Sitting: legs straight-forward, no knee bend/chair contact proven.
Fix path: redraw flawed pieces drawn-separate (golden law), owner
verdict per sheet, then bake approved pieces in like front.
Gate PASS != owner approval.
— Muse Cape (side back rig lane)
