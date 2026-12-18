// Cape Jones 2D rig, drawn from the owner's 2D cutout pieces only.
//
// Pieces: cape-jones-rig/sliced/ (clean-sliced body, cape, collar, head)
// and cape-jones-rig/cut-limbs-v7c/ (upper/lower arm and leg cuts with
// ball-centre pivots and round joint caps). Joint positions are the locked
// default rig (cape-jones-rig/locked-default-rig.json, joint-locked-v6);
// ball centres and anchors are joint_locked_rig_v7c.py's.
//
// No 3D mesh, render or camera is used anywhere in the 2D pipeline. This
// module only draws PNG pieces with a 2D canvas context.
//
// Layer order, bottom to top (cape-jones-rig/CAPE-LAYER-CORRECTION-20261031.md,
// joint_locked_rig_v6.py / v7c.py, docs/2D-RIG-LAYER-ORDER.md):
//   Cape_Back_Main, legs (upper, lower, knee cap), upper arms, Pelvis,
//   Cape_Collar, Torso_Chest, Belt_Overlay, lower arms (+ elbow caps),
//   Neck, Head_Front, face swaps.
// The cape collar is on the BACK layer: under the torso, never over it.
// Only exception (snap_figure.py cowl pass, ARM-FRONT-SNAP-RULE.md): an arm
// raised past the collar draws its UPPER arm above collar and torso, for
// that pose only; the forearm keeps its normal place.

export const RIG2D_PATHS = {
  sliced: 'cape-jones-rig/sliced/',
  cut: 'cape-jones-rig/cut-limbs-v7c/',
  parts: 'production/2d-parking-lot/v2/rig-parts/',
  footin: 'cape-jones-rig/dance-kneefeet-fix-correction-20261031/pieces/',
};
// Knee-feet rule (KNEE-FEET-RULE.md, coming-forward-walk-kneefeet-fix):
// thigh inward and knees not crossed -> mirrored FootIn lower, toe turns in.
const FOOTIN = { L: ['Leg_Front_Lower_FootIn', 59], R: ['Leg_Back_Lower_FootIn', 127] };

export const S = 0.95;                         // piece scale on the 1100x1500 rig canvas
export const RIG_W = 1100, RIG_H = 1500;
export const FIG_TOP = 248, FIG_FEET = 1338;   // head top / soles on the rig canvas
export const SHOULDER = { L: [430, 445], R: [670, 445] };
export const HIP = { L: [470, 740], R: [615, 740] };
const ARM = { L: { ball: [60, 222], anchor: [76, 30] }, R: { ball: [99, 222], anchor: [76, 30] } };
const LEG = { L: { ball: [95, 314], anchor: [77, 40] }, R: { ball: [100, 314], anchor: [84, 40] } };
const ARM_PIECES = { L: ['Arm_Front_Upper', 'Arm_Front_Lower', 'Arm_Front_Cap'],
                     R: ['Arm_Back_Upper', 'Arm_Back_Lower', 'Arm_Back_Cap'] };
const LEG_PIECES = { L: ['Leg_Front_Upper', 'Leg_Front_Lower', 'Leg_Front_Cap'],
                     R: ['Leg_Back_Upper', 'Leg_Back_Lower', 'Leg_Back_Cap'] };
const WRIST_IN_LOWER = 196;                    // ball -> wrist in the lower arm piece (whole arm 418 - ball 222)

// The order every frame is drawn in. check_2d.mjs fails if a frame's real
// draw log breaks it (except a flagged raised-arm snap).
export const LAYER_ORDER = [
  'Cape_Back_Main',
  'Leg_R_Upper', 'Leg_R_Lower', 'Leg_R_Cap', 'Leg_L_Upper', 'Leg_L_Lower', 'Leg_L_Cap',
  'Arm_L_Upper', 'Arm_R_Upper',
  'Pelvis', 'Cape_Collar', 'Torso_Chest', 'Belt_Overlay',
  'Arm_L_Lower', 'Arm_L_Cap', 'Arm_R_Lower', 'Arm_R_Cap', 'Remote',
  'Neck', 'Head_Front', 'Eyes', 'Mouth',
];

export function pieceList() {
  const s = RIG2D_PATHS.sliced, c = RIG2D_PATHS.cut, p = RIG2D_PATHS.parts;
  const out = {};
  for (const n of ['Cape_Back_Main', 'Cape_Collar', 'Torso_Chest', 'Belt_Overlay', 'Pelvis', 'Neck', 'Head_Front', 'Mouth_Smile'])
    out[n] = s + n + '.png';
  for (const side of ['L', 'R']) for (const n of [...ARM_PIECES[side], ...LEG_PIECES[side]]) out[n] = c + n + '.png';
  out.Leg_Front_Lower_FootIn = RIG2D_PATHS.footin + 'Leg_Front_Lower_FootIn.png';
  out.Leg_Back_Lower_FootIn = RIG2D_PATHS.footin + 'Leg_Back_Lower_FootIn.png';
  out.remote_small = p + 'remote_small.png';
  out.eyes_smug_sideeye = p + 'eyes_smug_sideeye.png';
  return out;
}

export async function loadRig2D(loadImage) {
  const list = pieceList(), img = {};
  await Promise.all(Object.entries(list).map(async ([k, path]) => { img[k] = await loadImage(path); }));
  return img;
}

const rad = (d) => d * Math.PI / 180;
// Same rotation as the Python builders (PIL): 0 = limb straight down,
// positive = the far end swings toward screen-right.
function rotVec([x, y], deg) {
  const a = rad(deg);
  return [x * Math.cos(a) + y * Math.sin(a), -x * Math.sin(a) + y * Math.cos(a)];
}

export function restPose() {
  return {
    arm_upper: { L: -8, R: 8 }, arm_lower: { L: -6, R: 6 },
    leg_upper: { L: -3, R: 3 }, leg_lower: { L: -2, R: 2 },
    bob: 0, sway: 0, cape: { sweep: 0, flare: 0, lift: 0 }, eyes: 'white', mouth: null, remote: true,
    head_x: 0,
  };
}

// Draw one frame of the figure onto ctx (rig-canvas units; the caller sets
// the transform). Returns the draw log: layer names in the order drawn, with
// a flag on any raised-arm snap.
export function drawFigure(ctx, img, pose, opt = {}) {
  const log = [];
  const only = opt.only || null;                 // check tool: draw just these layers
  const bx = pose.sway || 0, by = pose.bob || 0;
  const draw = (name, fn) => { log.push(name); if (!only || only.has(name)) { ctx.save(); fn(); ctx.restore(); } };

  const limb = (piece, joint, angle, anchor) => {
    const im = img[piece];
    ctx.translate(joint[0], joint[1]);
    ctx.rotate(-rad(angle));
    ctx.drawImage(im, -anchor[0] * S, -anchor[1] * S, im.width * S, im.height * S);
  };
  const cap = (piece, joint) => {
    const im = img[piece];
    ctx.drawImage(im, joint[0] - im.width * S / 2, joint[1] - im.height * S / 2, im.width * S, im.height * S);
  };
  const at = (piece, top, scale = S, dx = 0) => {
    const im = img[piece];
    ctx.drawImage(im, 550 + bx + dx - im.width * scale / 2, top + by, im.width * scale, im.height * scale);
  };

  // 1. cape, one continuous piece pinned at the collar line, bent in strips
  draw('Cape_Back_Main', () => drawCape(ctx, img.Cape_Back_Main, 550 + bx, 410 + by * 0.5, pose.cape || {}));

  // 2. legs: thigh, shin, knee cap
  const knees = {};
  for (const side of ['L', 'R']) {
    const L = LEG[side];
    const hip = [HIP[side][0] + bx * 0.6, HIP[side][1] + by];
    const rv = rotVec([(L.ball[0] - L.anchor[0]) * S, (L.ball[1] - L.anchor[1]) * S], pose.leg_upper[side]);
    knees[side] = { hip, knee: [hip[0] + rv[0], hip[1] + rv[1]] };
  }
  const crossed = knees.L.knee[0] > knees.R.knee[0];
  for (const side of ['L', 'R']) {
    const L = LEG[side], [up, low, kc] = LEG_PIECES[side], { hip, knee } = knees[side];
    const au = pose.leg_upper[side], al = pose.leg_lower[side];
    const inward = side === 'L' ? au > 0 : au < 0;
    const footIn = inward && !crossed;
    draw(`Leg_${side}_Upper`, () => limb(up, hip, au, L.anchor));
    draw(`Leg_${side}_Lower`, () => footIn ? limb(FOOTIN[side][0], knee, al, [FOOTIN[side][1], 0])
                                            : limb(low, knee, al, [L.ball[0], 0]));
    draw(`Leg_${side}_Cap`, () => cap(kc, knee));
  }

  // arm geometry (shoulder -> elbow -> wrist)
  const arms = {};
  for (const side of ['L', 'R']) {
    const A = ARM[side];
    const sh = [SHOULDER[side][0] + bx, SHOULDER[side][1] + by];
    const au = pose.arm_upper[side], al = pose.arm_lower[side];
    const rv = rotVec([(A.ball[0] - A.anchor[0]) * S, (A.ball[1] - A.anchor[1]) * S], au);
    const elbow = [sh[0] + rv[0], sh[1] + rv[1]];
    const wv = rotVec([0, WRIST_IN_LOWER * S], al);
    // Snap (snap_figure.py): an arm raised past the shoulder line crosses the
    // cape collar -> 'cowl' pass: UPPER only drawn after collar/torso,
    // lower stays in its normal place (whole-chain cowl is banned).
    const snap = Math.abs(au) > 90 ? 'cowl' : null;
    arms[side] = { sh, au, al, elbow, wrist: [elbow[0] + wv[0], elbow[1] + wv[1]], snap };
  }
  const upper = (side) => draw(`Arm_${side}_Upper`, () => limb(ARM_PIECES[side][0], arms[side].sh, arms[side].au, ARM[side].anchor));
  const lowerAndCap = (side) => {
    draw(`Arm_${side}_Lower`, () => limb(ARM_PIECES[side][1], arms[side].elbow, arms[side].al, [ARM[side].ball[0], 0]));
    draw(`Arm_${side}_Cap`, () => cap(ARM_PIECES[side][2], arms[side].elbow));
    if (side === 'L' && pose.remote) draw('Remote', () => drawRemote(ctx, img.remote_small, arms.L));
  };

  // 3. upper arms (tucked behind the torso at the shoulder), unless snapped
  for (const side of ['L', 'R']) if (!arms[side].snap) upper(side);
  // 4. body: pelvis, COLLAR (back layer), torso, belt
  draw('Pelvis', () => at('Pelvis', 680));
  draw('Cape_Collar', () => at('Cape_Collar', 370));
  draw('Torso_Chest', () => at('Torso_Chest', 400));
  draw('Belt_Overlay', () => at('Belt_Overlay', 670));
  // 5. forearms + elbow caps (in front of the torso)
  for (const side of ['L', 'R']) lowerAndCap(side);
  // 5b. cowl pass: raised upper arm above collar and torso, below the head
  for (const side of ['L', 'R']) if (arms[side].snap === 'cowl') { log.push(`SNAP_COWL_${side}`); upper(side); }
  // 6. neck + head + face swaps
  const hx = pose.head_x || 0;
  draw('Neck', () => at('Neck', 360, 1.05));
  draw('Head_Front', () => at('Head_Front', 250, S, hx));
  if (pose.eyes === 'smug') draw('Eyes', () => {
    const e = img.eyes_smug_sideeye, k = 0.42, hw = img.Head_Front.width * S;
    const hl = 550 + bx + hx - hw / 2;
    ctx.drawImage(e, hl + hw / 2 - e.width * k / 2, 250 + by + 76.4 * S - e.height * k / 2, e.width * k, e.height * k);
  });
  if (pose.mouth) draw('Mouth', () => {
    const m = img[pose.mouth], k = 0.34 * S, hw = img.Head_Front.width * S;
    const hl = 550 + bx + hx - hw / 2;
    ctx.drawImage(m, hl + hw / 2 - m.width * k / 2, 250 + by + 128 * S - m.height * k / 2, m.width * k, m.height * k);
  });
  return log;
}

// Remote laid on the arm's own fist, wrist to wrist, pointing down at rest
// (hand regression log 2026-11-23, Purple Lot clean-rig cut).
function drawRemote(ctx, im, arm) {
  const k = 0.52, hw = im.width * k, hh = im.height * k;
  ctx.translate(arm.wrist[0], arm.wrist[1] - 6 * S);
  ctx.rotate(-rad(arm.al + 180));
  ctx.drawImage(im, -hw * 0.46, -hh * 0.98, hw, hh);
}

// One continuous cape, pinned along its top edge, bent strip by strip:
// sweep = hem sideways (fraction of width), flare = hem widening,
// lift = hem raised (fraction of height). Same shape law as the Purple Lot
// cut's mesh warp, done with canvas strips so it runs in a browser.
function drawCape(ctx, im, cx, top, c) {
  const w = im.width * S, h = im.height * S, step = 2;
  const sweep = c.sweep || 0, flare = c.flare || 0, lift = c.lift || 0;
  for (let sy = 0; sy < im.height; sy += step) {
    const v = sy / im.height, sh = Math.min(step, im.height - sy);
    const dx = sweep * w * Math.pow(v, 1.6);
    const sc = 1 + flare * Math.pow(v, 1.4);
    const y = top + v * h - lift * h * v * v;
    const hgt = sh * S * (1 - lift * 2 * v) + 2.2;
    ctx.drawImage(im, 0, sy, im.width, sh, cx + dx - w * sc / 2, y, w * sc, Math.max(0.8, hgt));
  }
}

// NAMED CLIP "weird dance shuffle walk" (Marq, Dec 18 2026: "save that walk as weird dance shuffle
// walk, not an actual default walk"). It is the front rig's coming-forward walk used for sideways
// travel: the knee-feet FootIn swap turns the toes away from each other while the knees swing in, so
// it reads as a dance shuffle, not a walk. Kept only under that name (world.yaml walk_clip_2d), for
// the gag in the house. The default walk is engine/rig2d_side.js (tools/check_walk2d.mjs).
//
// Coming-forward walk keys, owner-corrected (cape-jones-rig/
// coming-forward-walk-elbow-fix-20261031/build_elbow_fix.py: CONTACT-L
// corrected, PASSING, CONTACT-R; elbows point out, forearms come back in;
// knee-feet fix applied per frame in drawFigure). Smoothstep between keys.
export const WALK_KEYS = [
  { arm_upper: { L: -20, R: 20 }, arm_lower: { L: 30, R: -30 }, leg_upper: { L: -28, R: 22 }, leg_lower: { L: 5, R: 15 } },   // CONTACT-L
  { arm_upper: { L: 0, R: 0 }, arm_lower: { L: -10, R: 10 }, leg_upper: { L: 0, R: 5 }, leg_lower: { L: 15, R: 5 } },         // PASSING
  { arm_upper: { L: -20, R: 20 }, arm_lower: { L: 30, R: -30 }, leg_upper: { L: 22, R: -28 }, leg_lower: { L: 15, R: 5 } },   // CONTACT-R
  { arm_upper: { L: 0, R: 0 }, arm_lower: { L: -10, R: 10 }, leg_upper: { L: 0, R: 5 }, leg_lower: { L: 15, R: 5 } },         // PASSING
];
export function walkPose(phase, base = restPose()) {
  const n = WALK_KEYS.length, t = ((phase % 1) + 1) % 1 * n, i = Math.floor(t), f = t - i;
  const a = WALK_KEYS[i], b = WALK_KEYS[(i + 1) % n], e = f * f * (3 - 2 * f);
  const p = structuredClone(base);
  for (const k of ['arm_upper', 'arm_lower', 'leg_upper', 'leg_lower'])
    p[k] = { L: a[k].L + (b[k].L - a[k].L) * e, R: a[k].R + (b[k].R - a[k].R) * e };
  const s = Math.sin(phase * Math.PI * 4);       // two steps per cycle
  p.bob = -Math.abs(s) * 9;                      // up on the passing pose
  p.sway = Math.sin(phase * Math.PI * 2) * 5;
  // cape lags the body sway by about a quarter step and flares on the passing pose
  p.cape = { sweep: -Math.sin(phase * Math.PI * 2 - 1.1) * 0.07, flare: 0.04 + 0.04 * Math.abs(Math.sin(phase * Math.PI * 4 - 0.8)), lift: 0.02 };
  return p;
}

// Remote press: cape sweeps first, then the screen-left arm rises overhead
// with the remote, thumb click at `click`, arm comes back down.
export function pressPose(t, base = restPose()) {
  const p = structuredClone(base);
  const ease = (x) => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);
  const up = ease(t / 0.35) * (1 - ease((t - 0.75) / 0.25));
  p.arm_upper.L = base.arm_upper.L + (-168 - base.arm_upper.L) * up;
  p.arm_lower.L = base.arm_lower.L + (-176 - base.arm_lower.L) * up;
  p.arm_upper.R = base.arm_upper.R + 4 * up;
  const capeUp = ease((t + 0.08) / 0.3) * (1 - ease((t - 0.7) / 0.3));
  p.cape = { sweep: 0.12 * capeUp, flare: 0.08 * capeUp + (base.cape?.flare || 0), lift: 0.05 * capeUp };
  p.bob = -4 * up;
  return p;
}

// The named clip "weird dance shuffle walk" (see the note above WALK_KEYS). walkPose stays as its old
// name for the front-rig layer gate (tools/check_2d.mjs).
export const shuffleDanceWalkPose = walkPose;
export const SHUFFLE_CLIP_NAME = 'weird dance shuffle walk';
