import {gradeWGSL} from './light'
// nightInk.xyz: lot color pick; nightInk.w: lotMix 0 lounge -> 1 lot (follow.js), drives the wave-1 grade in light.js
export const nightInk=new Float32Array([1,.46,.085,0]);export const buffers={nightInk}
// The look: a bright afternoon in candy colors over a field of mint grass. lib/sky draws `sky`; lib/light lights the world by `environment`, the same sky with no sun's disc or wisp. `lit` is how a surface answers the light: the sun's (sun.yml) through its shadow, every lamp's, the sky's, as rough and as much a metal as it is, seen through the air's haze. `tonemap` says the color a light is on the screen: `lit` and `sky` end in it, so the picture has no pass after the scene. For an eye that opens in the dark, a glow or pixel art, list lib/tone and take those calls out: it calls `tonemap` itself.
// the brush: grain made here once, which the sky's wisps are combed out of: no pixel works noise out
const grain = new Uint8Array(128 * 128 * 4);
for (let i = 0, h = 7; i < grain.length; i++) { h = (Math.imul(h, 1664525) + 1013904223) | 0; grain[i] = h >>> 24; }
export const textures = { grain: { source: grain, size: [128, 128], format: "rgba8unorm" } };
export const shader = `
${gradeWGSL}
// The colors, each as light (1: the picture's white). The sky: overhead, a quarter of the way up, low, at its foot; round a low sun and near it; its wisps; under the horizon, where the ground sends its color up
const skyHigh = vec3f(0.0976, 0.4793, 0.9387); const skyUp = vec3f(0.2462, 0.6308, 0.9734); const skyLow = vec3f(0.5776, 0.8388, 1.0);
const skyFoot = vec3f(1.0, 0.7758, 0.8714); const skyWarm = vec3f(1.0, 0.6308, 0.7454); const skyGlow = vec3f(1.0, 0.8714, 0.5271);
const skyWisp = vec3f(1.0, 1.0, 1.0); const skyUnder = vec3f(0.8714, 0.2159, 0.4342); const skyBand = vec2f(.1, .38);
// the sun's disc, over white: an HDR screen shows it so
const sunDisc = vec3f(6., 6., 5.13);
// the air far off, and far off toward the sun; the share of light a meter of it stops
const airFar = vec3f(0.314, 0.6867, 0.9387); const airWarm = vec3f(1.0, 0.5776, 0.7454); const airThick = 0.0003;
fn grained(uv: vec2f) -> vec2f { return textureSampleLevel(grain, repeatSampler, uv, 0.).rg - .5; }
// how far a unit direction is from the sun's, 0 at it, heights doubled: warm round a low sun, widest at the horizon
fn sunOff(direction: vec3f) -> f32 { let sun = sunDirection(); return 1. - (dot(direction, sun) + 3. * direction.y * sun.y) * inverseSqrt((1. + 3. * direction.y * direction.y) * (1. + 3. * sun.y * sun.y)); }
var<uniform> nightInk:vec4f;fn night(d:vec3f)->vec3f{return mix(.145*nightInk.xyz+vec3f(.012,.009,.04),vec3f(.003,.005,.022),smoothstep(0.,.42,d.y));}
fn environment(direction:vec3f)->vec3f{return night(direction);}
// off: its sunOff. skyFoot is mixed in under skyBand.x, skyHigh over skyBand.y
fn skyLight(direction: vec3f, off: f32) -> vec3f {
  let up = direction.y;
  if (up < skyBand.x || up > skyBand.y) {
    if (up > skyBand.y) { return glowed(mix(mix(skyLow, skyUp, smoothstep(.07, .42, up)), skyHigh, skyEase((up - skyBand.y) / (1. - skyBand.y))), off); }
    if (up < 0.) { return mix(skyUnder, glowed(skyFoot, off), smoothstep(-.2, -.01, up)); }
    let foot = mix(skyFoot, skyLow, skyEase(up / skyBand.x));
    if (up < .07) { return glowed(foot, off); }
    return glowed(mix(foot, skyUp, skyEase((up - .07) / .35)), off);
  }
  return glowed(mix(skyLow, skyUp, skyEase((up - .07) / .35)), off);
}
fn skyEase(t: f32) -> f32 { return t * (t * (3. - 2. * t)); }
fn glowed(seen: vec3f, off: f32) -> vec3f { return mix(seen + (.92 * skyWarm - .92 * seen) * exp(-off / .05), skyGlow, exp(-off / .016)); }
fn sky(direction:vec3f)->vec3f{return night(direction);}
// wisps of high cloud, combed out along the wind
fn wisped(light: vec3f, direction: vec3f, off: f32) -> vec3f {
  let p = direction.xz / (direction.y + .16); let q = vec2f(p.x * .838 + p.y * .547, p.y * .838 - p.x * .547);
  let drifts = grained(vec2f(q.x * .0055 + .31, q.y * .05));
  if (drifts.x > .02) {
    let thick = drifts.x + .5 * grained(vec2f(q.x * .011 + .1 * drifts.y, q.y * .13)).x;
    if (thick > .27) { return mix(light, mix(skyWisp, skyGlow, .7 * exp(-off / .08)), .7 * (smoothstep(.27, .45, thick) * smoothstep(.03, .16, direction.y) * smoothstep(.7, .4, direction.y))); }
  }
  return light;
}
struct Lit { color: vec3f, at: vec3f, normal: vec3f, roughness: f32, metalness: f32, emissive: vec3f }
fn lit(s: Lit) -> vec4f {
  // glints and the sky in it, asked ahead of its matte light: none, all rough, no metal
  if (s.roughness < 1. || s.metalness != 0.) { return vec4f(hazed(specular(s.at, s.normal, s.roughness, mix(vec3f(.04), s.color, s.metalness)) + matteOf(s.color * (1. - s.metalness), s.at, s.normal) + s.emissive, s.at), 1.); }
  return vec4f(hazed(matteOf(s.color, s.at, s.normal) + s.emissive, s.at), 1.);
}
fn matteOf(color: vec3f, at: vec3f, normal: vec3f) -> vec3f { return color * (sunlight(at, normal) + lamplight(at, normal) + ambient(at, normal)); }
fn hazed(color: vec3f, at: vec3f) -> vec3f {
  // night air, not the candy-daylight airFar/airWarm this shipped with:
  // amber lounge haze crossfading to purple lot haze on nightInk.w
  let way = at - camera.at; let far = length(way); let to = max(dot(way / max(far, .001), sunDirection()), 0.);
  let air = mix(mix(vec3f(.10,.055,.02), vec3f(.16,.085,.03), exp(-(1. - to) / .02)),
                mix(vec3f(.035,.02,.09), vec3f(.07,.035,.16), exp(-(1. - to) / .02)), nightInk.w);
  return tonemap(mix(color, air, 1. - exp(-airThick * far)));
}
fn pbr(color: vec3f, at: vec3f, normal: vec3f, roughness: f32, metalness: f32, emissive: vec3f) -> vec3f { return lit(Lit(color, at, normal, roughness, metalness, emissive)).rgb; }
// tonemapSDR: the light as it is; over 0.8 it keeps its color nearing white, a tanh by an exp. An HDR screen shows what that lays at white over white, softly, by stops over 1.25, where light first reaches white; another's peak is 1. camera.peak, the same: the arm's first read keeps the arm
fn tonemap(colorIn: vec3f) -> vec3f {
  let color = cjGrade(colorIn, nightInk.w);
  let m = max(color.r, max(color.g, color.b)); if (m <= .8 && mainCamera.peak == 1.) { return color; }
  let bent = tonemapSDR(color); let peak = camera.peak; if (peak == 1.) { return bent; }
  let p = log2(peak); let s = log2(max(m / 1.25, 1.001));
  return bent * exp2(p * s * s / (s * s + p * p));
}
fn tonemapSDR(color: vec3f) -> vec3f { let m = max(color.r, max(color.g, color.b)); if (m <= .8) { return color; } let e = exp((.8 - m) / .1); return color * ((1. + .6 * e) / (m + m * e)); }
`;
