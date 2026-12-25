// Cape Jones Lane B — shot/scene reuse + versioning + grounding shadow
// library. Shots are data (pose/cycle/labels/camera/comp refs), reused
// across episodes; every version content-hashed, never overwritten.
export const fnv1a=s=>{let h=0x811c9dc5;for(let i=0;i<s.length;i++){
  h^=s.charCodeAt(i);h=Math.imul(h,0x01000193)>>>0;}return h.toString(16).padStart(8,'0');};
const deepMerge=(a,b)=>{ const o={...a}; for(const k in b)
  o[k]=(b[k]&&typeof b[k]==='object'&&!Array.isArray(b[k])&&a[k])?deepMerge(a[k],b[k]):b[k];
  return o; };
export class ShotLibrary{ constructor(){ this.shots=new Map(); }
  register(shot){ const id=shot.id; if(!id) throw new Error('shot.id required');
    const prev=this.shots.get(id); const version=(prev?.version||0)+1;
    const body={...shot,version}; delete body.hash;
    const entry={...body,hash:fnv1a(JSON.stringify(body)),
      history:prev?[...prev.history,{version:prev.version,hash:prev.hash}]:[]};
    this.shots.set(id,entry); return entry; }
  get(id){ return this.shots.get(id)||null; }
  /** Reuse: instantiate a shot with overrides -> new versioned entry. */
  instantiate(id,newId,overrides={}){ const base=this.get(id);
    if(!base) throw new Error('unknown shot '+id);
    const {hash,history,version,...body}=base;
    return this.register(deepMerge({...body,id:newId,derivedFrom:id+'@v'+version},overrides)); }
  diff(a,b){ const out=[]; const walk=(x,y,p)=>{ for(const k of new Set([...Object.keys(x||{}),...Object.keys(y||{})])){
      if(JSON.stringify(x?.[k])!==JSON.stringify(y?.[k]))
        (x?.[k]&&y?.[k]&&typeof x[k]==='object')?walk(x[k],y[k],p+k+'.'):out.push(p+k); } };
    walk(a,b,''); return out.filter(k=>!['hash','version','history'].includes(k)); }
  list(){ return [...this.shots.values()].map(s=>({id:s.id,version:s.version,hash:s.hash})); } }
/** Grounding/contact shadow library: ellipse params by contact state.
 *  Shadow is comp-stage only, never baked into pieces (golden law 14). */
export const SHADOW_LIBRARY={
  standing:{rx:150,ry:26,opacity:0.42,blur:18,offsetY:6},
  walkContact:{rx:132,ry:22,opacity:0.40,blur:16,offsetY:5},
  walkPass:{rx:118,ry:20,opacity:0.34,blur:20,offsetY:8},
  crouch:{rx:168,ry:30,opacity:0.48,blur:14,offsetY:4},
  airborne:{rx:96,ry:16,opacity:0.22,blur:30,offsetY:26},
  landing:{rx:180,ry:32,opacity:0.52,blur:10,offsetY:3},
  capeWrap:{rx:172,ry:30,opacity:0.46,blur:16,offsetY:5} };
/** Interpolate shadow by foot height px above ground (jump/fall arc):
 *  higher = smaller, lighter, blurrier. Contact (h=0) = library preset. */
export function groundingShadow(preset='standing',footHeight=0){
  const b=SHADOW_LIBRARY[preset]||SHADOW_LIBRARY.standing;
  const k=Math.min(1,Math.max(0,footHeight/420));
  return {rx:+(b.rx*(1-0.45*k)).toFixed(1),ry:+(b.ry*(1-0.4*k)).toFixed(1),
    opacity:+(b.opacity*(1-0.55*k)).toFixed(3),blur:+(b.blur+22*k).toFixed(1),
    offsetY:+(b.offsetY+30*k).toFixed(1),contact:footHeight<=2}; }
/** Seed production shots (reuse templates, owner-verdict pending). */
export const SEED_SHOTS=[
  {id:'shot-hero-idle',scene:'rooftop',cycle:'idle',pose:'hero',eyes:'default-blank',
   mouth:'stern-default',brows:'stern',camera:{yaw:0,pitch:0,zoom:1},shadow:'standing',comp:'comp-hero'},
  {id:'shot-walk-cycle',scene:'street',cycle:'walk',pose:'neutral',eyes:'default-blank',
   mouth:'stern-default',brows:'neutral',camera:{yaw:90,pitch:0,zoom:0.9},shadow:'walkContact',comp:'comp-day'},
  {id:'shot-fight-guard',scene:'arena',cycle:'fight',pose:'fightGuard',eyes:'determined',
   mouth:'teeth-grit',brows:'determined',camera:{yaw:337.5,pitch:-15,zoom:1.15},shadow:'crouch',comp:'comp-hero'},
  {id:'shot-dialogue-cu',scene:'interior',cycle:'idle',pose:'neutral',eyes:'default-blank',
   mouth:'viseme-ah',brows:'raised',camera:{yaw:11.25,pitch:0,zoom:1.8},shadow:'standing',comp:'comp-interior'}];
// — Muse Cape (complete rig lane B)
