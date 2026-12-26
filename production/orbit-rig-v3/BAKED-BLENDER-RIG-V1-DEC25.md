# Baked Blender rig v1 — number one first approved Blender rig

Owner V, 2026-12-25: the Blender rig is decent/alright, bake it as the
number one first approved Blender rig, saved as-is not to be messed with;
any future change is a different version.

- Source: `blender523-rig-fixed-20261101/` — Blender 5.2.3 LTS,
  `cape_jones_toon_blender523_FIXED.blend` (114,612 B,
  sha256 920dfc6f…bd4cd2a), built 2026-11-01.
- Front rig of the 4 complete rigs around 2026-11-01
  (RIG-INVENTORY-NOV-DEC25.md). Refined / motion-snap dirs are separate
  later versions, not v1, untouched here.
- Rig facts (its own verify/gate, Nov 1): 17 pegs, 11 drawings,
  6 FK chains, parents OK, gate PASS 12/12.
- Bake = hash-lock only. All 15 source files frozen sha256+bytes in
  `master/baked-blender-rig-v1/baked-blender-rig-v1.json`. Art changed: NO.
  Proof renders byte-identical copies of the rig's own Nov 1 renders
  (no Blender binary on VM, so no re-render claimed).
- Rule: v1 never edited. Improvement = new version dir + new manifest.

Proof: proof/baked-blender-rig-v1/ (contact sheet, 3 poses, test clip).

— Muse Cape (bake blender rig v1 lane)
