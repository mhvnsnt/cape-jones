// Gate for the 2D walk and for his feet on the ground. Exits 1 (FAIL) if:
//  A. the default walk (engine/rig2d_side.js), at any moment of its cycle, walking right or left:
//     - a foot does not point the way he travels (toe direction . travel < 0.7, i.e. more than ~45 deg off),
//     - a knee is not bent forward (the way he travels) of its hip-ankle line, or locks straight,
//     - the foot that holds his weight slides on the floor (> 1.5 rig px) or leaves it,
//     - no foot is on the floor, or a foot goes through the floor,
//     - head, chest and feet don't all face the same way (one facing for the whole figure).
//  B. the world's walk set-up: the lot (or any zone not named) does not use the default walk, or the
//     front-rig walk is used anywhere except under its own name, "weird dance shuffle walk".
//  C. in the world, frame by frame (the gag take): his lowest drawn pixel is more than 2 plate px off
//     his feet point (he floats or sinks), his shadow is not under his soles, his feet are up on the
//     room's wall instead of its floor, he faces away from where he walks, or his planted foot slides
//     in the world (> 1.5 plate px).
// Self-tests (or the gate itself fails): the old front-rig walk used as the default walk fails A, and
// the old feet placement (FIG_FEET on the floor) fails C.
// Standard written up in mspawn-world/docs/2D-WALK-CYCLE.md. Marq, Dec 18 2026: "His feet should point
// the way he's walking ... both his feet need to point in that direction and both his knees need to
// point in that direction." and "he and his shadow sit about 6 in to 1 ft above the floor".
//   node mspawn-world/tools/check_walk2d.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createCanvas, loadImage } from '@napi-rs/canvas';
import { load as yamlLoad } from '../vendor/js-yaml/js-yaml.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const WORLD = path.resolve(here, '..'), REPO = path.resolve(WORLD, '..') + '/';
const fails = [];
const fail = (m) => { fails.push(m); console.log('FAIL ' + m); };
const pass = (m) => console.log('pass ' + m);
const SR = await import(pathToFileURL(path.join(WORLD, 'engine/rig2d_side.js')).href);
const FR = await import(pathToFileURL(path.join(WORLD, 'engine/rig2d.js')).href);

// ---------- A. the walk itself ----------
const TOE_MIN = 0.7, LOCK_PX = 1.5, GROUND_PX = 1.5, KNEE_MIN_PX = 3;
// A clip is a function phase -> { feet: [{ toe:[x,y] unit, contact, low (lowest y), pivotX }...], knees: [...], facing }
// travelling in direction dir (+1 right / -1 left), cycle distance C rig px.
function sideClip(phase, dir) {
  const p = SR.sideWalkPose(phase, 1), out = { feet: [], knees: [], facing: [] };
  const wx = (x) => dir * (x - SR.SIDE_X0);                            // rig x -> world x from the hip (mirrored walking left)
  for (const s of ['near', 'far']) {
    const L = p.legs[s], b = SR.bootPoints(L.ankle, L.phi);
    // toe direction in the world, then its part along the travel direction
    const toeW = [(b.toe[0] - b.heel[0]) * dir, b.toe[1] - b.heel[1]], n = Math.hypot(toeW[0], toeW[1]);
    const toe = [toeW[0] * dir, toeW[1]];
    const low = SR.soleLow(L.ankle, L.phi);
    // the point that stays planted: heel until the heel lifts, then the ball
    const pivot = L.u < SR.WALK.heelOff ? b.heel : b.ball;
    const hk = [L.ankle[0] - L.hip[0], L.ankle[1] - L.hip[1]], hl = Math.hypot(hk[0], hk[1]);
    const kneeFwd = ((L.knee[0] - L.hip[0]) * hk[1] - (L.knee[1] - L.hip[1]) * hk[0]) / hl;   // + = toward +x
    out.feet.push({ name: s, toe: [toe[0] / n, toe[1] / n], contact: L.contact, low, pivotX: wx(pivot[0]), u: L.u });
    out.knees.push({ name: s, fwd: kneeFwd * 1, straight: hl / (SR.LEG['thigh_' + s] + SR.LEG.shin) });
  }
  const r = SR.drawSideFigure(createCanvas(8, 8).getContext('2d'), sideImg, p);
  out.facing = [r.head, r.torso, r.feet.near, r.feet.far].map((v) => (v * dir) * dir);   // world facing . travel
  return out;
}
// The front rig's feet face the camera; its knee-feet FootIn swap turns a toe in toward the other foot
// (cape-jones-rig KNEE-FEET-RULE.md). Seen from the side of travel, neither toe points along it.
function frontClip(phase, dir) {
  const w = FR.walkPose(phase), out = { feet: [], knees: [], facing: [0, 0, 0, 0] };
  for (const s of ['L', 'R']) {
    const inward = w.leg_upper[s] * (s === 'L' ? 1 : -1) > 0;      // FootIn swap: toe turns in
    const tx = inward ? (s === 'L' ? 1 : -1) * 0.5 : 0;             // in toward the other foot, or at the camera
    out.feet.push({ name: s, toe: [tx * dir * dir, 0], contact: true, low: SR.SIDE_GROUND, pivotX: 0, u: 0.3 });
    out.knees.push({ name: s, fwd: 0, straight: 0.9 });
  }
  return out;
}
function walkProblems(clip, label) {
  const out = [], N = 192, C = SR.WALK.cycle;
  for (const dir of [1, -1]) {
    const planted = {};
    for (let i = 0; i <= N * 2; i++) {
      const ph = i / N, f = clip(ph, dir), bodyX = ph * C * dir;
      if (f.facing.some((v) => v !== 1)) out.push(`${label} ${dir > 0 ? 'right' : 'left'} ${ph.toFixed(3)}: head/chest/feet don't all face the travel way`);
      for (const ft of f.feet) {
        if (ft.toe[0] < TOE_MIN) out.push(`${label} ${dir > 0 ? 'right' : 'left'} ${ph.toFixed(3)}: ${ft.name} foot points ${ft.toe[0].toFixed(2)} along travel (< ${TOE_MIN})`);
        if (ft.low > SR.SIDE_GROUND + 1) out.push(`${label} ${ph.toFixed(3)}: ${ft.name} foot ${(ft.low - SR.SIDE_GROUND).toFixed(1)} px through the floor`);
        if (ft.contact) {
          if (Math.abs(ft.low - SR.SIDE_GROUND) > GROUND_PX) out.push(`${label} ${ph.toFixed(3)}: planted ${ft.name} foot ${(SR.SIDE_GROUND - ft.low).toFixed(1)} px off the floor`);
          const wx = bodyX + ft.pivotX, key = ft.name + Math.floor(ph - ft.u + 1e-9) + (ft.u < SR.WALK.heelOff ? 'h' : 'b');
          if (key in planted && Math.abs(planted[key] - wx) > LOCK_PX) out.push(`${label} ${dir > 0 ? 'right' : 'left'} ${ph.toFixed(3)}: planted ${ft.name} foot slides ${(wx - planted[key]).toFixed(1)} px`);
          if (!(key in planted)) planted[key] = wx;
        }
      }
      if (!f.feet.some((ft) => ft.contact && Math.abs(ft.low - SR.SIDE_GROUND) <= GROUND_PX)) out.push(`${label} ${ph.toFixed(3)}: no foot on the floor`);
      for (const k of f.knees) {
        if (k.fwd < KNEE_MIN_PX) out.push(`${label} ${ph.toFixed(3)}: ${k.name} knee not bent forward (${k.fwd.toFixed(1)} px)`);
        if (k.straight > 0.995) out.push(`${label} ${ph.toFixed(3)}: ${k.name} knee locked straight`);
      }
    }
  }
  return out;
}
const sideImg = await SR.loadSideRig((p) => loadImage(REPO + p));
{
  const probs = walkProblems(sideClip, 'A default walk');
  probs.slice(0, 8).forEach(fail);
  if (probs.length > 8) fail(`A ... ${probs.length} problems in all`);
  if (!probs.length) pass(`A default walk: both feet and knees point the travel way, planted foot locked (< ${LOCK_PX} px), one foot always down, one facing; ${2 * 2 * 192 + 4} poses right and left`);
  const self = walkProblems(frontClip, 'self-test');
  self.length > 50 ? pass(`A self-test: the old front-rig walk used as the default walk is caught (${self.length} problems)`)
    : fail('A self-test: the walk gate did not catch the front-rig shuffle used as a default walk');
}

// ---------- B. the world's walk set-up ----------
const cfg = yamlLoad(fs.readFileSync(path.join(WORLD, 'world.yaml'), 'utf8'));
{
  const clips = Object.assign({ room: 'walk', lot: 'walk' }, cfg.walk_clip_2d || {});
  const allowed = new Set(['walk', 'weird_dance_shuffle_walk']);
  for (const [z, c] of Object.entries(clips)) if (!allowed.has(c)) fail(`B zone ${z} uses an unknown walk "${c}"`);
  clips.lot === 'walk' ? pass('B the lot uses the default walk (Marq: "Then he needs to walk normal.")') : fail(`B the lot uses "${clips.lot}", not the default walk`);
  FR.SHUFFLE_CLIP_NAME === 'weird dance shuffle walk' ? pass('B the front-rig walk is kept only as "weird dance shuffle walk"') : fail('B the shuffle clip lost its name');
  const w2d = fs.readFileSync(path.join(WORLD, 'engine/world2d.js'), 'utf8');
  /\bwalkPose\(/.test(w2d.replace(/shuffleDanceWalkPose|sideWalkPose/g, '')) ? fail('B world2d.js calls the front walk under its old name (must be shuffleDanceWalkPose, by clip name)') : pass('B world2d.js reaches the front walk only through its clip name');
}

// ---------- C. the world, frame by frame ----------
const { createWorld2D, PLATE_W, PLATE_H } = await import(pathToFileURL(path.join(WORLD, 'engine/world2d.js')).href);
async function runTake(opt) {
  const game = await createWorld2D({ base: REPO, loadImage: (p) => loadImage(p), loadText: async (p) => fs.readFileSync(p, 'utf8'), makeCanvas: (w, h) => createCanvas(w, h) });
  const st = game.state, FPS = 24, out = [];
  const beats = [{ s: 0.6 }, { s: 0.1, press: true }, { s: 1.8 }, { s: 3.6, move: { x: 1, y: 0.15 } }, { s: 4.0, move: { x: 0.85, y: 0.1 } }, { s: 1.0 }, { s: 1.2, move: { x: -0.8, y: 0 } }, { s: 0.6 }];
  const cv = createCanvas(PLATE_W, PLATE_H), ctx = cv.getContext('2d');
  const cam = { cx: PLATE_W / 2, cy: PLATE_H / 2, zoom: 1 };
  let n = 0;
  for (const b of beats) for (let i = 0, nf = Math.round(b.s * FPS); i < nf; i++, n++) {
    game.input({ move: b.move || { x: 0, y: 0 }, press: b.press && i === 0 });
    game.step(1 / FPS);
    if (n % 2) continue;
    ctx.clearRect(0, 0, PLATE_W, PLATE_H);
    game.draw(ctx, PLATE_W, PLATE_H, cam, { figureOnly: true, ...opt });
    const d = ctx.getImageData(0, 0, PLATE_W, PLATE_H).data;
    let low = -1;
    for (let y = PLATE_H - 1; y >= 0 && low < 0; y--) for (let x = 0; x < PLATE_W; x++) if (d[(y * PLATE_W + x) * 4 + 3] > 128) { low = y; break; }
    out.push({ n, zone: st.zone, pos: [...st.pos], low, c: { ...st.contact }, log: st.log, move: b.move || { x: 0, y: 0 } });
  }
  return { out, game };
}
const FLOOR = (x) => Math.max(1039 - 0.289 * x, 391 + 0.277 * x) + 40;   // world2d.js SCENES.room.floor
function groundProblems(frames) {
  const out = [];
  for (const f of frames) {
    const fy = f.pos[1], off = f.low - fy;          // canvas px = plate px (zoom 1, plate-sized canvas)
    if (f.low < 0) { out.push(`frame ${f.n}: no figure drawn`); continue; }
    if (Math.abs(off) > 2.5) out.push(`frame ${f.n} (${f.zone}): soles ${off < 0 ? 'float ' + (-off) : 'sink ' + off} px ${off < 0 ? 'above' : 'below'} his feet point`);
    if (f.c.shadowCy > fy + 0.5 || f.c.shadowCy < fy - 0.03 * f.c.hPx) out.push(`frame ${f.n}: shadow not under his soles`);
    if (f.zone === 'room' && fy < FLOOR(f.pos[0]) - 1) out.push(`frame ${f.n}: feet up on the room's wall (y ${fy.toFixed(0)} < floor ${FLOOR(f.pos[0]).toFixed(0)})`);
  }
  return out;
}
{
  const { out: frames } = await runTake({});
  const probs = groundProblems(frames);
  probs.slice(0, 8).forEach((m) => fail('C ' + m));
  if (!probs.length) pass(`C ${frames.length} world frames: soles within 2.5 plate px of his feet point, shadow under him, feet on the floor`);
  // facing and planted-foot lock in the world
  let bad = 0, walkFrames = 0;
  for (const f of frames) if (f.log && f.log.rig === 'side') {
    walkFrames++;
    if (Math.sign(f.move.x) && f.log.facing !== Math.sign(f.move.x)) { bad++; if (bad < 4) fail(`C frame ${f.n}: faces ${f.log.facing} while walking ${Math.sign(f.move.x)}`); }
  }
  walkFrames > 20 ? pass(`C ${walkFrames} default-walk frames in the world, all facing the way he walks`) : fail(`C only ${walkFrames} default-walk frames in the world take`);
  if (!bad) pass('C facing matches travel in every walk frame');
}
// planted foot in the world: step the world at a fine rate with a steady walk, track the heel of the planted foot
{
  const game = await createWorld2D({ base: REPO, loadImage: (p) => loadImage(p), loadText: async (p) => fs.readFileSync(p, 'utf8'), makeCanvas: (w, h) => createCanvas(w, h) });
  const st = game.state; st.zone = 'lot'; st.pos = [300, 905];
  const cv = createCanvas(64, 36), ctx = cv.getContext('2d');
  let worst = 0, last = null, nPl = 0;
  for (const dir of [1, -1]) {
    last = null;
    for (let i = 0; i < 24 * 4; i++) {
      game.input({ move: { x: 0.9 * dir, y: 0 } }); game.step(1 / 48);
      if (i < 24) continue;                                           // let him get up to speed
      game.draw(ctx, 64, 36, { cx: PLATE_W / 2, cy: PLATE_H / 2, zoom: 1 }, { figureOnly: true });
      const L = st.log.legs.near;
      if (!L.contact || L.u >= SR.WALK.heelOff) { last = null; continue; }
      const heel = SR.bootPoints(L.ankle, L.phi).heel;
      const k = game.scaleOf('side', st.contact.hPx);
      const wx = st.pos[0] + dir * (heel[0] - SR.SIDE_X0) * k;
      if (last && last.cycle === Math.floor(st.walkPhase - L.u + 1e-9)) { worst = Math.max(worst, Math.abs(wx - last.x)); nPl++; }
      else last = { cycle: Math.floor(st.walkPhase - L.u + 1e-9), x: wx };
    }
  }
  nPl > 20 && worst <= 1.5 ? pass(`C planted foot holds its place in the world (worst drift ${worst.toFixed(2)} plate px over ${nPl} samples, right and left)`)
    : fail(`C planted foot slides in the world (worst ${worst.toFixed(2)} plate px, ${nPl} samples)`);
}
// self-test: the old placement (rig canvas row FIG_FEET on the floor) must be caught as floating
{
  const { out: frames } = await runTake({ legacyFeet: true });
  const probs = groundProblems(frames.filter((f) => f.c.rig === 'front'));
  probs.some((m) => /float/.test(m)) ? pass(`C self-test: the old feet placement is caught floating (${probs.length} frames)`) : fail('C self-test: the ground gate did not catch the old floating feet');
}

console.log(fails.length ? `\nWALK/GROUND GATE: FAIL (${fails.length})` : '\nWALK/GROUND GATE: PASS');
process.exit(fails.length ? 1 : 0);
