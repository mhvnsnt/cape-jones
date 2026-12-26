// Cape Jones — original room/district system. Muse Fringe, Wave 1 Dec 26.
// No commercial assets/code. His material/look untouched; this is logic only.
export class RoomDistrictSystem {
  constructor({rooms=[],districts=[],interactables=[],schedules=[]}={}){
    this.rooms=new Map(rooms.map(r=>[r.id,{doors:[],...r}]));
    this.districts=new Map(districts.map(d=>[d.id,{unlocked:!!d.unlocked,...d}]));
    this.interactables=new Map(interactables.map(i=>[i.id,{used:0,...i}]));
    this.schedules=schedules; this.current=null; this.log=[];
    for(const r of this.rooms.values()) if(!this.districts.has(r.district)) throw new Error(`unknown district ${r.district}`);
  }
  enter(roomId){const r=this.rooms.get(roomId); if(!r) throw new Error(`unknown room ${roomId}`);
    if(!this.districts.get(r.district).unlocked) return {ok:false,reason:'district-locked',district:r.district};
    const from=this.current; this.current=roomId; this.log.push({type:'enter',from,to:roomId}); return {ok:true,from,to:roomId};}
  transition(doorId){const cur=this.rooms.get(this.current); if(!cur) return {ok:false,reason:'no-current-room'};
    const door=(cur.doors||[]).find(d=>d.id===doorId); if(!door) return {ok:false,reason:'no-door'};
    if(door.locked && !door.keyFlag) return {ok:false,reason:'door-locked'};
    return this.enter(door.to);}
  interact(id){const i=this.interactables.get(id); if(!i) return {ok:false,reason:'unknown'};
    if(i.room!==this.current) return {ok:false,reason:'not-here'};
    if(i.once && i.used) return {ok:false,reason:'already-used'};
    i.used++; this.log.push({type:'interact',id}); return {ok:true,id,effect:i.effect||null,used:i.used};}
  unlockDistrict(id){const d=this.districts.get(id); if(!d) throw new Error(`unknown district ${id}`); d.unlocked=true; return d;}
  npcsAt(hour,roomId=this.current){return this.schedules.filter(s=>s.room===roomId&&hour>=s.from&&hour<s.to).map(s=>s.npc);}
  save(){return JSON.stringify({current:this.current,unlocked:[...this.districts.values()].filter(d=>d.unlocked).map(d=>d.id),used:[...this.interactables.values()].map(i=>[i.id,i.used]),log:this.log});}
  static load(json,defs){const s=new RoomDistrictSystem(defs),d=JSON.parse(json); s.current=d.current; d.unlocked.forEach(id=>s.unlockDistrict(id)); d.used.forEach(([id,n])=>{if(s.interactables.has(id))s.interactables.get(id).used=n;}); s.log=d.log||[]; return s;}
}
export const demoDefs={
 districts:[{id:'harbor',unlocked:true},{id:'uptown',unlocked:false}],
 rooms:[{id:'dock',district:'harbor',doors:[{id:'dock-to-alley',to:'alley'}]},{id:'alley',district:'harbor',doors:[{id:'alley-to-dock',to:'dock'},{id:'alley-to-plaza',to:'plaza'}]},{id:'plaza',district:'uptown',doors:[{id:'plaza-to-alley',to:'alley'}]}],
 interactables:[{id:'notice-board',room:'dock',effect:'show-notice'},{id:'locked-cache',room:'alley',once:true,effect:'open-cache'}],
 schedules:[{npc:'demo-npc',room:'dock',from:8,to:12},{npc:'demo-npc',room:'alley',from:12,to:18}]};
