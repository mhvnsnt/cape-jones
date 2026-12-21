# Roxie/Sable default 40 via Google Flow Nano Banana 3 — Dec 21 15:52 CST

Status: **NOT APPROVED pending owner verdict. INCOMPLETE until sheets download,
slice, gate 40/40 each, FLA extraction, and read-back landing.**

## Exact state
- Parent report Dec 21 15:52 CST: **Roxie Sheet A passed in the Flow
  Nano Banana 3 project** ("Cape Jones - Roxie Sable default 40").
- The passed Sheet A result file is **not on this machine yet**
  (checked `cape-flow-route-dec21/`, `cape-roxie-sable-default40-dec21/`,
  `browser_downloads/` — no sheet image). This lane cannot operate the
  live browser, so download + remaining generations are the parent/main
  browser route. Nothing is faked from the catsuit packs; catsuit stays
  swap-only. Roxie/Sable default cells on disk remain 1/40 each until the
  Flow sheets land here.
- Correction carried from `docs/google-flow-route-dec21/`: sheets/avatar
  made in Muse chats are Muse Image (Meta), not Google. Flow is a
  separate route; Nano Banana 3 is its top image model, 0 credits, daily
  cap. No unrestricted Flow exists; Google's filter passed Roxie Sheet A
  where Muse Image blocked — different filter, plain request, no
  rewording around any block.

## Remaining batch (browser, in order)
1. Download Roxie Sheet A original from the Flow project →
   `sheets-inbox/roxie/roxie-sheet-A.png` (original size, no screenshot).
2. Generate + download Roxie Sheet B (10 figures, pitch -30/-60) →
   `sheets-inbox/roxie/roxie-sheet-B.png`.
3. Generate + download Sable Sheet A (15 figures, pitch +60/+30/0) →
   `sheets-inbox/sable/sable-sheet-A.png`.
4. Generate + download Sable Sheet B (10 figures) →
   `sheets-inbox/sable/sable-sheet-B.png`.
Prompts/identity/style locks: `flow-prompts.json` (fill `{identity}` and
`{style}` from its roxie_identity/sable_identity/style_lock fields).
References per generation: approved default front, owner original exploded
sheet, Velvet 40-chart layout only. Character setup `@Roxie` / `@Sable`
from approved front + original sheet. If any sheet blocks, record the
exact message and stop that sheet; do not reword around it.

## Slice / gate / FLA / land (ready, tested)
```
python3 slice_gate.py roxie sheets-inbox/roxie/roxie-sheet-A.png A
python3 slice_gate.py roxie sheets-inbox/roxie/roxie-sheet-B.png B
python3 slice_gate.py sable sheets-inbox/sable/sable-sheet-A.png A
python3 slice_gate.py sable sheets-inbox/sable/sable-sheet-B.png B
```
Sheet A yields 24 cells (15 generated + 9 baked left-yaw mirrors), Sheet B
16 cells (10 + 6 mirrors) = 40/character. Canonical height 1400, baseline
1460, similarity only, clean alpha border 0, cell-edge-touch fails gate
(square-crop guard). Slicer tested Dec 21 on a synthetic Velvet sheet:
24 cells sliced; whole-figure straight-run is reported, piece-level
threshold applies at FLA extraction.
Then eye-check vs approved fronts (Roxie bangs over eyes, orange tiger
center ring/side ties, gold pendant, pink heels; Sable exact thin black
straps, silver rings, crossed midriff straps, pink heels), FLA extraction
via `cape-clean-fla-giga-dec20/build_clean_fla.py` pointed at
`cells-default40/<char>/cells` (capsule socket pieces, no band slices),
then `land.py` to cape-jones main
`production/universal-rig-8dir/roxie-sable-flow-dec21/`, read-back verify,
sweep verified local copies, update RIG-APPROVAL registry.

## Files
- `batch-plan.json` — remaining batch, download names, hard rules.
- `flow-prompts.json` — exact prompts and identity/style locks.
- `slice_gate.py` — slicer + canonical scale + gate.
- `land.py` — repo landing for this pack (docs now; cells/pieces after).
- `proof/flow-batch-proof.jpg` — approved fronts + batch status.
