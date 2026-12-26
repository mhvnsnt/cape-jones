# Chimera Wave 2 — Cape Jones wiring — Muse Fringe (Dec 26)

Original code only. No commercial retail assets/code/art/audio downloaded,
decrypted, extracted, copied or uploaded. His material/look untouched,
zero deletions, additive only. Repo-side only (no Spawn/Savi).

## What changed
- `src/chimera-wave2/capeDefs.js` — Wave 1 `demoDefs` remapped to his real
  file-given names: districts `room`/`lot` (world.yaml zones); rooms
  `living_room`/`stoop`/`lot_ground`/`streetlight`/`dumpster`/`back_fence`
  (mspawn-world/objects ids); door `front_door` (house_front.yaml);
  interactables `LEDRemote` (living_room.yaml), `streetlight`, `mailbox`
  (house_front.yaml), `dumpster` (once); schedules `jerome`/`pantera`
  (characters/). Save/load slot helpers (localStorage-shaped store).
- `mspawn-world/scripts/sim.js` — wired into the real game entry: rooms
  created at init (`world.rooms`, spawn = living_room), walking room<->lot
  is a transition, `remote_click` registers LEDRemote/streetlight use,
  clock drives `state.hour`/`state.npcsHere`, `world.saveGame/loadGame`.
  Light/grade behavior unchanged.
- `mspawn-world/scripts/input.js` + `mspawn-world/index.html` — K saves the
  slot, L loads it (3D view; 2D view unwired, no-op there).

## Gate (headless, honest)
- `node src/chimera-wave2/tests/wave2.test.mjs` — PASS: no demo names left,
  front_door/stoop/lot/dumpster/back_fence transitions, mailbox/dumpster
  (once)/LEDRemote interactables, jerome/pantera schedule, save/load slot
  roundtrip, and sim+input wiring against a headless world stub.
- `node src/chimera-wave1/tests/roomDistrict.test.mjs` — PASS (unchanged).
- `node mspawn-world/tools/check_world.mjs` — PASS: 15 objects, 6 clips,
  remote colors ok.
- NOT proven: in-browser render/play-test, NPC models in-world (schedule is
  presence data only; jerome rig still owed per characters/jerome/README.md),
  2D-view save/load, finer-than-zone room sync (stoop/dumpster/etc. are
  graph rooms; walk sync anchors room=living_room, lot=lot_ground).

## Playable vs remains
Playable now (existing world, plus): walk living_room -> lot with room
state tracked, remote presses counted as interactables, NPC presence by
hour in state, K/L save/load of room+light+presses+hour.
Remains: owner play-test, NPC bodies/dialogue, per-object proximity rooms,
2D wiring, more districts/rooms as his world grows.

— Muse Fringe
