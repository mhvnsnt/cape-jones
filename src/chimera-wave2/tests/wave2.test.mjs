// Wave 2 gate — Muse Fringe. Run: node src/chimera-wave2/tests/wave2.test.mjs
// Proves, on his real names only: door transitions, interactables, NPC
// schedule, save/load slot, and the wiring inside the real game entry
// (mspawn-world/scripts/sim.js + input.js) with a headless world stub.
// It does NOT prove in-browser rendering or NPC models (none spawned).
import assert from 'node:assert';
import { capeDefs, createCapeRooms, saveSlot, loadSlot } from '../capeDefs.js';
import * as sim from '../../../mspawn-world/scripts/sim.js';
import { onInput } from '../../../mspawn-world/scripts/input.js';

// --- defs: no demo placeholder names survive ---
const ids = JSON.stringify(capeDefs);
for (const demo of ['harbor', 'uptown', 'dock', 'alley', 'plaza', 'demo-npc', 'notice-board', 'locked-cache'])
  assert.ok(!ids.includes(demo), `demo name ${demo} still present`);

// --- transitions through his rooms ---
const s = createCapeRooms();
assert.equal(s.current, 'living_room');
assert.equal(s.transition('front_door').ok, true);
assert.equal(s.current, 'stoop');
assert.equal(s.interact('mailbox').ok, true);
assert.equal(s.transition('stoop-to-lot_ground').ok, true);
assert.equal(s.transition('lot_ground-to-dumpster').ok, true);
assert.equal(s.interact('dumpster').ok, true);
assert.equal(s.interact('dumpster').ok, false); // once
assert.equal(s.interact('LEDRemote').ok, false); // not here
assert.equal(s.transition('dumpster-to-lot_ground').ok, true);
assert.equal(s.transition('lot_ground-to-back_fence').ok, true);

// --- schedule on his cast ---
assert.deepEqual(s.npcsAt(21, 'living_room'), ['jerome']);
assert.deepEqual(s.npcsAt(21, 'lot_ground'), ['pantera']);
assert.deepEqual(s.npcsAt(2, 'back_fence'), ['pantera']);
assert.deepEqual(s.npcsAt(12, 'living_room'), []);

// --- save/load slot roundtrip ---
const store = new Map();
const storage = { getItem: (k) => store.get(k) ?? null, setItem: (k, v) => store.set(k, v) };
assert.equal(loadSlot(storage).ok, false); // empty slot
assert.equal(saveSlot(s, { presses: 3 }, storage).ok, true);
const back = loadSlot(storage);
assert.equal(back.ok, true);
assert.equal(back.system.current, 'back_fence');
assert.equal(back.system.interactables.get('dumpster').used, 1);
assert.equal(back.extra.presses, 3);

// --- real entry wiring: sim.init/tick/onEvent + input save/load ---
const color = () => ({ lerp() {}, copy() {} });
const world = {
  cfg: {
    start_light: { room: 'led_violet', lot: 'sodium' },
    grade: { led_violet: 'bulb-purple', sodium: 'bulb-orange' },
    remote: { fade_s: 0.35, room_cycle: ['led_violet', 'red'], lot_cycle: ['broken_streetlight', 'sodium'] },
    grade_door: [2.4, 3.6], grade_strength: { room: 0.75, lot: 1.0 },
  },
  state: {}, color,
  zoneOf: (p) => (p.z > 3.0 ? 'lot' : 'room'),
  objects: { cape_jones: { state: { pos: { x: 0.9, z: 0.2 } } } },
};
let clock = 0;
const ctx = { world, now: () => clock };
sim.init(ctx);
assert.equal(world.state.room, 'living_room');
assert.deepEqual(world.state.npcsHere, ['jerome']); // hour 20, living_room
sim.onEvent(ctx, 'remote_click', { zone: 'room' });
assert.equal(world.state.light.room, 'red'); // existing mechanic unchanged
assert.equal(world.rooms.interactables.get('LEDRemote').used, 1);
world.objects.cape_jones.state.pos.z = 10; // walk out through front_door to the lot
sim.tick(ctx, 0.016);
assert.equal(world.state.room, 'lot_ground');
assert.deepEqual(world.state.npcsHere, ['pantera']);
sim.onEvent(ctx, 'remote_click', { zone: 'lot' });
assert.equal(world.rooms.interactables.get('streetlight').used, 1);
// save via input path, mutate, load via input path
globalThis.localStorage = storage;
onInput(ctx, { save: true });
world.state.light.lot = 'sodium'; world.state.presses = 99;
world.rooms.enter('living_room');
onInput(ctx, { load: true });
assert.equal(world.state.room, 'lot_ground');
assert.equal(world.state.light.lot, 'broken_streetlight');
assert.notEqual(world.state.presses, 99);
delete globalThis.localStorage;

console.log('CAPE WAVE2 GATE PASS real-names transitions/interactables/schedule/save-load-slot/sim+input wiring');
