# Tekken 8 effects inventory — Cape Ep1 V30 — Muse Fringe

Dec 28, 2026. Honest state: **real Tekken 8 hit/block/counter effects are NOT in V30 yet.**
V30 removes V29's hand-built flat procedural sparks entirely rather than faking them.
No hand-drawn hit, block, counter, or launch effect is rendered in V30.

## What we actually hold for Tekken 8

- Frame data and clip maps only.
- **0 Niagara VFX assets held.** No extracted Tekken 8 hit-spark, block-spark,
  counter-hit, heavy-hit, or launch effect systems, emitters, materials, or
  textures are in hand.
- The fight reactions in V30 come from the held Tekken hit-reaction clip bank
  (for example `common_396`, `common_750`, `common_753`, `common_748`,
  `common_751`, `common_752`, `common_754`, `common_755`, `common_324`),
  with contact timing, pushback, and hitstop kept from V29. Those are
  animation/timing systems, not T8 VFX assets.

## Community extraction route (researched, not yet executed on held files)

- Tools: **FModel + retoc + UAssetGUI** — the community route for opening,
  converting, and inspecting Tekken 8 Unreal pak/IoStore content and its
  Niagara/UAsset effect definitions.
- Reference mods that name or replace the relevant effect assets:
  - Nexus Mods **1245** — Heihachi Legacy (effect replacement reference).
  - tekkenmods **7547** and **7805** (effect mod references).
  - **NoHitEffects 1264** — names the common / heavy / counter / block effect
    assets, which gives the asset-name map to target when extracting the real
    common, heavy, counter, and block effects instead of inventing substitutes.

## Blocker, plainly

- Extraction needs the **PC Tekken 8 pak files, which are not held**.
- Tekken 8 is owned on **Xbox**; there is **no PC** available to pull the PC
  pak/IoStore files from, and the Xbox install does not provide those PC
  packages for FModel/retoc.
- So the next real step is obtaining legitimate access to the PC Tekken 8
  files, then extracting the named common/heavy/counter/block Niagara assets
  with FModel + retoc + UAssetGUI and wiring the actual systems in. Until
  then, no flat procedural stand-in goes back in.

## Alignment note (Dec 28 research)

Tekken 8 is UE5; many cutscenes are real-time with the same models as
battle, some pre-rendered, Maya/MotionBuilder animation, no Nanite/Lumen
at 60 fps, ~100 min of story movies. Held animation labels: Lars
`amla/kola/layt`, King `kg/yg/su/mo`, `common_*` reactions, `rotsm_*`
chain pairs. None of that changes the VFX state above: 0 Niagara assets
held, PC pak files still required for real effects/cutscene clips.

## V30 gate

- `render_v30.py` contains no spark/effect drawing code (no radial lines,
  ellipses, or effect overlay in `emit()`).
- Kept exact from V29: models, temple plate card, HUD, grapple chain,
  source hit reactions, defender-stance-until-impact contact timing,
  pushback spacing, and 2-frame hitstop on contact.
- `contact_kind` in the timeline is metadata only (hit/block/counter/launch/
  none) for reaction/timing; it draws nothing.

— Muse Fringe
