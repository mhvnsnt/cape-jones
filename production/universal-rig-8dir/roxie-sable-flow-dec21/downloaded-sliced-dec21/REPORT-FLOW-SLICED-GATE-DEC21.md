# Flow sheets downloaded, sliced, gated — Dec 21 16:11 CST

Status: **NOT APPROVED pending owner verdict. Canonical 40 GATE FAIL.
Reference only, never rig base. Roxie/Sable default approved still 1/40 each.**

## Downloaded (browser_downloads, 16:02-16:10 CST, JPEG 1344x756)
- `sheets-inbox/roxie/roxie-sheet-A.jpg` sha256 c09921062fc20cae6d6941ec2530932f7882acc84a7d89b9a040455efecf6aa6
- `sheets-inbox/roxie/roxie-sheet-B.jpg` sha256 c3b767960d12c9325d9a466f2b2302cc98b2cd95449ea062677dcb0444d87089
- `sheets-inbox/sable/sable-sheet-A.jpg` sha256 f1c18c10fcd73206704158879d2bbad2326041a090b7ddad272272e7086c0494
- `sheets-inbox/sable/sable-sheet-B.jpg` sha256 812487bc1f4d0026831ba6a5928353b2afed8685b9687485065ceb04fd3943e2

## Sliced
25 figures/character (Sheet A 15 + Sheet B 10), actual labels, clean alpha,
canonical canvas 1100x1500 height 1400 baseline 1460 similarity only,
border alpha 0: **alpha gate PASS 50/50** (`gate-flow-actual.json`,
`slice_actual.py`, cells in `cells-flow-actual/<char>/`).
Source figures only ~179-331px tall (4.2-7.8x upscale) — not FLA source res.

## Gate FAIL reasons (eye-checked vs approved fronts)
1. Style photorealistic 3D-render, not retro TV-cartoon thin ink flat cel.
2. Roxie eyes visible (approved bangs cover eyes); tiger halter + shorts,
   not approved center-ring/side-tie two-piece.
3. Sable snow-leopard top + full leggings/harness, not approved default
   two-piece exact thin black straps/silver rings/crossed midriff straps.
4. Angles: Sheet A front hemisphere yaw -90..+90 only, no 3q-back/back,
   pitch labels -25/0/+25 (Roxie) / -15/0/+15 (Sable), not +60/+30/0.
   Sheet B single low pitch full-circle sequence, not -30/-60 rows.
5. Baked text/labels/panel borders/floor grids in sheets.

## FLA
**Blocked by gate fail.** Extracting FLA pieces would lock wrong style/outfit
into the rig (banned shortcut/regression). No FLA pieces made from these
sheets. Catsuit packs remain swap-only; nothing faked/mirrored into default.

## Next (browser/Flow route, prompts ready in flow-prompts-v2.json)
Regenerate one pitch row per generation (5 figures: front, 3q-front-right,
side-right, 3q-back-right, back), 5 rows/character (+60/+30/0/-30/-60),
cartoon approved-front + Velvet chart as style/layout references, explicit
NOT photorealistic/NOT 3D render, exact outfit locks, no text/labels/panels/
floor grid, 2K download. Then slice_gate.py canonical + FLA extraction.
