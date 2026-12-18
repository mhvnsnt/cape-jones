// Color key + grade for the world: the light the remote sets doesn't only tint a lamp,
// it grades the whole frame with the show's own grade for that light
// (production/pipeline/grades.py -> assets/grades.json via tools/grades_to_json.py).
// Same order as the ffmpeg finish: channel mixer -> saturation/contrast/brightness -> curves.
// This is Lighting Level 1 (grade/LUT) of cape-jones-rig/LIGHTING-LEVELS-0-5.md; the color
// key on him (rim + light wrap in the light's color) is the Level 2 part, done in the scene
// (3D: scripts/objects/cape_jones.js rim light) and in world2d.js (2D).
// No three import here: the 2D world uses the CPU path, the 3D runtime passes THREE in.

const N = 256;

// monotone cubic through the curve points (no overshoot), sampled to N steps
function curveTable(pts) {
  const t = new Float32Array(N);
  if (!pts || pts.length < 2) { for (let i = 0; i < N; i++) t[i] = i / (N - 1); return t; }
  const x = pts.map((p) => p[0]), y = pts.map((p) => p[1]), n = x.length;
  const d = [], m = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) d.push((y[i + 1] - y[i]) / (x[i + 1] - x[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < n - 1; i++) if (d[i] === 0) { m[i] = 0; m[i + 1] = 0; } else {
    const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
    if (s > 9) { const k = 3 / Math.sqrt(s); m[i] = k * a * d[i]; m[i + 1] = k * b * d[i]; }
  }
  for (let j = 0; j < N; j++) {
    const v = j / (N - 1);
    if (v <= x[0]) { t[j] = y[0]; continue; } if (v >= x[n - 1]) { t[j] = y[n - 1]; continue; }
    let i = 0; while (v > x[i + 1]) i++;
    const h = x[i + 1] - x[i], s = (v - x[i]) / h, s2 = s * s, s3 = s2 * s;
    t[j] = (2 * s3 - 3 * s2 + 1) * y[i] + (s3 - 2 * s2 + s) * h * m[i] + (-2 * s3 + 3 * s2) * y[i + 1] + (s3 - s2) * h * m[i + 1];
  }
  return t;
}

// one grade -> tables: per-channel curve already composed with the master ('all') curve
function compile(g) {
  const all = curveTable(g.curves.all), out = [];
  for (const c of ['r', 'g', 'b']) {
    const ch = curveTable(g.curves[c]), t = new Float32Array(N);
    for (let i = 0; i < N; i++) { const v = Math.max(0, Math.min(1, ch[i])); t[i] = all[Math.round(v * (N - 1))]; }
    out.push(t);
  }
  return { mix: g.mix, sat: g.saturation, con: g.contrast, bri: g.brightness, curve: out };
}

const IDENT = compile({ mix: [1, 0, 0, 0, 1, 0, 0, 0, 1], saturation: 1, contrast: 1, brightness: 0, curves: {} });

export function makeGrader(gradesJson) {
  const lib = {};
  for (const [k, g] of Object.entries(gradesJson.grades)) lib[k] = compile(g);
  // weights: {gradeName: w} (they need not sum to 1; the rest is "no grade")
  function blend(weights) {
    const r = { mix: new Float32Array(9), sat: 0, con: 0, bri: 0, curve: [new Float32Array(N), new Float32Array(N), new Float32Array(N)] };
    let tot = 0;
    const add = (c, w) => {
      if (w <= 0) return; tot += w;
      for (let i = 0; i < 9; i++) r.mix[i] += c.mix[i] * w;
      r.sat += c.sat * w; r.con += c.con * w; r.bri += c.bri * w;
      for (let k = 0; k < 3; k++) for (let i = 0; i < N; i++) r.curve[k][i] += c.curve[k][i] * w;
    };
    for (const [k, w] of Object.entries(weights)) if (lib[k]) add(lib[k], w);
    add(IDENT, Math.max(0, 1 - tot));
    const s = 1 / Math.max(1e-6, Math.max(1, tot));
    for (let i = 0; i < 9; i++) r.mix[i] *= s; r.sat *= s; r.con *= s; r.bri *= s;
    for (let k = 0; k < 3; k++) for (let i = 0; i < N; i++) r.curve[k][i] *= s;
    return r;
  }
  return { lib, blend };
}

// CPU path (2D world, and the tests): grade 8-bit sRGB pixels in place
export function gradePixels(data, p, amount = 1) {
  const M = p.mix, C = p.curve;
  for (let i = 0; i < data.length; i += 4) {
    const r0 = data[i] / 255, g0 = data[i + 1] / 255, b0 = data[i + 2] / 255;
    let r = M[0] * r0 + M[1] * g0 + M[2] * b0, g = M[3] * r0 + M[4] * g0 + M[5] * b0, b = M[6] * r0 + M[7] * g0 + M[8] * b0;
    const l = 0.299 * r + 0.587 * g + 0.114 * b;
    r = l + (r - l) * p.sat; g = l + (g - l) * p.sat; b = l + (b - l) * p.sat;
    r = (r - 0.5) * p.con + 0.5 + p.bri; g = (g - 0.5) * p.con + 0.5 + p.bri; b = (b - 0.5) * p.con + 0.5 + p.bri;
    const q = (v) => Math.round(Math.max(0, Math.min(1, v)) * (N - 1));
    r = C[0][q(r)]; g = C[1][q(g)]; b = C[2][q(b)];
    data[i] = Math.round((r0 + (r - r0) * amount) * 255);
    data[i + 1] = Math.round((g0 + (g - g0) * amount) * 255);
    data[i + 2] = Math.round((b0 + (b - b0) * amount) * 255);
  }
}

// GPU path (3D world): render the scene into a target, then one full-frame pass that does
// the renderer's own tone map + sRGB, then the grade, exactly like the finish does on video.
export function makeGradePass(THREE, renderer) {
  const size = new THREE.Vector2();
  renderer.getDrawingBufferSize(size);
  // float target so the dark lot doesn't band before the grade; WebGL1 (headless) has float, not half float
  const ext = renderer.extensions, gl2 = renderer.capabilities.isWebGL2;
  const type = gl2 || ext.has('OES_texture_half_float') ? THREE.HalfFloatType : ext.has('OES_texture_float') ? THREE.FloatType : THREE.UnsignedByteType;
  const opts = { type, depthBuffer: true, samples: 0, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter };
  let rt = new THREE.WebGLRenderTarget(size.x, size.y, opts);
  const curveData = new Float32Array(N * 4);
  const curveTex = new THREE.DataTexture(curveData, N, 1, THREE.RGBAFormat, THREE.FloatType);
  curveTex.magFilter = curveTex.minFilter = THREE.LinearFilter; curveTex.needsUpdate = true;
  const mat = new THREE.ShaderMaterial({
    uniforms: { src: { value: rt.texture }, curve: { value: curveTex }, mixm: { value: new THREE.Matrix3() },
      sat: { value: 1 }, con: { value: 1 }, bri: { value: 0 }, exposure: { value: 1 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `
      uniform sampler2D src, curve; uniform mat3 mixm; uniform float sat, con, bri, exposure; varying vec2 vUv;
      vec3 RRTAndODTFit(vec3 v){ vec3 a = v*(v+0.0245786)-0.000090537; vec3 b = v*(0.983729*v+0.4329510)+0.238081; return a/b; }
      vec3 aces(vec3 c){ const mat3 i = mat3(vec3(0.59719,0.07600,0.02840),vec3(0.35458,0.90834,0.13383),vec3(0.04823,0.01566,0.83777));
        const mat3 o = mat3(vec3(1.60475,-0.10208,-0.00327),vec3(-0.53108,1.10813,-0.07276),vec3(-0.07367,-0.00605,1.07602));
        c *= exposure/0.6; c = i*c; c = RRTAndODTFit(c); c = o*c; return clamp(c,0.0,1.0); }
      vec3 srgb(vec3 c){ return mix(c*12.92, 1.055*pow(c, vec3(1.0/2.4))-0.055, step(vec3(0.0031308), c)); }
      void main(){
        vec3 c = srgb(aces(texture2D(src, vUv).rgb));
        c = mixm * c;
        float l = dot(c, vec3(0.299,0.587,0.114));
        c = mix(vec3(l), c, sat);
        c = (c-0.5)*con + 0.5 + bri;
        c = clamp(c, 0.0, 1.0) * (255.0/256.0) + 0.5/256.0;
        gl_FragColor = vec4(texture2D(curve, vec2(c.r,0.5)).r, texture2D(curve, vec2(c.g,0.5)).g, texture2D(curve, vec2(c.b,0.5)).b, 1.0);
      }`,
    depthTest: false, depthWrite: false,
  });
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat); quad.frustumCulled = false;
  const scene2 = new THREE.Scene(); scene2.add(quad);
  const cam2 = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  return {
    target: () => rt,
    render(scene, camera, p) {
      renderer.getDrawingBufferSize(size);
      if (rt.width !== size.x || rt.height !== size.y) rt.setSize(size.x, size.y);
      const M = p.mix; mat.uniforms.mixm.value.set(M[0], M[1], M[2], M[3], M[4], M[5], M[6], M[7], M[8]);
      mat.uniforms.sat.value = p.sat; mat.uniforms.con.value = p.con; mat.uniforms.bri.value = p.bri;
      mat.uniforms.exposure.value = renderer.toneMappingExposure;
      for (let i = 0; i < N; i++) { curveData[i * 4] = p.curve[0][i]; curveData[i * 4 + 1] = p.curve[1][i]; curveData[i * 4 + 2] = p.curve[2][i]; curveData[i * 4 + 3] = 1; }
      curveTex.needsUpdate = true;
      const tm = renderer.toneMapping;
      renderer.setRenderTarget(rt); renderer.render(scene, camera);
      renderer.setRenderTarget(null); renderer.toneMapping = THREE.NoToneMapping;
      const cs = renderer.outputColorSpace; renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
      renderer.render(scene2, cam2);
      renderer.toneMapping = tm; renderer.outputColorSpace = cs;
    },
  };
}
