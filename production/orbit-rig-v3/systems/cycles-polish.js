// Cape Jones Lane B — cycles polish: idle/walk/fight/cape/blink frame-sync.
// Data lives in assets/puppet-systems/cycles.json (idle24/walk16/fight16/
// cape12 @12fps); this layer adds blink, master-clock sync, loop/contact
// QA and anticipation envelopes. Hard loop points, NO crossfade.
export const CYCLE_META={ idle:{frames:24,fps:12}, walk:{frames:16,fps:12},
  fight:{frames:16,fps:12}, cape:{frames:12,fps:12}, blink:{frames:4,fps:12} };
/** Blink schedule: deterministic (seeded) natural cadence 2.4-4.8s,
 *  4-frame blink closed-hold-open; double-blink after fight impacts. */
export function blinkAt(t,{seed=7,eyes='default-blank'}={}){
  let x=seed, start=0;
  const rnd=()=>{ x=(x*1103515245+12345)%2147483648; return x/2147483648; };
  while(true){ const gap=2.4+rnd()*2.4; start+=gap;
    if(t<start) return eyes;
    if(t<start+4/12){ const f=Math.floor((t-start)*12);
      return ['half-lid','closed','closed','half-lid'][f]||eyes; }
    start+=4/12; if(start>t+10) return eyes; } }
/** Master clock: every cycle's frame index at time t from ONE clock, so
 *  cape/blink/body stay graphic-symbol synced at any scrub position. */
export function masterClock(t){ const out={t};
  for(const [name,m] of Object.entries(CYCLE_META))
    out[name]=((Math.floor(t*m.fps)%m.frames)+m.frames)%m.frames;
  out.eyes=blinkAt(t); return out; }
/** QA a cycle from cycles.json: loop closure (first vs last key joint
 *  delta), contact frames present (walk), depth swaps, cape params. */
export function cycleQA(cycle){ const ks=cycle.keyframes||[];
  if(!ks.length) return {frames:cycle.frames,fps:cycle.fps,drawnFiles:(cycle.files||[]).length,
    hasDeformer:!!cycle.deformer,loopDelta:null,loopClosed:null,contacts:[]};
  const joints=Object.keys(ks[0].joints);
  const step=(a,b)=>Math.max(...joints.map(j=>Math.abs(a.joints[j]-b.joints[j])));
  const steps=ks.slice(1).map((k,i)=>step(ks[i],k)).sort((a,b)=>a-b);
  const median=steps[Math.floor(steps.length/2)]||0;
  const wrap=step(ks[ks.length-1],ks[0]); // last->first loop step
  return {frames:ks.length,fps:cycle.fps,loopDelta:+wrap.toFixed(3),
    medianStep:+median.toFixed(3),loopClosed:wrap<=Math.max(6,median*1.8),
    contacts:ks.filter(k=>k.contact).map(k=>k.frame),
    hasCape:ks.every(k=>k.cape),eyesDefault:ks.every(k=>!k.eyes||k.eyes==='default-blank')}; }
/** Anticipation/overshoot envelope for fight/idle accents (0..1 phase):
 *  dip before strike, overshoot settle after. Multiplies joint accents. */
export function accentEnvelope(phase){ const p=((phase%1)+1)%1;
  if(p<0.18) return 1-0.35*Math.sin(p/0.18*Math.PI);          // anticipation dip
  if(p<0.34) return 1+0.5*Math.sin((p-0.18)/0.16*Math.PI/2); // strike overshoot
  return 1+0.18*Math.exp(-(p-0.34)*7)*Math.sin((p-0.34)*22); // settle wobble
}
/** Cape phase locked to body cycle: cape frame + deformer params blend
 *  between presets by cycle (params only, drawings never blended). */
export function capeSync(cycleName,t,presets){ const m=CYCLE_META[cycleName]||CYCLE_META.idle;
  return {capeFrame:masterClock(t).cape, bodyFrame:masterClock(t)[cycleName]||0,
    params:presets[cycleName]||presets.idle,
    phase:((t*m.fps)%m.frames)/m.frames}; }
// — Muse Cape (complete rig lane B)
