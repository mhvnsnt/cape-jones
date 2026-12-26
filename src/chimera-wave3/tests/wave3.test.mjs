// Wave 3 gate — Muse Fringe. Run: node src/chimera-wave3/tests/wave3.test.mjs
// Proves: finer proximity sub-zones, NPC placed bodies + dialogue hooks
// (file-given lines only), skippable once-only cutscene hooks, sharp
// contain-fit art math, 2D<->3D save-slot parity, and sim/input wiring.
// It does NOT prove in-browser rendering, NPC mesh spawn, or owner eye-check.
import assert from 'node:assert';
import fs from 'node:fs';
import { subzoneAt, npcBodiesAt, dialogueFor, CutsceneDirector, CUTSCENES } from '../tuning.js';
import { containFit } from '../artFit.js';
import { saveSlot, loadSlot, createCapeRooms, SAVE_SLOT } from '../../chimera-wave2/capeDefs.js';
import * as sim from '../../../mspawn-world/scripts/sim.js';
import { onInput } from '../../../mspawn-world/scripts/input.js';

// --- sub-zones: walking to a thing enters its room, anchors catch the rest ---
assert.equal(subzoneAt({ x: 0.9, z: 0.2 }).room, 'living_room');       // spawn
assert.equal(subzoneAt({ x: 0, z: 3.6 }).id, 'stoop');
assert.equal(subzoneAt({ x: 0, z: 4.25 }).id, 'curb');
assert.equal(subzoneAt({ x: -5.1, z: 10.4 }).id, 'car_blue');
assert.equal(subzoneAt({ x: 5.3, z: 10.6 }).id, 'car_coral');
assert.equal(subzoneAt({ x: 2.2, z: 10.5 }).room, 'streetlight');
assert.equal(subzoneAt({ x: -9.5, z: 19 }).room, 'dumpster');
assert.equal(subzoneAt({ x: 0, z: 21 }).room, 'back_fence');
assert.equal(subzoneAt({ x: 0.9, z: 10 }).room, 'lot_ground');          // open lot anchor
assert.equal(subzoneAt({ x: -3, z: 2.8 }).room, 'living_room');         // room anchor, no lot leak

// --- NPC placed bodies by hour, dialogue hooks, no invented lines ---
const at20 = npcBodiesAt(20);
assert.deepEqual(at20.map((b) => b.npc).sort(), ['jerome', 'pantera']);
const jerome = at20.find((b) => b.npc === 'jerome');
assert.equal(jerome.room, 'living_room');
assert.ok(jerome.at && jerome.body.src.includes('characters/jerome/'));
assert.equal(jerome.body.rigOwed, true);                                 // honest: rig still owed
assert.deepEqual(jerome.dialogueHook.lines, []);                         // no file-given jerome lines
const pantera = at20.find((b) => b.npc === 'pantera');
assert.equal(pantera.body.attire, 'classic');
assert.deepEqual(pantera.dialogueHook.lines, []);
assert.ok(pantera.dialogueHook.attireChange.lines.length === 2 &&
          pantera.dialogueHook.attireChange.source.includes('pantera'));
assert.deepEqual(npcBodiesAt(12), []);                                   // nobody placed at noon
assert.equal(dialogueFor('jerome', at20).id, 'jerome:talk');
assert.equal(dialogueFor('jerome', []), null);
// every non-empty line in tuning carries a repo source
for (const c of CUTSCENES) for (const st of c.steps)
  if (st.lines?.length) assert.ok(st.source, `${c.id} line without source`);

// --- cutscene hooks: trigger, skip, once, persistence ---
const d = new CutsceneDirector();
assert.equal(d.fire({ type: 'enter-room', room: 'lot_ground' }), null);
assert.equal(d.fire({ type: 'enter-room', room: 'stoop' }).id, 'front_door:first-exit');
assert.equal(d.fire({ type: 'npc-here', npc: 'pantera' }), null);        // one at a time
assert.deepEqual(d.skip(), { ok: true, id: 'front_door:first-exit', how: 'skipped' });
assert.equal(d.fire({ type: 'enter-room', room: 'stoop' }), null);       // once: seen
const d2 = new CutsceneDirector(undefined, d.save());                     // seen survives save
assert.equal(d2.fire({ type: 'enter-room', room: 'stoop' }), null);
assert.equal(d2.fire({ type: 'remote-click', zone: 'lot', light: 'broken_streetlight' }).id,
             'streetlight:broken_streetlight');
assert.equal(d2.advance().ok, true);
assert.equal(d2.advance().how, 'played');

// --- sharp art: contain-fit never squeezes, never upscales ---
for (const [dw, dh] of [[1920, 1080], [800, 1200], [4096, 2160], [640, 480]]) {
  const f = containFit(2048, 1152, dw, dh);
  assert.ok(f.scale <= 1, 'upscaled');
  assert.ok(Math.abs(f.w / f.h - 2048 / 1152) < 1e-9, 'squeezed');
  assert.ok(f.w <= dw && f.h <= dh, 'overflows');
}
assert.equal(containFit(2048, 1152, 4096, 2160).scale, 1);               // capped, letterboxed
const world2d = fs.readFileSync(new URL('../../../mspawn-world/engine/world2d.js', import.meta.url), 'utf8');
assert.ok(world2d.includes('containFit(PLATE_W, PLATE_H, W, H)'), 'world2d not on contain-fit');
assert.ok(!/Math\.max\(W \/ PLATE_W/.test(world2d), 'cover-fit crop still in world2d');

// --- 2D<->3D save parity on the one slot (shape world2d saveGame writes) ---
const store = new Map();
const storage = { getItem: (k) => store.get(k) ?? null, setItem: (k, v) => store.set(k, v) };
const rooms2d = createCapeRooms(); rooms2d.enter('lot_ground');
saveSlot(rooms2d, { view: '2d', zone: 'lot', pos: [900, 905],
  light: { room: 'led_violet', lot: 'broken_streetlight' }, presses: 4, hour: 21 }, storage);
assert.ok(store.has(SAVE_SLOT));
const back = loadSlot(storage);                                          // what 3D loadGame reads
assert.equal(back.system.current, 'lot_ground');
assert.equal(back.extra.light.lot, 'broken_streetlight');
assert.equal(back.extra.presses, 4);
assert.ok(world2d.includes('saveSlot(rooms') && world2d.includes('loadSlot(storage)'),
          'world2d not wired to the shared slot');
const html = fs.readFileSync(new URL('../../../mspawn-world/index.html', import.meta.url), 'utf8');
assert.ok((html.match(/slotKey\('k'\)/g) || []).length === 2, 'K not wired in both views');

// --- sim/input wiring headless (same stub shape as Wave 2 gate) ---
const color = () => ({ lerp() {}, copy() {} });
const world = {
  cfg: { start_light: { room: 'led_violet', lot: 'sodium' },
    grade: { led_violet: 'bulb-purple', sodium: 'bulb-orange', broken_streetlight: 'purple-streetlight' },
    remote: { fade_s: 0.35, room_cycle: ['led_violet', 'red'], lot_cycle: ['sodium', 'broken_streetlight'] },
    grade_door: [2.4, 3.6], grade_strength: { room: 0.75, lot: 1.0 } },
  state: {}, color, zoneOf: (p) => (p.z > 3.0 ? 'lot' : 'room'),
  objects: { cape_jones: { state: { pos: { x: 0.9, z: 0.2 } } } },
};
let clock = 0;
const ctx = { world, now: () => clock };
sim.init(ctx);
assert.deepEqual(world.state.npcBodies.map((b) => b.npc).sort(), ['jerome', 'pantera']);
sim.tick(ctx, 0.016);
assert.equal(world.state.cutscene, 'jerome:first-meet');                  // npc-here trigger
onInput(ctx, { skip: true });
assert.equal(world.state.cutscene, null);                                // X skips
onInput(ctx, { talk: true });
assert.equal(world.state.dialogue.id, 'jerome:talk');                    // T opens hook
world.objects.cape_jones.state.pos = { x: 0, z: 3.6 }; sim.tick(ctx, 0.016);
assert.equal(world.state.room, 'stoop');                                 // proximity room
assert.equal(world.state.subzone, 'stoop');
world.objects.cape_jones.state.pos = { x: -9.5, z: 19 }; sim.tick(ctx, 0.016);
assert.equal(world.state.room, 'dumpster');
assert.deepEqual(world.state.npcsHere, ['pantera']);                     // district presence
sim.onEvent(ctx, 'remote_click', { zone: 'lot' });                       // -> broken_streetlight
assert.equal(world.state.light.lot, 'broken_streetlight');
// save carries subzone + cutscene seen; load restores them
globalThis.localStorage = storage;
onInput(ctx, { save: true });
world.state.subzone = 'living_room'; world.cutscenes.seen.clear();
onInput(ctx, { load: true });
assert.equal(world.state.subzone, 'dumpster');
assert.ok(world.cutscenes.seen.has('jerome:first-meet'));
delete globalThis.localStorage;

console.log('CAPE WAVE3 GATE PASS subzones/npc-bodies/dialogue-hooks/cutscene-skip-once/contain-fit/2d-save-parity/sim+input');
