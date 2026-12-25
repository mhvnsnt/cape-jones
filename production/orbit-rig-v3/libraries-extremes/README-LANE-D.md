# Lane D — libraries / cast prep (reuse-first inventory)

Golden law automatic: approved base only, pieces drawn separate complete
shapes, clean raw alpha untouched, **no square crop/window, no crossfade**,
UNUSED hash-blocklist enforced, gate before proof, owner verdict before lock.
Owner correction applied: **inventory existing vs missing exact, reuse first,
build only genuinely missing, no duplicates.**

## Existing (reused, NOT rebuilt)
| Library | Existing exact | Source |
|---|---|---|
| Trick/extreme pieces | 76 = 4 generated-drawn keys (fist/foot/wide-lens/smear-multiples front) + 72 transform-derived | `assets/tricks/` |
| Hands | 28 = 12 FLA + 16 generated gestures | `assets/fla-pieces/hands/`, `assets/puppet-v8/hands-cape/` |
| Cape | 12-frame cycle + shoulder/clasp/hem parts (26 bank entries) | `assets/libraries/cape-cycle/`, bank.json |
| Expressions | 12 generated + eyes 37 / mouths 144 / brows 16 banks | `assets/libraries/`, `assets/banks/` |
| Body cycles | idle/walk/fight 8f each | `assets/libraries/body-cycles/` |
| Pivots | Cape measured 8 dirs × 16 joints; cast front-only template-derived 14 joints | `assets/pivots/` |
| Front pieces | 12 drawn pieces (cape/arms/hands/legs/boots/torso/face/eyes/mouth) | `assets/drawn-pieces-front/` |
| Sable/Roxie golden parts | sable 33 / roxie 29 part files in repo | `production/cold-open-pensive-window/rigs-golden/` |

Transform-derived tricks are **never counted as drawn extremes**.

## Genuinely missing → built this lane (CANDIDATES, verdict owed)
- **Drawn redraw-extremes** (`extremes/`, 8): impact-recoil, squash-anticipation,
  stretch-leap, offmodel-scream, offmodel-terror-take, spin-tornado-smear,
  impact-landing-held — no drawn equivalents existed (only transforms).
  `smear-speed-multiples` overlaps the existing drawn smear-multiples category:
  flagged **alternate, not new depth**, owner may reject as duplicate.
  Known defects: smear trail reaches sheet left edge; terror-take cowl reads
  grey (palette drift in off-model take); smear/spin multiples render solid pink
  (drawn translucent over magenta, hard-keyed) — all flagged for verdict, not hidden.
- **Hand depth in-shot** (`hand-depth/`, 8): front-of-face reach, behind-head,
  front-torso palm, behind-torso peek, profile reach, back-3Q raised,
  top-down reach — existing 28 hands are isolated pieces, no depth states.
  `hand-front-fist-camera` overlaps existing drawn fist-to-camera trick:
  flagged alternate. Bust drawings end at torso (not complete full-body
  shapes) — depth reference pieces only, not body pieces.
- **Live-action/photo comp proof** (`proof/libraries/verdict-liveaction-photo-comp.png`):
  approved front (`assets/directions/cape-jones-front.png`) raw alpha untouched,
  comp copy scaled once onto generated photo plate; contact shadow is
  comp-stage only, nothing baked into the piece. No such comp existed.
- **Outfit/skin swap system** (`outfit-skin/registry.json` + validator in
  `audit_lane_d.py`, PASS): 12 Cape front slots, swap must match slot
  pivot/scale/z exactly or validator FAILs. 0 alternate outfits registered —
  system ready, art owed. Missing slots in current piece set: pelvis, head_cowl.

## Missing, NOT built (verdict flag)
- **Sable/Roxie default outfit 39 cells each missing**; canonical40 gate-failed
  ⇒ **no approved base exists to generate from. Generation withheld.**
  Owner call: approve identity-locked Sable/Roxie base first, then generate
  default40 + swaps on the registry contract. (Checklist D, cast template.)
- Cast banks/pivots beyond Cape: owed per template (see `cast/`), nobody complete.

## Cast rollout
`cast/ROLLOUT-TEMPLATE.md` + `cast/cast-audit.json`: per-character pivot/bank/
approved-cell counts exact. BROTHERMAN 2 approved cells, AfroBeatz/Sable/
Velvet/Roxie/Pantera/Jerome 1 each, Chowder 0 (no 40-sheet). **No character
claimed complete.** Queue: BROTHERMAN → AfroBeatz → Sable/Velvet/Roxie →
Pantera → Jerome, after Cape verdict.

## Gate
`gate.py` on the 3 proof sheets: all checks PASS except `source-is-master`
(3 FAIL) — candidates are not master/ sources and sidecars declare true
sources honestly; gate PASS is not approval and this FAIL is expected until
owner verdict promotes pieces. Blocklist clean; pink smear multiples flagged above.

## DONE / OWED / VERDICT
- DONE: reuse-first inventory; 7 genuinely-new drawn extremes + 7 hand-depth
  states (+2 flagged alternates); photo comp proof; outfit/skin registry+
  validator PASS; cast template + audit counts.
- OWED: alternate outfit art; cast banks/measured pivots; per-angle extremes
  depth beyond front/3Q/profile/top-down set; production-shot proof.
- VERDICT: extremes sheet, hand-depth sheet, photo comp (shown individually);
  Sable/Roxie base approval before any generation.

— Muse Cape (complete rig lane D)
