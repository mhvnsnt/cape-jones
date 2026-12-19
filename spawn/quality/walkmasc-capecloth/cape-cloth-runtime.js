/**
 * Cape cloth collision runtime for Spawn (three.js).
 * Bone colliders (capsules on thighs/shins/arms, ellipsoids on torso/hips,
 * spheres on shoulders/hips/hands) measured from the body mesh — see
 * collider-spec.json. XPBD/PBD particles = the 11x8 cape bone grid
 * (cape_CC_RR), guide = authored bone animation (input-attract), colliders
 * override the guide on contact so legs/arms cannot clip through the cape.
 *
 * Usage:
 *   import { CapeCloth } from './cape-cloth-runtime.js';
 *   const cape = new CapeCloth(modelRoot, colliderSpec); // after load
 *   // per frame, AFTER AnimationMixer.update(dt):
 *   cape.update(dt);
 * Baked clips (cape-jones-spawn-capecloth.glb) already contain this solve;
 * runtime mode is for live poses (IK, blends, ragdoll) the bake cannot see.
 * In runtime mode play the ORIGINAL guide clips, not the baked ones.
 */
import * as THREE from 'three';

const COLS = 11, ROWS = 8;
const v3 = () => new THREE.Vector3();
const _a = v3(), _b = v3(), _c = v3(), _d = v3(), _q = new THREE.Quaternion();

export class CapeCloth {
  constructor(root, spec, opts = {}) {
    this.spec = spec;
    this.params = Object.assign({
      substeps: 5, solverRounds: 2, gravity: -3.0, damping: 2.0,
      friction: 0.55, margin: 0.009,
      attract: [1, 0.35, 0.18, 0.1, 0.1, 0.1, 0.1, 0.1],
    }, opts);
    this.bones = [];
    for (let c = 0; c < COLS; c++)
      for (let r = 0; r < ROWS; r++) {
        const b = root.getObjectByName(`cape_${String(c).padStart(2, '0')}_${r}`);
        if (!b) throw new Error(`cape bone missing col ${c} row ${r}`);
        this.bones.push(b);
      }
    this.bodyBones = {};
    for (const col of spec.colliders)
      for (const n of [col.bone, col.bone_a, col.bone_b])
        if (n && !this.bodyBones[n]) this.bodyBones[n] = root.getObjectByName(n);
    root.updateMatrixWorld(true);
    this.x = this.bones.map(b => b.getWorldPosition(v3()));
    this.vel = this.bones.map(() => v3());
    this.guide = this.bones.map(() => v3());
    this.rest = [];
    const idx = (c, r) => c * ROWS + r;
    const add = (i, j, k) => this.rest.push([i, j, this.x[i].distanceTo(this.x[j]), k]);
    for (let c = 0; c < COLS; c++) for (let r = 0; r < ROWS; r++) {
      if (c + 1 < COLS) add(idx(c, r), idx(c + 1, r), 0.9);
      if (r + 1 < ROWS) add(idx(c, r), idx(c, r + 1), 0.9);
      if (c + 1 < COLS && r + 1 < ROWS) { add(idx(c, r), idx(c + 1, r + 1), 0.45); add(idx(c + 1, r), idx(c, r + 1), 0.45); }
      if (c + 2 < COLS) add(idx(c, r), idx(c + 2, r), 0.25);
      if (r + 2 < ROWS) add(idx(c, r), idx(c, r + 2), 0.25);
    }
    this.pinned = this.bones.map((_, i) => i % ROWS === 0);
  }

  collidersWorld() {
    const out = [];
    for (const col of this.spec.colliders) {
      if (col.type === 'capsule') {
        const a = this.bodyBones[col.bone_a].getWorldPosition(v3());
        const b = this.bodyBones[col.bone_b].getWorldPosition(v3());
        out.push({ type: 'capsule', a, b, r: col.radius });
      } else {
        const bone = this.bodyBones[col.bone];
        const c = bone.getWorldPosition(v3());
        if (col.type === 'sphere') out.push({ type: 'sphere', c, r: col.radius });
        else out.push({ type: 'sphere', c, r: Math.max(...col.radii) * 0.82 }); // ellipsoid->sphere approx
      }
    }
    return out;
  }

  pushOut(x, colliders, hit, normals) {
    const m = this.params.margin;
    for (const col of colliders) {
      for (let i = 0; i < x.length; i++) {
        if (this.pinned[i]) continue;
        let closest, R;
        if (col.type === 'capsule') {
          _d.subVectors(col.b, col.a);
          const t = THREE.MathUtils.clamp(_a.subVectors(x[i], col.a).dot(_d) / _d.lengthSq(), 0, 1);
          closest = _b.copy(col.a).addScaledVector(_d, t); R = col.r + m;
        } else { closest = _b.copy(col.c); R = col.r + m; }
        _c.subVectors(x[i], closest);
        const d = _c.length();
        if (d < R && d > 1e-9) {
          _c.multiplyScalar(1 / d);
          x[i].copy(closest).addScaledVector(_c, R);
          hit[i] = true; normals[i].copy(_c);
        }
      }
    }
  }

  update(dt) {
    dt = THREE.MathUtils.clamp(dt, 1 / 240, 1 / 10);
    const P = this.params, h = dt / P.substeps;
    this.bones.forEach((b, i) => b.getWorldPosition(this.guide[i]));
    const colliders = this.collidersWorld();
    const hit = new Array(this.x.length).fill(false);
    const normals = this.bones.map(() => v3());
    for (let s = 0; s < P.substeps; s++) {
      const prev = this.x.map(p => p.clone());
      for (let i = 0; i < this.x.length; i++) {
        if (this.pinned[i]) { this.x[i].copy(this.guide[i]); continue; }
        this.vel[i].y += P.gravity * h;
        this.vel[i].multiplyScalar(Math.max(0, 1 - P.damping * h));
        this.x[i].addScaledVector(this.vel[i], h);
      }
      hit.fill(false);
      for (let round = 0; round < P.solverRounds; round++) {
        for (let i = 0; i < this.x.length; i++) {
          if (this.pinned[i]) continue;
          this.x[i].lerp(this.guide[i], P.attract[i % ROWS]);
        }
        // distance constraints (Jacobi)
        const dx = this.bones.map(() => v3()), cnt = new Array(this.x.length).fill(0);
        for (const [i, j, rest, k] of this.rest) {
          _d.subVectors(this.x[j], this.x[i]);
          const dist = Math.max(_d.length(), 1e-9);
          _d.multiplyScalar(((dist - rest) / 2) * k / dist);
          if (!this.pinned[i]) { dx[i].add(_d); cnt[i]++; }
          if (!this.pinned[j]) { dx[j].sub(_d); cnt[j]++; }
        }
        for (let i = 0; i < this.x.length; i++)
          if (cnt[i]) this.x[i].addScaledVector(dx[i], 2 / cnt[i]);
        this.pushOut(this.x, colliders, hit, normals);
        for (let i = 0; i < this.x.length; i++)
          if (this.pinned[i]) this.x[i].copy(this.guide[i]);
      }
      for (let i = 0; i < this.x.length; i++) {
        this.vel[i].subVectors(this.x[i], prev[i]).divideScalar(h);
        if (hit[i]) { // friction: damp tangential velocity, kill inward
          const vn = this.vel[i].dot(normals[i]);
          _a.copy(normals[i]).multiplyScalar(vn);
          _b.subVectors(this.vel[i], _a).multiplyScalar(1 - P.friction);
          this.vel[i].copy(_b).addScaledVector(normals[i], Math.max(vn, 0));
        }
      }
    }
    // write back: world particle -> bone local position (parent = Spine2)
    this.bones.forEach((bone, i) => {
      if (this.pinned[i]) return;
      bone.parent.worldToLocal(_a.copy(this.x[i]));
      bone.position.copy(_a);
    });
  }
}
