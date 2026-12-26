// Cape Jones Wave 2 — demoDefs remapped to his real names. Muse Fringe, Dec 26.
// Every id below is file-given in this repo, nothing invented:
//   districts room/lot        mspawn-world/world.yaml zones
//   rooms living_room/stoop/lot_ground/dumpster/streetlight/back_fence
//                             mspawn-world/objects/*.yaml ids + world.yaml objects
//   door front_door           mspawn-world/objects/house_front.yaml door.node
//   LEDRemote                 mspawn-world/objects/living_room.yaml hide list
//   mailbox                   mspawn-world/objects/house_front.yaml fade list
//   jerome / pantera          characters/jerome/, characters/pantera/
// Original code only; no commercial assets/code. His material untouched.
import { RoomDistrictSystem } from '../chimera-wave1/rooms/roomDistrict.js';

export const capeDefs = {
  // Both zones are walkable in the shipped world, so both start unlocked.
  districts: [{ id: 'room', unlocked: true }, { id: 'lot', unlocked: true }],
  rooms: [
    { id: 'living_room', district: 'room', doors: [{ id: 'front_door', to: 'stoop' }] },
    { id: 'stoop', district: 'lot', doors: [
      { id: 'stoop-to-living_room', to: 'living_room' },
      { id: 'stoop-to-lot_ground', to: 'lot_ground' }] },
    { id: 'lot_ground', district: 'lot', doors: [
      { id: 'lot_ground-to-stoop', to: 'stoop' },
      { id: 'lot_ground-to-streetlight', to: 'streetlight' },
      { id: 'lot_ground-to-dumpster', to: 'dumpster' },
      { id: 'lot_ground-to-back_fence', to: 'back_fence' }] },
    { id: 'streetlight', district: 'lot', doors: [{ id: 'streetlight-to-lot_ground', to: 'lot_ground' }] },
    { id: 'dumpster', district: 'lot', doors: [{ id: 'dumpster-to-lot_ground', to: 'lot_ground' }] },
    { id: 'back_fence', district: 'lot', doors: [{ id: 'back_fence-to-lot_ground', to: 'lot_ground' }] },
  ],
  interactables: [
    // The real first mechanic: Space/E remote press (scripts/sim.js remote_click).
    { id: 'LEDRemote', room: 'living_room', effect: 'remote_click' },
    { id: 'streetlight', room: 'lot_ground', effect: 'remote_click' }, // pressed from anywhere in the lot
    { id: 'mailbox', room: 'stoop', effect: 'check-mailbox' },
    { id: 'dumpster', room: 'dumpster', once: true, effect: 'search-dumpster' },
  ],
  // Schedule hooks only: no NPC model is spawned by this wave (jerome rig is
  // still owed per characters/jerome/README.md). npcsAt() drives presence data.
  schedules: [
    { npc: 'jerome', room: 'living_room', from: 18, to: 23 },
    { npc: 'jerome', room: 'stoop', from: 23, to: 24 },
    { npc: 'pantera', room: 'lot_ground', from: 20, to: 24 },
    { npc: 'pantera', room: 'back_fence', from: 0, to: 4 },
  ],
};

// Zone (world.yaml) -> anchor room, for syncing the system to where he walks.
export const zoneRoom = { room: 'living_room', lot: 'lot_ground' };
export const SAVE_SLOT = 'cape-jones:chimera-wave2:slot1';

export function createCapeRooms() {
  const s = new RoomDistrictSystem(capeDefs);
  s.enter('living_room'); // world.yaml spawn is inside the room zone
  return s;
}

// Save/load slot over any localStorage-shaped store (browser localStorage in
// game, an in-memory stub in the gate). Extra game state rides alongside.
export function saveSlot(system, extra = {}, storage = globalThis.localStorage) {
  if (!storage) return { ok: false, reason: 'no-storage' };
  storage.setItem(SAVE_SLOT, JSON.stringify({ rooms: system.save(), extra }));
  return { ok: true, slot: SAVE_SLOT };
}
export function loadSlot(storage = globalThis.localStorage) {
  if (!storage) return { ok: false, reason: 'no-storage' };
  const raw = storage.getItem(SAVE_SLOT);
  if (!raw) return { ok: false, reason: 'empty-slot' };
  const d = JSON.parse(raw);
  return { ok: true, system: RoomDistrictSystem.load(d.rooms, capeDefs), extra: d.extra || {} };
}
