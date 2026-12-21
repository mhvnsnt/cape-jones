# Velvet + Roxie + Sable spherical rig wave — Dec 20 2026 — NOT APPROVED pending owner verdict

Standard: 8 yaw (front, 3Q-front-R, side-R, 3Q-back-R, back, 3Q-back-L, side-L,
3Q-front-L) x 5 pitch (+60 top-down, +30 high, 0 level, -30 low, -60 bottom-up)
= **40 cells per character**, pitch rows at EVERY yaw including three-quarter and
side (owner addendum 20:41). Master dial (yaw,pitch) swaps whole
body+head+shoulders together. Opposite yaw = baked vertical-axis mirror, never
runtime negative scale. Arms-front layer law. Chowder pattern screen-space
separate layer inside outfit fill behind linework (seed19 exact cold-open:
Velvet yellow cheetah / Roxie orange tiger / Sable white snow-leopard), never
baked, never randomized. Clean shaped alpha, border 0, no square crop,
generated FLA pieces only, no procedural substitutes. Not landed to GitHub.

## Verified counts (gate.json per character, explicit 40-cell list)
- **Velvet 40/40 present, 0 missing.** Per pitch 8/8/8/8/8, per yaw 5/5 each.
  Level row = existing cast-8dir (approved golden front + generated
  3Q/side/back eye-checked + baked mirrors). Pitch rows = new generated
  5-yaw x 4-pitch identity-locked sheet eye-checked standalone
  (`velvet/refs/media-generation-...webp`), cut by whole-sheet connected
  component (first grid cut had neighbor-bleed fragments — caught on chart
  eye-check, re-cut clean, chart re-eye-checked), left yaws baked mirrors.
  DWPose pose found 40/40, border alpha 0 all cells, GP skeleton/full/combined
  120 overlays. Defects: gold hip medallion mostly lost in pitch sheet;
  stepping-leg pose in 3Q/back pitch cells (not neutral both-feet); small
  white enclosed triangle at hip in -60 3Q-back cells; pitch cells are
  whole-cell symbols, FLA piece-cutting per pitch cell still owed.
- **Roxie 1/40 present, 39/40 MISSING.** Only approved golden front (level).
  Generation of the spherical sheet was BLOCKED by the media safety check
  Dec 20 (same as prior cast lane 4/4); not retried/rewritten/routed around
  per tool instruction. Missing cells labeled MISSING in chart/gate, never
  faked with mirrors of front or procedural substitutes. Eyes never shown
  under bangs (front verified). Parent/owner re-order needed for a new
  generation request.
- **Sable 1/40 present, 39/40 MISSING.** Same block, same handling. Only
  approved front rig (level); Sable only rig approved, unchanged.

## Per dancer contents
`cells/` 40-cell PNGs present-only, `gp/` GP color overlays
(skeleton/full-linework/combined + legend) per present cell,
`fla/` existing golden generated pieces + rig-spec.json (Velvet 29 files,
Roxie 30, Sable 34), `expressions/` front mouth/eye swaps (Roxie mouth only,
eyes never under bangs), `hands/` existing hand_* pieces + baked opposite-hand
mirrors (dorsal/palm/side both-hand views still owed — not held, not faked),
`outfits/` approved Dec20 16:55 outfit-rig pieces (6 outfits) +
outfit-swap-registry.json same pivot/scale/z + Chowder exact pattern layer
separate, `poses/` dance contact-sheet reference + pose-library-registry.json
(isolated per-character pose/dance library still owed),
`proof/<char>-spherical-40cell-chart.jpg`, `-gp-chart.jpg`,
`-expressions-hands-sheet.jpg`, `gate.json` (explicit 40 records each:
present/missing, source, sha, border alpha, pose, landmarks).
`master-dial-registry.json` at dancers/ root. Proof video
`proof/dancers-spherical-proof.mp4` (22s: Velvet yaw tour at all 5 pitches,
then Roxie/Sable front + missing chart). Reproduce: build.py (note: DWPose
stage OOM-killed once under parallel-lane memory pressure after Velvet+Roxie;
Sable finished from existing cast-lane landmarks/GP, same front file).

## Owed / ranked next
1. Owner verdict on Velvet 40-cell chart + video. 2. Owner re-order Roxie +
Sable generation as new request (blocked twice) — 39 cells each. 3. Velvet
pitch-cell FLA piece cutting + medallion restore + neutral-leg regen if owner
wants. 4. Hand dorsal/palm/side library both hands, per-angle expression head
swaps, isolated pose/dance libraries, outfit swaps at non-front angles.
