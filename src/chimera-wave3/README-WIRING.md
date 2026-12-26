# Chimera Wave 3 — Cape Jones tuning — Muse Fringe (Dec 26)

Original code/his material only. No commercial retail assets/code/art/audio
downloaded, copied or uploaded. Zero file deletions, additive wiring,
repo-side only (no Spawn/Savi). No invented dialogue/lore: every line is
quoted from a repo file with its source named in code.

## What changed
- `src/chimera-wave3/tuning.js` — finer proximity sub-zones (centres from
  `mspawn-world/objects/*.yaml` positions + `world.yaml` zones):
  `living_room:front_door`, `living_room:room_decor`, `stoop`, `curb`,
  `car_blue`, `car_coral`, `streetlight`, `dumpster`, `back_fence`, plus
  `living_room`/`lot_ground` anchors. NPC placed bodies: presence-by-hour
  (Wave 2 schedules) -> placed body per NPC (stand position, his asset ref:
  jerome concept art with `rigOwed: true`, pantera `classic` show-rig GLB)
  + dialogue hook point. Default dialogue lines are empty (none file-given
  for jerome/pantera talk); pantera attire-change lines are the two quoted
  in `characters/pantera/show-rig/README.md`. Cutscene/narrative hooks:
  `front_door:first-exit`, `streetlight:broken_streetlight` (line
  "ah, that's better", SHOW-BIBLE 8 via `world.yaml`),
  `pantera:first-meet`, `jerome:first-meet` — triggered, skippable,
  once-only, seen-set persisted in the save slot.
- `src/chimera-wave3/artFit.js` — sharp art path: contain-fit, uniform
  scale capped at 1 (never squeezed, never upscaled past the plate's own
  pixels, letterbox instead of crop/stretch).
- `mspawn-world/scripts/sim.js` — sub-zone proximity sync (walking to
  stoop/streetlight/dumpster/back_fence enters that graph room),
  `state.subzone/npcBodies/dialogue/cutscene/cutsceneStep`, district
  presence, cutscene triggers + 2.5 s/step auto-advance, save extra gains
  `subzone` + `cutscenesSeen`. Light/grade behavior unchanged.
- `mspawn-world/scripts/input.js` + `index.html` — T talks to whoever is
  here, X skips the active cutscene hook (3D); K/L now also in the 2D view.
- `mspawn-world/engine/world2d.js` — draw uses contain-fit (was cover-fit
  crop) with high-quality smoothing; K/L save/load parity on the same slot
  as 3D (`cape-jones:chimera-wave2:slot1`): light/presses/hour shared both
  ways, 2D zone/plate-pos in extra, loading a 3D save lands at that
  district's scene start.

## Gate (headless, honest)
- `node src/chimera-wave3/tests/wave3.test.mjs` — PASS: sub-zone
  resolution, placed bodies/dialogue hooks (no unsourced lines), cutscene
  trigger/skip/once/seen-persistence, contain-fit math + world2d wiring,
  2D<->3D slot parity shape, sim+input wiring headless.
- `node src/chimera-wave2/tests/wave2.test.mjs` — PASS (unchanged).
- `node src/chimera-wave1/tests/roomDistrict.test.mjs` — PASS (unchanged).
- NOT run: `mspawn-world/tools/check_world.mjs` / `check_2d.mjs` (need the
  full tree/assets; this lane worked sparse per instruction). NOT proven:
  in-browser render/play-test either view, NPC mesh spawn on screen,
  contain-fit look on his plates.

## Playable now
Walk living_room -> stoop -> lot sub-zones with room state tracking where
he actually stands; jerome/pantera placed by hour with talk hooks (T);
first-exit/streetlight/first-meet narrative hooks fire once and skip with
X; K/L save/load in both 3D and 2D on one slot; 2D plates contain-fit
sharp, never squeezed/upscaled.

## Exact remaining unused/unfinished (6 named, 0 buildable left in scope)
1. jerome body visual — rig owed after owner approval
   (`characters/jerome/README.md`); placed body + hook are wired, no
   stand-in drawn.
2. pantera body visual spawn in-world + owner eye-check (placed body,
   asset ref and hook wired; mesh not spawned by this wave).
3. Default dialogue lines for jerome/pantera — his words only; hooks
   ready, lines empty. Attire-change lines wired as hook, trigger waits
   on an attire-swap system (none in this world yet).
4. Cutscene step execution layer (camera moves / dialogue UI) — triggers,
   skip, once, seen-persistence and `state.cutsceneStep` hook point wired.
5. Owner play-test in browser, both views (K/L, T/X, contain-fit look).
6. Full-tree gates `check_world.mjs` / `check_2d.mjs` run on a full
   checkout (sparse lane could not).

— Muse Fringe
