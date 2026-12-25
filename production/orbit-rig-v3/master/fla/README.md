# Cape Jones FLA master (lane puppet-systems)
`cape-jones-master/` = XFL folder (DOMDocument.xml, LIBRARY symbols, META-INF);
`cape-jones-master.fla` = same XFL zipped (the .fla container format).
HONEST: not opened in Adobe Animate on this VM (no Animate binary) — structure
follows the XFL schema (DOMDocument/DOMSymbolItem/DOMFrame name labels,
DOMBitmapInstance/DOMSymbolInstance matrices); verify on first Animate open.
Symbols: 02-body/* limb-isolated pieces registered at measured joint pivots
(matrix tx/ty = joint fig px, art offset by -pivot), 01-head/eyes (37 labels,
default-blank first = all-white NO pupils), 01-head/mouths (144 labels,
registration mouth centre 239,154), 01-head/brows (16), 03-cape/cape-cycle (12f).
CharacterRoot timeline layers = draw_order_rest with LAYERING-LAWS depths in names.
`build_cape_jones.jsfl` rebuilds/refreshes the library inside Animate from
assets/pieces-limb-isolated + assets/banks if the XFL needs regeneration.
Cycles/IK/cape/lip-sync data: assets/puppet-systems/cycles.json,
assets/puppet/{ik,cape-deformer,cycles,lipsync}.js, godot/ik_cape.gd.
Lane C Dec 25 (reuse existing, missing only): nested
00-root/CharacterRoot>BodyRig/HeadRoot>FaceMask>eyes/mouths/brows added,
DOMBitmapItem media declarations added, .fla rezipped, JSFL builder
completed. Adobe Animate still not available on VM — NOT Animate-verified.
Inventory/validation: fla-master/INVENTORY.json, proof/export/.
— Muse Cape (complete rig lane C)
