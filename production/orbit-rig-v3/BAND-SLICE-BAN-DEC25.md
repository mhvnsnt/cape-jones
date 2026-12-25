# Band-Slice Ban + Deletion (owner, 2026-12-25)

Owner: band-sliced square-cropped pieces banned forever unless he explicitly
says slice that way (he never does); delete every band-sliced square-cropped
thing out of the repo, never make any again. He never approved square-cropped
FLA pieces.

## Deleted (repo + local mirror, 232 files)
- assets/pieces-front/ (12 band-slice pieces + pivots; README: "Pieces are
  overlapping band slices")
- assets/pieces-front-masked/ (11 socket-masked copies)
- assets/pieces-limb-isolated/ (13, derived from masked band pieces)
- assets/pieces-back/, pieces-side-left/right/, pieces-3q-front-left/right/,
  pieces-3q-back-left/right/ (76 direction band pieces, pupils baked in 3Q/side)
- assets/pieces-head-360/ + assets/head360/ (9+9 duplicate head extracts)
- assets/expressions/nopupils/pieces-nopupils/ (88 copies of band pieces)
- master/fla/cape-jones-master.fla + 12 LIBRARY/media band pieces embedded
  (FLA rebuild owed from drawn/bank pieces only; banks in XFL kept)

## Blocklist
230 new hashes added UNUSED; total 5,705 unique hashes. One exempt hash:
frozen master / bank base-head (approved master bytes, kept in
assets/master/ + assets/banks/ — the piece-dir copies are deleted).

## Kept
Approved drawn pieces (drawn-pieces-front verdict-kept, drawn-pieces-8dir),
banks eyes37/mouths144/brows16, fla-pieces source, dance/episode rig work
elsewhere in repo, 360+359 approved angle set, direction SHEETS labelled
sheets not pieces (assets/directions/README.md).

## Gate
gate.py `band-slice-ban`: banned piece paths FAIL; declared sources
referencing banned dirs FAIL proofs-never-inputs; blocklisted hashes FAIL
unused-blocklist. Verified: banned path FAIL, drawn piece path not banned.

— Muse Cape (band-slice ban lane)
