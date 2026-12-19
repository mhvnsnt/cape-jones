// Blinks for Cape Jones in the M Spawn world (Marq, Dec 18: "breathing, looking around, blinking").
// His Tripo model has no eye geometry: the eyes are white slits painted in the purple cowl. So the blink is a
// lid: the eye-white triangles are copied out of his body mesh, coloured with his own cowl purple, and given one
// morph target. At rest every lid vertex sits on the top edge of its eye (zero area, nothing shows); at blink = 1
// each vertex is back on the eye surface (a hair in front), so the purple lid slides down over the white.
// Same idea as 3d-assets/cape-jones-tripo/scripts/cj_step2_face.py (eye patches with blink keys), done on this
// GLB's own vertices so the GLB isn't re-cut.
//   node mspawn-world/tools/build_face_lids.mjs   -> writes assets/cape-jones-face.json
// The runtime (scripts/objects/cape_jones.js) builds the lid mesh from that file; check_3d (G) checks it.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto';
import { fileURLToPath, pathToFileURL } from 'node:url';
import jpeg from 'jpeg-js'; import pngjs from 'pngjs';
globalThis.__MSPAWN_FS = fs;
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.join(here, '..');
const base = pathToFileURL(root + '/').href;
const { createWorld, THREE } = await import(base + 'engine/runtime.js');
const decodeImage = (bytes, mime) => { if (mime === 'image/png') { const p = pngjs.PNG.sync.read(Buffer.from(bytes)); return { data: new Uint8Array(p.data), width: p.width, height: p.height }; }
  const j = jpeg.decode(bytes, { useTArray: true, formatAsRGBA: true }); return { data: j.data, width: j.width, height: j.height }; };
const game = await createWorld({ base, view: '3d', decodeImage });
const cj = game.world.objects.cape_jones; let body;
cj.gltf.scene.traverse((o) => { if (o.isSkinnedMesh && o.name !== cj.cape.spec.mesh && !body) body = o; });
const sk = body.skeleton, hi = sk.bones.findIndex((b) => b.name === 'head');
const hp = new THREE.Vector3().setFromMatrixPosition(new THREE.Matrix4().copy(sk.boneInverses[hi]).invert());
const img = body.material.map.image, g = body.geometry, P = g.attributes.position, UV = g.attributes.uv, N = g.attributes.normal, I = g.index;
const col = (u, v) => { const x = Math.min(img.width - 1, Math.max(0, Math.floor((((u % 1) + 1) % 1) * img.width))), y = Math.min(img.height - 1, Math.max(0, Math.floor((((v % 1) + 1) % 1) * img.height)));
  const k = (y * img.width + x) * 4; return [img.data[k], img.data[k + 1], img.data[k + 2]]; };
const tri = (t) => [I.getX(3 * t), I.getX(3 * t + 1), I.getX(3 * t + 2)];
const cen = (vs, A) => vs.reduce((s, v) => s + A(v), 0) / 3;
// the eye band, measured from the face map (eyes are slits ~2-4 cm either side of centre, ~3.5 cm above the head joint)
const band = { y0: hp.y + 0.022, y1: hp.y + 0.052, xi: 0.004, xo: 0.050, zmin: 0.06 };
const whites = { L: [], R: [] }, purples = [];
for (let t = 0; t < I.count / 3; t++) {
  const vs = tri(t), x = cen(vs, (v) => P.getX(v)), y = cen(vs, (v) => P.getY(v)), z = cen(vs, (v) => P.getZ(v));
  if (y < band.y0 - 0.02 || y > band.y1 + 0.02 || Math.abs(x) > band.xo + 0.02 || z < band.zmin) continue;
  const nz = cen(vs, (v) => N.getZ(v)); if (nz < 0.2) continue;                        // front-facing only
  const c = col(cen(vs, (v) => UV.getX(v)), cen(vs, (v) => UV.getY(v)));
  const lo = Math.min(...c), hiC = Math.max(...c);
  if (lo > 150 && hiC - lo < 45 && y > band.y0 && y < band.y1 && Math.abs(x) > band.xi && Math.abs(x) < band.xo) whites[x > 0 ? 'L' : 'R'].push(t);
  else if (c[2] > c[0] && c[0] > c[1] && hiC - lo > 40) purples.push(c);
}
// close small gaps: add triangles that share 2+ vertices with the white set (one ring), twice
const vt = new Map(); for (let t = 0; t < I.count / 3; t++) for (const v of tri(t)) { if (!vt.has(v)) vt.set(v, []); vt.get(v).push(t); }
for (const s of ['L', 'R']) for (let k = 0; k < 2; k++) {
  const set = new Set(whites[s]), vs = new Set(whites[s].flatMap(tri)), add = [];
  for (const v of vs) for (const t of vt.get(v)) if (!set.has(t) && tri(t).filter((u) => vs.has(u)).length >= 2) { set.add(t); add.push(t); }
  whites[s].push(...add);
}
const med = (a) => a.slice().sort((p, q) => p - q)[a.length >> 1];
const purple = [0, 1, 2].map((k) => med(purples.map((c) => c[k])));
const lids = {};
for (const s of ['L', 'R']) {
  const ts = [...new Set(whites[s])], verts = [...new Set(ts.flatMap(tri))];
  // top edge of the eye: max y per x bin, smoothed
  const xs = verts.map((v) => P.getX(v)), x0 = Math.min(...xs), x1 = Math.max(...xs), B = 10, top = new Array(B).fill(-1e9);
  for (const v of verts) { const b = Math.min(B - 1, Math.floor((P.getX(v) - x0) / (x1 - x0 + 1e-9) * B)); top[b] = Math.max(top[b], P.getY(v)); }
  for (let b = 0; b < B; b++) if (top[b] < -1e8) top[b] = top[b - 1] ?? top.find((t) => t > -1e8);
  const topAt = (x) => { const f = Math.min(B - 1.001, Math.max(0, (x - x0) / (x1 - x0 + 1e-9) * B - 0.5)), i = Math.floor(f); return top[i] + (top[Math.min(B - 1, i + 1)] - top[i]) * (f - i); };
  const OUT = 0.0007;                                    // a hair in front of the painted eye so it never z-fights
  const vrow = verts.map((v) => {
    const n = [N.getX(v), N.getY(v), N.getZ(v)], p = [P.getX(v), P.getY(v), P.getZ(v)];
    const closed = p.map((q, k) => +(q + n[k] * OUT).toFixed(5));
    const open = [closed[0], +(Math.max(p[1], topAt(p[0])) + n[1] * OUT).toFixed(5), closed[2]];
    return { v, open, closed };
  });
  lids[s] = { vertices: vrow, tris: ts.map(tri) };
  console.log('lid', s, 'tris', ts.length, 'verts', verts.length, 'x', x0.toFixed(3), x1.toFixed(3));
}
const glb = fs.readFileSync(path.join(root, 'assets/cape-jones-full.glb'));
const out = { source: 'tools/build_face_lids.mjs', glb_sha1: crypto.createHash('sha1').update(glb).digest('hex'), body: body.name,
  body_vertices: P.count, color: purple, lids };
fs.writeFileSync(path.join(root, 'assets/cape-jones-face.json'), JSON.stringify(out));
console.log('cowl purple', purple, 'wrote assets/cape-jones-face.json');
process.exit(0);
