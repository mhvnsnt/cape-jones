# Cape Jones FLA/export — Lane C (reuse existing, missing only)

Owner correction Dec 25: reuse existing front rig/FLA first, no duplicate
rig/FLA. Existing master = `master/fla/cape-jones-master.fla` + XFL twin
(16 symbols, 221 media, eyes 37 / mouths 144 / brows 16 / cape-cycle 12,
permanent measured joint pivots). A duplicate FLA started this lane was
deleted. Full exact inventory: `INVENTORY.json`.

Built only what was missing:
- Nested `00-root/CharacterRoot > BodyRig / HeadRoot > FaceMask > swaps`
  added to the EXISTING XFL (was flat timeline, banks unplaced), media
  declarations added to DOMDocument, existing `.fla` rezipped (243 entries).
- `master/fla/build_cape_jones.jsfl` completed (was trace-only stub).
- `pivots-all-cells.json` — 360 cells, measured alpha bbox/centroid,
  joints derived-scaled from front measured and labelled derived.
- `spine/` — Spine 4.2 JSON + packed atlas (221 regions, native pixels)
  from existing FLA media; import-verify by re-parse/reference/pixel check.
- `godot/` — in-engine proof harness loading existing pieces/banks/master
  sprites directly (no art copies). Godot 4.3 run PASS, capture in
  `proof/export/godot-rig-proof.png` (rig left, master sprites right).
- Hires candidate gate re-verified (existing candidate, not copied/promoted).

Honest: Adobe Animate and Spine editor are NOT available on this VM.
XFL/Spine validation is schema-structure/zip/reference/hash/pixel only —
NOT Animate-verified, NOT Spine-editor-verified. First Animate open owed.
Existing limb-isolated pieces show slice artifacts vs master (see proof);
drawn-pieces rollout is another lane's verdict-owed work, not duplicated here.
Default eyes frame 0 = default-blank, all-white, NO pupils.

Rebuild: `python3 fla-master/build_missing_only.py`

— Muse Cape (complete rig lane C)
