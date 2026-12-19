// lib/light equivalent for this game: the wave-1 retail grade, as code.
// Source of every value: spawn/quality/wave1_cape_lighting.py (Blender
// 3-point rig) + wave1_render.py (capped tints, exposure). Amber lounge
// key crossfades to the purple lot rim as the player crosses x=5;
// follow.js drives the mix through nightInk.w (lotMix, 0 lounge, 1 lot).
// The player's four-color pick still drives lamps/neon/rim hue; this
// grade sits under it and never replaces it.
export const GRADE = {
  // wave1_render.py capped tints (all <= 1 so whites never blow out)
  amberTint: [1.00, 0.87, 0.66],
  purpleTint: [0.80, 0.68, 1.00],
  exposure: 0.94,
  // wave1_cape_lighting.py area lights: color, lounge->lot energy
  keyAmber: { color: [1.00, 0.62, 0.28], energy: [950, 260] },
  fillCool: { color: [0.65, 0.75, 1.00], energy: [220, 220] },
  rimPurple: { color: [0.55, 0.25, 1.00], energy: [300, 1400] },
  // world background (0.015, 0.010, 0.035) at strength 0.55
  world: [0.015, 0.010, 0.035],
  worldStrength: 0.55,
}
// Relative light strengths at each end of the walk, normalized to the
// lounge key so shader terms stay in the same range as the old rig.
const rel = (e) => e.map((v) => +(v / GRADE.keyAmber.energy[0]).toFixed(4))
export const RIG = {
  key: rel(GRADE.keyAmber.energy),   // [1, 0.2737]
  fill: rel(GRADE.fillCool.energy),  // [0.2316, 0.2316]
  rim: rel(GRADE.rimPurple.energy),  // [0.3158, 1.4737]
}
const v3 = (a) => `vec3f(${a.map((n) => n.toFixed(4)).join(',')})`
// WGSL half, included once by look.js; jones.js/neon.js call cjGrade and
// read nightInk.w. lotMix is smoothed in follow.js, so the grade walks
// with the player instead of snapping at the doorway.
export const gradeWGSL = `
const cjAmberTint=${v3(GRADE.amberTint)};const cjPurpleTint=${v3(GRADE.purpleTint)};
const cjKeyAmber=${v3(GRADE.keyAmber.color)};const cjFillCool=${v3(GRADE.fillCool.color)};
const cjRimPurple=${v3(GRADE.rimPurple.color)};
const cjWorld=${v3(GRADE.world.map((n) => n * GRADE.worldStrength))};
fn cjGrade(color:vec3f,lotMix:f32)->vec3f{
 return color*mix(cjAmberTint,cjPurpleTint,clamp(lotMix,0.,1.))*${GRADE.exposure};
}
fn cjKeyStrength(lotMix:f32)->f32{return mix(${RIG.key[0].toFixed(4)},${RIG.key[1].toFixed(4)},lotMix);}
fn cjRimStrength(lotMix:f32)->f32{return mix(${RIG.rim[0].toFixed(4)},${RIG.rim[1].toFixed(4)},lotMix);}
`
