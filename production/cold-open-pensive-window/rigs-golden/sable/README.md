# Sable — golden rig (2026-12-19)

One dancer, Velvet golden method, defect-empty gate before showing.

- Source sheet sha256 `47d2286479b2b7e4b79f7fe033a29df4e88095553af99af2b70df8438a78579`
  (owner sheet 6392_1_gu8r.jpg, 2048x1152), sha-locked in spec + gate.
- `extract.py` — whole-component flood-key extraction: border-connected
  near-white background, shaped alpha, fringe decontamination, native scale,
  tight bbox + offset per part, no crop boxes / square windows. Cross joint
  marks measured by dark-pixel centroid, then inpainted out (dark-aware hole
  so cross arms go too). Enclosed near-white pockets (hair strands, inside
  the strap X) keyed to shaped alpha. Mouth/eye swap patches feathered
  shaped alpha (no square patch edge). L upper-arm/forearm touch through a
  thin JPEG bridge on the sheet: split by erosion seeds + nearest-seed
  assignment, art intact. 17 body pieces (incl. midriff straps) + 6 swap
  hands + 6 mouth visemes + 4 eye swaps in `parts/`, offsets/marks in
  `extract-meta.json`.
- `sable-rig-spec.json` — rig-as-data: pivots (measured crosses), parents
  (pelvis root > torso > neck/head/hair, arm chains, leg chains), written
  z-order (shorts over midriff bottom, straps over both, under forearms),
  hand/mouth/eye swaps registered on pivots, named hidden underlaps,
  segment lengths, ROM. Midriff straps are a floating peg: least-squares
  similarity (uniform scale + rotation, no shear) fitted to the torso
  underbust ring + pelvis waistband rings, averaging torso/pelvis frames.
- `rig.py` — FK local rotations + aim() 2-bone IK (planted heels, hand
  targets), full-canvas premultiplied bicubic affine layers, alpha composite
  in z-order, Unmoving Plaid screen-space pattern masked to snow-leopard
  outfit.
- `neutral-assembly.png` — neutral still, heels grounded, straps connected.
- `gate.py` / `gate-output.txt` — source sha, piece names/count, parents,
  layer pairs, pivots==measured marks, clean-alpha square-edge/fringe audit,
  neutral coverage/grounding, straps anchor residuals + no-shear, eye-swap
  placement, ROM-end fragments/holes/dark, all 72 dance poses (shared
  choreography in `../dance/dance.py`) connected + in frame with straps
  residuals bounded.
- Trio proof: `../dance/` (Velvet + Roxie + Sable).
