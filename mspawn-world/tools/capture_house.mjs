// Stills of the house front and the room decor in the world's own engine (same runtime, lights, grade).
//   xvfb-run -a node mspawn-world/tools/capture_house.mjs --out <dir> [--w 1280 --h 720] [--variant open_front]
// Shots: porch (the front from the walk, lot light), house (the whole front from across the lot), door
// (the door open from inside, as he walks out), sofa (from the front: pillows on the back, blanket, prints), table (coffee
// table and TV corner), entry (coat rack, shoes, entry rug by the front door).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import createGL from 'gl';
import pngjs from 'pngjs';
import jpeg from 'jpeg-js';

globalThis.__MSPAWN_FS = fs;
const here = path.dirname(fileURLToPath(import.meta.url));
const base = pathToFileURL(path.join(here, '..') + '/').href;
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const OUT = path.resolve(arg('out', '/tmp/house')), W = +arg('w', 1280), H = +arg('h', 720);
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
const game = await createWorld({ base, view: '3d', decodeImage, variant: arg('variant', null) });
const { world } = game;
(await import('./webgl1_skinning.mjs')).webgl1Skinning(THREE, world.scene);
const st = world.objects.cape_jones.state;
const cam = new THREE.PerspectiveCamera(40, W / H, 0.05, 200);
const px = new Uint8Array(W * H * 4);
function grab(name) {
  game.render(renderer, cam);
  gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px);
  const png = new pngjs.PNG({ width: W, height: H });
  for (let y = 0; y < H; y++) png.data.set(px.subarray((H - 1 - y) * W * 4, (H - y) * W * 4), y * W * 4);
  fs.writeFileSync(path.join(OUT, `still-${name}.png`), pngjs.PNG.sync.write(png));
}
// [name, his spot (x, z, facing deg), camera position, look-at, settle steps]
const SHOTS = [
  ['porch', [0.95, 4.6, 180], [2.9, 1.25, 7.2], [0.7, 1.35, 3.1]],
  ['house', [0.95, 9.6, 180], [-1.8, 1.6, 16.5], [0.2, 2.0, 3.0]],
  ['door', [0.95, 2.4, 0], [0.4, 1.3, -0.6], [1.0, 1.0, 3.2]],
  ['sofa', [1.2, -1.2, 250], [-0.7, 1.15, 1.6], [-2.5, 0.5, 0.2]],
  ['table', [2.0, 1.6, 200], [1.0, 1.0, 1.0], [-0.6, 0.3, -1.4]],
  ['entry', [-0.6, 0.4, 60], [-0.2, 1.4, 0.4], [2.2, 0.8, 2.8]],
];
for (const [name, him, cp, at] of SHOTS) {
  st.pos.set(him[0], 0, him[1]); st.facing = him[2] * Math.PI / 180;
  for (let i = 0; i < 40; i++) game.step(1 / 30);
  cam.position.set(...cp); cam.lookAt(...at);
  grab(name);
}
console.log('stills', SHOTS.map((s) => s[0]).join(' '), '->', OUT);
