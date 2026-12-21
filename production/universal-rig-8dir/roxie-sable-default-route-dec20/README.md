# Roxie + Sable default-attire route audit Dec20 23:34 CST — NOT APPROVED, INCOMPLETE

Owner order: Roxie and Sable default attire generation is blocked; find another
clean way, same models, less restricted, free/unlimited route, build clean rigs,
do not let the catsuit substitute for default attire.

## Exact result
- Roxie default attire: **1/40 present** (approved golden level-front),
  **39/40 missing**. Identity: fair skin, long red hair, blunt bangs covering
  eyes (eyes never shown), red lips, gold pendant, orange tiger-print halter
  top with center ring, matching side-tie bottoms, pink platform heels.
- Sable default attire: **1/40 present** (approved cold-open level-front exact),
  **39/40 missing**. Identity: tan skin, brown wavy hair, white snow-leopard
  top and bottoms, exact thin black straps, silver rings, thin same-colour
  neck choker connector, crossed midriff straps, black waistband, pink heels.
- Catsuit packs remain **separate swap only**: Roxie 40/40 and Sable 40/40 at
  `production/universal-rig-8dir/roxie-sable-complete-dec20/`. They are not
  default attire and were not substituted into any default cell.
- No cells faked, mirrored into default attire, procedurally painted,
  band-sliced, square-cropped, or presented as complete.

## Route checked
- Approved default fronts/original sheets and catsuit spherical sheets/charts
  were read and eye-checked. Catsuit angle geometry is reference only; its
  costume is not default.
- One identity-locked costume-edit generation was attempted for Roxie's
  15-figure sheet (+60/+30/0 pitch, front through back yaw), preserving
  layout/pose/camera/hair/shoes and changing only costume to the approved
  default reference. The image tool returned `integrity_check_failed`:
  "The image request was blocked by a safety check." After that block, the
  request was not retried, reworded, or routed through another generator in
  this lane. Sable was not separately attempted after the Roxie block.
- Local same-weights route is not present on this VM: no NVIDIA GPU, 4 CPUs,
  7.8 GiB RAM, no torch/diffusers/transformers, no Hugging Face cache, no
  ComfyUI/Stable Diffusion install found. The in-house image model's weights
  are not exposed as a local free-unlimited route.

## Proof
- `roxie/cells/pitch+0_front.png`, `sable/cells/pitch+0_front.png`: only real
  default cells, exact copies from landed default-attire fix.
- `proof/roxie-default-40cell-chart.jpg`,
  `proof/sable-default-40cell-chart.jpg`: labeled 8x5 charts, 1 present and
  39 missing each, no fake figures.
- `proof/gate.json`: counts, route audit, blocker.
- `land.py`: reproducible GitHub git-data landing script.

## Status
**NOT APPROVED. Default-attire spherical rigs are not complete.** Completion
needs owner-supplied default-attire turnaround sheets, a new/changed owner
generation request for the tool to decide, or hand-authored Grease Pencil
turnaround art from approved fronts. Until then Roxie/Sable default stays
1/40 each; do not claim 320/320 default-attire cells.
