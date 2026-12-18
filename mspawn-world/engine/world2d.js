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
import { loadRig2D, drawFigure, restPose, walkPose, pressPose, FIG_TOP, FIG_FEET } from './rig2d.js';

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
          window: [1222, 324, 1508, 552] },
  lot: { feet: { xmin: 80, xmax: 1970, ymin: 800, ymax: 1080 }, height: (y) => 360 + (y - 905) * 1.05, start: [260, 905] },
};

const hexRGB = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];

export async function createWorld2D({ base = '', loadImage, loadText, makeCanvas }) {
  const cfg = yamlLoad(await loadText(base + 'mspawn-world/world.yaml'));
  const img = await loadRig2D((p) => loadImage(base + p));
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
    walkPhase: 0, moving: 0,
    press: null,                    // seconds into a press, or null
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
    state.fade = 0; state.after = 0;
  }

  function step(dt) {
    state.t += dt;
    if (wantPress && state.press === null) state.press = 0;
    wantPress = false;
    const sc = SCENES[state.zone];
    if (state.press === null) {
      const k = sc.height(state.pos[1]) / 360;
      state.pos[0] += move.x * speedPx * k * dt;
      state.pos[1] += move.y * speedPx * 0.45 * k * dt;
      state.pos[1] = Math.min(sc.feet.ymax, Math.max(sc.feet.ymin, state.pos[1]));
      if (state.zone === 'room' && state.pos[0] > sc.feet.xmax) { state.zone = 'lot'; state.pos = [SCENES.lot.feet.xmin + 20, 905]; }
      else if (state.zone === 'lot' && state.pos[0] < SCENES.lot.feet.xmin) { state.zone = 'room'; state.pos = [SCENES.room.feet.xmax - 20, 930]; }
      state.pos[0] = Math.min(SCENES[state.zone].feet.xmax + 30, Math.max(SCENES[state.zone].feet.xmin - 30, state.pos[0]));
      const m = Math.min(1, Math.hypot(move.x, move.y));
      state.moving += (m - state.moving) * Math.min(1, dt * 10);
      state.walkPhase += dt * 0.55 * (m > 0.05 ? 1 : 0);   // one full cycle (two steps) ~1.8 s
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
    if (state.moving > 0.05) {
      const w = walkPose(state.walkPhase);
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
  function draw(ctx, W, H, cam = { cx: PLATE_W / 2, cy: PLATE_H / 2, zoom: 1 }) {
    const zone = state.zone, k = Math.max(W / PLATE_W, H / PLATE_H) * cam.zoom;
    ctx.save();
    ctx.fillStyle = '#07060D'; ctx.fillRect(0, 0, W, H);
    ctx.translate(W / 2, H / 2); ctx.scale(k, k); ctx.translate(-cam.cx, -cam.cy);
    const cur = look(zone, state.light[zone]);
    if (state.fade < 1 && state.prevLight) {
      ctx.drawImage(look(zone, state.prevLight), 0, 0);
      ctx.globalAlpha = state.fade; ctx.drawImage(cur, 0, 0); ctx.globalAlpha = 1;
    } else ctx.drawImage(cur, 0, 0);

    // figure: feet on the plate, height by depth
    const [fx, fy] = state.pos, hPx = SCENES[zone].height(fy), s = hPx / (FIG_FEET - FIG_TOP);
    ctx.save();                                           // contact shadow
    ctx.fillStyle = 'rgba(8,4,16,0.45)';
    ctx.beginPath(); ctx.ellipse(fx, fy + 4, hPx * 0.2, hPx * 0.035, 0, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
    const fig = makeCanvas(1100, 1500), f = fig.getContext('2d');
    const p = pose();
    state.log = drawFigure(f, img, p);
    rim(fig, hexRGB(cfg.colors[state.light[zone]]), zone === 'lot' ? 1 : 0.7, zone === 'lot' ? 1 : -1);
    ctx.drawImage(fig, fx - 550 * s, fy - FIG_FEET * s, 1100 * s, 1500 * s);
    ctx.restore();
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

  return {
    cfg, state, step, draw, pose,
    input(i) { if (i.move) move = i.move; if (i.press) wantPress = true; },
    remoteColor: () => cfg.colors[state.light[state.zone]],
  };
}
