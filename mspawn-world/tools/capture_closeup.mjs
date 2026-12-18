// Close-up proof of Cape Jones in the world's own engine (same runtime, rig, clips and cloth
// as the page). Scripted take in the lot under the streetlight: idle, walk toward camera,
// turn, walk away, stop, press the remote. Camera orbits close so arms, shoulders, hips and
// the cape read. Writes PNG frames, an MP4, and stills at named beats.
//   xvfb-run -a node mspawn-world/tools/capture_closeup.mjs --out <dir> [--w 1280 --h 720]
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import createGL from 'gl';
import pngjs from 'pngjs';
import jpeg from 'jpeg-js';

globalThis.__MSPAWN_FS = fs;
const here = path.dirname(fileURLToPath(import.meta.url));
const base = pathToFileURL(path.join(here, '..') + '/').href;
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const OUT = path.resolve(arg('out', '/tmp/closeup')), W = +arg('w', 1280), H = +arg('h', 720), FPS = 30;
fs.mkdirSync(OUT, { recursive: true });
const { createWorld, THREE } = await import(new URL('engine/runtime.js', base).href);
const decodeImage = (b, m) => {
  if (m === 'image/png') { const p = pngjs.PNG.sync.read(Buffer.from(b)); return { data: new Uint8Array(p.data), width: p.width, height: p.height }; }
  const j = jpeg.decode(b, { useTArray: true, formatAsRGBA: true }); return { data: j.data, width: j.width, height: j.height };
};
const gl = createGL(W, H, { preserveDrawingBuffer: true, antialias: true });
const canvas = { width: W, height: H, style: {}, addEventListener() {}, removeEventListener() {}, getContext: () => gl };
const renderer = new THREE.WebGLRenderer({ canvas, context: gl, antialias: true });
renderer.setSize(W, H, false); renderer.toneMapping = THREE.ACESFilmicToneMapping;
const game = await createWorld({ base, view: '3d', decodeImage });
const { world } = game;
(await import('./webgl1_skinning.mjs')).webgl1Skinning(THREE, world.scene);
const cj = world.objects.cape_jones, st = cj.state;
// start him in the lot under the streetlight; the lot's own lights do the lighting
st.pos.set(0.95, 0, 9.2); st.facing = Math.PI;
const cam = new THREE.PerspectiveCamera(35, W / H, 0.05, 100);
const px = new Uint8Array(W * H * 4);
const framesDir = path.join(OUT, 'frames'); fs.rmSync(framesDir, { recursive: true, force: true }); fs.mkdirSync(framesDir, { recursive: true });
function grab(file) {
  if (arg('grade', 'on') === 'off') renderer.render(world.scene, cam); else game.render(renderer, cam);
  gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px);
  const png = new pngjs.PNG({ width: W, height: H });
  for (let y = 0; y < H; y++) png.data.set(px.subarray((H - 1 - y) * W * 4, (H - y) * W * 4), y * W * 4);
  fs.writeFileSync(file, pngjs.PNG.sync.write(png));
}
// beats: [start s, move {x,z} or null, press?, camera yaw relative to his facing (0 = in front), still name]
const BEATS = [
  [0.0, null, false, 0.35, 'idle-front'],
  [2.0, null, false, 1.9, 'idle-side'],
  [3.5, { x: 0, z: -1 }, false, 0.5, 'walk-toward'],
  [6.0, { x: 1, z: 0 }, false, 1.57, 'walk-side'],
  [8.5, { x: 0, z: 1 }, false, 2.9, 'walk-away-cape'],
  [11.0, null, false, 0.6, 'stop'],
  [12.2, null, true, 0.75, 'press'],
  [15.5, null, false, 0.75, 'end'],
];
const stills = {}; let frame = 0, yaw = BEATS[0][3], fired = -1;
const camPos = new THREE.Vector3(), look = new THREE.Vector3();
for (let t = 0; t < 15.5; t += 1 / FPS) {
  let b = 0; for (let i = 0; i < BEATS.length; i++) if (t >= BEATS[i][0]) b = i;
  if (b !== fired) { fired = b; game.input({ move: BEATS[b][1] || { x: 0, z: 0 } }); if (BEATS[b][2]) game.input({ press: true }); }
  game.step(1 / FPS);
  yaw += (BEATS[b][3] - yaw) * Math.min(1, 2.2 / FPS);
  const a = st.facing + yaw, d = 2.1;
  look.set(st.pos.x, 0.52, st.pos.z);
  camPos.set(st.pos.x + Math.sin(a) * d, 0.78, st.pos.z + Math.cos(a) * d);
  cam.position.lerp(camPos, frame === 0 ? 1 : 0.25); cam.lookAt(look);
  const f = path.join(framesDir, String(frame).padStart(5, '0') + '.png');
  grab(f);
  const next = BEATS[b + 1] ? BEATS[b + 1][0] : 15.5;
  if (!stills[BEATS[b][4]] && t >= next - 0.6) stills[BEATS[b][4]] = f;
  if (BEATS[b][4] === 'press' && st.press >= cj.clickAt && !stills['press-click']) stills['press-click'] = f;
  frame++;
}
for (const [k, f] of Object.entries(stills)) fs.copyFileSync(f, path.join(OUT, `still-${k}.png`));
const mp4 = path.join(OUT, 'cape-jones-3d-closeup.mp4');
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(framesDir, '%05d.png'),
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-movflags', '+faststart', mp4]);
console.log('frames', frame, 'stills', Object.keys(stills).join(' '), 'presses', world.state.presses, 'lot', world.state.light.lot);
