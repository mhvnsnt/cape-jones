// Cape Jones Wave 3 tuning — Muse Fringe, Dec 26.
// NPC placed bodies + dialogue hooks, finer proximity sub-zones, and
// skippable cutscene/narrative hooks, on his file-given names/material only.
// Original code only; no commercial assets/code. No invented dialogue/lore:
// the only lines below are quoted from files in this repo, with sources.
// Body asset refs are his material; this module places bodies in state —
// it does not spawn a mesh or a flat stand-in (jerome rig is still owed per
// characters/jerome/README.md, pantera visual spawn needs owner eye-check).
import { capeDefs } from '../chimera-wave2/capeDefs.js';

// --- finer proximity sub-zones -------------------------------------------
// Centres are the object positions in mspawn-world/objects/*.yaml and the
// zone rects in mspawn-world/world.yaml (room x±3.5 z-3..3, lot z3..22).
// `room` is the Wave 2 graph room the sub-zone syncs to.
export const SUBZONES = [
  { id: 'living_room:front_door', room: 'living_room', at: { x: 0.95, z: 2.6 }, radius: 1.4 }, // front_door node, house_front.yaml door
  { id: 'living_room:room_decor', room: 'living_room', at: { x: -2.2, z: -1.2 }, radius: 1.8 }, // room_decor object
  { id: 'living_room', room: 'living_room', at: { x: 0, z: 0 }, radius: 99 },
  { id: 'stoop', room: 'stoop', at: { x: 0, z: 3.6 }, radius: 1.1 },        // stoop pos [0,-0.03,3.6]
  { id: 'curb', room: 'lot_ground', at: { x: 0, z: 4.25 }, radius: 0.55 },  // curb pos [0,0.06,4.25]
  { id: 'car_blue', room: 'lot_ground', at: { x: -5.1, z: 10.4 }, radius: 2.4 },
  { id: 'car_coral', room: 'lot_ground', at: { x: 5.3, z: 10.6 }, radius: 2.4 },
  { id: 'streetlight', room: 'streetlight', at: { x: 2.2, z: 10.5 }, radius: 1.2 },
  { id: 'dumpster', room: 'dumpster', at: { x: -9.5, z: 19.0 }, radius: 2.2 },
  { id: 'back_fence', room: 'back_fence', at: { x: 0, z: 21.2 }, radius: 1.6 }, // fence at z22, stand in front of it
  { id: 'lot_ground', room: 'lot_ground', at: { x: 0, z: 12.5 }, radius: 99 },
];

// Nearest sub-zone within its radius; the two radius-99 anchors are the
// fallbacks, so every walkable position resolves to exactly one sub-zone.
export function subzoneAt(pos) {
  const zone = pos.z > 3.0 ? 'lot' : 'room'; // world.yaml zones / runtime zoneOf
  let best = null, bestD = Infinity;
  for (const s of SUBZONES) {
    if ((s.room === 'living_room') !== (zone === 'room')) continue;
    const d = Math.hypot(pos.x - s.at.x, pos.z - s.at.z);
    if (d <= s.radius && d < bestD) { best = s; bestD = d; }
  }
  return best;
}

// --- NPC placed bodies + dialogue hooks ----------------------------------
// Presence-by-hour (Wave 2 schedules) -> a placed body per present NPC:
// where he stands, which of his assets is the body, and the dialogue hook
// point. Lines only where a repo file gives them; otherwise lines: [] and
// the hook is a named point waiting on his words, never invented ones.
export const NPC_BODIES = {
  jerome: {
    // Rig owed (characters/jerome/README.md: "Rig owed: cut-from-concept
    // parts + pivots after owner approval") — body ref is his concept art.
    body: { kind: 'concept', src: 'characters/jerome/concept/jerome-front-v1.png', rigOwed: true },
    stands: { living_room: { x: -1.6, z: 0.6 }, stoop: { x: 1.2, z: 3.6 } },
    dialogue: { id: 'jerome:talk', lines: [], source: null },
  },
  pantera: {
    // His real 3D show rig, default attire classic (characters/pantera/
    // show-rig/README.md). Placed in state; visual spawn is owner-eye work.
    body: { kind: 'model', src: 'characters/pantera/show-rig/glb/classic.glb', attire: 'classic' },
    stands: { lot_ground: { x: 1.2, z: 11.4 }, back_fence: { x: -2.0, z: 20.6 } },
    dialogue: {
      id: 'pantera:talk', lines: [], source: null,
      // File-given only, for the attire-change story device in that README.
      attireChange: {
        id: 'pantera:attire-change',
        lines: ['hey man, you look different', 'shit, I changed clothes'],
        source: 'characters/pantera/show-rig/README.md',
      },
    },
  },
};

export function npcBodiesAt(hour, schedules = capeDefs.schedules) {
  return schedules
    .filter((s) => hour >= s.from && hour < s.to)
    .map((s) => {
      const def = NPC_BODIES[s.npc];
      return {
        npc: s.npc, room: s.room,
        at: def?.stands[s.room] ?? null,
        body: def?.body ?? null,
        dialogueHook: def?.dialogue ?? null,
      };
    });
}

// Talk hook for an NPC standing in the same graph room; null if absent.
export function dialogueFor(npc, bodies) {
  const b = bodies.find((x) => x.npc === npc);
  return b ? { npc, room: b.room, ...b.dialogueHook } : null;
}

// --- cutscene / narrative hooks (skippable, triggered) --------------------
// Hook points only: each step names an existing room/interactable/NPC/line
// source. Nothing here writes story; a trigger fires the hook, skip() ends
// it, and seen ids persist in the save slot so it never replays unasked.
export const CUTSCENES = [
  {
    id: 'front_door:first-exit', trigger: { type: 'enter-room', room: 'stoop' }, once: true,
    steps: [{ hook: 'camera', at: 'front_door' }, { hook: 'room', at: 'stoop' }],
  },
  {
    // The streetlight fix is his canon beat: broken_streetlight purple,
    // "ah, that's better" (SHOW-BIBLE 8, quoted in mspawn-world/world.yaml).
    id: 'streetlight:broken_streetlight', trigger: { type: 'remote-click', zone: 'lot', light: 'broken_streetlight' }, once: true,
    steps: [{ hook: 'camera', at: 'streetlight' },
            { hook: 'line', lines: ["ah, that's better"], source: 'mspawn-world/world.yaml (SHOW-BIBLE 8)' }],
  },
  {
    id: 'pantera:first-meet', trigger: { type: 'npc-here', npc: 'pantera' }, once: true,
    steps: [{ hook: 'camera', at: 'pantera' }, { hook: 'dialogue', at: 'pantera:talk' }],
  },
  {
    id: 'jerome:first-meet', trigger: { type: 'npc-here', npc: 'jerome' }, once: true,
    steps: [{ hook: 'camera', at: 'jerome' }, { hook: 'dialogue', at: 'jerome:talk' }],
  },
];

export class CutsceneDirector {
  constructor(defs = CUTSCENES, seen = []) {
    this.defs = defs; this.seen = new Set(seen); this.active = null; this.step = 0; this.log = [];
  }
  // Returns the cutscene started by this event, or null. Event shapes:
  // {type:'enter-room',room} {type:'remote-click',zone,light} {type:'npc-here',npc}
  fire(event) {
    if (this.active) return null;
    const def = this.defs.find((d) => !this.seen.has(d.id) &&
      Object.entries(d.trigger).every(([k, v]) => event[k] === v));
    if (!def) return null;
    this.active = def; this.step = 0;
    this.log.push({ type: 'cutscene-start', id: def.id });
    return def;
  }
  advance() {
    if (!this.active) return { ok: false, reason: 'none-active' };
    this.step++;
    if (this.step >= this.active.steps.length) return this.finish('played');
    return { ok: true, step: this.active.steps[this.step] };
  }
  skip() { return this.active ? this.finish('skipped') : { ok: false, reason: 'none-active' }; }
  finish(how) {
    const id = this.active.id;
    if (this.active.once) this.seen.add(id);
    this.active = null; this.step = 0;
    this.log.push({ type: 'cutscene-end', id, how });
    return { ok: true, id, how };
  }
  save() { return [...this.seen]; }
}
