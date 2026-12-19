# Velvet — golden rig (2026-12-19)

One dancer, Duet Rig Jones 3 method, defect-empty gate before showing.

- Source sheet sha256 `9f6c1fa66484e6650e3f31f083b7da294a915d71bee3a75d010c62bfc563af41`
  (owner sheet 6393_0_gc8c.jpg, 2048x1152), sha-locked in spec + gate.
- `extract.py` — whole-component flood-key extraction: border-connected
  near-white background, shaped alpha, fringe decontamination, native scale,
  tight bbox + offset per part, no crop boxes / square windows. Grey pivot
  dots measured on the art, then inpainted out. 16 body pieces + 6 swap
  hands + 6 mouth visemes in `parts/`, offsets/dots in `extract-meta.json`.
- `velvet-rig-spec.json` — rig-as-data: pivots (measured dots), parents
  (pelvis root > torso > neck/head/hair, arm chains, leg chains), written
  z-order, hand/mouth swaps registered on pivots, named hidden underlaps
  (own nearest colour, ink rim), segment lengths pivot-to-pivot, ROM.
- `rig.py` — FK local rotations + aim() 2-bone IK (planted heels, hand
  targets), full-canvas premultiplied bicubic affine layers, alpha composite
  in z-order, Unmoving Plaid screen-space cheetah pattern masked to outfit,
  purple club scene + post grade.
- `dance.py` — 6s dance, 24fps on twos (72 unique poses), assembled Velvet
  only in scene. `velvet-dance.mp4`, `dance-contact-sheet.png`.
- `neutral-assembly.png` — neutral still, heels grounded, bang clear of nose.
- `gate.py` / `gate-output.txt` — source sha, piece names/count, no cap
  pieces, parents, layer pairs, head last, pivots==joints, clean-alpha
  square-edge/fringe audit, neutral coverage/grounding, ROM-end
  fragments/holes/dark, all 72 dance poses connected + in frame.
- Research: `docs/AI-RIG-RESEARCH-2026-12-19.md` in repo root — no shipping
  AI auto-rigger; rig-as-data + gates is the top route.
