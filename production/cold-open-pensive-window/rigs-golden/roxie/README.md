# Roxie — golden rig (2026-12-19)

One dancer, Velvet golden method, defect-empty gate before showing.

- Source sheet sha256 `3111de76f0a0bf0a66d4b760356812a16e05b90d1a34d7ee96cf65089590ab1f`
  (owner sheet 6391_2_xfct.jpg, 2048x1152), sha-locked in spec + gate.
- `extract.py` — whole-component flood-key extraction: border-connected
  near-white background, shaped alpha, fringe decontamination, native scale,
  tight bbox + offset per part, no crop boxes / square windows. Ring-dot
  joint marks measured by circle fit, then inpainted out (dark-aware hole so
  cross arms go too). Enclosed near-white pockets (hair strands, hip-tie
  loops) keyed to shaped alpha. Pelvis thigh-stump / midriff skin cut edges
  feather into the piece beneath. Mouth swap patches feathered shaped alpha.
  17 body pieces (incl. gold necklace) + 6 swap hands + 6 mouth visemes in
  `parts/`, offsets/marks in `extract-meta.json`.
- `roxie-rig-spec.json` — rig-as-data: pivots (measured dots), parents
  (pelvis root > torso > neck/head/hair, arm chains, leg chains, necklace
  pendulum on chest), written z-order, hand/mouth swaps registered on
  pivots, named hidden underlaps, segment lengths, ROM. Bangs cover the
  eye line at all bounce extremes (head base has no eyes drawn — gate
  checks the eye-line row is bang hair).
- `rig.py` — FK local rotations + aim() 2-bone IK (planted heels, hand
  targets), full-canvas premultiplied bicubic affine layers, alpha composite
  in z-order, Unmoving Plaid screen-space pattern masked to tiger outfit.
- `neutral-assembly.png` — neutral still, heels grounded, eyes hidden.
- `gate.py` / `gate-output.txt` — source sha, piece names/count, parents,
  layer pairs, pivots==measured marks, clean-alpha square-edge/fringe audit,
  neutral coverage/grounding, bang eye-line coverage, necklace pendulum
  swing, ROM-end fragments/holes/dark, all 72 dance poses (shared
  choreography in `../dance/dance.py`) connected + in frame.
- Trio proof: `../dance/` (Velvet + Roxie + Sable).
