// Contact sheet of the default 2D walk (engine/rig2d_side.js): 8 moments of one cycle on a floor line.
//   node mspawn-world/tools/walk_strip.mjs --out <png>
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createCanvas, loadImage } from '@napi-rs/canvas';
const here = path.dirname(fileURLToPath(import.meta.url)), REPO = path.resolve(here, '..', '..') + '/';
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const m = await import(pathToFileURL(path.join(here, '..', 'engine', 'rig2d_side.js')).href);
const img = await m.loadSideRig((p) => loadImage(REPO + p));
const keys = [[0, 'contact'], [0.06, 'down'], [0.2, 'passing'], [0.36, 'up'], [0.5, 'contact'], [0.56, 'down'], [0.7, 'passing'], [0.86, 'up']];
const cw = 420, ch = 760, out = createCanvas(cw * keys.length, ch), o = out.getContext('2d');
o.fillStyle = '#2b2735'; o.fillRect(0, 0, out.width, ch);
keys.forEach(([ph, name], i) => {
  const c = createCanvas(m.SIDE_W, m.SIDE_H);
  m.drawSideFigure(c.getContext('2d'), img, m.sideWalkPose(ph));
  const sc = 0.5;
  o.drawImage(c, 300, 0, 840, 1500, i * cw, 10, 840 * sc, 1500 * sc);
  o.strokeStyle = '#d8b25a'; o.lineWidth = 2; o.beginPath(); o.moveTo(i * cw, 10 + m.SIDE_GROUND * sc); o.lineTo((i + 1) * cw, 10 + m.SIDE_GROUND * sc); o.stroke();
  o.fillStyle = '#eee'; o.font = '22px sans-serif'; o.fillText(`${name} ${ph.toFixed(2)}`, i * cw + 12, ch - 14);
});
fs.writeFileSync(arg('out', '/tmp/walk-strip.png'), out.toBuffer('image/png'));
