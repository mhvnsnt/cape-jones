# GOLDEN RIG GATE — permanent (owner law 2026-12-19 12:53 CST)

Owner, rejecting the BROTHERMAN flex proof:

> "That has too many square crops and not clean alphas. You should never see
> the crops on the rigs. That's not professional, that's not industry
> standard. There's a golden way of making rigs at this point and you can't
> regress underneath that. It can't have square crops, visible crops, visible
> stretching and distortion, unless I ask for it. Fix that and make it
> permanent so you stop regressing beneath that."

## The golden standard

Velvet / Roxie golden dancers
(`production/cold-open-pensive-window/rigs-golden/`, APPROVED PERFECT
2026-12-19) are the floor. Every rig, piece and swap in this repo is built
the golden way and gated before it is shown:

1. **Cut from approved art.** Rest pose pixel-identical to the approved
   concept/sheet. Nothing unapproved or superseded as build base
   (`docs/APPROVAL-REGISTRY.md`).
2. **Shaped clean alpha.** Zero opaque pixels on any image border — no
   square crop, no invisible window/clip rect. Pieces are padded, never
   tight-cropped. Socket cuts are ink-cell shaped with named underlap so
   rotation never exposes a straight cut line.
3. **No visible stretch/distortion.** Similarity transforms only (rotate /
   translate / uniform scale). Approved pixels are never warped to fake a
   pose: a flex/open/grab swap is a new drawing or the approved piece with
   rounded socket underlap healed behind the joint + ink separation only.
   Warping approved art to swell a muscle is the exact regression rejected
   2026-12-19 (flex arms stretched up to 78%).
4. **Fringe audit.** Near-white semi-transparent edge pixels < 2% (white
   clothing's own AA edge is art, not fringe).
5. **One solid shape.** No crumbs/fragments > 60px (named underlap islands
   excepted). No straight alpha-boundary run > 70px (golden dancers max
   61px forearm socket; square partition cuts run 150–330px).
6. **Proof = assembled character performing**, eye-checked, self-audit
   defect list empty before showing. Floating/exploded pieces are internal
   gates only, never proof.

## The gate (run before showing any rig work)

```bash
# any pieces/swaps
python3 tools/rig/golden_rig_gate.py path/to/piece.png [more.png|dir ...]
# BROTHERMAN Rig Jones 3 (pieces + swaps + no-warp pixel identity)
python3 production/2d-parking-lot/brotherman-v3/golden_gate.py
python3 production/2d-parking-lot/brotherman-v3/check_rig_v3.py
```

CI: `.github/workflows/golden-rig-gate.yml` (BROTHERMAN golden gate) and
`.github/workflows/brotherman-rig-gate.yml` (floor gate). A FAIL is never
shown as done.

## Legacy floors (may only improve)

Pre-golden-law base pieces with straight partition cuts are floored at
measured values in `golden_gate.py` (`LEGACY_STRAIGHT_FLOOR`: ThighR 330,
ThighL 329, Torso 319, Pelvis 92) and owed a golden rebuild from an
exploded sheet. Every swap and every new piece is hard-gated with no floor.
Floors only rise; never edit a floor down.

## BROTHERMAN golden rebuild (2026-12-19)

`make_golden_swaps.py` rebuilds flex/open/grab: approved arm pixels
untouched (gate-verified 1.8–2.5% ink-only change vs ~100% for the rejected
warp), rounded socket underlap at shoulder/elbow/wrist filled with the
piece's own edge colours, ink separation line, shaped clean alpha, padded
pieces (`pad_pieces_golden.py`), Head_fullhair straight bottom healed
247px → 66px (`heal_legacy_golden.py`). Open/grab hands have no source
drawing in the concepts: shaped silhouette filled with the fist piece's own
skin/ink, uniform scale, labelled in `rig_v3.json`. Status: NOT APPROVED
pending owner verdict (previous flex proof rejected 2026-12-19 12:53 CST).

See also: `docs/RIG-STANDARD.md`, `docs/APPROVAL-REGISTRY.md`.
