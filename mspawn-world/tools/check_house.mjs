// No-regress gate for the house front and the room decor (Marq, Dec 18 2026: "We need to build an actual
// front to his house, a front door, windows, like porch lights, stuff around his house, some bushes, stuff
// like that. And actual inner decor to his house as well." ... the open front "would be good for a gag").
//   node mspawn-world/tools/check_house.mjs            (headless, no GPU)
//   node mspawn-world/tools/check_house.mjs --break    (self-test: the door stays shut, the gate must fail)
// It fails when:
//   A. the 3D world loses the house front (wall, door, both windows, both porch lights, bushes, planters,
//      mailbox, roof) or the decor (prints, clock, pillows, coffee-table props, coat rack, shoes, rugs, games)
//   B. he can't walk out of the house through the front door to the lot, or back in (the door must open
//      before he reaches it, he must not be stopped by the wall, and the door must close behind him)
//   C. the porch lights aren't real lights (two point lights, lamp yellow)
//   D. the open-front gag variant stops hiding the house front, or the 2D world loads any of it
//   E. decor leaves the room, floats or sinks (pillows must sit on the sofa seat, props on the coffee table)
//   F. a house or decor color leaves the canon palette (build_house_front.py's CANON table)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

globalThis.__MSPAWN_FS = fs;
const here = path.dirname(fileURLToPath(import.meta.url));
const base = pathToFileURL(path.join(here, '..') + '/').href;
const BREAK = process.argv.includes('--break');
const { createWorld, THREE } = await import(new URL('engine/runtime.js', base).href);
const decodeImage = () => ({ data: new Uint8Array([128, 128, 128, 255]), width: 1, height: 1 });
const fail = [], ok = [];
const need = (c, msg) => (c ? ok : fail).push(msg);

// ---- A + C + E + F: the 3D world
const game = await createWorld({ base, view: '3d', decodeImage });
const { world } = game, H = world.objects.house_front, D = world.objects.room_decor;
need(!!H && !!D, 'A house_front and room_decor load in the 3D world');
if (!H || !D) { report(); }
const hn = new Set(Object.keys(H.nodes)), dn = new Set(Object.keys(D.nodes));
for (const n of ['front_wall_L', 'front_wall_R', 'front_wall_header', 'front_door', 'door_frame', 'window_L', 'window_R',
  'porch_light_L', 'porch_light_R', 'roof', 'gable', 'mailbox', 'planter_L', 'planter_R', 'yard'])
  need(hn.has(n), `A house front has ${n}`);
need([...hn].filter((n) => /^bush_/.test(n)).length >= 4, `A at least 4 bushes (${[...hn].filter((n) => /^bush_/.test(n)).length})`);
for (const n of ['decor_prints', 'decor_clock', 'decor_sofa_soft', 'decor_coffee_table', 'decor_coat_rack', 'decor_shoes',
  'decor_entry_rug', 'decor_ceiling_light', 'decor_games']) need(dn.has(n), `A room decor has ${n}`);

const pl = []; H.node.traverse((o) => { if (o.isPointLight) pl.push(o); });
need(pl.length >= 2 && pl.every((l) => l.color.getHexString().toUpperCase() === 'FFE996' && l.intensity > 0),
  `C two porch point lights in lamp yellow (${pl.length}: ${pl.map((l) => l.color.getHexString()).join(',')})`);

world.scene.updateMatrixWorld(true);
const box = (o) => new THREE.Box3().setFromObject(o);
let outside = [];
D.node.traverse((o) => { if (!o.isMesh) return; const b = box(o);
  if (b.min.x < -3.55 || b.max.x > 3.55 || b.min.z < -3.05 || b.max.z > 3.05 || b.min.y < -0.02 || b.max.y > 3.02) outside.push(o.name); });
need(!outside.length, `E all decor inside the room shell (outside: ${outside.join(',') || 'none'})`);
const lr = world.objects.living_room; let sofa = null, table = null;
lr.node.traverse((o) => { if (o.isMesh && o.name === 'Mesh_loungeDesignSofa') sofa = box(o); });
lr.node.traverse((o) => { if (o.isMesh && /coffee|table/i.test(o.name) && !/side/i.test(o.name)) { const b = box(o); if (b.max.x <= 0.05 && b.min.x > -0.8) table = table ? table.union(b) : b; } });
const soft = box(D.nodes.decor_sofa_soft), props = box(D.nodes.decor_coffee_table);
if (sofa) need(soft.min.y >= 0.2 && soft.min.y <= 0.26 && soft.min.x >= sofa.min.x - 0.02 && soft.max.x <= sofa.max.x + 0.02 &&
  soft.min.z >= sofa.min.z - 0.02 && soft.max.z <= sofa.max.z + 0.02,
  `E pillows + blanket sit on the sofa seat (y ${soft.min.y.toFixed(2)}, x ${soft.min.x.toFixed(2)}..${soft.max.x.toFixed(2)}, z ${soft.min.z.toFixed(2)}..${soft.max.z.toFixed(2)})`);
else need(false, 'E the room still has its sofa (Mesh_loungeDesignSofa)');
need(Math.abs(props.min.y - 0.23) < 0.02 && props.min.x > -0.7 && props.max.x < 0.02 && props.min.z > -0.72 && props.max.z < -0.28,
  `E coffee-table props rest on the table top (y ${props.min.y.toFixed(3)})`);

const py = fs.readFileSync(path.join(here, 'build_house_front.py'), 'utf8');
const canon = new Set((py.match(/CANON\s*=\s*\{[\s\S]*?\n\}/)?.[0].match(/#[0-9A-Fa-f]{6}/g) || []).map((h) => h.toUpperCase()));
need(canon.size >= 10, `F canon palette table found in build_house_front.py (${canon.size} colors)`);
const off = new Set();
for (const o of [H, D]) o.node.traverse((m) => { if (!m.isMesh) return;
  for (const mt of [].concat(m.material)) { const c = '#' + mt.color.getHexString().toUpperCase(); if (!near(c)) off.add(`${mt.name}=${c}`); } });
need(!off.size, `F every house/decor color is a canon color (off: ${[...off].join(' ') || 'none'})`);
function near(hex) {   // glTF stores linear color; three converts back to sRGB, so allow 1-2 units of rounding
  const v = parseInt(hex.slice(1), 16);
  for (const c of canon) { const w = parseInt(c.slice(1), 16);
    if (Math.abs((v >> 16) - (w >> 16)) <= 2 && Math.abs(((v >> 8) & 255) - ((w >> 8) & 255)) <= 2 && Math.abs((v & 255) - (w & 255)) <= 2) return true; }
  return false;
}

// ---- B: he walks out the front door to the lot, and back in
const cj = world.objects.cape_jones.state, door = H.state;
if (BREAK) H.row.door.open_within_m = -1;           // self-test: the door never opens
cj.pos.set(0.95, 0, 0.2);
const walk = (tx, tz, max) => {
  let openAtWall = null, t = 0, minZ = Infinity, maxZ = -Infinity;
  for (; t < max; t += 1 / 30) {
    const dx = tx - cj.pos.x, dz = tz - cj.pos.z, d = Math.hypot(dx, dz);
    if (d < 0.15) break;
    game.input({ move: { x: dx / d, z: dz / d } });
    const before = cj.pos.z; game.step(1 / 30);
    if ((before - 3) * (cj.pos.z - 3) <= 0 && openAtWall == null) openAtWall = door.open;
    minZ = Math.min(minZ, cj.pos.z); maxZ = Math.max(maxZ, cj.pos.z);
  }
  game.input({ move: { x: 0, z: 0 } });
  return { t, openAtWall, at: [cj.pos.x, cj.pos.z] };
};
const out = walk(0.95, 6.0, 10);
need(out.at[1] > 5.7, `B he walks out the front door to the lot (reached z ${out.at[1].toFixed(2)} in ${out.t.toFixed(1)} s)`);
need(out.openAtWall != null && out.openAtWall > 0.8, `B the door is open as he crosses the doorway (${out.openAtWall?.toFixed(2)})`);
for (let i = 0; i < 90; i++) game.step(1 / 30);
need(door.open < 0.1, `B the door closes behind him (${door.open.toFixed(2)})`);
const back = walk(0.95, 0.4, 10);
need(back.at[1] < 0.7, `B he walks back in (reached z ${back.at[1].toFixed(2)})`);

// ---- D: the gag variant and the 2D world
const gag = await createWorld({ base, view: '3d', decodeImage, variant: 'open_front' });
need(!gag.world.objects.house_front && !!gag.world.objects.room_decor, 'D ?variant=open_front hides the house front (decor stays)');
const flat = await createWorld({ base, view: '2d', decodeImage });
need(!flat.world.objects.house_front && !flat.world.objects.room_decor, 'D the 2D world loads no 3D house pieces');

report();
function report() {
  for (const m of ok) console.log('ok   ' + m);
  for (const m of fail) console.log('FAIL ' + m);
  if (BREAK) { if (fail.length) { console.log(`self-test ok: the broken door is caught (${fail.length} fails)`); process.exit(0); }
    console.log('SELF-TEST FAILED: a door that never opens passed'); process.exit(1); }
  if (fail.length) { console.error(`HOUSE CHECK FAILED (${fail.length})`); process.exit(1); }
  console.log(`house ok: ${ok.length} checks`);
  process.exit(0);
}
