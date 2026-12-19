# Cape Jones environments / arenas registry

Owner order Dec 19, 2026: save the dojo environment/setting/arena and list
all environments/arenas in the game. Foot IK / grounding / weight shift /
realistic walking + collision are DEFAULT in every environment, never
re-asked (see `spawn/quality/walkfix/`).

## Spawn game (Cape Jones, spawn/game/)
| Environment | State | Notes |
|---|---|---|
| Lounge interior (amber) | In game | Couch, TV, lamps; sit/remote; grade lounge end |
| Purple lot exterior (streetlight purple) | In game | LED remote color-grade shift; grade lot end; street/buildings backdrop |
| Street / lot edge | In game | Walk bounds x -4.38..13.24, door threshold x=5, snag/collision at doorway |

## Show stages (production/stages/)
| Stage | State | Path |
|---|---|---|
| Dojo (reskinnable) | Held, GLB | `production/stages/dojo/stage.glb` |
| Dojo purple-lot night reskin | Saved setting, proofed | `production/stages/dojo-purple-lot/` (stage-purple-lot.glb + grade + proof) |

## Held fighting-game stages (game-reverse-engineering, export one at a time)
Tekken 7 stage uassets stg01, stg03, stg04, stg05, stg06, stg08, stg10,
stg11, stg12, stg13, stg14, stg15, stg16, stg17, stg18, stg19, stg20,
stg21, plus ENV prop sets (ring/wall/buildings/cars/heli),
stgChr_Cust (customization), stgChr_view (viewer). Reskin rule: identity
names/branding never ship as-is; geometry/layout/lighting are show material.

## 2D show environments (existing material)
Purple lot (parking lot), lounge/room, stage (magenta), street golden
hour, cold-open house exterior + pink window interior, club/dance room
(Chowder curtains), canonical lounge chair room. Paths under
`cape-jones-rig/art-owed-backgrounds-20261031/`,
`production/cold-open-pensive-window/`, dancers/dance-cut production.

## Default locomotion standard (all environments)
- Default idle/walk = UNHUNCHED (`idle_default_ik` / `walk_default_ik`):
  upright torso (bind-pose spine), arms down, reciprocal swing.
- Hunched bent-arm campy walk = selectable option only
  (`campy_hunched_walk`, KeyF toggle in Spawn), exact saved clip.
- Foot IK baked: stance foot flattened heel-toe, hips grounded to sole
  height (no float/sink), weight shift toward stance foot.
- Collision: doorway snag + walk bounds in follow.js; foot planting
  measured per clip in the walkfix gate.
