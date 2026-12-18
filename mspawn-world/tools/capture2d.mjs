// Headless capture of the world's 2D version. Runs engine/world2d.js (the
// same code the page runs) with a 2D canvas (@napi-rs/canvas), writes PNG
// frames and an MP4. No WebGL, no 3D scene, no xvfb needed.
//   node mspawn-world/tools/capture2d.mjs --out <dir> [--take gag] [--w 1280 --h 720]
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createCanvas, loadImage } from '@napi-rs/canvas';

const here = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(here, '..', '..') + '/';
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const OUT = path.resolve(arg('out', path.join(here, '..', 'proof')));
const TAKE = arg('take', 'gag');
const W = +arg('w', 1280), H = +arg('h', 720), FPS = 24;
const frameDir = path.join(OUT, 'frames-2d-' + TAKE);
fs.mkdirSync(frameDir, { recursive: true });

const { createWorld2D, PLATE_W, PLATE_H } = await import(pathToFileURL(path.join(here, '..', 'engine', 'world2d.js')).href);
const game = await createWorld2D({
  base: REPO,
  loadImage: (p) => loadImage(p),
  loadText: async (p) => fs.readFileSync(p, 'utf8'),
  makeCanvas: (w, h) => createCanvas(w, h),
});
const st = game.state;

// The take: a list of beats; each beat sets input and camera for a span.
const WIDE = () => ({ cx: PLATE_W / 2, cy: PLATE_H / 2, zoom: 1 });
const near = (z, dy = -0.42) => () => ({ cx: Math.min(PLATE_W - PLATE_W / 2 / z, Math.max(PLATE_W / 2 / z, st.pos[0])),
                                        cy: Math.min(PLATE_H - PLATE_H / 2 / z, Math.max(PLATE_H / 2 / z, st.pos[1] + dy * 360)), zoom: z });
const TAKES = {
  gag: [
    { s: 1.4, cam: WIDE },                                         // home, the LED room, breathing
    { s: 0.1, cam: WIDE, press: true },
    { s: 2.4, cam: WIDE },                                         // room goes red
    { s: 3.6, cam: WIDE, move: { x: 1, y: 0.15 } },                // walks out, right side: the weird dance shuffle walk (house only)
    { s: 4.2, cam: WIDE, move: { x: 0.85, y: 0.12 } },             // the lot, dim orange; now he walks normal (default walk)
    { s: 0.8, cam: WIDE },
    { s: 0.1, cam: near(1.4, -0.75), press: true },                       // remote up
    { s: 1.7, cam: near(1.4, -0.75) },                                    // click: broken-streetlight purple
    { s: 2.6, cam: WIDE },                                         // better. Not saved, better.
  ],
};
const beats = TAKES[TAKE];
if (!beats) throw new Error('unknown take ' + TAKE);

const canvas = createCanvas(W, H), ctx = canvas.getContext('2d');
let n = 0;
const logs = [];
for (const b of beats) {
  const frames = Math.round(b.s * FPS);
  for (let i = 0; i < frames; i++) {
    game.input({ move: b.move || { x: 0, y: 0 }, press: b.press && i === 0 });
    game.step(1 / FPS);
    const log = game.draw(ctx, W, H, b.cam());
    logs.push({ frame: n, zone: st.zone, light: st.light[st.zone], log });
    fs.writeFileSync(path.join(frameDir, `f${String(n).padStart(4, '0')}.png`), canvas.toBuffer('image/png'));
    n++;
  }
}
fs.writeFileSync(path.join(OUT, `drawlog-2d-${TAKE}.json`), JSON.stringify(logs));
const mp4 = path.join(OUT, `cape-jones-world-2d-${TAKE}.mp4`);
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(frameDir, 'f%04d.png'),
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', mp4]);
console.log(`2D take "${TAKE}": ${n} frames -> ${mp4}`);
