// Cloth cape for Cape Jones: his own Tripo cape shell, driven by a cloth sim.
//
// How it works (the usual game way: a light cloth proxy drives the detailed render mesh):
//   - proxy: a rows x cols particle grid fitted to the outer surface of his cape
//     (built by tools/export_cape_jones_full.py into assets/cape-jones-cloth.json).
//   - the top rows are pinned: they ride his collar and shoulder blades through his own
//     skin weights, so the cape hangs from the collar and turns with his shoulders.
//   - the rest is Verlet cloth: gravity, damping, stretch + shear + bend constraints,
//     a weak pull back toward the cape's own rest shape (stiff cape fabric), collision
//     capsules on his torso, thighs, shins and upper arms, and the floor.
//   - render: every vertex of his cape mesh is bound to the nearest proxy triangle
//     (barycentric + offset along the triangle normal) and follows it; the collar region
//     stays on his skin weights and blends into the cloth below it. Normals are rebuilt
//     every frame, so the cape shades smooth.
// Pure math on arrays: same code in the browser and in node (headless capture + gate).

export function makeCape(THREE, root, spec) {
  let body = null, capeSrc = null;
  root.traverse((o) => {
    if (o.isSkinnedMesh && o.name === spec.mesh) capeSrc = o;
    else if (o.isSkinnedMesh && !body) body = o;
  });
  if (!body || !capeSrc) throw new Error('cloth: body or cape mesh missing');
  const skel = body.skeleton, boneIx = {};
  skel.bones.forEach((b, i) => { boneIx[b.name] = i; });
  const R = spec.rows, C = spec.cols, N = R * C;
  const bind = body.bindMatrix.clone();
  const rest = new Float32Array(N * 3);
  spec.rest.forEach((p, i) => { const v = new THREE.Vector3(...p).applyMatrix4(bind); rest.set([v.x, v.y, v.z], i * 3); });
  const pinned = spec.follow.map((f) => f >= 1);
  // collar pins ride the torso and clavicles only: upper-arm weight on a pin would drag the cape
  // down with his arms when they drop from the bind pose
  const TORSO = new Set(['pelvis', 'spine_1', 'spine_2', 'chest', 'neck_1', 'clavicle_L', 'clavicle_R']);
  const skin = spec.skin.map((s, i) => {
    let l = s.filter(([b]) => boneIx[b] !== undefined && (spec.follow[i] < 1 || TORSO.has(b)));
    if (!l.length) l = [['chest', 1]];
    const t = l.reduce((a, [, w]) => a + w, 0);
    return l.map(([b, w]) => [boneIx[b], w / t]);
  });

  // constraints: structural, shear, bend
  const cons = [];
  const id = (r, c) => r * C + c;
  const add = (a, b, k) => {
    const dx = rest[a * 3] - rest[b * 3], dy = rest[a * 3 + 1] - rest[b * 3 + 1], dz = rest[a * 3 + 2] - rest[b * 3 + 2];
    cons.push([a, b, Math.hypot(dx, dy, dz), k]);
  };
  for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
    if (c + 1 < C) add(id(r, c), id(r, c + 1), 1);
    if (r + 1 < R) add(id(r, c), id(r + 1, c), 1);
    if (r + 1 < R && c + 1 < C) { add(id(r, c), id(r + 1, c + 1), 0.7); add(id(r, c + 1), id(r + 1, c), 0.7); }
    if (c + 2 < C) add(id(r, c), id(r, c + 2), 0.35);
    if (r + 2 < R) add(id(r, c), id(r + 2, c), 0.35);
  }
  const tris = [];
  for (let r = 0; r + 1 < R; r++) for (let c = 0; c + 1 < C; c++) {
    tris.push([id(r, c), id(r + 1, c), id(r, c + 1)], [id(r, c + 1), id(r + 1, c), id(r + 1, c + 1)]);
  }

  // skinning helpers (world space = bone.matrixWorld * boneInverse * bindMatrix * p)
  const mats = skel.bones.map(() => new THREE.Matrix4());
  const updMats = () => { skel.bones.forEach((b, i) => mats[i].multiplyMatrices(b.matrixWorld, skel.boneInverses[i])); };
  const tv = new THREE.Vector3(), acc = new THREE.Vector3();
  const skinPoint = (x, y, z, list, out, o) => {
    acc.set(0, 0, 0);
    for (const [bi, w] of list) { tv.set(x, y, z).applyMatrix4(mats[bi]); acc.addScaledVector(tv, w); }
    out[o] = acc.x; out[o + 1] = acc.y; out[o + 2] = acc.z;
  };

  const pos = new Float32Array(N * 3), prev = new Float32Array(N * 3), tgt = new Float32Array(N * 3);
  const targets = () => { for (let i = 0; i < N; i++) skinPoint(rest[i * 3], rest[i * 3 + 1], rest[i * 3 + 2], skin[i], tgt, i * 3); };

  // render mesh binding
  const g0 = capeSrc.geometry, P = g0.attributes.position, NV = P.count;
  const vrest = new Float32Array(NV * 3);
  for (let i = 0; i < NV; i++) { tv.fromBufferAttribute(P, i).applyMatrix4(capeSrc.bindMatrix); vrest.set([tv.x, tv.y, tv.z], i * 3); }
  const wcl = new Float32Array(NV), vt = new Int32Array(NV), vu = new Float32Array(NV), vv = new Float32Array(NV), vd = new Float32Array(NV);
  const vskin = [];
  const SI = g0.attributes.skinIndex, SW = g0.attributes.skinWeight;
  const capeBoneIx = capeSrc.skeleton.bones.map((b) => boneIx[b.name]);
  const rowY = []; for (let r = 0; r < R; r++) rowY.push(rest[id(r, 0) * 3 + 1]);
  const A = new THREE.Vector3(), B = new THREE.Vector3(), Cc = new THREE.Vector3(), Q = new THREE.Vector3(), tmpT = new THREE.Triangle(), bary = new THREE.Vector3(), cp = new THREE.Vector3(), nrm = new THREE.Vector3();
  const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  for (let i = 0; i < NV; i++) {
    const x = vrest[i * 3], y = vrest[i * 3 + 1], z = vrest[i * 3 + 2];
    wcl[i] = smooth(spec.pin_y, spec.blend_y, y);
    const l = [];
    for (let k = 0; k < 4; k++) { const w = SW.getComponent(i, k); if (w > 1e-4) l.push([capeBoneIx[SI.getComponent(i, k)], w]); }
    vskin.push(l);
    Q.set(x, y, z);
    let r0 = 0; for (let r = 0; r < R; r++) if (Math.abs(rowY[r] - y) < Math.abs(rowY[r0] - y)) r0 = r;
    let best = 1e9;
    for (let r = Math.max(0, r0 - 2); r <= Math.min(R - 2, r0 + 1); r++) for (let c = 0; c + 1 < C; c++) for (let h = 0; h < 2; h++) {
      const t = (r * (C - 1) + c) * 2 + h, [a, b, cc] = tris[t];
      A.fromArray(rest, a * 3); B.fromArray(rest, b * 3); Cc.fromArray(rest, cc * 3);
      tmpT.set(A, B, Cc); tmpT.closestPointToPoint(Q, cp);
      const d = cp.distanceToSquared(Q);
      if (d < best) { best = d; vt[i] = t; }
    }
    const [a, b, cc] = tris[vt[i]];
    A.fromArray(rest, a * 3); B.fromArray(rest, b * 3); Cc.fromArray(rest, cc * 3);
    tmpT.set(A, B, Cc); tmpT.getNormal(nrm);
    let dn = Q.clone().sub(A).dot(nrm);
    if (best > 0.05 * 0.05) {
      // parts of his cape that sit far off the sheet (the side edge that flares out in the model's rest
      // pose) ride on the nearest point of the sheet, close to its surface, so they fold with the cloth
      // instead of staying out stiff at the hip (Dec 18 still showed that as a flat panel)
      tmpT.closestPointToPoint(Q, cp); dn = Math.max(-0.02, Math.min(0.02, dn));
    } else cp.copy(Q).addScaledVector(nrm, -dn);
    THREE.Triangle.getBarycoord(cp, A, B, Cc, bary);
    if (Math.min(bary.x, bary.y, bary.z) < -0.35) { tmpT.closestPointToPoint(Q, cp); THREE.Triangle.getBarycoord(cp, A, B, Cc, bary); } // no long levers off the sheet edge
    vu[i] = bary.y; vv[i] = bary.z; vd[i] = dn;
  }

  const geo = new THREE.BufferGeometry();
  for (const k of Object.keys(g0.attributes)) if (k !== 'skinIndex' && k !== 'skinWeight') geo.setAttribute(k, g0.attributes[k].clone());
  geo.setIndex(g0.index.clone());
  const mat = capeSrc.material.clone(); mat.side = THREE.DoubleSide;
  const mesh = new THREE.Mesh(geo, mat); mesh.name = 'cape_cloth'; mesh.frustumCulled = false;
  capeSrc.visible = false;

  // collision capsules: radius never larger than the cape's own rest distance (no rest-pose push)
  const caps = spec.capsules.filter((c) => boneIx[c.a] !== undefined && boneIx[c.b] !== undefined).map((c) => ({ ...c, ia: boneIx[c.a], ib: boneIx[c.b] }));
  const capWorld = caps.map(() => [new THREE.Vector3(), new THREE.Vector3()]);
  const restBones = skel.bones.map((b, i) => new THREE.Vector3().setFromMatrixPosition(skel.boneInverses[i].clone().invert()));
  for (const c of caps) {
    const a = restBones[c.ia], b = restBones[c.ib];
    let m = 1e9;
    for (let i = 0; i < N; i++) if (!pinned[i]) m = Math.min(m, segDist(rest[i * 3], rest[i * 3 + 1], rest[i * 3 + 2], a, b));
    c.r = Math.min(c.r, 0.92 * m);
  }
  function segDist(x, y, z, a, b) {
    const abx = b.x - a.x, aby = b.y - a.y, abz = b.z - a.z, L = abx * abx + aby * aby + abz * abz;
    let t = ((x - a.x) * abx + (y - a.y) * aby + (z - a.z) * abz) / (L || 1); t = Math.max(0, Math.min(1, t));
    return Math.hypot(x - a.x - abx * t, y - a.y - aby * t, z - a.z - abz * t);
  }

  const stats = { maxPen: 0, maxStretch: 0, pinErr: 0 };
  const cape = {
    mesh, spec, stats, pos, tgt, pinned, caps, R, C,
    reset() {
      root.updateWorldMatrix(true, true); updMats(); targets();
      pos.set(tgt); prev.set(tgt);
    },
    step(dt) {
      root.updateWorldMatrix(true, true); updMats(); targets();
      // a teleport (spawn, respawn) would whip the cloth: start it fresh at the new spot instead
      let jump = 0; for (let i = 0; i < N; i++) if (pinned[i]) jump = Math.max(jump, Math.hypot(tgt[i * 3] - pos[i * 3], tgt[i * 3 + 1] - pos[i * 3 + 1], tgt[i * 3 + 2] - pos[i * 3 + 2]));
      if (jump > 0.35) { pos.set(tgt); prev.set(tgt); }
      const sub = Math.max(1, Math.ceil(dt / (1 / 120))), h = dt / sub, g = spec.gravity * h * h, damp = spec.damping;
      for (let s = 0; s < sub; s++) {
        for (let i = 0; i < N; i++) {
          const o = i * 3;
          if (pinned[i]) { prev[o] = pos[o]; prev[o + 1] = pos[o + 1]; prev[o + 2] = pos[o + 2];
            const f = (s + 1) / sub; for (let k = 0; k < 3; k++) pos[o + k] += (tgt[o + k] - pos[o + k]) * f; continue; }
          for (let k = 0; k < 3; k++) {
            const v = (pos[o + k] - prev[o + k]) * damp; prev[o + k] = pos[o + k]; pos[o + k] += v + (k === 1 ? g : 0);
            pos[o + k] += (tgt[o + k] - pos[o + k]) * spec.follow[i];
          }
        }
        for (let it = 0; it < spec.iterations; it++) {
          for (const [a, b, L, k] of cons) {
            const ia = a * 3, ib = b * 3, dx = pos[ib] - pos[ia], dy = pos[ib + 1] - pos[ia + 1], dz = pos[ib + 2] - pos[ia + 2];
            const d = Math.hypot(dx, dy, dz) || 1e-9, wa = pinned[a] ? 0 : 1, wb = pinned[b] ? 0 : 1;
            if (wa + wb === 0) continue;
            const f = k * (d - L) / d / (wa + wb);
            pos[ia] += dx * f * wa; pos[ia + 1] += dy * f * wa; pos[ia + 2] += dz * f * wa;
            pos[ib] -= dx * f * wb; pos[ib + 1] -= dy * f * wb; pos[ib + 2] -= dz * f * wb;
          }
          collide(false);
        }
      }
      collide(true);
      draw();
    },
  };
  function collide(measure) {
    caps.forEach((c, j) => { capWorld[j][0].setFromMatrixPosition(skel.bones[c.ia].matrixWorld); capWorld[j][1].setFromMatrixPosition(skel.bones[c.ib].matrixWorld); });
    let pen = 0;
    for (let i = 0; i < N; i++) {
      if (pinned[i]) continue;
      const o = i * 3;
      for (let j = 0; j < caps.length; j++) {
        const a = capWorld[j][0], b = capWorld[j][1], r = caps[j].r;
        const abx = b.x - a.x, aby = b.y - a.y, abz = b.z - a.z, L = abx * abx + aby * aby + abz * abz;
        let t = ((pos[o] - a.x) * abx + (pos[o + 1] - a.y) * aby + (pos[o + 2] - a.z) * abz) / (L || 1); t = Math.max(0, Math.min(1, t));
        const qx = pos[o] - a.x - abx * t, qy = pos[o + 1] - a.y - aby * t, qz = pos[o + 2] - a.z - abz * t, d = Math.hypot(qx, qy, qz);
        if (d < r) { if (measure) pen = Math.max(pen, r - d); else { const f = (r - d) / (d || 1e-6); pos[o] += qx * f; pos[o + 1] += qy * f; pos[o + 2] += qz * f; } }
      }
      if (pos[o + 1] < 0.006) pos[o + 1] = 0.006;
    }
    if (measure) {
      stats.maxPen = pen; let st = 0;
      for (const [a, b, L, k] of cons) if (k === 1) { const r = Math.hypot(pos[a * 3] - pos[b * 3], pos[a * 3 + 1] - pos[b * 3 + 1], pos[a * 3 + 2] - pos[b * 3 + 2]) / L; if (r > st) { st = r; stats.worst = [a, b, pinned[a], pinned[b]]; } }
      stats.maxStretch = st;
    }
  }
  const out = geo.attributes.position.array;
  function draw() {
    for (let i = 0; i < NV; i++) {
      const o = i * 3, w = wcl[i];
      let sx = 0, sy = 0, sz = 0, cx = 0, cy = 0, cz = 0;
      if (w < 1) { skinPoint(vrest[o], vrest[o + 1], vrest[o + 2], vskin[i], out, o); sx = out[o]; sy = out[o + 1]; sz = out[o + 2]; }
      if (w > 0) {
        const [a, b, c] = tris[vt[i]];
        A.fromArray(pos, a * 3); B.fromArray(pos, b * 3); Cc.fromArray(pos, c * 3);
        tmpT.set(A, B, Cc); tmpT.getNormal(nrm);
        const u = vu[i], v = vv[i];
        cx = A.x + (B.x - A.x) * u + (Cc.x - A.x) * v + nrm.x * vd[i];
        cy = A.y + (B.y - A.y) * u + (Cc.y - A.y) * v + nrm.y * vd[i];
        cz = A.z + (B.z - A.z) * u + (Cc.z - A.z) * v + nrm.z * vd[i];
      }
      out[o] = sx + (cx - sx) * w; out[o + 1] = sy + (cy - sy) * w; out[o + 2] = sz + (cz - sz) * w;
    }
    geo.attributes.position.needsUpdate = true;
    geo.computeVertexNormals();
  }
  cape.reset();
  return cape;
}
