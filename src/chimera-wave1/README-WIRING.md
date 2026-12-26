# Chimera Wave 1 — Cape Jones room/district system — Muse Fringe (Dec 26)

Original code only. No commercial retail assets/code/art/audio downloaded,
decrypted, extracted, copied or uploaded. His material/look untouched,
zero deletions, additive only.

- `rooms/roomDistrict.js` — rooms, doors/transitions, interactables
  (once/repeat, room-gated), NPC schedule hooks (`npcsAt(hour)`),
  district unlock state, save/load JSON.
- `tests/roomDistrict.test.mjs` — gate: `node src/chimera-wave1/tests/roomDistrict.test.mjs`
  (import adjusted `../src/rooms/` -> `../rooms/` for this in-repo path;
  staged original was `src/rooms/roomDistrict.js` + `tests/roomDistrict.test.mjs`).

Demo defs (`demoDefs`: harbor/uptown/dock/alley/plaza) are placeholders to
remap to his existing room/district names — do not rename his material to
fit the demo.

Remains: remap demo defs to his names, in-engine wiring, play-test.

— Muse Fringe
