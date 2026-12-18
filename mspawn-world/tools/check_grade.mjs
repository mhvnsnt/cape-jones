// Gate for the lot's light taking over the frame (color key + grade), 3D and 2D.
// Marq, Dec 18: the purple light "is supposed to color code and color hue shift, lighting shift the
// whole area, not just a slight tint on the background". Exits 1 (FAIL) if, in the lot:
//  A. under the dim sodium light, most of the lit frame doesn't read warm (red over blue), or
//  B. after the remote fixes the light, most of the lit frame doesn't turn violet-blue, or the frame's
//     mean color doesn't move far enough (the take-over, not a tint), or
//  C. Cape Jones himself doesn't change with it (the color key reaches him, not only the background), or
//  D. the grade isn't the show's own (assets/grades.json must match production/pipeline/grades.py).
// Self-test: with the grade switched off, A-C must fail, or the gate itself fails.
//   xvfb-run -a node mspawn-world/tools/check_grade.mjs
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import createGL from 'gl';
import pngjs from 'pngjs';
import jpeg from 'jpeg-js';
import { createCanvas, loadImage } from '@napi-rs/canvas';

// Linux with no screen: headless WebGL needs a virtual display, so re-run under xvfb-run when it's there
if (process.platform === 'linux' && !process.env.DISPLAY) {
  const { spawnSync } = await import('node:child_process');
  if (spawnSync('which', ['xvfb-run']).status === 0) {
    const r = spawnSync('xvfb-run', ['-a', process.execPath, fileURLToPath(import.meta.url), ...process.argv.slice(2)], { stdio: 'inherit' });
    process.exit(r.status ?? 1);
  }
}
globalThis.__MSPAWN_FS = fs;
const here = path.dirname(fileURLToPath(import.meta.url));
const WORLD = path.resolve(here, '..'), REPO = path.resolve(WORLD, '..') + '/';
const base = pathToFileURL(WORLD + '/').href;
let failures = 0;
const need = (ok, msg) => { console.log((ok ? 'ok   ' : 'FAIL ') + msg); if (!ok) failures++; return ok; };

// D: grades.json is generated from the show's grade library, not hand-made
{
  const tmp = '/tmp/_grades_check.json';
  execFileSync('python3', ['-I', path.join(here, 'grades_to_json.py'), path.join(REPO, 'production/pipeline/grades.py'), tmp]);
  const a = JSON.parse(fs.readFileSync(tmp, 'utf8')), b = JSON.parse(fs.readFileSync(path.join(WORLD, 'assets/grades.json'), 'utf8'));
  need(JSON.stringify(a) === JSON.stringify(b), 'D assets/grades.json is the show grade library (production/pipeline/grades.py), unchanged');
}

// frame stats over the lit pixels (dark sky/void left out)
function stats(px, W, H, rect) {
  let n = 0, warm = 0, cool = 0, R = 0, G = 0, B = 0;
  const [x0, y0, x1, y1] = rect || [0, 0, W, H];
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
    const i = (y * W + x) * 4, r = px[i], g = px[i + 1], b = px[i + 2];
    if (0.299 * r + 0.587 * g + 0.114 * b < 14) continue;
    n++; R += r; G += g; B += b;
    if (r > b * 1.15) warm++; if (b > r * 1.15 && b > g * 1.15) cool++;
  }
  return { n, warm: warm / Math.max(1, n), cool: cool / Math.max(1, n), mean: [R / Math.max(1, n), G / Math.max(1, n), B / Math.max(1, n)] };
}
const shift = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);

function judge(tag, s0, s1, h0, h1, expectFail) {
  const q = (ok, m) => (expectFail ? ok : need(ok, m));
  const r = [
    q(s0.warm >= 0.75, `A ${tag} sodium: lit frame reads warm (${(s0.warm * 100).toFixed(0)}% >= 75%)`),
    q(s1.cool >= 0.75, `B ${tag} fixed light: lit frame reads violet-blue (${(s1.cool * 100).toFixed(0)}% >= 75%)`),
    q(shift(s0.mean, s1.mean) >= 60, `B ${tag} the whole frame moves, not a tint (mean color shift ${shift(s0.mean, s1.mean).toFixed(0)} >= 60)`),
    q(h0.mean[0] > h0.mean[2] * 1.2 && h1.mean[2] > h1.mean[0] * 1.2, `C ${tag} he takes the light too (him: sodium R/B ${(h0.mean[0] / h0.mean[2]).toFixed(2)}, fixed B/R ${(h1.mean[2] / h1.mean[0]).toFixed(2)})`),
  ];
  return r.every(Boolean);
}

// ---------- 3D ----------
const W = 640, H = 360;
const { createWorld, THREE } = await import(new URL('engine/runtime.js', base).href);
const decodeImage = (b, m) => {
  if (m === 'image/png') { const p = pngjs.PNG.sync.read(Buffer.from(b)); return { data: new Uint8Array(p.data), width: p.width, height: p.height }; }
  const j = jpeg.decode(b, { useTArray: true, formatAsRGBA: true }); return { data: j.data, width: j.width, height: j.height };
};
const gl = createGL(W, H, { preserveDrawingBuffer: true });
const canvas = { width: W, height: H, style: {}, addEventListener() {}, removeEventListener() {}, getContext: () => gl };
const renderer = new THREE.WebGLRenderer({ canvas, context: gl });
renderer.setSize(W, H, false); renderer.toneMapping = THREE.ACESFilmicToneMapping;
async function run3d(grade) {
  const game = await createWorld({ base, view: '3d', decodeImage });
  const { world } = game;
  (await import('./webgl1_skinning.mjs')).webgl1Skinning(THREE, world.scene);
  const cj = world.objects.cape_jones, st = cj.state;
  st.pos.set(0.95, 0, 9.2); st.facing = Math.PI;
  const cam = new THREE.PerspectiveCamera(35, W / H, 0.05, 100);
  cam.position.set(0.95, 1.2, 6.6); cam.lookAt(0.95, 0.55, 9.2);
  const px = new Uint8Array(W * H * 4);
  const shot = () => {
    for (let i = 0; i < 40; i++) game.step(1 / 30);
    if (grade) game.render(renderer, cam); else renderer.render(world.scene, cam);
    gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px);
    const v = new THREE.Vector3().setFromMatrixPosition(cj.nodes.chest.matrixWorld).project(cam);
    const cx = Math.round((v.x + 1) / 2 * W), cy = Math.round((v.y + 1) / 2 * H);           // readPixels is bottom-up
    return { all: stats(px, W, H), him: stats(px, W, H, [cx - 10, cy - 18, cx + 10, cy + 8]) };
  };
  const a = shot();
  game.input({ press: true }); for (let i = 0; i < 90; i++) game.step(1 / 30);
  need(world.state.light.lot === 'broken_streetlight', `3D the remote fixed the lot light (${world.state.light.lot})`);
  const b = shot();
  return [a, b];
}
const [g0, g1] = await run3d(true);
judge('3D', g0.all, g1.all, g0.him, g1.him, false);
const [n0, n1] = await run3d(false);
need(!judge('3D', n0.all, n1.all, n0.him, n1.him, true), 'self-test: 3D gate fails the old look (grade off, light only)');

// ---------- 2D ----------
const { createWorld2D } = await import(pathToFileURL(path.join(WORLD, 'engine/world2d.js')).href);
async function run2d(grade) {
  const g = await createWorld2D({ base: REPO, loadImage, loadText: async (p) => {
    const t = fs.readFileSync(p, 'utf8');
    if (grade || !p.endsWith('world.yaml')) return t;
    return t.replace(/grade_strength_2d:.*\n/, 'grade_strength_2d: {room: 0, lot: 0}\n').replace(/color_key_2d:.*\n/, 'color_key_2d: {room: 0, lot: 0}\n').replace(/density_2d:.*\n/, 'density_2d: {room: 0, lot: 0}\n');
  }, makeCanvas: (w, h) => createCanvas(w, h) });
  g.state.zone = 'lot'; g.state.pos = [1000, 905];
  const c = createCanvas(W, H), x = c.getContext('2d');
  const shot = () => { for (let i = 0; i < 30; i++) g.step(1 / 30); g.draw(x, W, H); const d = x.getImageData(0, 0, W, H).data;
    // his chest on screen: plate (1000, 905) feet, ~360 px tall, plate 2048 wide -> W
    const k = Math.max(W / 2048, H / 1152), cx = Math.round(W / 2 + (1000 - 1024) * k), cy = Math.round(H / 2 + (905 - 0.72 * 360 - 576) * k);
    return { all: stats(d, W, H), him: stats(d, W, H, [cx - 5, cy - 6, cx + 5, cy + 6]) }; };
  const a = shot();
  g.input({ press: true }); for (let i = 0; i < 90; i++) g.step(1 / 30);
  const b = shot();
  return [a, b, g.state.light.lot];
}
const [t0, t1, lit] = await run2d(true);
need(lit === 'broken_streetlight', `2D the remote fixed the lot light (${lit})`);
judge('2D', t0.all, t1.all, t0.him, t1.him, false);
const [u0, u1] = await run2d(false);
need(!judge('2D', u0.all, u1.all, u0.him, u1.him, true), 'self-test: 2D gate fails the old look (plates only, no grade or key)');

console.log(failures ? `GRADE GATE: FAIL (${failures})` : 'GRADE GATE: PASS');
process.exit(failures ? 1 : 0);
