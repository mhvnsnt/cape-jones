// The world's 2D version: Cape Jones's 2D cutout rig on the owner's painted
// 2D backgrounds. Same world rules as the 3D version (world.yaml: zones,
// remote cycles, canon colors, fade), drawn only with a 2D canvas context.
//
// No 3D mesh, render, camera or WebGL is used here (tools/check_2d.mjs
// fails the build if this file or rig2d.js ever imports three or a .glb).
//
// Backgrounds:
//   room: cape-jones-rig/canonical-main-room-10-angles-20261101/
//         canonical-main-room-approved-2d-20261101.png  (approved 2026-11-01)
//   lot:  production/2d-parking-lot/purple-lot-layered-v2/composite-sodium.png
//         and composite-purple.png  (the 2D Purple Lot plates)
// The two places are one walk apart: walk off the room's right side and you
// are in the lot; walk off the lot's left side and you are home.
import { load as yamlLoad } from '../vendor/js-yaml/js-yaml.mjs';
import { makeGrader, gradePixels } from './grade.js';
import { loadRig2D, drawFigure, restPose, shuffleDanceWalkPose, pressPose, FIG_TOP, FIG_FEET } from './rig2d.js';
import { loadSideRig, drawSideFigure, sideWalkPose, SIDE_W, SIDE_H, SIDE_X0, WALK } from './rig2d_side.js';
// Wave 3 (Muse Fringe, Dec 26): sharp contain-fit art path + save/load
// parity with the 3D view on the same slot (src/chimera-wave2/capeDefs.js).
import { containFit } from '../../src/chimera-wave3/artFit.js';
import { createCapeRooms, saveSlot, loadSlot } from '../../src/chimera-wave2/capeDefs.js';

export const PLATES = {
  room: 'cape-jones-rig/canonical-main-room-10-angles-20261101/canonical-main-room-approved-2d-20261101.png',
  lot_sodium: 'production/2d-parking-lot/purple-lot-layered-v2/composite-sodium.png',
  lot_purple: 'production/2d-parking-lot/purple-lot-layered-v2/composite-purple.png',
};
export const PLATE_W = 2048, PLATE_H = 1152;

// Where he can stand on each plate (plate px) and how tall he reads there.
// Lot: feet (1000, 905) at 360 px tall, the Purple Lot cut's own numbers.
// Room: measured from the approved plate's armchair (about 170 px tall with
// its feet on y 770; he stands a little over twice its height).
const SCENES = {
  room: { feet: { xmin: 180, xmax: 1960, ymin: 820, ymax: 1100 }, height: (y) => 360 + (y - 770) * 1.15, start: [700, 930],
          window: [1222, 324, 1508, 552],
          // where the walls meet the floor on the approved plate (measured from its painted lines:
          // left wall (100,1010)-(900,777), right wall (1700,862)-(2000,945)); his feet stay on the floor,
          // at least 40 px in front of the wall line, never up on the wall
          floor: (x) => Math.max(1039 - 0.289 * x, 391 + 0.277 * x) + 40 },
  lot: { feet: { xmin: 80, xmax: 1970, ymin: 800, ymax: 1080 }, height: (y) => 360 + (y - 905) * 1.05, start: [260, 905], floor: () => 800 },
};

const hexRGB = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];

export async function createWorld2D({ base = '', loadImage, loadText, makeCanvas }) {
  const cfg = yamlLoad(await loadText(base + 'mspawn-world/world.yaml'));
  const img = await loadRig2D((p) => loadImage(base + p));
  const sideImg = await loadSideRig((p) => loadImage(base + p));
  // Which walk each zone uses (world.yaml walk_clip_2d). 'walk' = the real default walk (side view,
  // engine/rig2d_side.js); 'weird_dance_shuffle_walk' = the old front-rig walk, kept only by that name.
  const clips = Object.assign({ room: 'walk', lot: 'walk' }, cfg.walk_clip_2d || {});
  // Figure heights: both rigs are drawn so head top to sole is the same plate height at a depth.
  const soleRow = (c) => { const w = c.width, h = c.height, d = c.getContext('2d').getImageData(0, 0, w, h).data;
    for (let y = h - 1; y >= 0; y--) for (let x = 0; x < w; x++) if (d[(y * w + x) * 4 + 3] > 128) return y; return h - 1; };
  const topRow = (c) => { const w = c.width, h = c.height, d = c.getContext('2d').getImageData(0, 0, w, h).data;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (d[(y * w + x) * 4 + 3] > 128) return y; return 0; };
  const figH = {};
  { const c = makeCanvas(1100, 1500); drawFigure(c.getContext('2d'), img, restPose()); figH.front = soleRow(c) - topRow(c); }
  { const c = makeCanvas(SIDE_W, SIDE_H); drawSideFigure(c.getContext('2d'), sideImg, sideWalkPose(0.3, 0)); figH.side = soleRow(c) - topRow(c); }
  // plate px per rig px for a figure hPx tall (hPx keeps its old meaning: head top to FIG_FEET on the front rig)
  const frontVisible = figH.front / (FIG_FEET - FIG_TOP);
  const scaleOf = (rig, hPx) => rig === 'side' ? hPx * frontVisible / figH.side : hPx / (FIG_FEET - FIG_TOP);
  const grader = makeGrader(JSON.parse(await loadText(base + 'mspawn-world/assets/grades.json')));
  const plates = {};
  for (const [k, p] of Object.entries(PLATES)) plates[k] = await loadImage(base + p);

  // Light looks, built once: each canon color gets its own version of the plate.
  // Room: the approved plate IS the led_violet look; other colors turn the
  // room's light hue to that color (window kept as painted, it's outside).
  // Lot: sodium and broken-streetlight purple are the two painted plates;
  // other colors turn the purple plate's light to that hue.
  const looks = {};
  function look(zone, name) {
    const key = zone + ':' + name;
    if (looks[key]) return looks[key];
    const c = makeCanvas(PLATE_W, PLATE_H), x = c.getContext('2d');
    if (zone === 'lot' && name === 'sodium') x.drawImage(plates.lot_sodium, 0, 0);
    else if (zone === 'lot' && name === 'broken_streetlight') x.drawImage(plates.lot_purple, 0, 0);
    else if (zone === 'room' && name === 'led_violet') x.drawImage(plates.room, 0, 0);
    else {
      const src = zone === 'room' ? plates.room : plates.lot_purple;
      x.drawImage(src, 0, 0);
      x.globalCompositeOperation = 'hue'; x.globalAlpha = 0.9;
      x.fillStyle = cfg.colors[name]; x.fillRect(0, 0, PLATE_W, PLATE_H);
      x.globalCompositeOperation = 'multiply'; x.globalAlpha = 0.14; x.fillRect(0, 0, PLATE_W, PLATE_H);
      x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1;
      if (zone === 'room') {
        const [x0, y0, x1, y1] = SCENES.room.window;
        x.drawImage(src, x0, y0, x1 - x0, y1 - y0, x0, y0, x1 - x0, y1 - y0);
      }
    }
    return (looks[key] = c);
  }

  const state = {
    zone: 'room',
    pos: [...SCENES.room.start],
    light: { room: cfg.start_light.room, lot: cfg.start_light.lot },
    prevLight: null, fade: 1,
    walkPhase: 0, moving: 0, facing: 1, rig: 'front', contact: null,
    press: null,                    // seconds into a press, or null
    presses: 0, hour: 20,           // Wave 3: save-slot parity fields
    after: 0,                       // seconds since the last click (smug side-eye)
    t: 0, log: [],
  };
  let move = { x: 0, y: 0 }, wantPress = false;
  const speedPx = 300;              // plate px / s across the plate at full height

  function click() {
    const zone = state.zone, cyc = cfg.remote[zone + '_cycle'];
    const i = cyc.indexOf(state.light[zone]);
    state.prevLight = state.light[zone];
    state.light[zone] = cyc[(i + 1) % cyc.length];
    state.fade = 0; state.after = 0; state.presses++;
  }

  function step(dt) {
    state.t += dt;
    if (wantPress && state.press === null) state.press = 0;
    wantPress = false;
    const sc = SCENES[state.zone];
    if (state.press === null) {
      const hNow = sc.height(state.pos[1]), k = hNow / 360;
      if (Math.abs(move.x) > 0.05) state.facing = Math.sign(move.x);
      const side = clips[state.zone] === 'walk';
      // real walk: he moves exactly as far as his planted foot pushes him (stride x cadence), so the
      // foot holding his weight never slides on the floor (tools/check_walk2d.mjs)
      const vx = side ? move.x * WALK.rate * WALK.cycle * scaleOf('side', hNow) : move.x * speedPx * k;
      state.pos[0] += vx * dt;
      state.pos[1] += move.y * speedPx * 0.45 * k * dt;
      state.pos[1] = Math.min(sc.feet.ymax, Math.max(sc.feet.ymin, sc.floor(state.pos[0]), state.pos[1]));
      if (state.zone === 'room' && state.pos[0] > sc.feet.xmax) { state.zone = 'lot'; state.pos = [SCENES.lot.feet.xmin + 20, 905]; }
      else if (state.zone === 'lot' && state.pos[0] < SCENES.lot.feet.xmin) { state.zone = 'room'; state.pos = [SCENES.room.feet.xmax - 20, 930]; }
      state.pos[0] = Math.min(SCENES[state.zone].feet.xmax + 30, Math.max(SCENES[state.zone].feet.xmin - 30, state.pos[0]));
      const m = Math.min(1, Math.hypot(move.x, move.y));
      state.moving += (m - state.moving) * Math.min(1, dt * 10);
      if (side) state.walkPhase += dt * WALK.rate * Math.abs(move.x);
      else state.walkPhase += dt * 0.55 * (m > 0.05 ? 1 : 0);   // shuffle: one full cycle (two steps) ~1.8 s
      state.rig = side && state.moving > 0.25 ? 'side' : 'front';
    } else {
      const before = state.press;
      state.press += dt;
      const clickAt = 0.55 * 1.6;
      if (before < clickAt && state.press >= clickAt) click();
      if (state.press >= 1.6) state.press = null;
    }
    state.fade = Math.min(1, state.fade + dt / cfg.remote.fade_s);
    state.after += dt;
  }

  function pose() {
    let p = restPose();
    const br = Math.sin(state.t * 2 * Math.PI / 3.6);
    p.bob = br * 2.5;                                    // breathing
    p.cape = { sweep: Math.sin(state.t * 0.9) * 0.015, flare: 0.02 + 0.01 * br, lift: 0 };
    if (state.moving > 0.05 && clips[state.zone] !== 'walk') {
      const w = shuffleDanceWalkPose(state.walkPhase);
      for (const k of ['arm_upper', 'arm_lower', 'leg_upper', 'leg_lower'])
        for (const s of ['L', 'R']) p[k][s] += (w[k][s] - p[k][s]) * state.moving;
      p.bob = w.bob * state.moving + p.bob * (1 - state.moving);
      p.sway = w.sway * state.moving; p.cape = w.cape;
    }
    if (state.press !== null) p = pressPose(state.press / 1.6, p);
    if (state.press === null && state.after > 0.5 && state.after < 3.2) { p.eyes = 'smug'; p.head_x = 3; }
    return p;
  }

  // Draw the world into ctx at W x H. cam = { cx, cy, zoom } on the plate
  // (zoom 1 = the whole plate). Returns the figure's draw log.
  function draw(ctx, W, H, cam = { cx: PLATE_W / 2, cy: PLATE_H / 2, zoom: 1 }, opt = {}) {
    const zone = state.zone;
    // Wave 3 sharp art: contain-fit, uniform scale capped at 1 — the plate
    // is never squeezed, cropped to fill, or upscaled past its own pixels.
    const k = containFit(PLATE_W, PLATE_H, W, H).scale * cam.zoom;
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
    ctx.save();
    if (!opt.figureOnly) { ctx.fillStyle = '#07060D'; ctx.fillRect(0, 0, W, H); }
    ctx.translate(W / 2, H / 2); ctx.scale(k, k); ctx.translate(-cam.cx, -cam.cy);
    const cur = look(zone, state.light[zone]);
    if (opt.figureOnly) { /* figure alone on a clear canvas (the ground gate reads it) */ }
    else if (state.fade < 1 && state.prevLight) {
      ctx.drawImage(look(zone, state.prevLight), 0, 0);
      ctx.globalAlpha = state.fade; ctx.drawImage(cur, 0, 0); ctx.globalAlpha = 1;
    } else ctx.drawImage(cur, 0, 0);

    // figure: soles flush on the plate at his feet point, height by depth
    const [fx, fy] = state.pos, hPx = SCENES[zone].height(fy), rig = state.press === null ? state.rig : 'front';
    const s = scaleOf(rig, hPx);
    if (!opt.figureOnly) {
      ctx.save();                                         // contact shadow: centred on the soles, under him
      ctx.fillStyle = 'rgba(8,4,16,0.45)';
      ctx.beginPath(); ctx.ellipse(fx, fy - hPx * 0.004, hPx * (rig === 'side' ? 0.24 : 0.2), hPx * 0.03, 0, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }
    let fig, anchorX;
    if (rig === 'side') {
      fig = makeCanvas(SIDE_W, SIDE_H); const f = fig.getContext('2d');
      if (state.facing < 0) { f.translate(SIDE_W, 0); f.scale(-1, 1); }
      const sp = sideWalkPose(state.walkPhase, state.moving); sp.facing = state.facing;
      const r = drawSideFigure(f, sideImg, sp);
      state.log = { rig: 'side', order: r.order, facing: state.facing, phase: state.walkPhase,
                    legs: { near: sp.legs.near, far: sp.legs.far } };
      anchorX = state.facing < 0 ? SIDE_W - SIDE_X0 : SIDE_X0;
    } else {
      fig = makeCanvas(1100, 1500);
      state.log = drawFigure(fig.getContext('2d'), img, pose());
      anchorX = 550;
    }
    const f = fig.getContext('2d');
    // color key on him: he takes the light's color like a lit surface (multiply, so his black cape stays
    // black, cape-jones-rig/COMPOSITING-LIGHTING-SPEC.md) and the scene's density (a night lot is darker
    // than his model-sheet paint), so he sits in the same light as the plate before the frame grade below.
    // The same pass finds his lowest opaque row (the sole that's on the ground).
    let sole = 0;
    { const ck = cfg.color_key_2d[zone], dn = 1 - cfg.density_2d[zone], lc = hexRGB(cfg.colors[state.light[zone]]);
      const m = lc.map((v) => dn * (1 - ck + ck * v / 255));
      const id = f.getImageData(0, 0, fig.width, fig.height), d = id.data, w = fig.width;
      for (let i = 0; i < d.length; i += 4) if (d[i + 3]) { d[i] *= m[0]; d[i + 1] *= m[1]; d[i + 2] *= m[2]; if (d[i + 3] > 128) sole = (i >> 2) / w | 0; }
      f.putImageData(id, 0, 0); }
    if (!opt.figureOnly) rim(fig, hexRGB(cfg.colors[state.light[zone]]), zone === 'lot' ? 1 : 0.7, zone === 'lot' ? 1 : -1);
    // the old placement put the rig canvas's FIG_FEET row on the floor: his real soles sit above that
    // row, so he floated (Marq, Dec 18). Now his measured sole row lands on fy.
    const footRow = opt.legacyFeet && rig === 'front' ? FIG_FEET : sole;
    ctx.drawImage(fig, fx - anchorX * s, fy - footRow * s, fig.width * s, fig.height * s);
    state.contact = { fy, sole: fy - footRow * s + sole * s, shadowCy: fy - hPx * 0.004, hPx, rig, fx };
    ctx.restore();
    // whole-frame grade: the light's own grade (world.yaml grade:, production/pipeline/grades.py) over
    // plate and figure together, faded with the light; the 2D plates are painted in their light already,
    // so the 2D strength is its own (grade_strength_2d)
    if (!opt.figureOnly) { const gw = {}, gs = cfg.grade_strength_2d[zone], cg = cfg.grade[state.light[zone]];
      if (state.fade < 1 && state.prevLight) { const pg = cfg.grade[state.prevLight]; gw[pg] = (gw[pg] || 0) + (1 - state.fade) * gs; gw[cg] = (gw[cg] || 0) + state.fade * gs; }
      else gw[cg] = gs;
      const id = ctx.getImageData(0, 0, W, H); gradePixels(id.data, grader.blend(gw)); ctx.putImageData(id, 0, 0); }
    return state.log;
  }

  // 2-4 px rim on the side facing the light, in the light's color (the
  // Purple Lot cut's rim, done with canvas compositing). Suit stays white.
  function rim(fig, rgb, strength, side) {
    const w = fig.width, h = fig.height, r = makeCanvas(w, h), x = r.getContext('2d');
    x.drawImage(fig, 0, 0);
    x.globalCompositeOperation = 'source-in';
    x.fillStyle = `rgb(${rgb[0]},${rgb[1]},${rgb[2]})`; x.fillRect(0, 0, w, h);
    x.globalCompositeOperation = 'destination-out';
    x.drawImage(fig, 9 * side, 3);
    const fc = fig.getContext('2d');
    fc.globalCompositeOperation = 'source-atop'; fc.globalAlpha = 0.75 * strength;
    fc.drawImage(r, 0, 0);
    fc.globalCompositeOperation = 'source-over'; fc.globalAlpha = 1;
  }

  // Wave 3: K/L parity — same slot as the 3D view. 2D-only fields (zone,
  // plate pos) ride in extra; light/presses/hour are shared both ways, and
  // loading a 3D save lands at the saved room's district scene start.
  const rooms = createCapeRooms();
  function saveGame(storage) {
    rooms.enter(state.zone === 'lot' ? 'lot_ground' : 'living_room');
    return saveSlot(rooms, { view: '2d', zone: state.zone, pos: [...state.pos],
      light: { ...state.light }, presses: state.presses, hour: state.hour }, storage);
  }
  function loadGame(storage) {
    const r = loadSlot(storage);
    if (!r.ok) return r;
    if (r.extra.light) state.light = { ...r.extra.light };
    if (Number.isFinite(r.extra.presses)) state.presses = r.extra.presses;
    if (Number.isFinite(r.extra.hour)) state.hour = r.extra.hour;
    state.zone = r.extra.zone || (r.system.rooms.get(r.system.current)?.district === 'lot' ? 'lot' : 'room');
    state.pos = Array.isArray(r.extra.pos) ? [...r.extra.pos] : [...SCENES[state.zone].start];
    state.prevLight = null; state.fade = 1;
    return { ok: true, zone: state.zone };
  }

  return {
    cfg, state, step, draw, pose, scaleOf, clips, saveGame, loadGame,
    input(i) { if (i.move) move = i.move; if (i.press) wantPress = true;
               if (i.save) saveGame(); if (i.load) loadGame(); },
    remoteColor: () => cfg.colors[state.light[state.zone]],
  };
}
