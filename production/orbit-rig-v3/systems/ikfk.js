// Cape Jones Lane B — IK/FK switch + deformers + cape deformer.
// Golden law: pose interpolation only (exact drawn pieces, NO crossfade of
// drawings), raw alphas untouched, measured pivots from assets/puppet/ik.js.
import { JOINTS, LIMITS, solveArm, solveLeg, fkChain } from '../assets/puppet/ik.js';
import { CAPE, capeMesh, capeOffset } from '../assets/puppet/cape-deformer.js';
export { JOINTS, LIMITS, CAPE, capeMesh, capeOffset };
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
export const easeInOut=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
export const lerpAngle=(a,b,t)=>{let d=((b-a+540)%360)-180;return a+d*t;};

/** One limb (arm_L/arm_R/leg_L/leg_R) with seamless IK<->FK switching.
 *  blend 0 = pure FK angles, 1 = pure IK solve. switchTo() animates the
 *  blend over N frames (pose blend, never a drawing crossfade) and
 *  matchPose() snaps the inactive system to the active pose first, so
 *  switching never pops — the standard Maya/Toon Boom IK/FK snap. */
export class LimbRig {
  constructor(limb){ this.limb=limb; this.side=limb.endsWith('_L')?'L':'R';
    this.isArm=limb.startsWith('arm'); this.mode='FK'; this.blend=0;
    this.fk={root:0,mid:0}; this.target=null; this._from=0; this._to=0; this._f=0; this._frames=0; }
  ikAngles(target=this.target){ if(!target) return {...this.fk};
    const r=this.isArm?solveArm(this.side,target):solveLeg(this.side,target);
    return this.isArm?{root:r.shoulder,mid:r.elbow}:{root:r.hip,mid:r.knee}; }
  /** End-effector position of current FK pose (figure px). */
  fkEnd(){ const root=this.isArm?`shoulder_${this.side}`:`hip_${this.side}`;
    const mid=this.isArm?`elbow_${this.side}`:`knee_${this.side}`;
    const end=this.isArm?`wrist_${this.side}`:`ankle_${this.side}`;
    const chain=fkChain([[root,this.fk.root],[mid,this.fk.mid],[end,0]]);
    return chain[chain.length-1].pos; }
  /** Snap inactive system onto active pose (no pop on switch). */
  matchPose(){ if(this.mode==='FK'){ this.target=this.fkEnd(); }
    else { this.fk=this.ikAngles(); } return this; }
  switchTo(mode,frames=6){ if(mode===this.mode&&this._frames===0) return this;
    this.matchPose(); this.mode=mode; this._from=this.blend;
    this._to=mode==='IK'?1:0; this._f=0; this._frames=Math.max(1,frames); return this; }
  /** Advance one frame; returns blended joint angles {root,mid,blend,mode}. */
  step(){ if(this._frames>0){ this._f++; const t=easeInOut(clamp(this._f/this._frames,0,1));
      this.blend=this._from+(this._to-this._from)*t; if(this._f>=this._frames)this._frames=0; }
    const ik=this.ikAngles();
    return { root:lerpAngle(this.fk.root,ik.root,this.blend),
             mid:lerpAngle(this.fk.mid,ik.mid,this.blend),
             blend:this.blend, mode:this.mode, switching:this._frames>0 }; }
}
export const makeRig=()=>({arm_L:new LimbRig('arm_L'),arm_R:new LimbRig('arm_R'),
  leg_L:new LimbRig('leg_L'),leg_R:new LimbRig('leg_R')});

/* ---- Deformers (piece-local, applied at render; masters untouched) ---- */
/** Volume-preserving squash & stretch: sx*sy=1 exactly. amount -1..1. */
export function squashStretch(amount,axis='y'){ const s=1+clamp(amount,-0.6,0.6);
  return axis==='y'?{sx:1/s,sy:s}:{sx:s,sy:1/s}; }
/** Bend deformer: rotate points around bend centre by k*x (radians/px). */
export function bendPoint([x,y],k,centre=[0,0]){ const dx=x-centre[0],dy=y-centre[1];
  const a=k*dx,c=Math.cos(a),s=Math.sin(a);
  return [centre[0]+dx*c-dy*s, centre[1]+dx*s+dy*c]; }
/** Taper: scale x by (1+t*v), v=0 top..1 bottom of piece. */
export const taperPoint=([x,y],t,v)=>[x*(1+t*v),y];
/** Envelope/asset warp: bilinear displacement from a cols x rows control
 *  grid of [dx,dy] offsets over piece-local (u,v). Corners pinned by
 *  passing zero offsets there (collar/waist pins). */
export function envelopeWarp(u,v,grid,cols,rows){
  const gx=clamp(u,0,1)*(cols-1), gy=clamp(v,0,1)*(rows-1);
  const x0=Math.floor(gx),y0=Math.floor(gy),x1=Math.min(x0+1,cols-1),y1=Math.min(y0+1,rows-1);
  const fx=gx-x0,fy=gy-y0, g=(x,y)=>grid[y*cols+x]||[0,0];
  const mix=(a,b,t)=>a+(b-a)*t;
  return [0,1].map(i=>mix(mix(g(x0,y0)[i],g(x1,y0)[i],fx),mix(g(x0,y1)[i],g(x1,y1)[i],fx),fy)); }

/** Cape spring chain (verlet, deterministic): rows hang from pinned collar
 *  row, gravity+wind+body-velocity lag. Complements analytic capeMesh();
 *  use for shot-specific follow-through. Same presets as CAPE.presets. */
export class CapeSpring {
  constructor(cols=CAPE.cols,rows=CAPE.rows){ this.cols=cols; this.rows=rows;
    this.p=[]; this.pp=[];
    for(let r=0;r<rows;r++)for(let c=0;c<cols;c++){
      const pt=[CAPE.attachL[0]+(CAPE.attachR[0]-CAPE.attachL[0])*c/(cols-1),
                300+r*(900/(rows-1))]; this.p.push([...pt]); this.pp.push([...pt]); } }
  step(dt=1/24,{wind=0.2,lift=0,bodyVel=[0,0],damping=0.92}={}){
    const seg=900/(this.rows-1);
    for(let r=1;r<this.rows;r++)for(let c=0;c<this.cols;c++){ const i=r*this.cols+c;
      const [x,y]=this.p[i],[px,py]=this.pp[i];
      const vx=(x-px)*damping-bodyVel[0]*dt*0.4, vy=(y-py)*damping-bodyVel[1]*dt*0.4;
      this.pp[i]=[x,y];
      this.p[i]=[x+vx+wind*900*dt*dt*(r/this.rows), y+vy+(1400*(1-lift*0.85))*dt*dt]; }
    for(let k=0;k<3;k++)for(let r=1;r<this.rows;r++)for(let c=0;c<this.cols;c++){
      const i=r*this.cols+c,j=(r-1)*this.cols+c;
      let dx=this.p[i][0]-this.p[j][0],dy=this.p[i][1]-this.p[j][1];
      const d=Math.hypot(dx,dy)||1e-6,f=(d-seg)/d;
      if(r===1){ this.p[i][0]-=dx*f; this.p[i][1]-=dy*f; } // collar pinned
      else { this.p[i][0]-=dx*f/2; this.p[i][1]-=dy*f/2;
             this.p[j][0]+=dx*f/2; this.p[j][1]+=dy*f/2; } }
    return this.p; }
  hem(){ return this.p.slice((this.rows-1)*this.cols); }
}
// — Muse Cape (complete rig lane B)
