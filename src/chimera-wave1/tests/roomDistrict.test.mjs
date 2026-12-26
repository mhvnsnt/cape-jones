import assert from 'node:assert';
import {RoomDistrictSystem,demoDefs} from '../rooms/roomDistrict.js';
const s=new RoomDistrictSystem(demoDefs);
assert.equal(s.enter('dock').ok,true);
assert.deepEqual(s.npcsAt(9),['demo-npc']);
assert.equal(s.interact('notice-board').ok,true);
assert.equal(s.transition('dock-to-alley').ok,true);
assert.equal(s.interact('locked-cache').ok,true);
assert.equal(s.interact('locked-cache').ok,false); // once
assert.equal(s.transition('alley-to-plaza').ok,false); // uptown locked
s.unlockDistrict('uptown');
assert.equal(s.transition('alley-to-plaza').ok,true);
const restored=RoomDistrictSystem.load(s.save(),demoDefs);
assert.equal(restored.current,'plaza');
assert.equal(restored.districts.get('uptown').unlocked,true);
console.log('CAPE GATE PASS rooms/doors/interactables/schedule/unlock/save-load');
