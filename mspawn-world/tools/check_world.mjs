// Still-works check for the M Spawn world: every object row is well formed and points
// at files that exist, every color the remote can pick is defined, and the scripts load.
//   node mspawn-world/tools/check_world.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { load } from '../vendor/js-yaml/js-yaml.mjs';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const fail = [];
const need = (ok, msg) => { if (!ok) fail.push(msg); };
const w = load(fs.readFileSync(path.join(root, 'world.yaml'), 'utf8'));
const KINDS = ['box', 'group', 'repeat', 'sky', 'model'], BODIES = ['static', 'dynamic', 'character', 'none'];
for (const id of w.objects) {
  const f = path.join(root, 'objects', id + '.yaml');
  if (!fs.existsSync(f)) { fail.push(`objects/${id}.yaml missing`); continue; }
  const r = load(fs.readFileSync(f, 'utf8'));
  need(r.id === id, `${id}: id is ${r.id}`);
  need(KINDS.includes(r.kind), `${id}: kind ${r.kind}`);
  need(BODIES.includes(r.body), `${id}: body ${r.body}`);
  if (r.src) need(fs.existsSync(path.join(root, r.src)), `${id}: src ${r.src} missing`);
  if (r.script) need(fs.existsSync(path.join(root, r.script)), `${id}: script ${r.script} missing`);
}
for (const k of [...w.remote.room_cycle, ...w.remote.lot_cycle, w.start_light.room, w.start_light.lot])
  need(/^#[0-9A-Fa-f]{6}$/.test(w.colors[k] || ''), `color ${k} not defined`);
need(w.colors.led_violet.toUpperCase() === '#731AE5', 'LED violet must stay canon #731AE5');
need(w.colors.broken_streetlight.toUpperCase() === '#A448A4', 'broken-streetlight purple must stay canon #A448A4');
for (const s of ['scripts/sim.js', 'scripts/input.js']) need(fs.existsSync(path.join(root, s)), `${s} missing`);
const cj = load(fs.readFileSync(path.join(root, 'objects/cape_jones.yaml'), 'utf8'));
const glb = fs.readFileSync(path.join(root, cj.src));
const j = JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)).toString());
const anims = (j.animations || []).map((a) => a.name);
for (const k of Object.values(cj.clips)) need(anims.includes(k), `${cj.src} has no clip ${k}: ${anims}`);
need((j.skins || []).length >= 1, `${cj.src} should be skinned`);
if (cj.cloth) need(fs.existsSync(path.join(root, cj.cloth)), `cloth spec ${cj.cloth} missing`);
if (fail.length) { console.error('WORLD CHECK FAILED\n- ' + fail.join('\n- ')); process.exit(1); }
console.log(`world ok: ${w.objects.length} objects, ${anims.length} clips, remote colors ok`);
