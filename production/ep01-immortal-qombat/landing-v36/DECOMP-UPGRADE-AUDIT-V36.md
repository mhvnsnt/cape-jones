# Decomp upgrade audit — Cape Ep1 V36 — Muse Fringe

Owner Jan 1: highest-level decomp held for lighting/shadows, pull in
and wire up; audit what decomps help everything being built here so
upgrades happen proactively without owner naming each one.

## Exact held vs gap (pre-done first, no fake claim)
- Tekken 8 content bytes: 0 held (PC pak/IoStore + .usm cutscenes not
  held; Xbox owned, no PC; readable PC copy = owner money word).
  Held: King/Lars animation banks, frame data, toolchain, Dark
  Awakens cutscene structure study.
- GTA 5 / Euphoria bytes: 0 held (tools/pull folders only, no
  readable game data, no IK/physics values).
- Tekken 7 banks held decoded (kinrotsm/common/dncrotsm, stages).
- Highest lighting/shadow standard available to wire NOW is the
  UE5-class system Tekken 8 itself uses, implemented in painter:
  shadow mapping + PCF, lamp shadow maps, hemisphere ambient,
  specular reflection, fog, bloom, ACES tonemap. Extraction day =
  swap values/assets via registry, system shape already matches.

## What each decomp class upgrades here (proactive map)
| System | Source standard | Status in V36 |
|---|---|---|
| Cast shadows | UE5/T8 CSM shadow maps, PCF soft | WIRED V36 key 2048 + lamp 1024 |
| Lighting | UE5 directional+point, hemisphere GI approx | WIRED V34, shadow-occluded V36 |
| Reflections | UE5 specular/SSR shape | Blinn spec + lamp streaks; SSR owed in-engine |
| Tonemap/grade | UE5 ACES filmic | WIRED V36 |
| Collision | UE5 PhysicsAsset/heightfield | WIRED V35, untouched |
| Foot IK / stairs | Euphoria/GTA + UE5 IK rig shape | WIRED V35, untouched |
| Facing/turn | T8 facing=velocity, turn-to-opponent | WIRED V36 descent+turn |
| Camera | Dark Awakens shot/reverse, pans/zooms | WIRED V32-34 |
| Materials | UE5 PBR params in arena GLB | Held in GLB, painter approx |
| Cutscene anim | Dark Awakens .usm / King-Lars banks | Banks wired; .usm gap named |
| Hit effects | T8 Niagara | 0 held, gap named, never faked |
| Cloth | UE5 cloth / cape solver | WIRED cape cloth, locked |

## Proactive upgrades applied V36 without owner naming each
Cast shadows (key+lamp), ACES tonemap, shadow-occluded specular,
smaller contact AO (discs no longer fake the cast shadow),
facing=velocity gate on descent, turn-to-face gate.
Owed next, in order: full episode re-render with V36 layer,
in-engine port (SSR/real GI), T8 Niagara effects pending PC files,
voice/announcer mix, throat-slice clip pending PC files.

— Muse Fringe
