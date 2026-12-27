// Pantera spawn gate (Dec 26 eye-check, Muse Fringe): the classic show-rig GLB
// is wired into the 3D world at the Wave 3 placed body, on grounded clips.
// 'Idle' (traveling, floats) and 'Walk'/'Run' (static T-poses) must not return.
import fs from 'node:fs';
import assert from 'node:assert';
const root = new URL('../../../', import.meta.url);
const read = (p) => fs.readFileSync(new URL(p, root), 'utf8');
const world = read('mspawn-world/world.yaml');
assert.match(world, /^\s+- pantera$/m, 'pantera in world objects');
const row = read('mspawn-world/objects/pantera.yaml');
assert.match(row, /src: \.\.\/characters\/pantera\/show-rig\/glb\/classic\.glb/);
assert.match(row, /clips: \{idle: neutral, walk: walk\}/, 'grounded clips only');
assert.match(row, /views: \['3d'\]/, '3D only, 2D view stays 2D rig/plates');
const script = read('mspawn-world/scripts/objects/pantera.js');
assert.match(script, /npcBodies/, 'spawn follows Wave 3 placed body');
assert.match(script, /facing = Math\.atan2\(dx, dz\)/, 'facing == velocity');
// The named clips exist in his GLB (header JSON only, no mesh decode).
const glb = fs.readFileSync(new URL('characters/pantera/show-rig/glb/classic.glb', root));
const jsonLen = glb.readUInt32LE(12);
const gltf = JSON.parse(glb.subarray(20, 20 + jsonLen).toString('utf8'));
const names = gltf.animations.map((a) => a.name);
for (const n of ['neutral', 'walk']) assert.ok(names.includes(n), `clip ${n} in classic.glb`);
console.log('PANTERA SPAWN GATE PASS world row + grounded clips + placed-body spawn');
