# Cape Jones cast — APPROVED cells audit vs 144-cell full-360 standard
Date: 2026-12-22. Standard: 16 yaw (22.5°) × 9 pitch = 144 cells/character.
Counting rule (owner): APPROVED cells only. NOT APPROVED pending verdict,
gate-failed, superseded, and transform-derived cells count ZERO.
A "cell" = one whole-figure yaw/pitch direction in default outfit/face
unless a variant is named. Approval of a rig/chart/scene is not approval
of a cell pack unless the source says so.

## Headline
Every character has a 40/40 cell pack PRESENT (320/320 cast, default-outfit
242/320), but **all eight 40-cell packs are NOT APPROVED pending verdict**
(inventory.json approval_note, outfit-swap-dec21). Approved cells are only
the approved base rigs/directions below — mostly front level. The gap is
therefore mostly a VERDICT gap on existing 40s, plus a real build gap for
the diagonal/pitch expansion 40 → 144 (104 cells/character beyond the 40
grid: 8 diagonal yaw × 9 pitch = 72, plus 4 extra pitch rows × 8 base yaw
= 32; 72+32 = 104).

## Table (approved default cells)
| Character | Approved cells | Which cells | Gap to 144 | Packs present (status) |
|---|---|---|---|---|
| Cape Jones | 1 default (+8 pupils-variant) | front level (approved 2D rig/front likeness); pupils turntable APPROVED PERFECT Dec20 20:23 = 8 level yaw, pupils variant only — default no-pupils 8-dir NOT APPROVED | 143 default (136 counting pupils variant) | cape-jones-v2 8dir NOT APPROVED; nopupils-rig NOT APPROVED; spherical 40/40 NOT APPROVED; orbit-rig v3/v4 NOT APPROVED |
| BROTHERMAN | 2 | front level (rig v16 APPROVED Dec20 12:56) + side-R level (side v8 APPROVED perfect Dec20) | 142 | universal-8dir/v2 new dirs NOT APPROVED; spherical 40/40 NOT APPROVED; belt-angles NOT APPROVED |
| AfroBeatz | 1 | front level (rig v7 APPROVED, face v5 APPROVED PERFECT) | 143 | spherical 40/40 default present, pack NOT APPROVED (cleanest counts, 0 defects named) |
| Sable | 1 | front level default (golden rig APPROVED only rig Dec20 12:44) | 143 | 40/40 catsuit swap NOT APPROVED; default outfit 1/40, 39 owed; Flow sheets GATE FAIL reference-only |
| Velvet | 1 | front level (golden APPROVED PERFECT Dec19 05:00) | 143 | spherical 40/40 NOT APPROVED |
| Roxie | 1 | front level default (golden APPROVED PERFECT Dec19 05:01) | 143 | 40/40 catsuit swap NOT APPROVED; default outfit 1/40, 39 owed; Flow GATE FAIL |
| Pantera (2D) | 1 | front level classic purple design APPROVED PERFECT Dec20 22:51 (3D Pantera is show default; 2D is swap/reference) | 143 | Pantera-2D spherical 40/40 NOT APPROVED |
| Jerome | 1* | front level mouth-fix rig v4 APPROVED Dec22 09:50 (thumbs-up on proof); 40-cell CHART approved Dec21 23:06 — chart only, cells/sheet/rig v3 NOT APPROVED | 143 | spherical 40/40 present NOT APPROVED; sheet v3/voice v3 pending |
| Chowder / dancers | 0 documented | dancer outfit rigs APPROVED Dec20 16:55, but no cell/yaw count documented in sources read | 144 (undocumented) | outfit-rigs approved; wardrobe NOT APPROVED; Chowder baked into Sable/Velvet cells (defect, separation owed) |

*Jerome front count is the mouth-fix proof approval; if owner meant proof
only, approved = 0, gap 144. Flagged, not guessed silently.

Cast total approved default cells: 10 of 8×144 = 1,152 (gap 1,142),
plus Cape pupils-variant 8. Present-but-unapproved: 320 cells (40×8).

## Sources
- docs/RIG-APPROVAL-STATUS-DEC20.md (approved bases, dates)
- WHERE-IS-EVERYTHING.md (rig table; BROTHERMAN side v8 approved;
  Velvet/Roxie/Sable/AfroBeatz front-only approved, 7 dirs missing each;
  Jerome front pending at Dec20; outfit-swap + diagonal section;
  Jerome v4 mouth fix approved Dec22)
- production/universal-rig-8dir/outfit-swap-dec21/inventory/inventory.json
  (approval_note: 40 packs NOT APPROVED all 8; per-character counts/defects)
- production/universal-rig-8dir/spherical-all-characters-dec20/README.md
  (NOT APPROVED; Roxie/Sable then 1/40, later catsuit 40/40)
- production/universal-rig-8dir/cape-jones-nopupils-rig-dec20/README.md
  (pupils APPROVED PERFECT, no-pupils NOT APPROVED)
- ~/workspace/cape-jones-rig/README.md v2–v4 (orbit rig status, pitch transform)

## Plan to close gap (per character, Cape first)
1. Verdict pass on existing 40s (biggest lever): owner verdict on
   spherical/clean-FLA packs converts up to 40 present cells/character to
   approved where defects are fixed first (Cape cape-cloth remainder +
   15 alpha owed; BROTHERMAN bandana level row; Velvet 7 alpha;
   Roxie/Sable default-outfit 39 each must be GENERATED, catsuit ≠ default).
2. Diagonal build 40 → 144: 8 diagonal yaw × 9 pitch (72) + 4 added pitch
   rows × 16 yaw… net +104/character. Reuse-first: identity-locked
   whole-figure references per missing angle from approved front/side,
   generated clean FLA pieces, clean-alpha cuts, NO black outline/halo on
   alpha edges, measured placement manifest (eye/mouth/brow pixel-measured,
   documented, never guessed), all-white default eyes for Cape (pupils
   expression-only swappable FLA pieces, never hand-filled).
3. Gate each row (clean-alpha gate, no-crop, identity/outfit lock) before
   presenting; label transform-derived cells until real art replaces them;
   they do not count as approved.
4. Land labeled on cape-jones main in batched pushes; cast rollout in
   template order BROTHERMAN → AfroBeatz → Sable/Velvet/Roxie → Pantera →
   Jerome → Chowder/dancers, only after Cape perfect.
