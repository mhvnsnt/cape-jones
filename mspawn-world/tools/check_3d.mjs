// 3D gate for Cape Jones (Marq, Dec 14: "he's only folding at the elbows ... stiff Roblox ...
// the cape is like a bunch of flat Lego pieces"). Fails the build if any of that comes back.
//   node mspawn-world/tools/check_3d.mjs
// Runs the real world headless (same runtime, rig, clips, cloth as the page), scripts a take
// (idle, walk, turn, stop, remote press) and measures:
//   A full rig: the GLB carries the full deform skeleton (pelvis, spine_1, spine_2, chest, neck,
//     head, clavicles, upper arms, forearms, hands, thighs, shins, feet), >= 45 joints.
//   B real motion: during the walk, clavicles, upper arms, spine, chest, hips and thighs all
//     rotate past a floor; during the press, the right clavicle and upper arm do too.
//     Elbow-only motion (upper arm locked) fails here.
//   C no H arms: standing, each upper arm points down (shoulder above elbow, mostly vertical),
//     and the skinned forearm/upper-arm mesh sits on its bones (the Nov 10 arm-chain defect
//     put the mesh one joint off the bones).
//   D no hand-posed bones: the character script never writes a bone rotation.
//   E cloth cape: a real cloth mesh (thousands of verts, smooth normals), collar rows stay on
//     the collar, hem stays down (no ride-up), no body penetration, no over-stretch, and the
//     cape actually moves when he walks and turns.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

globalThis.__MSPAWN_FS = fs;
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.join(here, '..');
const base = pathToFileURL(root + '/').href;
const { createWorld, THREE } = await import(base + 'engine/runtime.js');
const fail = [], info = [];
const need = (ok, msg) => { (ok ? info : fail).push(msg); };

// D: static scan of the character script
const src = fs.readFileSync(path.join(root, 'scripts/objects/cape_jones.js'), 'utf8').replace(/\/\/.*$/gm, '');
need(!/quaternion|setFromAxisAngle|rotateOn|rotateX|rotateY|rotateZ|rotWorld|\.rotation\.(x|z)\b/.test(src.replace(/self\.node\.rotation\.y/g, '')),
  'D character script writes no bone rotations (all motion from clips)');

const game = await createWorld({ base, view: '3d', decodeImage: () => ({ data: new Uint8Array([128, 128, 128, 255]), width: 1, height: 1 }) });
const cj = game.world.objects.cape_jones, N = cj.nodes, cape = cj.cape;

// A: full skeleton
const FULL = ['pelvis', 'spine_1', 'spine_2', 'chest', 'neck_1', 'head', 'clavicle_L', 'clavicle_R', 'upperarm_L', 'upperarm_R',
  'forearm_L', 'forearm_R', 'hand_L', 'hand_R', 'thigh_L', 'thigh_R', 'shin_L', 'shin_R', 'foot_L', 'foot_R'];
let body = null; cj.gltf.scene.traverse((o) => { if (o.isSkinnedMesh && o.name !== cape.spec.mesh && !body) body = o; });
const bones = body.skeleton.bones.map((b) => b.name);
need(FULL.every((b) => bones.includes(b)) && bones.length >= 45, `A full deform skeleton: ${bones.length} joints, missing [${FULL.filter((b) => !bones.includes(b))}]`);

// helpers
const W = (b) => new THREE.Vector3().setFromMatrixPosition(N[b].matrixWorld);
const track = {};
const sample = (tag) => { for (const b of FULL) (track[tag] ??= {})[b] ??= []; for (const b of FULL) track[tag][b].push(N[b].quaternion.clone()); };
const range = (qs) => { let m = 0; for (const a of qs) for (const b of qs) m = Math.max(m, a.angleTo(b)); return m * 180 / Math.PI; };
const hemLocal = [], capeAll = [];
const inv = new THREE.Matrix4();
// --break elbow|harms|cape: deliberately reproduce round 1's faults; the gate must fail on each
const BREAK = (process.argv.indexOf('--break') > 0) ? process.argv[process.argv.indexOf('--break') + 1] : null;
const LOCK = ['clavicle_L', 'clavicle_R', 'upperarm_L', 'upperarm_R', 'spine_1', 'spine_2', 'chest', 'pelvis'];
const locked = Object.fromEntries(LOCK.map((b) => [b, N[b].quaternion.clone()]));
if (BREAK === 'cape') cape.spec.follow = cape.spec.follow.map(() => 1);
const breakPose = () => {
  if (BREAK === 'elbow') for (const b of LOCK) N[b].quaternion.copy(locked[b]);
  if (BREAK === 'harms') for (const b of ['upperarm_L', 'upperarm_R']) N[b].quaternion.identity();
  if (BREAK) cj.node.updateMatrixWorld(true);
};
let reach = null;
const step = (n, tag) => {
  for (let i = 0; i < n; i++) {
    game.step(1 / 30); breakPose(); sample(tag);
    inv.copy(cj.node.matrixWorld).invert();
    const R = cape.R, C = cape.C, p = cape.pos, hem = [];
    for (let c = 0; c < C; c += 4) { const k = ((R - 1) * C + c) * 3; hem.push(new THREE.Vector3(p[k], p[k + 1], p[k + 2]).applyMatrix4(inv)); }
    hemLocal.push([tag, hem]);
    if (tag === 'press') { const h = W('hand_R').applyMatrix4(inv), hd = W('head').applyMatrix4(inv), sh = W('upperarm_R').applyMatrix4(inv);
      if (!reach || h.y > reach.h.y) reach = { h, hd, sh }; }
    capeAll.push({ tag, pen: cape.stats.maxPen, stretch: cape.stats.maxStretch, pin: pinErr(), hemY: Math.max(...hem.map((h) => h.y)) });
  }
};
const pinErr = () => { let e = 0; for (let i = 0; i < cape.pinned.length; i++) if (cape.pinned[i]) e = Math.max(e, Math.hypot(cape.pos[i * 3] - cape.tgt[i * 3], cape.pos[i * 3 + 1] - cape.tgt[i * 3 + 1], cape.pos[i * 3 + 2] - cape.tgt[i * 3 + 2])); return e; };

step(45, 'idle');
// C: no H arms, standing
for (const s of ['L', 'R']) {
  const sh = W('upperarm_' + s), el = W('forearm_' + s), wr = W('hand_' + s), up = el.clone().sub(sh), len = up.length();
  need(up.y / len < -0.6, `C ${s} upper arm hangs down standing (down-component ${(-up.y / len).toFixed(2)} >= 0.60)`);
  need(el.y < sh.y - 0.5 * len && wr.y < sh.y, `C ${s} elbow and wrist below the shoulder`);
}
// C: skinned arm mesh sits on its bones
{
  const pos = body.geometry.attributes.position, SI = body.geometry.attributes.skinIndex, SWt = body.geometry.attributes.skinWeight;
  const v = new THREE.Vector3();
  for (const name of ['upperarm_L', 'upperarm_R', 'forearm_L', 'forearm_R']) {
    const bi = bones.indexOf(name), child = name.startsWith('upper') ? 'forearm_' + name.slice(-1) : 'hand_' + name.slice(-1);
    const a = W(name), b = W(child), ab = b.clone().sub(a);
    let sum = 0, n = 0;
    for (let i = 0; i < pos.count; i += 3) {
      let dom = -1, dw = 0; for (let k = 0; k < 4; k++) { const w = SWt.getComponent(i, k); if (w > dw) { dw = w; dom = SI.getComponent(i, k); } }
      if (dom !== bi || dw < 0.6) continue;
      v.fromBufferAttribute(pos, i); body.applyBoneTransform(i, v); v.applyMatrix4(body.matrixWorld);
      const t = Math.max(0, Math.min(1, v.clone().sub(a).dot(ab) / ab.lengthSq()));
      sum += v.distanceTo(a.clone().addScaledVector(ab, t)); n++;
    }
    const mean = sum / Math.max(1, n);
    need(n > 50 && mean < 0.06, `C ${name} skinned mesh on its bone (mean ${(mean * 100).toFixed(1)} cm over ${n} verts)`);
  }
}
game.input({ move: { x: 0, z: 1 } }); step(30, 'start'); step(60, 'walk');
game.input({ move: { x: 1, z: 0 } }); step(30, 'turn');
game.input({ move: { x: 0, z: 0 } }); step(30, 'stop');
game.input({ press: true }); step(60, 'press');
need(game.world.state.presses === 1, `B remote press registered a click (${game.world.state.presses})`);

// B: real full-body motion
const WALK = { clavicle_L: 2, clavicle_R: 2, upperarm_L: 10, upperarm_R: 10, spine_1: 1.5, chest: 1.5, pelvis: 3, thigh_L: 20, thigh_R: 20, shin_L: 20, forearm_L: 3 };
for (const [b, min] of Object.entries(WALK)) { const r = range(track.walk[b]); need(r >= min, `B walk ${b} rotates ${r.toFixed(1)} deg (>= ${min})`); }
const PRESS = { clavicle_R: 5, upperarm_R: 35, forearm_R: 10 };
for (const [b, min] of Object.entries(PRESS)) { const r = range(track.press[b]); need(r >= min, `B press ${b} rotates ${r.toFixed(1)} deg (>= ${min})`); }
// B: the press reaches the remote out in front, not a salute over the head
{ const { h, hd, sh } = reach;
  need(h.y < hd.y - 0.02, `B press hand stays below the head at its highest (hand ${(h.y - hd.y).toFixed(3)} m vs head)`);
  need(h.z - sh.z > 0.12, `B press hand reaches forward of the shoulder (${(h.z - sh.z).toFixed(3)} m >= 0.12)`); }
// elbow-only guard: in the walk the upper arm must move at least a third as much as the forearm
{ const ua = range(track.walk.upperarm_L), fa = range(track.walk.forearm_L);
  need(ua >= fa / 3, `B walk not elbow-only: upper arm ${ua.toFixed(1)} vs forearm ${fa.toFixed(1)} deg`); }

// E: cloth
need(cape.mesh.geometry.attributes.position.count >= 5000, `E cape is a cloth mesh (${cape.mesh.geometry.attributes.position.count} verts)`);
need(!!cape.mesh.geometry.attributes.normal && cape.mesh.material.flatShading !== true, 'E cape shades smooth (normals rebuilt each frame)');
const worst = (k) => Math.max(...capeAll.map((c) => c[k]));
need(worst('pin') < 0.01, `E collar rows stay on the collar (max ${(worst('pin') * 100).toFixed(2)} cm)`);
need(worst('pen') < 0.012, `E no body penetration (max ${(worst('pen') * 100).toFixed(2)} cm)`);
need(worst('stretch') < 1.25, `E no over-stretch (max ${worst('stretch').toFixed(2)}x)`);
const pelvisY = N.pelvis.getWorldPosition(new THREE.Vector3()).y;
need(worst('hemY') < pelvisY * 0.6, `E hem stays down, no ride-up (hem ${worst('hemY').toFixed(3)} m vs hips ${pelvisY.toFixed(3)} m)`);
const spread = (tag) => { const h = hemLocal.filter(([t]) => t === tag).map(([, v]) => v); if (!h.length) return 0;
  let m = 0; for (let j = 0; j < h[0].length; j++) { const xs = h.map((v) => v[j]); const c = xs.reduce((a, v) => a.add(v), new THREE.Vector3()).divideScalar(xs.length);
    m = Math.max(m, Math.max(...xs.map((v) => v.distanceTo(c)))); } return m; };
need(spread('walk') + spread('turn') > 0.03, `E cape moves with the walk and turn (hem swing ${((spread('walk') + spread('turn')) * 100).toFixed(1)} cm)`);

if (process.env.CJ_DEBUG) for (const t of ['idle','start','walk','turn','stop','press']) { const c = capeAll.filter((x) => x.tag === t); console.log(t, ['pen','stretch','hemY'].map((k) => k + ' ' + Math.max(...c.map((x) => x[k])).toFixed(3)).join(' '), 'first-bad', c.findIndex((x) => x.stretch > 1.25)); }
for (const m of info) console.log('ok   ' + m);
if (fail.length) { for (const m of fail) console.error('FAIL ' + m); console.error('3D GATE: FAIL'); process.exit(1); }
// self-test: the gate has to catch each of round 1's faults
if (!BREAK) {
  const { spawnSync } = await import('node:child_process');
  for (const b of ['elbow', 'harms', 'cape']) {
    const r = spawnSync(process.execPath, [fileURLToPath(import.meta.url), '--break', b], { encoding: 'utf8' });
    if (r.status === 0) { console.error(`FAIL self-test: gate did not catch --break ${b}`); console.error('3D GATE: FAIL'); process.exit(1); }
    console.log(`ok   self-test: gate catches ${b} (${(r.stderr.match(/^FAIL .*/gm) || []).length} checks fail)`);
  }
}
console.log('3D GATE: PASS');
