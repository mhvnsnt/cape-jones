// Idle proof of Cape Jones in the world's own engine (same runtime, rig, clips, cloth, lids as the page).
// He stands under the lot's streetlight for 16 s and does nothing but idle: weight on his feet, breathing,
// looking down the street now and then, blinking. Medium shot first, then a slow push in to his face.
// Writes PNG frames, an MP4, and stills: medium, side, face-open, face-blink, look (head turned furthest).
//   xvfb-run -a node mspawn-world/tools/capture_idle.mjs --out <dir> [--w 1280 --h 720 --s 16]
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
const OUT = path.resolve(arg('out', '/tmp/idle')), W = +arg('w', 1280), H = +arg('h', 720), FPS = 30, LEN = +arg('s', 16);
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
const cj = world.objects.cape_jones, st = cj.state, N = cj.nodes;
st.pos.set(0.95, 0, 9.2); st.facing = Math.PI;
// --fill: an inspection light at the camera (checking the lids and the face; not the show's lighting)
const fill = arg('fill', null) ? new THREE.PointLight(0xffffff, +arg('fill', 0), 0, 2) : null;
if (fill) world.scene.add(fill);
const cam = new THREE.PerspectiveCamera(30, W / H, 0.02, 100);
const px = new Uint8Array(W * H * 4);
const framesDir = path.join(OUT, 'frames'); fs.rmSync(framesDir, { recursive: true, force: true }); fs.mkdirSync(framesDir, { recursive: true });
function grab(file) {
  game.render(renderer, cam);
  gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px);
  const png = new pngjs.PNG({ width: W, height: H });
  for (let y = 0; y < H; y++) png.data.set(px.subarray((H - 1 - y) * W * 4, (H - y) * W * 4), y * W * 4);
  fs.writeFileSync(file, pngjs.PNG.sync.write(png));
}
const yawOf = (b) => { const v = new THREE.Vector3(0, 0, 1).applyQuaternion(N[b].getWorldQuaternion(new THREE.Quaternion())); return Math.atan2(v.x, v.z); };
const stills = {}; let look = { d: 0 }, frame = 0, d0 = null;
const head = new THREE.Vector3(), camPos = new THREE.Vector3(), aim = new THREE.Vector3();
for (let t = 0; t < LEN; t += 1 / FPS) {
  game.step(1 / FPS);
  N.head.getWorldPosition(head);
  // 0-5 s medium front, 5-8 s swing to his side, 8 s on push in to the face
  const push = Math.min(1, Math.max(0, (t - 8) / 2.5)), side = t > 5 && t < 8 ? Math.sin((t - 5) / 3 * Math.PI) : 0;
  const a = st.facing + 0.3 + side * 1.3, d = 2.2 - push * 1.65;
  aim.set(st.pos.x, 0.5 + push * (head.y - 0.5), st.pos.z);
  camPos.set(st.pos.x + Math.sin(a) * d, 0.72 + push * (head.y + 0.02 - 0.72), st.pos.z + Math.cos(a) * d);
  cam.position.copy(camPos); cam.lookAt(aim); if (fill) fill.position.copy(camPos);
  const f = path.join(framesDir, String(frame).padStart(5, '0') + '.png');
  grab(f);
  if (t > 2.5 && !stills.medium) stills.medium = f;
  if (t > 6.4 && !stills.side) stills.side = f;
  if (push >= 1) {
    if (st.blink > 0.95 && !stills['face-blink']) stills['face-blink'] = f;
    if (st.blink < 0.02 && st.lookW < 0.2 && !stills['face-open']) stills['face-open'] = f;
  }
  const raw = yawOf('head') - yawOf('chest'); if (d0 === null) d0 = raw;          // relative to his first frame (gaze ahead)
  const dy = Math.abs(((raw - d0 + 3 * Math.PI) % (2 * Math.PI)) - Math.PI);
  if (dy > look.d) look = { d: dy, f };
  frame++;
}
stills.look = look.f;
for (const [k, f] of Object.entries(stills)) if (f) fs.copyFileSync(f, path.join(OUT, `still-${k}.png`));
const mp4 = path.join(OUT, 'cape-jones-3d-idle.mp4');
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(framesDir, '%05d.png'),
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-movflags', '+faststart', mp4]);
console.log('frames', frame, 'stills', Object.keys(stills).filter((k) => stills[k]).join(' '), 'max head-vs-chest', (look.d * 180 / Math.PI).toFixed(1), 'deg');
