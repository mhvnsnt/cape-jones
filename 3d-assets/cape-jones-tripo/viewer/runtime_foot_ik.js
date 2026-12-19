// Runtime foot IK for Cape Jones (round5). Same algorithm as the measured
// Python proof in scripts/runtime_foot_ik.py: hips-height share + analytic
// two-bone leg IK toward groundHeight(x,z)+toeTarget, stance-gated, authored
// foot orientation restored. Call solveFootIK() after the animation mixer
// updates bone poses, before render.
import * as THREE from 'three';

const _v = Array.from({length: 10}, () => new THREE.Vector3());
const _q = Array.from({length: 6}, () => new THREE.Quaternion());

function aimDelta(fromDir, toDir, out) {
  const a = _v[8].copy(fromDir).normalize(), b = _v[9].copy(toDir).normalize();
  return out.setFromUnitVectors(a, b);
}
// Rotate bone by a world-space delta quaternion (converted into parent space).
function applyWorldDelta(bone, dq) {
  bone.getWorldQuaternion(_q[0]);
  const desired = _q[1].copy(dq).multiply(_q[0]);
  bone.parent.getWorldQuaternion(_q[2]).invert();
  bone.quaternion.copy(_q[2].multiply(desired));
  bone.updateWorldMatrix(true, false);
}

export function makeFootIK(root, opts = {}) {
  const toeTarget = opts.toeTarget ?? 0.016;
  const bones = {};
  root.traverse(o => { if (o.isBone) bones[o.name] = o; });
  const hips = bones['Hips'];
  const hipsBaseY = hips.position.y;
  // stance gate state: track toe height history per foot
  const hist = { Left: [], Right: [] };
  function stanceWeight(side, toeY) {
    const h = hist[side]; h.push(toeY); if (h.length > 90) h.shift();
    const mn = Math.min(...h);
    return THREE.MathUtils.clamp(1 - (toeY - mn) / 0.055, 0, 1);
  }
  return function solveFootIK(groundHeight, strength = 1) {
    if (!hips || strength <= 0) return;
    root.updateWorldMatrix(true, true);
    const toes = {}, weights = {}, errs = {};
    for (const s of ['Left', 'Right']) {
      toes[s] = bones[s + 'ToeBase'].getWorldPosition(new THREE.Vector3());
      weights[s] = stanceWeight(s, toes[s].y);
      errs[s] = toes[s].y - (groundHeight(toes[s].x, toes[s].z) + toeTarget);
    }
    for (let pass = 0; pass < 2; pass++) {
      // hips share toward the more-planted foot (world -Y, capped)
      const main = weights.Left >= weights.Right ? 'Left' : 'Right';
      if (weights[main] > 0.05) {
        const w = rig => rig.getWorldPosition(_v[0]);
        const toe = bones[main + 'ToeBase'].getWorldPosition(new THREE.Vector3());
        const err = toe.y - (groundHeight(toe.x, toe.z) + toeTarget);
        const drop = THREE.MathUtils.clamp(0.55 * err * weights[main], -0.035, 0.035) / 2 * strength;
        if (Math.abs(drop) > 1e-5) {
          hips.parent.getWorldQuaternion(_q[3]).invert();
          _v[1].set(0, -drop, 0).applyQuaternion(_q[3]);
          hips.position.add(_v[1]);
          hips.updateWorldMatrix(true, false);
        }
      }
      for (const s of ['Left', 'Right']) {
        if (weights[s] <= 0.02) continue;
        const up = bones[s + 'UpLeg'], leg = bones[s + 'Leg'],
              foot = bones[s + 'Foot'], toeB = bones[s + 'ToeBase'];
        const toe = toeB.getWorldPosition(new THREE.Vector3());
        const err = toe.y - (groundHeight(toe.x, toe.z) + toeTarget);
        const d = THREE.MathUtils.clamp(err, -0.04, 0.05) * weights[s] / 2 * strength;
        if (Math.abs(d) < 0.0004) continue;
        const H = up.getWorldPosition(new THREE.Vector3());
        const K = leg.getWorldPosition(new THREE.Vector3());
        const A = foot.getWorldPosition(new THREE.Vector3());
        const footWQ = foot.getWorldQuaternion(new THREE.Quaternion());
        const L1 = K.distanceTo(H), L2 = A.distanceTo(K);
        const A_des = A.clone(); A_des.y -= d;
        let dist = A_des.distanceTo(H); const maxd = (L1 + L2) * 0.999;
        if (dist > maxd) { A_des.sub(H).multiplyScalar(maxd / dist).add(H); dist = maxd; }
        const u = A_des.clone().sub(H).divideScalar(dist);
        const a = (L1 * L1 - L2 * L2 + dist * dist) / (2 * dist);
        const h = Math.sqrt(Math.max(L1 * L1 - a * a, 0));
        const pole = K.clone().sub(H).addScaledVector(u, -K.clone().sub(H).dot(u));
        if (pole.lengthSq() < 1e-12) pole.set(0, 0, -1); pole.normalize();
        const K_des = H.clone().addScaledVector(u, a).addScaledVector(pole, h);
        applyWorldDelta(up, aimDelta(K.clone().sub(H), K_des.clone().sub(H), new THREE.Quaternion()));
        const K2 = leg.getWorldPosition(new THREE.Vector3());
        const A2 = foot.getWorldPosition(new THREE.Vector3());
        applyWorldDelta(leg, aimDelta(A2.clone().sub(K2), A_des.clone().sub(K_des), new THREE.Quaternion()));
        const nowQ = foot.getWorldQuaternion(new THREE.Quaternion());
        applyWorldDelta(foot, footWQ.multiply(nowQ.invert()));
      }
    }
  };
}
