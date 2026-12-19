// Headless capture: runs the world with the same engine the page uses, renders
// with real WebGL (headless-gl) and writes PNG stills and an MP4 of a scripted take.
//   xvfb-run -a node mspawn-world/tools/capture.mjs --out <dir> [--view 3d|2d] [--take gag|room] [--w 1280 --h 720]
// Needs: gl, pngjs, jpeg-js (see tools/package.json), ffmpeg for the video.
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
const OUT = path.resolve(arg('out', path.join(here, '..', 'proof')));
const VIEW = arg('view', '3d');
const W = +arg('w', 1280), H = +arg('h', 720), FPS = 30;
fs.mkdirSync(OUT, { recursive: true });

const { createWorld, THREE } = await import(new URL('engine/runtime.js', base).href);
const { cameraFor } = await import(new URL('engine/cameras.js', base).href);

const decodeImage = (bytes, mime) => {
  if (mime === 'image/png') { const p = pngjs.PNG.sync.read(Buffer.from(bytes)); return { data: new Uint8Array(p.data), width: p.width, height: p.height }; }
  const j = jpeg.decode(bytes, { useTArray: true, formatAsRGBA: true }); return { data: j.data, width: j.width, height: j.height };
};

const gl = createGL(W, H, { preserveDrawingBuffer: true, antialias: true });
if (!gl) throw new Error('no WebGL: run under xvfb-run -a');
const canvas = { width: W, height: H, style: {}, addEventListener() {}, removeEventListener() {}, getContext: () => gl };
const renderer = new THREE.WebGLRenderer({ canvas, context: gl, antialias: true });
renderer.setSize(W, H, false);

const game = await createWorld({ base, view: VIEW, decodeImage, variant: arg('variant', null) });
const { world } = game;
const { webgl1Skinning } = await import('./webgl1_skinning.mjs');
webgl1Skinning(THREE, world.scene);
const cam = cameraFor(world, W / H, renderer);

const px = new Uint8Array(W * H * 4);
function grab(file) {
  if (arg('grade', 'on') === 'off') renderer.render(world.scene, cam.camera); else game.render(renderer, cam.camera);
  gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px);
  const png = new pngjs.PNG({ width: W, height: H });
  for (let y = 0; y < H; y++) png.data.set(px.subarray((H - 1 - y) * W * 4, (H - y) * W * 4), y * W * 4);
  fs.writeFileSync(file, pngjs.PNG.sync.write(png));
}

// Takes, scripted in seconds. move = world-space direction; press = his thumb on the remote.
//  gag:  the parking lot gag from the show bible. Violet room, he walks out into the dim
//        orange lot, stops under the streetlight, presses: broken-streetlight purple. Holds.
//  room: three presses in the living room, stepping the LED strips through canon colors.
const TAKES = {
  gag: [
    { at: 0.0, shot: 'room_wide' },
    { at: 2.2, shot: 'follow' },
    { at: 2.2, walkTo: [0.95, 10.0] },
    { at: 'arrived+0.2', shot: 'lot_wide' },
    { at: 'arrived+1.4', press: true },
    { at: 'arrived+5.2', end: true },
  ],
  room: [
    { at: 0.0, shot: 'room_front' },
    { at: 1.0, press: true },
    { at: 2.8, press: true },
    { at: 4.6, press: true },
    { at: 6.6, end: true },
  ],
};
const TAKE = arg('take', 'gag');
const take = TAKES[TAKE];
const cape = world.objects.cape_jones.state;
const stills = [];
const dt = 1 / FPS;
let t = 0, frame = 0, arrived = null, walkTo = null, done = false;
const when = (a) => (typeof a === 'number' ? a : arrived == null ? Infinity : arrived + parseFloat(a.split('+')[1]));
const fired = new Set();
const framesDir = path.join(OUT, `frames-${VIEW}-${TAKE}`);
fs.rmSync(framesDir, { recursive: true, force: true }); fs.mkdirSync(framesDir, { recursive: true });
const notes = [];
while (!done && t < 60) {
  take.forEach((e, i) => {
    if (fired.has(i) || t < when(e.at)) return;
    fired.add(i);
    if (e.shot) cam.cut(e.shot);
    if (e.press) { game.input({ press: true }); notes.push(`${t.toFixed(2)}s press in ${world.zoneOf(cape.pos)}`); }
    if (e.walkTo) walkTo = e.walkTo;
    if (e.end) done = true;
  });
  if (walkTo) {
    const dx = VIEW === '2d' ? 0 : walkTo[0] - cape.pos.x, dz = walkTo[1] - cape.pos.z, d = Math.hypot(dx, dz);
    if (d < 0.12) { walkTo = null; arrived = t; game.input({ move: { x: 0, z: 0 } }); notes.push(`${t.toFixed(2)}s arrived at ${cape.pos.x.toFixed(2)},${cape.pos.z.toFixed(2)}`); }
    else { const m = VIEW === '2d' ? Math.sign(dz) : 1; game.input({ move: VIEW === '2d' ? { x: 0, z: m } : { x: dx / d, z: dz / d } }); }
  }
  game.step(dt);
  cam.update(dt);
  grab(path.join(framesDir, String(frame).padStart(5, '0') + '.png'));
  frame++; t += dt;
}
const st = world.state;
notes.push(`room light now ${st.light.room}, lot light now ${st.light.lot}, presses ${st.presses}`);
const mp4 = path.join(OUT, `cape-jones-world-${VIEW}-${TAKE}.mp4`);
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(framesDir, '%05d.png'),
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-movflags', '+faststart', mp4]);
console.log(notes.join('\n'));
console.log('frames', frame, 'video', mp4);
