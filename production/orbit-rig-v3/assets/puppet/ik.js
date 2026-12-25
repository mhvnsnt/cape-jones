// Cape Jones two-bone IK + FK (lane puppet-systems, Dec 22)
// Measured front pivots/bones: assets/pivots/cape-jones-pivots.json (PIVOT-GRID-STANDARD).
// Angles in degrees, 0 = rest direction (bone pointing down in figure px coords,
// x right, y down), positive = clockwise on screen. No piece ever translates
// independently of its parent joint (FK rule, PIVOT-GRID-STANDARD §1).
export const JOINTS = {
  neck:[322,235], waist:[322,640],
  shoulder_L:[140,340], elbow_L:[125,525], wrist_L:[125,775],
  shoulder_R:[505,340], elbow_R:[520,525], wrist_R:[525,775],
  hip_L:[250,730], knee_L:[240,1000], ankle_L:[220,1315],
  hip_R:[400,730], knee_R:[410,1000], ankle_R:[430,1315],
};
export const BONES = { // measured lengths px, front
  upperArm:185.6, forearm:250.0, thigh:270.2, shin:315.6,
};
export const LIMITS = { // PIVOT-GRID-STANDARD magnitudes, signed for this
  // renderer convention (positive = clockwise on screen): L elbow flexes
  // negative, R elbow positive (mirror), knees flex negative (shin trails).
  shoulder:[-170,170], elbow_L:[-150,10], elbow_R:[-10,150], wrist:[-90,90],
  hip:[-120,120], knee:[-150,10], ankle:[-60,60], neck:[-45,45], waist:[-40,40],
};
const rad = d => d*Math.PI/180, deg = r => r*180/Math.PI;
const clamp = (v,[a,b]) => Math.min(b, Math.max(a, v));
// Direction angle of a bone from straight-down, clockwise positive (screen).
export const boneAngle = (from,to) => deg(Math.atan2(to[0]-from[0], to[1]-from[1]));
export const restAngle = (a,b) => boneAngle(JOINTS[a], JOINTS[b]);

/** Analytic two-bone IK. root/target in figure px. pole=+1 bends the mid
 *  joint clockwise of root->target (screen), -1 counter-clockwise.
 *  Reach is clamped to |L1-L2|+eps .. L1+L2-eps (no stretch: bone lengths
 *  are measured law; use opts.stretch<=0.05 only for smear frames).
 *  Returns absolute bone angles (from straight-down), mid/end positions,
 *  relative joint angle for limit checks, and reach error. */
export function solveTwoBone(root, target, L1, L2, pole=1, opts={}) {
  let dx = target[0]-root[0], dy = target[1]-root[1];
  let d = Math.hypot(dx,dy) || 1e-6;
  const maxD = (L1+L2)*(1+(opts.stretch||0)) - 0.01;
  const minD = Math.abs(L1-L2) + 0.01;
  const dc = Math.min(maxD, Math.max(minD, d));
  const ux = dx/d, uy = dy/d;
  const a = (L1*L1 - L2*L2 + dc*dc) / (2*dc);       // root->mid along axis
  const h = Math.sqrt(Math.max(0, L1*L1 - a*a));      // mid offset from axis
  // perpendicular (clockwise in y-down screen coords)
  const px = uy*pole, py = -ux*pole;
  const mid = [root[0]+ux*a+px*h, root[1]+uy*a+py*h];
  const end = [root[0]+ux*dc, root[1]+uy*dc];
  const ang1 = boneAngle(root, mid), ang2 = boneAngle(mid, end);
  return { mid, end, ang1, ang2, bend: ang2-ang1,
           reached: Math.abs(dc-d) < 0.01, reachError: d-dc };
}

/** Arm IK: returns slider-ready relative rotations vs rest pose.
 *  Elbow pole: arms bend forearm forward/inward => pole sign per side. */
export function solveArm(side, wristTarget, opts={}) {
  const s = side==='L' ? -1 : 1;
  const root = JOINTS['shoulder_'+side];
  // elbow-down pole rule: choose pole putting elbow lower (anatomical for
  // reach/punch/hand-on-hip); explicit opts.pole overrides for extremes.
  let pole = opts.pole;
  if (pole === undefined) {
    const m1 = solveTwoBone(root, wristTarget, BONES.upperArm, BONES.forearm, 1, opts);
    const m2 = solveTwoBone(root, wristTarget, BONES.upperArm, BONES.forearm, -1, opts);
    pole = m1.mid[1] >= m2.mid[1] ? 1 : -1;
  }
  const r = solveTwoBone(root, wristTarget, BONES.upperArm, BONES.forearm, pole, opts);
  // renderer rotation theta maps bone angle a -> a-theta, hence negation
  const shoulder = clamp(-(r.ang1 - restAngle('shoulder_'+side,'elbow_'+side)), LIMITS.shoulder);
  const elbowRaw = -(r.bend - (restAngle('elbow_'+side,'wrist_'+side)
                              - restAngle('shoulder_'+side,'elbow_'+side)));
  const elbow = clamp(elbowRaw, LIMITS['elbow_'+side]);
  return { ...r, shoulder, elbow, clamped: elbow!==elbowRaw };
}
/** Leg IK: knees bend backward (shin trails) => pole opposite the arm. */
export function solveLeg(side, ankleTarget, opts={}) {
  const s = side==='L' ? -1 : 1;
  const root = JOINTS['hip_'+side];
  const r = solveTwoBone(root, ankleTarget, BONES.thigh, BONES.shin,
                         opts.pole ?? s, opts);
  const hip = clamp(-(r.ang1 - restAngle('hip_'+side,'knee_'+side)), LIMITS.hip);
  const kneeRaw = -(r.bend - (restAngle('knee_'+side,'ankle_'+side)
                             - restAngle('hip_'+side,'knee_'+side)));
  const knee = clamp(kneeRaw, LIMITS.knee);
  return { ...r, hip, knee, clamped: knee!==kneeRaw };
}
/** FK chain: child pivot = parent pivot + R(parent) x (child rest - parent rest). */
export function fkChain(chain) { // [[jointName, relDeg],...] parent-first
  let pos = null, total = 0; const out = [];
  for (const [name, rel] of chain) {
    total += rel;
    if (pos === null) pos = [...JOINTS[name]];
    else {
      const prev = out[out.length-1];
      const rest = [JOINTS[name][0]-JOINTS[prev.name][0],
                    JOINTS[name][1]-JOINTS[prev.name][1]];
      const c = Math.cos(rad(prev.total)), s = Math.sin(rad(prev.total));
      pos = [prev.pos[0] + rest[0]*c - rest[1]*s,
             prev.pos[1] + rest[0]*s + rest[1]*c];
    }
    out.push({ name, pos, total });
  }
  return out;
}
// Layering law hook: IK target in front of torso/face raises depth (LAYERING-LAWS).
export function ikDepth(piece, target, faceBox=[194,121,288,203]) {
  const inFace = target[0]>=faceBox[0] && target[0]<=faceBox[2]
              && target[1]>=faceBox[1] && target[1]<=faceBox[3];
  if (inFace && piece.startsWith('forearm')) return 75; // hand in front of face
  return piece.endsWith('_L') ? 80 : 10;                // near/far default
}
