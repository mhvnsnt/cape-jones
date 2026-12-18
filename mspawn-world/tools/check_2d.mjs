// Gate for the world's 2D version. Exits 1 (FAIL) if:
//  A. any 2D file imports or names the 3D side (three, WebGL, gl, a .glb/.gltf),
//  B. any image the 2D world loads comes from the 3D side (3d-assets/, stages/,
//     mspawn-world/assets/, .glb/.gltf) instead of the 2D rig and 2D plates,
//  C. any frame draws the cape collar after the torso, or the cape back is
//     not the bottom layer, or an upper arm sits above the collar without a
//     flagged cowl snap,
//  D. the cape collar shows anywhere over the torso in the rendered pixels.
// It also proves part D can fail: a deliberately wrong build (collar laid
// over the torso) must be caught, or the gate itself fails.
//   node mspawn-world/tools/check_2d.mjs [--drawlog <capture drawlog json>]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createCanvas, loadImage } from '@napi-rs/canvas';

const here = path.dirname(fileURLToPath(import.meta.url));
const WORLD = path.resolve(here, '..'), REPO = path.resolve(WORLD, '..') + '/';
const fails = [];
const fail = (m) => { fails.push(m); console.log('FAIL ' + m); };
const pass = (m) => console.log('pass ' + m);

// A. static scan of the 2D pipeline's own files
const files2d = ['engine/rig2d.js', 'engine/rig2d_side.js', 'engine/world2d.js', 'tools/capture2d.mjs'];
const banned = [/from\s+['"][^'"]*three[^'"]*['"]/i, /from\s+['"]gl['"]/, /\bTHREE\b/, /WebGL/, /\.glb\b/i, /\.gltf\b/i, /runtime\.js/, /cameras\.js/];
for (const f of files2d) {
  const src = fs.readFileSync(path.join(WORLD, f), 'utf8').split('\n').filter((l) => !/^\s*\/\//.test(l)).join('\n');
  const hit = banned.find((re) => re.test(src));
  hit ? fail(`A ${f} touches the 3D side (${hit})`) : pass(`A ${f} has no 3D import`);
}

// A (page). index.html's 2D branch must not reach the 3D side either.
{
  const html = fs.readFileSync(path.join(WORLD, 'index.html'), 'utf8');
  const a = html.indexOf("if (view === '2d') {"), b = html.indexOf('} else {', a);
  const branch = a >= 0 && b > a ? html.slice(a, b) : null;
  const hit = branch && banned.find((re) => re.test(branch.split('\n').filter((l) => !/^\s*\/\//.test(l)).join('\n')));
  const head = a >= 0 ? html.slice(html.indexOf('<script type="module">'), a) : '';
  const headHit = /import\s|runtime\.js|THREE/.test(head.split('\n').filter((l) => !/^\s*\/\//.test(l)).join('\n'));
  !branch ? fail('A index.html has no separate 2D branch')
    : hit || headHit ? fail(`A index.html 2D path touches the 3D side (${hit || 'import before the 2D branch'})`)
    : pass('A index.html 2D path loads only engine/world2d.js (no three.js before or inside it)');
}

// B. run the 2D world and record every image it loads
const loaded = [];
const R = await import(pathToFileURL(path.join(WORLD, 'engine/rig2d.js')).href);
const { createWorld2D } = await import(pathToFileURL(path.join(WORLD, 'engine/world2d.js')).href);
const game = await createWorld2D({
  base: REPO,
  loadImage: (p) => { loaded.push(path.relative(REPO, p)); return loadImage(p); },
  loadText: async (p) => fs.readFileSync(p, 'utf8'),
  makeCanvas: (w, h) => createCanvas(w, h),
});
const bad3d = /(^|\/)(3d-assets|stages)\/|^mspawn-world\/assets\/|\.(glb|gltf|blend|fbx)$/i;
const ok2d = /^(cape-jones-rig\/|production\/2d-parking-lot\/).+\.png$/;
for (const p of loaded) {
  if (bad3d.test(p) || !ok2d.test(p)) fail(`B loads a non-2D source: ${p}`);
}
if (!fails.some((f) => f.startsWith('B'))) pass(`B all ${loaded.length} images are 2D rig pieces or 2D plates`);
const usesRig = loaded.some((p) => p.startsWith('cape-jones-rig/sliced/')) && loaded.some((p) => p.startsWith('cape-jones-rig/cut-limbs-v7c/'));
usesRig ? pass('B the figure is the 2D rig (sliced + cut-limbs-v7c)') : fail('B the figure is not built from the 2D rig');

// C. layer order on every pose the world can make
function orderProblems(log) {
  const at = (n) => log.indexOf(n), out = [];
  if (log[0] !== 'Cape_Back_Main') out.push('cape back is not the bottom layer');
  if (at('Cape_Collar') < 0 || at('Torso_Chest') < 0) out.push('collar or torso missing');
  if (at('Cape_Collar') > at('Torso_Chest')) out.push('cape collar drawn over the torso');
  for (const s of ['L', 'R']) {
    const up = log.lastIndexOf(`Arm_${s}_Upper`), snapped = log.includes(`SNAP_COWL_${s}`);
    if (up > at('Cape_Collar') && !snapped) out.push(`upper arm ${s} above the collar with no cowl snap`);
    if (up > at('Head_Front')) out.push(`upper arm ${s} above the head`);
    if (log.lastIndexOf(`Leg_${s}_Upper`) > at('Pelvis')) out.push(`leg ${s} over the pelvis`);
  }
  return out;
}
const poses = [['rest', R.restPose()]];
for (let i = 0; i < 20; i++) poses.push([`walk ${i / 20}`, R.walkPose(i / 20)]);
for (let i = 0; i <= 20; i++) poses.push([`press ${i / 20}`, R.pressPose(i / 20)]);
const img = await R.loadRig2D((p) => loadImage(REPO + p));
let orderBad = 0;
for (const [name, p] of poses) {
  const c = createCanvas(1100, 1500), log = R.drawFigure(c.getContext('2d'), img, p);
  for (const m of orderProblems(log)) { orderBad++; fail(`C ${name}: ${m}`); }
}
if (!orderBad) pass(`C layer order holds on ${poses.length} poses (collar under torso, cape back at the bottom)`);
const dl = process.argv.includes('--drawlog') ? process.argv[process.argv.indexOf('--drawlog') + 1] : null;
if (dl) {
  const frames = JSON.parse(fs.readFileSync(dl, 'utf8'));
  let bad = 0;
  const sideOrder = (await import(pathToFileURL(path.join(WORLD, 'engine/rig2d_side.js')).href)).SIDE_LAYER_ORDER;
  for (const f of frames) {
    // side-view walk frames (engine/rig2d_side.js): pieces must follow SIDE_LAYER_ORDER (cape at the back,
    // far limbs behind the body, pelvis over the thighs, near arm on top)
    const probs = f.log && f.log.rig === 'side'
      ? (f.log.order.join() === sideOrder.join() ? [] : ['side walk drawn out of SIDE_LAYER_ORDER'])
      : orderProblems(f.log);
    for (const m of probs) { bad++; if (bad < 5) fail(`C capture frame ${f.frame}: ${m}`); }
  }
  bad ? fail(`C ${bad} problems in the capture's ${frames.length} frames`) : pass(`C capture: all ${frames.length} frames drawn in order`);
}

// D. pixels: does the collar show anywhere over the torso?
const allButCollar = new Set(R.LAYER_ORDER.filter((n) => n !== 'Cape_Collar'));
for (const s of ['L', 'R']) allButCollar.add(`Arm_${s}_Upper`);
function render(p, only) { const c = createCanvas(1100, 1500); R.drawFigure(c.getContext('2d'), img, p, only ? { only } : {}); return c; }
function collarOverTorso(full, noCollar, torso) {
  const a = full.getContext('2d').getImageData(0, 0, 1100, 1500).data;
  const b = noCollar.getContext('2d').getImageData(0, 0, 1100, 1500).data;
  const t = torso.getContext('2d').getImageData(0, 0, 1100, 1500).data;
  let n = 0, inside = 0;
  for (let i = 0; i < a.length; i += 4) {
    if (t[i + 3] < 200) continue;
    inside++;
    if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 24) n++;
  }
  return { n, inside };
}
let pixBad = 0;
for (const [name, p] of poses.filter((_, i) => i % 3 === 0)) {
  const full = render(p), noCollar = render(p, allButCollar), torso = render(p, new Set(['Torso_Chest']));
  const { n, inside } = collarOverTorso(full, noCollar, torso);
  if (n > inside * 0.001) { pixBad++; fail(`D ${name}: collar visible over ${n} torso pixels`); }
}
if (!pixBad) pass('D the collar shows over 0 torso pixels in every checked pose');
// self-test: a wrong build with the collar laid over the torso must be caught
{
  const p = R.restPose(), full = render(p), noCollar = render(p, allButCollar), torso = render(p, new Set(['Torso_Chest']));
  const collar = render(p, new Set(['Cape_Collar']));
  full.getContext('2d').drawImage(collar, 0, 0);          // the old mistake
  const { n } = collarOverTorso(full, noCollar, torso);
  n > 500 ? pass(`D self-test: a collar-over-torso build is caught (${n} px)`) : fail('D self-test: the pixel gate did not catch a collar-over-torso build');
}

console.log(fails.length ? `\n2D GATE: FAIL (${fails.length})` : '\n2D GATE: PASS');
process.exit(fails.length ? 1 : 0);
