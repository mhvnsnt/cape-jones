// Cape Jones 2D SIDE rig and his real default walk.
//
// Pieces: the owner's own side sheet ("Mars side sheet", side-pack-new-20261101/,
// the BASE side pack), copied (not moved) to cape-jones-rig/side-walk-rig-20261218/pieces/.
// Idle placement of record: side-rig-fixed-20261101/build_side_rig_fixed.py
// (side-idle-arms-down-fixed-20261101.png), canvas 1400x1600, ground 1450.
// Only 2D PNG pieces and a 2D canvas context are used here.
//
// The walk is built the standard way (contact, down, passing, up; Richard
// Williams' Animator's Survival Kit / Preston Blair), written up in
// mspawn-world/docs/2D-WALK-CYCLE.md:
//   - the figure faces the way he travels: head, chest, hips, both knees and
//     both feet point the same way (tools/check_walk2d.mjs fails anything else)
//   - each foot is planted on the ground and LOCKED in the world while it holds
//     his weight (heel strike -> flat -> roll off the ball), then swings forward
//   - legs are two-bone IK from the hip to the ankle, knee always bent forward
//   - the hips drop on the down (just after contact) and rise on the up
//   - arms swing opposite the legs, the cape trails
// Drawn facing screen-right; the world mirrors the whole figure to walk left.

export const SIDE_PIECES_DIR = 'cape-jones-rig/side-walk-rig-20261218/pieces/';
export const SIDE_W = 1400, SIDE_H = 1600, SIDE_GROUND = 1450;
export const SIDE_X0 = 660;                       // hip x on the side canvas (the figure's root)

// piece: file, scale, pivot (local px), end (local px) for bones
const PIECE = {
  cape_long:  { f: 'side_cape_long.png', k: 1.15, idle: [410, 380], anchor: [225, 2] },
  cape_drape: { f: 'side_cape_drape.png', k: 0.9, idle: [430, 350], anchor: [140, 20] },
  pelvis:     { f: 'side_pelvis_hip_walk.png', k: 1.25, idle: [570, 790] },   // socket closed: tools/make_walk_pelvis.py
  torso:      { f: 'side_torso_belt.png', k: 1.3, idle: [560, 360] },
  cowl:       { f: 'side_cowl_neck.png', k: 1.3, idle: [600, 280] },
  head:       { f: 'side_head_profile.png', k: 1.3, idle: [600, 120], anchor: [80, 170] },
  thigh_near: { f: 'side_thigh_left.png', k: 1, P: [72, 54], E: [85, 297] },
  thigh_far:  { f: 'side_thigh_right.png', k: 1, P: [66, 53], E: [75, 300] },
  shin:       { f: 'side_shin_right.png', k: 1, P: [60, 40], E: [56, 262] },
  boot_near:  { f: 'side_boot_left.png', k: 1, P: [45, 95] },
  boot_far:   { f: 'side_boot_right.png', k: 1, P: [45, 95] },
  uarm_near:  { f: 'side_upper_arm_left.png', k: 1.2, idle: [640, 400], P: [67, 60], E: [54, 240] },
  uarm_far:   { f: 'side_upper_arm_right.png', k: 1.15, idle: [570, 410], P: [72, 60], E: [72, 240] },
  forearm:    { f: 'side_forearm_gauntlet_right.png', k: 1.1, P: [15, 53], E: [226, 52] },
  fist:       { f: 'side_fist_right.png', k: 1.1, P: [10, 55], E: [120, 55] },
};
// boot points relative to its ankle pivot, flat on the ground (sole row 198)
const BOOT = { heel: [8 - 45, 198 - 95], ball: [140 - 45, 198 - 95], toe: [190 - 45, 190 - 95] };
// the boot's real sole outline (lowest opaque row per column of both boot pieces), relative to the ankle
const SOLE = [[8, 192], [16, 195], [24, 196], [32, 196], [40, 197], [48, 196], [56, 195], [64, 193], [72, 194], [80, 196],
  [88, 197], [96, 198], [104, 200], [112, 200], [120, 200], [128, 201], [136, 200], [144, 200], [152, 199], [160, 198],
  [168, 196], [176, 194], [184, 192], [192, 187]].map(([x, y]) => [x - 45, y + 1 - 95]);
// lowest point of the boot's sole for ankle A and pitch phi (deg, toe up +)
export function soleLow(A, phi) { const r = -phi * Math.PI / 180; let m = -Infinity;
  for (const q of SOLE) m = Math.max(m, A[1] + q[0] * Math.sin(r) + q[1] * Math.cos(r)); return m; }

// The hip joint is the pelvis piece's own socket centre (77,113) x1.25 at its idle place (570,790);
// both thighs pivot there (+-4 px for depth) and sit under the pelvis, so the thigh balls are covered.
const IDLE_HIP = [570 + 77 * 1.25, 790 + 113 * 1.25];

export const SIDE_LAYER_ORDER = [
  'cape_long', 'cape_drape',
  'uarm_far', 'forearm_far', 'fist_far',
  'thigh_far', 'shin_far', 'boot_far',
  'thigh_near', 'shin_near', 'boot_near',
  'pelvis', 'torso', 'cowl', 'head',
  'uarm_near', 'forearm_near', 'fist_near',
];

export async function loadSideRig(loadImage) {
  const img = {};
  await Promise.all(Object.entries(PIECE).map(async ([k, p]) => { img[k] = await loadImage(SIDE_PIECES_DIR + p.f); }));
  return img;
}

const D = Math.PI / 180;
const rot = ([x, y], r) => [x * Math.cos(r) - y * Math.sin(r), x * Math.sin(r) + y * Math.cos(r)];
const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const mul = (a, s) => [a[0] * s, a[1] * s];
const len = (a) => Math.hypot(a[0], a[1]);
const ss = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;
const boneLen = (p) => len(sub(p.E, p.P)) * p.k;

export const LEG = { thigh_near: boneLen(PIECE.thigh_near), thigh_far: boneLen(PIECE.thigh_far), shin: boneLen(PIECE.shin) };

// ---- the walk cycle (per leg, u in [0,1): 0 = heel contact) ----
export const WALK = {
  cycle: 720,          // rig px the body travels in one cycle (two steps); one step = 360 (about 0.75 leg length)
  rate: 0.95,          // cycles per second at full walk: a step every ~0.53 s, an easy deadpan pace
  stanceEnd: 0.62,     // foot holds weight 0 .. 0.62 (both feet down 0..0.12 and 0.5..0.62)
  heelRoll: 0.1,       // heel strike -> foot flat
  heelOff: 0.42,       // heel leaves the ground, roll over the ball
  heelUp: 15,          // deg, toe up at contact
  toeOff: 35,          // deg, heel up at toe-off
  lift: 64,            // rig px, swing foot clearance
  bend: 10,            // rig px the hip sits below the straight-leg limit (knees never lock)
  lean: 4,             // deg, forward lean while walking
  armSwing: 20,        // deg
  armLag: 0.04,        // arms trail the legs a little
};


function footAt(u) {
  const W = WALK, C = W.cycle;
  const xh0 = SIDE_X0 + 0.31 * C + BOOT.heel[0];              // heel at contact: the ankle passes under the hip mid-stance
  const G = SIDE_GROUND;
  const heelFlatAt = (uu) => [xh0 - C * uu, G];
  const ankleFromPivot = (pivot, pivotLocal, phi) => sub(pivot, rot(pivotLocal, -phi * D));
  let A, phi, contact;
  if (u < W.stanceEnd) {
    contact = true;
    if (u < W.heelRoll) { phi = W.heelUp * (1 - ss(u / W.heelRoll)); A = ankleFromPivot(heelFlatAt(u), BOOT.heel, phi); }
    else if (u < W.heelOff) { phi = 0; A = ankleFromPivot(heelFlatAt(u), BOOT.heel, 0); }
    else {
      phi = -W.toeOff * ss((u - W.heelOff) / (W.stanceEnd - W.heelOff));
      const ball = add(heelFlatAt(u), [BOOT.ball[0] - BOOT.heel[0], 0]);
      A = ankleFromPivot(ball, BOOT.ball, phi);
    }
  } else {
    contact = false;
    const v = (u - W.stanceEnd) / (1 - W.stanceEnd);
    const off = footAt(W.stanceEnd - 1e-9), on = footAt(0);
    const e = ss(v);
    A = [lerp(off.A[0], on.A[0], e), lerp(off.A[1], on.A[1], e) - W.lift * Math.sin(Math.PI * Math.pow(v, 0.8))];
    phi = lerp(-W.toeOff, W.heelUp, ss(v * 1.15));
  }
  // the rigid boot rolls on its real sole: a planted boot's lowest sole point sits exactly on the floor,
  // a swinging boot never dips through it
  const low = soleLow(A, phi);
  if (contact || low > G) A = [A[0], A[1] + (G - low)];
  return { A, phi, contact };
}

// world points of a boot (heel, ball, toe) for ankle A and pitch phi
export function bootPoints(A, phi) {
  const r = -phi * D;
  return { heel: add(A, rot(BOOT.heel, r)), ball: add(A, rot(BOOT.ball, r)), toe: add(A, rot(BOOT.toe, r)) };
}

// Hip height follows the legs: at each moment the hip sits as high as the lower of the two
// reaching legs allows (minus a little bend). That IS the walk's bob: it drops on the down
// (both feet planted, legs spread) and rises on the up/passing (one leg under him).
const REACH = 0.985;
function hipNeed(u) {
  let need = -Infinity;
  for (const [uu, L1] of [[u, LEG.thigh_near], [(u + 0.5) % 1, LEG.thigh_far]]) {
    const { A } = footAt(uu), L = REACH * (L1 + LEG.shin), dx = A[0] - SIDE_X0;
    need = Math.max(need, A[1] - Math.sqrt(Math.max(0, L * L - dx * dx)));
  }
  return need + WALK.bend;
}
// smoothed (a few % of a cycle) so the bob has no kinks
const HIP_TABLE = (() => { const n = 240, raw = [], out = [];
  for (let i = 0; i < n; i++) raw.push(hipNeed(i / n));
  for (let i = 0; i < n; i++) { let m = -Infinity; for (let j = -6; j <= 6; j++) m = Math.max(m, raw[(i + j + n) % n]); out.push(m); }
  const sm = []; for (let i = 0; i < n; i++) { let a = 0; for (let j = -8; j <= 8; j++) a += out[(i + j + n) % n]; sm.push(a / 17); }
  return sm; })();
export function hipYAt(u) { const n = HIP_TABLE.length, t = (((u % 1) + 1) % 1) * n, i = Math.floor(t), f = t - i;
  return HIP_TABLE[i] * (1 - f) + HIP_TABLE[(i + 1) % n] * f; }
// standing hip: straight-ish legs, feet under him
export const HIP_STAND = SIDE_GROUND - (BOOT.heel[1]) - 0.99 * (LEG.thigh_near + LEG.shin) * 0.995;
export const HIP_Y0 = Math.min(...HIP_TABLE);

function ikKnee(H, A, L1, L2) {
  let v = sub(A, H), d = len(v);
  const dmax = (L1 + L2) * 0.999;
  if (d > dmax) { A = add(H, mul(v, dmax / d)); v = sub(A, H); d = dmax; }
  const u = mul(v, 1 / d);
  const a = Math.acos(Math.min(1, Math.max(-1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))));
  const k1 = add(H, mul(rot(u, a), L1)), k2 = add(H, mul(rot(u, -a), L1));
  // knee forward (+x, the way he faces) of the hip-ankle line
  const side = (k) => (k[0] - H[0]) * u[1] - (k[1] - H[1]) * u[0];
  return { knee: side(k1) > side(k2) ? k1 : k2, A };
}

// The pose of the default walk at phase (0..1 = one cycle, two steps).
// Returns joint positions on the side canvas, facing screen-right.
export function sideWalkPose(phase, amount = 1) {
  const u = ((phase % 1) + 1) % 1, W = WALK;
  const hipY = lerp(HIP_STAND, hipYAt(u), amount);
  const H = [SIDE_X0, hipY];
  const legs = {};
  for (const [side, uu, L1] of [['near', u, LEG.thigh_near], ['far', (u + 0.5) % 1, LEG.thigh_far]]) {
    const f = footAt(uu);
    const Hs = add(H, [side === 'near' ? -4 : 4, 0]);
    const { knee, A } = ikKnee(Hs, f.A, L1, LEG.shin);
    legs[side] = { hip: Hs, knee, ankle: A, phi: f.phi, contact: f.contact, u: uu };
  }
  const swing = (uu) => -W.armSwing * Math.cos(2 * Math.PI * (uu - W.armLag));
  return {
    u, hip: H, legs,
    lean: W.lean * amount,
    arm: { near: swing(u) * amount, far: swing((u + 0.5) % 1) * amount },
    cape: (6 + 2.5 * Math.sin(4 * Math.PI * u)) * amount,
    nod: 1.2 * Math.sin(4 * Math.PI * (u - 0.15)) * amount,
    facing: 1,
  };
}

// The side idle of record (arms down), for standing still in profile.
export function sideIdlePose(t = 0) {
  const p = sideWalkPose(0.3, 0);
  const H = [SIDE_X0, HIP_STAND];
  for (const side of ['near', 'far']) {
    const Hs = add(H, [side === 'near' ? -4 : 4, 0]);
    const A = [SIDE_X0 + (side === 'near' ? 10 : -30) + 37, SIDE_GROUND - BOOT.heel[1]];
    const { knee } = ikKnee(Hs, A, side === 'near' ? LEG.thigh_near : LEG.thigh_far, LEG.shin);
    p.legs[side] = { hip: Hs, knee, ankle: A, phi: 0, contact: true, u: 0.3 };
  }
  p.hip = H; p.lean = 0; p.arm = { near: 2 * Math.sin(t * 1.7), far: 2 * Math.sin(t * 1.7 + 1) };
  p.cape = 1.5 * Math.sin(t * 0.9); p.nod = 0.8 * Math.sin(t * 2 * Math.PI / 3.6);
  return p;
}

// Draw a bone piece from joint J toward direction dir.
function drawBone(ctx, img, p, J, dir) {
  const r = Math.atan2(dir[1], dir[0]) - Math.atan2(p.E[1] - p.P[1], p.E[0] - p.P[0]);
  ctx.save(); ctx.translate(J[0], J[1]); ctx.rotate(r); ctx.scale(p.k, p.k); ctx.drawImage(img, -p.P[0], -p.P[1]); ctx.restore();
}
function drawAt(ctx, img, p, pos) {
  ctx.save(); ctx.translate(pos[0], pos[1]); ctx.scale(p.k, p.k); ctx.drawImage(img, 0, 0); ctx.restore();
}

// Draw the side figure on a SIDE_W x SIDE_H canvas, facing screen-right.
// Returns the draw log (piece names in order, with facing and joint data for the gates).
export function drawSideFigure(ctx, img, pose) {
  const log = [];
  const shift = sub(pose.hip, IDLE_HIP);                    // the upper body rides on the hip
  const lean = pose.lean * D;
  const up = (pt) => add(pose.hip, rot(sub(add(pt, shift), pose.hip), lean));   // idle point -> leaned world point
  const upperXf = (fn) => { ctx.save(); ctx.translate(pose.hip[0], pose.hip[1]); ctx.rotate(lean); ctx.translate(-pose.hip[0] + shift[0], -pose.hip[1] + shift[1]); fn(); ctx.restore(); };

  const arm = (side) => {
    const pu = PIECE['uarm_' + side];
    const S = add(pu.idle, mul(pu.P, pu.k));                  // shoulder (idle)
    const El = add(pu.idle, mul(pu.E, pu.k));                 // elbow (idle)
    const sw = pose.arm[side] * D;                            // + = forward
    const Sw = up(S);
    const axis0 = sub(El, S);
    const axis = rot(axis0, -sw + lean);
    drawBone(ctx, img['uarm_' + side], pu, Sw, axis); log.push('uarm_' + side);
    const Ew = add(Sw, axis);
    const aDown = Math.atan2(axis[0], axis[1]);                // angle from straight down, + forward
    const bend = (14 + 22 * Math.max(0, pose.arm[side] / WALK.armSwing)) * D;
    const fa = aDown + bend;
    const fdir = [Math.sin(fa), Math.cos(fa)];
    drawBone(ctx, img.forearm, PIECE.forearm, Ew, fdir); log.push('forearm_' + side);
    const W = add(Ew, mul(fdir, (PIECE.forearm.E[0] - PIECE.forearm.P[0]) * PIECE.forearm.k * 0.97));
    const ha = fa + 6 * D;
    drawBone(ctx, img.fist, PIECE.fist, W, [Math.sin(ha), Math.cos(ha)]); log.push('fist_' + side);
  };
  const leg = (side) => {
    const L = pose.legs[side];
    drawBone(ctx, img['thigh_' + side], PIECE['thigh_' + side], L.hip, sub(L.knee, L.hip)); log.push('thigh_' + side);
    drawBone(ctx, img.shin, PIECE.shin, L.knee, sub(L.ankle, L.knee)); log.push('shin_' + side);
    const pb = PIECE['boot_' + side];
    ctx.save(); ctx.translate(L.ankle[0], L.ankle[1]); ctx.rotate(-L.phi * D); ctx.scale(pb.k, pb.k);
    ctx.drawImage(img['boot_' + side], -pb.P[0], -pb.P[1]); ctx.restore(); log.push('boot_' + side);
  };

  // cape (behind everything), trailing
  for (const n of ['cape_long', 'cape_drape']) {
    const p = PIECE[n], A = add(p.idle, mul(p.anchor, p.k));
    upperXf(() => { ctx.translate(A[0], A[1]); ctx.rotate(pose.cape * D * (n === 'cape_long' ? 1 : 0.5)); ctx.translate(-A[0], -A[1]); drawAt(ctx, img[n], p, p.idle); });
    log.push(n);
  }
  arm('far');
  leg('far'); leg('near');
  for (const n of ['pelvis', 'torso', 'cowl']) { upperXf(() => drawAt(ctx, img[n], PIECE[n], PIECE[n].idle)); log.push(n); }
  { const p = PIECE.head, A = add(p.idle, mul(p.anchor, p.k));       // head keeps the gaze level: counters the lean
    upperXf(() => { ctx.translate(A[0], A[1]); ctx.rotate((-pose.lean * 0.7 + pose.nod) * D); ctx.translate(-A[0], -A[1]); drawAt(ctx, img.head, p, p.idle); });
    log.push('head'); }
  arm('near');
  return { order: log, facing: pose.facing, head: 1, torso: 1, feet: { near: 1, far: 1 } };
}
