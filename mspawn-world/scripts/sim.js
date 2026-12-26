// Global rules, run once per tick after every object's update.
// The light state lives here: which canon color each zone is set to, and the
// color each zone is showing right now (the LED fade).
// Wave 2 (Muse Fringe, Dec 26): room/district system wired in on his real
// room/zone/NPC names (src/chimera-wave2/capeDefs.js) — transitions sync to
// where he walks, remote presses register as interactables, NPC schedule
// presence is tracked, K/L save/load the slot. Light behavior unchanged.
import { createCapeRooms, zoneRoom, saveSlot, loadSlot } from '../../src/chimera-wave2/capeDefs.js';
// Wave 3 (Muse Fringe, Dec 26): finer proximity sub-zones, NPC placed bodies
// + dialogue hooks, skippable cutscene hooks (src/chimera-wave3/tuning.js).
import { subzoneAt, npcBodiesAt, dialogueFor, CutsceneDirector } from '../../src/chimera-wave3/tuning.js';

export function init(ctx) {
  const { world } = ctx, s = world.state, c = world.cfg;
  s.input = { move: { x: 0, z: 0 }, press: false };
  s.light = { ...c.start_light };                         // names from world.yaml colors
  s.show = { room: world.color(s.light.room), lot: world.color(s.light.lot), remote: world.color(s.light.room) };
  s.presses = 0;
  // grade weights per zone (names from world.yaml grade:), faded like the LEDs
  s.gradeW = { room: { [c.grade[s.light.room]]: 1 }, lot: { [c.grade[s.light.lot]]: 1 } };
  s.grade = {};
  // Wave 2 rooms: current room, schedule presence, save/load slot.
  world.rooms = createCapeRooms();
  s.room = world.rooms.current;
  s.hour = 20;                       // the world is at night (world.yaml/README)
  s.npcsHere = world.rooms.npcsAt(s.hour);
  s.subzone = 'living_room';
  s.npcBodies = npcBodiesAt(s.hour);       // placed bodies for who is present
  s.dialogue = null;                       // last dialogue hook opened
  world.cutscenes = new CutsceneDirector();
  s.cutscene = null; s.cutsceneStep = null;
  world.talk = (npc) => (s.dialogue = dialogueFor(npc, s.npcBodies));
  world.skipCutscene = () => { const r = world.cutscenes.skip(); s.cutscene = null; s.cutsceneStep = null; return r; };
  world.saveGame = (storage) => saveSlot(world.rooms,
    { light: { ...s.light }, presses: s.presses, hour: s.hour, subzone: s.subzone,
      cutscenesSeen: world.cutscenes.save() }, storage);
  world.loadGame = (storage) => {
    const r = loadSlot(storage);
    if (!r.ok) return r;
    world.rooms = r.system;
    if (r.extra.light) s.light = { ...r.extra.light };
    if (Number.isFinite(r.extra.presses)) s.presses = r.extra.presses;
    if (Number.isFinite(r.extra.hour)) s.hour = r.extra.hour;
    s.room = world.rooms.current;
    if (r.extra.subzone) s.subzone = r.extra.subzone;
    world.cutscenes = new CutsceneDirector(undefined, r.extra.cutscenesSeen || []);
    s.cutscene = null;
    s.npcBodies = npcBodiesAt(s.hour);
    s.npcsHere = world.rooms.npcsAt(s.hour);
    return { ok: true, room: s.room };
  };
}

export function onEvent(ctx, name, data) {
  if (name !== 'remote_click') return;
  const { world } = ctx, s = world.state, r = world.cfg.remote;
  const cycle = r[data.zone + '_cycle'];
  const i = cycle.indexOf(s.light[data.zone]);
  s.light[data.zone] = cycle[(i + 1) % cycle.length];     // not in the cycle yet = its first color
  s.presses += 1;
  // Wave 2: the press is also an interactable use in the room he stands in.
  if (world.rooms) world.rooms.interact(data.zone === 'room' ? 'LEDRemote' : 'streetlight');
  // Wave 3: narrative hook on the canon streetlight beat (skippable).
  if (world.cutscenes) {
    const started = world.cutscenes.fire({ type: 'remote-click', zone: data.zone, light: s.light[data.zone] });
    if (started) s.cutscene = started.id;
  }
}

export function tick(ctx, dt) {
  const { world } = ctx, s = world.state;
  // Wave 2: walking across the front_door line is a room transition; the
  // clock advances the NPC schedule. Guarded so headless stubs still tick.
  if (world.rooms && world.objects.cape_jones?.state?.pos) {
    // Wave 3: finer proximity sync — sub-zone decides the graph room, so
    // stoop/streetlight/dumpster/back_fence are entered by walking to them,
    // not just room<->lot. Falls back to the Wave 2 zone anchor.
    const pos = world.objects.cape_jones.state.pos;
    const sub = subzoneAt(pos);
    const want = sub?.room || zoneRoom[world.zoneOf(pos)];
    if (sub) s.subzone = sub.id;
    if (want && world.rooms.current !== want) {
      world.rooms.enter(want);
      const started = world.cutscenes?.fire({ type: 'enter-room', room: want });
      if (started) s.cutscene = started.id;
    }
    s.room = world.rooms.current;
    s.hour = (20 + ctx.now() / 3600) % 24;
    s.npcBodies = npcBodiesAt(s.hour);
    // Present = standing in this district (a sub-zone room still counts).
    const district = world.rooms.rooms.get(s.room)?.district;
    s.npcsHere = s.npcBodies
      .filter((b) => world.rooms.rooms.get(b.room)?.district === district)
      .map((b) => b.npc);
    if (world.cutscenes?.active) {           // hooks play through; X skips
      s.cutsceneT = (s.cutsceneT || 0) + dt;
      if (s.cutsceneT >= 2.5) { s.cutsceneT = 0; if (world.cutscenes.advance().how) { s.cutscene = null; s.cutsceneStep = null; } }
    }
    s.cutsceneStep = world.cutscenes?.active?.steps[world.cutscenes.step] ?? null;
    for (const npc of s.npcsHere) {
      const started = world.cutscenes?.fire({ type: 'npc-here', npc });
      if (started) { s.cutscene = started.id; break; }
    }
  }
  const k = 1 - Math.exp(-dt / Math.max(1e-3, world.cfg.remote.fade_s / 3));
  for (const z of ['room', 'lot']) s.show[z].lerp(world.color(s.light[z]), k);
  s.show.remote.copy(s.show[world.zoneOf(world.objects.cape_jones.state.pos)]);
  // whole-frame grade: the zone he's in, crossing over at the door
  const c = world.cfg, [z0, z1] = c.grade_door, pz = world.objects.cape_jones.state.pos.z;
  const t = Math.min(1, Math.max(0, (pz - z0) / (z1 - z0))), lotW = t * t * (3 - 2 * t);
  s.zoneMix = lotW;
  const out = {};
  for (const z of ['room', 'lot']) {
    const W = s.gradeW[z], want = c.grade[s.light[z]];
    if (!(want in W)) W[want] = 0;
    for (const n of Object.keys(W)) { W[n] += ((n === want ? 1 : 0) - W[n]) * k; if (W[n] < 1e-4 && n !== want) delete W[n]; }
    const zw = (z === 'lot' ? lotW : 1 - lotW) * c.grade_strength[z];
    for (const [n, w] of Object.entries(W)) out[n] = (out[n] || 0) + w * zw;
  }
  s.grade = out;
}
