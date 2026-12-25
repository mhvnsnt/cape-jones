// Cape Jones Lane B — animator controls model: sliders/dials/orbit dial/
// label picker/presets. Pure model (DOM in controls-ui.js) so it is
// unit-testable and mirrorable in Godot.
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
export class Slider{ constructor({id,label,min,max,value,step=1,unit='°'}){
    Object.assign(this,{id,label,min,max,step,unit}); this.value=clamp(value,min,max); this._fn=[]; }
  set(v){ const nv=clamp(Math.round(v/this.step)*this.step,this.min,this.max);
    if(nv!==this.value){this.value=nv;this._fn.forEach(f=>f(nv));} return this.value; }
  nudge(d){ return this.set(this.value+d*this.step); }
  norm(){ return (this.value-this.min)/(this.max-this.min); }
  onChange(f){ this._fn.push(f); return this; } }
/** Rotary dial: pointer angle -> value, with detent snap (orbit 11.25°). */
export class Dial{ constructor({min=0,max=360,value=0,snap=0,wrap=true}={}){
    Object.assign(this,{min,max,snap,wrap}); this.value=value; }
  set(v){ if(this.wrap) v=((v-this.min)%(this.max-this.min)+(this.max-this.min))%(this.max-this.min)+this.min;
    else v=clamp(v,this.min,this.max);
    if(this.snap) v=Math.round(v/this.snap)*this.snap;
    this.value=v; return v; }
  fromPointer(cx,cy,px,py){ // 0° at top, clockwise (orbit dial convention)
    return this.set((Math.atan2(px-cx,-(py-cy))*180/Math.PI+360)%360); }
  turn(deltaDeg){ return this.set(this.value+deltaDeg); } }
/** Orbit dial: yaw dial (11.25° detents = 32-yaw grid) + pitch slider
 *  clamped to poles; cell id matches Godot orbit_face cell_id(). */
export class OrbitDial{ constructor(){ this.yaw=new Dial({min:0,max:360,value:0,snap:11.25});
    this.pitch=new Slider({id:'pitch',label:'Pitch',min:-90,max:90,value:0,step:15}); }
  drag(dx,dy){ this.yaw.turn(dx/2); this.pitch.set(this.pitch.value+dy/3); return this.state(); }
  state(){ return {yaw:this.yaw.value,pitch:this.pitch.value,
    cell:`y${String(this.yaw.value).padStart(3,'0')}_p${this.pitch.value>=0?'+':''}${this.pitch.value}`,
    pole:Math.abs(this.pitch.value)===90}; } }
/** Label picker over swap banks: search, category filter, favourites,
 *  recents — the UX over eyes37/mouths144/brows16/hands label sets. */
export class LabelPicker{ constructor(banks){ this.banks=banks; // {eyes:[...],mouths:[...]}
    this.favs=new Set(); this.recents=[]; }
  search(q='',bank=null){ const s=q.toLowerCase(); const out=[];
    for(const [b,labels] of Object.entries(this.banks)){ if(bank&&b!==bank)continue;
      for(const l of labels) if(l.toLowerCase().includes(s))
        out.push({bank:b,label:l,fav:this.favs.has(b+':'+l)}); }
    return out.sort((a,b)=>(b.fav-a.fav)||a.label.localeCompare(b.label)); }
  pick(bank,label){ const k=bank+':'+label;
    this.recents=[k,...this.recents.filter(r=>r!==k)].slice(0,12); return {bank,label}; }
  toggleFav(bank,label){ const k=bank+':'+label;
    this.favs.has(k)?this.favs.delete(k):this.favs.add(k); return this.favs.has(k); }
  cycle(bank,current,dir=1){ const ls=this.banks[bank]; if(!ls?.length)return current;
    return ls[((ls.indexOf(current)+dir)%ls.length+ls.length)%ls.length]; } }
/** Pose presets (joint deg, ik.js convention) + Foster skew presets. */
export const POSE_PRESETS={
  neutral:{shoulder_L:0,elbow_L:0,shoulder_R:0,elbow_R:0,hip_L:0,knee_L:0,hip_R:0,knee_R:0,neck:0,waist:0},
  hero:{shoulder_L:-35,elbow_L:-20,shoulder_R:35,elbow_R:20,hip_L:-12,knee_L:-4,hip_R:12,knee_R:-4,neck:0,waist:-4},
  fightGuard:{shoulder_L:-55,elbow_L:-70,shoulder_R:40,elbow_R:75,hip_L:-18,knee_L:-22,hip_R:16,knee_R:-18,neck:4,waist:-8},
  point:{shoulder_L:-88,elbow_L:-4,shoulder_R:14,elbow_R:28,hip_L:-8,knee_L:-2,hip_R:10,knee_R:-6,neck:-6,waist:-10},
  slump:{shoulder_L:10,elbow_L:-12,shoulder_R:-10,elbow_R:12,hip_L:4,knee_L:-10,hip_R:-4,knee_R:-10,neck:14,waist:12},
  kick:{shoulder_L:-40,elbow_L:-30,shoulder_R:55,elbow_R:20,hip_L:-95,knee_L:-8,hip_R:6,knee_R:-4,neck:-4,waist:10} };
export const SKEW_PRESETS={ none:{kx:0,ky:0}, leanFwd:{kx:0.14,ky:0}, leanBack:{kx:-0.12,ky:0},
  squash:{kx:0,ky:-0.10}, stretch:{kx:0,ky:0.12}, pringle:{kx:0.18,ky:-0.06} };
/** Full animator control set definition (single source for web + Godot). */
export const CONTROL_DEFS=[
  {id:'yaw',kind:'dial',label:'Orbit yaw',snap:11.25},{id:'pitch',kind:'slider',label:'Orbit pitch',min:-90,max:90,step:15},
  {id:'ikfk_arm_L',kind:'slider',label:'Arm L IK/FK',min:0,max:1,step:0.01,unit:''},
  {id:'ikfk_arm_R',kind:'slider',label:'Arm R IK/FK',min:0,max:1,step:0.01,unit:''},
  {id:'ikfk_leg_L',kind:'slider',label:'Leg L IK/FK',min:0,max:1,step:0.01,unit:''},
  {id:'ikfk_leg_R',kind:'slider',label:'Leg R IK/FK',min:0,max:1,step:0.01,unit:''},
  {id:'squash',kind:'slider',label:'Squash/stretch',min:-0.6,max:0.6,step:0.01,unit:''},
  {id:'skewX',kind:'slider',label:'Skew X (Foster)',min:-0.3,max:0.3,step:0.01,unit:''},
  {id:'capeWind',kind:'slider',label:'Cape wind',min:-1,max:1,step:0.01,unit:''},
  {id:'capeBillow',kind:'slider',label:'Cape billow',min:0,max:1,step:0.01,unit:''},
  {id:'onionBefore',kind:'slider',label:'Onion before',min:0,max:5,step:1,unit:''},
  {id:'onionAfter',kind:'slider',label:'Onion after',min:0,max:5,step:1,unit:''}];
// — Muse Cape (complete rig lane B)
