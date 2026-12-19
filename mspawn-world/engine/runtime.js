// M Spawn runtime for the Cape Jones world.
// The repo is the game: world.yaml + one row per object in objects/, behavior in scripts/.
// Same code runs in the browser (index.html) and headless (tools/capture.mjs).
import * as THREE from '../vendor/three/three.module.js';
import { GLTFLoader } from '../vendor/three/addons/GLTFLoader.js';
import { load as yamlLoad } from '../vendor/js-yaml/js-yaml.mjs';
import { makeLoader } from './assets.js';
import { makeGrader, makeGradePass } from './grade.js';

export { THREE };

function seeded(seed) {           // mulberry32: same seed, same world, every run
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

const col = (c) => new THREE.Color(c);

function makeMat(p) {
  const m = new THREE.MeshStandardMaterial({ color: col(p.color || '#888888'), roughness: p.roughness ?? 0.85, metalness: p.metalness ?? 0 });
  if (p.emissive) { m.emissive = col(p.emissive); m.emissiveIntensity = p.emissive_strength ?? 1; }
  return m;
}

function makeShape(p) {
  let g;
  if (p.shape === 'cylinder') g = new THREE.CylinderGeometry(p.size[0], p.size[0], p.size[1], 20);
  else g = new THREE.BoxGeometry(...p.size);
  const mesh = new THREE.Mesh(g, makeMat(p));
  if (p.at) mesh.position.set(...p.at);
  if (p.rot_deg) mesh.rotation.set(...p.rot_deg.map((d) => d * Math.PI / 180));
  if (p.name) mesh.name = p.name;
  return mesh;
}

// Node has no image decoder: capture.mjs hands one in, and this plugin uses it.
function nodeTexturePlugin(decode) {
  return (parser) => ({
    name: 'MSPAWN_node_textures',
    loadTexture(ti) {
      const json = parser.json, tex = json.textures[ti], img = json.images[tex.source];
      return parser.getDependency('bufferView', img.bufferView).then((buf) => {
        const { data, width, height } = decode(new Uint8Array(buf), img.mimeType);
        const t = new THREE.DataTexture(data, width, height, THREE.RGBAFormat);
        t.flipY = false; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter;
        t.generateMipmaps = true; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true;
        return t;
      });
    },
  });
}

export async function createWorld({ base, view = '3d', decodeImage = null, variant = null }) {
  const L = makeLoader(base);
  const cfg = yamlLoad(await L.text('world.yaml'));
  const scene = new THREE.Scene();
  const rnd = seeded(cfg.seed);
  let clock = 0;
  const listeners = [];
  const world = {
    cfg, scene, view, THREE, objects: {}, colliders: [], state: {},
    color: (name) => col(cfg.colors[name] || name),
    emit(name, data) { for (const f of listeners) f(name, data); },
    // XZ circle against every static box; returns the corrected position.
    collide(pos, r) {
      for (const b of world.colliders) {
        const cx = Math.max(b.min.x, Math.min(pos.x, b.max.x));
        const cz = Math.max(b.min.z, Math.min(pos.z, b.max.z));
        const dx = pos.x - cx, dz = pos.z - cz, d2 = dx * dx + dz * dz;
        if (d2 < r * r) {
          const d = Math.sqrt(d2) || 1e-4;
          pos.x = cx + dx / d * r; pos.z = cz + dz / d * r;
        }
      }
      const z = cfg.zones;
      pos.x = Math.max(z.lot.xmin, Math.min(z.lot.xmax, pos.x));
      pos.z = Math.max(z.room.zmin + r, Math.min(z.lot.zmax - r, pos.z));
      return pos;
    },
    zoneOf(pos) { return pos.z > cfg.zones.room.zmax ? 'lot' : 'room'; },
  };
  const ctxFor = (self) => ({ world, self, random: rnd, now: () => clock, THREE });

  const gltfLoader = new GLTFLoader();
  if (decodeImage) gltfLoader.register(nodeTexturePlugin(decodeImage));

  async function build(obj) {
    const r = obj.row, node = obj.node;
    if (r.pos) node.position.set(...r.pos);
    if (r.kind === 'box') node.add(makeShape({ ...r, shape: 'box', pos: undefined }));
    if (r.kind === 'group') for (const p of r.parts) { const m = makeShape(p); node.add(m); if (p.name) obj.parts[p.name] = m; }
    if (r.kind === 'repeat') for (let i = 0; i < r.count; i++) {
      const m = makeShape({ ...r.part, at: r.from.map((v, k) => v + r.step[k] * i) }); node.add(m);
    }
    if (r.light && r.light.type === 'spot') {
      const l = r.light, s = new THREE.SpotLight(col(l.color), l.intensity, l.distance, l.angle_deg * Math.PI / 360, l.penumbra, 2);
      s.position.set(...l.at); s.target.position.set(...l.target); node.add(s, s.target); obj.light = s;
    }
    // point lights (porch lanterns etc.): lights: [{type: point, at, color, intensity, distance}]
    for (const l of r.lights || []) {
      if (l.type !== 'point') continue;
      const p = new THREE.PointLight(col(l.color), l.intensity, l.distance ?? 0, 2); p.position.set(...l.at); node.add(p);
      (obj.lights ||= []).push(p);
    }
    if (r.kind === 'sky') {
      scene.background = col(r.color);
      obj.light = new THREE.HemisphereLight(col(r.ambient.color), col('#0B0A10'), r.ambient.intensity); node.add(obj.light);
    }
    if (r.kind === 'model') {
      const gltf = await gltfLoader.parseAsync(await L.bytes(r.src), L.url(r.src).replace(/[^/]*$/, ''));
      node.add(gltf.scene);
      obj.gltf = gltf; obj.clips = {};
      if (r.cloth) obj.cloth = JSON.parse(await L.text(r.cloth));   // cloth spec (engine/cloth.js)
      if (r.face) obj.face = JSON.parse(await L.text(r.face));      // blink lids (tools/build_face_lids.mjs)
      for (const a of gltf.animations) obj.clips[a.name] = a;
      gltf.scene.traverse((o) => {
        if (o.name) obj.nodes[o.name] = o;
        if (r.hide && r.hide.includes(o.name)) o.visible = false;
        if (view === '2d' && r.hide_2d && r.hide_2d.includes(o.name)) o.visible = false;
        if (o.isLight) { o.intensity *= cfg.lights_scale; if (o.isPointLight || o.isSpotLight) o.decay = 2; }
        if (o.isMesh) o.frustumCulled = !o.isSkinnedMesh;
      });
    }
    if (r.body === 'static') {
      node.updateMatrixWorld(true);
      const skip = new Set(r.no_collide || []);          // pieces he passes through or that span an opening (door frame, siding)
      node.traverse((o) => {
        if (!o.isMesh || !o.visible) return;
        for (let p = o; p && p !== node; p = p.parent) if (skip.has(p.name)) return;
        const b = new THREE.Box3().setFromObject(o);
        if (b.max.y > 0.2 && b.min.y < 0.9) world.colliders.push(b);
      });
    }
  }

  // variants (world.yaml variants:): e.g. open_front = the sitcom-set gag, the house with no front wall
  const hidden = new Set((variant && cfg.variants?.[variant]?.hide) || []);
  world.variant = variant;
  for (const id of cfg.objects) {
    if (hidden.has(id)) continue;
    const row = yamlLoad(await L.text(`objects/${id}.yaml`));
    if (row.views && !row.views.includes(view)) continue;
    const obj = { id, row, node: new THREE.Group(), state: {}, parts: {}, nodes: {}, script: null };
    obj.node.name = id;
    await build(obj);
    scene.add(obj.node);
    if (row.script) obj.script = await L.module(row.script);
    world.objects[id] = obj;
  }
  // 2D view: same world, flat toon shading, seen side-on as a cutaway.
  if (view === '2d') {
    const ramp = new THREE.DataTexture(new Uint8Array([60, 60, 60, 255, 130, 130, 130, 255, 205, 205, 205, 255]), 3, 1, THREE.RGBAFormat);
    ramp.needsUpdate = true;
    scene.traverse((o) => {
      if (!o.isMesh) return;
      const s = o.material;
      if (!s || !s.isMeshStandardMaterial) return;
      const t = new THREE.MeshToonMaterial({ color: s.color, map: s.map, gradientMap: ramp, emissive: s.emissive, emissiveMap: s.emissiveMap,
        emissiveIntensity: s.emissiveIntensity, side: s.side, transparent: s.transparent, opacity: s.opacity });
      t.name = s.name; o.material = t;
    });
  }

  world.grader = makeGrader(JSON.parse(await L.text('assets/grades.json')));
  const sim = await L.module('scripts/sim.js');
  const input = await L.module('scripts/input.js');
  const simCtx = ctxFor(null);

  for (const o of Object.values(world.objects)) {
    o.ctx = ctxFor(o);
    if (o.script?.onEvent) listeners.push((n, d) => o.script.onEvent(o.ctx, n, d));
  }
  if (sim.onEvent) listeners.push((n, d) => sim.onEvent(simCtx, n, d));
  sim.init?.(simCtx);
  for (const o of Object.values(world.objects)) o.script?.init?.(o.ctx);

  let pass = null;
  return {
    world, THREE,
    // draw one frame: scene -> the color key grade for the light he's under -> screen
    render(renderer, camera) {
      pass ||= makeGradePass(THREE, renderer);
      for (const o of Object.values(world.objects)) o.script?.beforeRender?.(o.ctx, camera);   // e.g. the front wall fades when it's between the camera and him
      pass.render(world.scene, camera, world.grader.blend(world.state.grade));
    },
    input(ev) { input.onInput(simCtx, ev); },
    step(dt) {
      clock += dt;
      for (const o of Object.values(world.objects)) o.script?.update?.(o.ctx, dt);
      sim.tick(simCtx, dt);
    },
  };
}
