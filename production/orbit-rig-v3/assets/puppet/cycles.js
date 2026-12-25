// Cape Jones polished cycles (lane puppet-systems, Dec 22)
// Keyframe data: assets/puppet-systems/cycles.json (idle 24f, walk 16f,
// fight 16f, cape 12f drawn frames; 12fps graphic-symbol frame-sync).
// Joint angles are relative degrees vs rest, same convention as ik.js.
// Layer depths follow LAYERING-LAWS (stepping leg 50 / planted 20, swap on
// contact; fight hand in front of face 75; cape wrap beats only at 95).
import { EASE } from './puppet.js';
export async function loadCycles(url='assets/puppet-systems/cycles.json') {
  return (await fetch(url)).json();
}
/** Sample a cycle at time t (s): eased interpolation between keyframes,
 *  scrub-locked like a graphic symbol (frame = floor(t*fps) % frames). */
export function sampleCycle(cycle, t, {scrub=true}={}) {
  const frames = cycle.keyframes.length;
  const ft = ((t*cycle.fps) % frames + frames) % frames;
  const i = Math.floor(ft), j = (i+1)%frames;
  const f = scrub ? 0 : (EASE.easeInOut)(ft-i); // scrub = hold drawing (on twos feel)
  const a = cycle.keyframes[i], b = cycle.keyframes[j], out = {frame:i};
  for (const k of Object.keys(a.joints))
    out[k] = a.joints[k] + (b.joints[k]-a.joints[k])*f;
  out.root = [a.root[0]+(b.root[0]-a.root[0])*f, a.root[1]+(b.root[1]-a.root[1])*f];
  out.depths = a.depths; out.cape = a.cape; out.contact = a.contact||null;
  out.eyes = a.eyes||'default-blank';   // all-white default; pupils expression-only
  out.mouth = a.mouth||'stern-default';
  return out;
}
export const CYCLE_NAMES = ['idle','walk','fight','cape'];
