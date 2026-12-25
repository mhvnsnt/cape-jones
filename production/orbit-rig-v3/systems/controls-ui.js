// Cape Jones Lane B — animator controls panel (DOM). Wired into index.html
// by one appended module script; drives existing selects/sliders only,
// never overwrites Lane A markup. Safe no-op if elements are absent.
import { OrbitDial, LabelPicker, POSE_PRESETS, CONTROL_DEFS } from './controls.js';
import { onionSkin } from './timing.js';
import { masterClock } from './cycles-polish.js';
export function mountControls(root=document.getElementById('systems-panel')){
  if(!root) return null;
  const banks={}; for(const id of ['eyes','mouth','brows']){
    const sel=document.getElementById(id);
    if(sel) banks[id]=[...sel.options].map(o=>o.value); }
  const picker=new LabelPicker(banks), orbit=new OrbitDial();
  root.innerHTML=`<h3>Animator controls (Lane B systems)</h3>
  <canvas id=sys-orbit width=150 height=150 style="background:#181820;border-radius:50%"></canvas>
  <div id=sys-orbit-lab>yaw 0 pitch 0</div>
  <label>Label search <input id=sys-search placeholder="viseme / wink / angry"></label>
  <div id=sys-results style="max-height:120px;overflow:auto"></div>
  <label>Pose preset <select id=sys-pose>${Object.keys(POSE_PRESETS).map(p=>`<option>${p}</option>`).join('')}</select></label>
  <label>Onion before <input id=sys-onion-b type=range min=0 max=5 value=2></label>
  <label>Onion after <input id=sys-onion-a type=range min=0 max=5 value=2></label>
  <div id=sys-clock></div>
  <details><summary>Control defs (${CONTROL_DEFS.length})</summary><pre>${CONTROL_DEFS.map(c=>c.id+' '+c.kind).join('\n')}</pre></details>`;
  const cv=root.querySelector('#sys-orbit'), ctx=cv.getContext('2d');
  const drawDial=()=>{ const {yaw,pitch}=orbit.state();
    ctx.clearRect(0,0,150,150); ctx.strokeStyle='#555';
    ctx.beginPath(); ctx.arc(75,75,66,0,7); ctx.stroke();
    for(let i=0;i<32;i++){ const a=i*11.25*Math.PI/180;
      ctx.beginPath(); ctx.moveTo(75+Math.sin(a)*58,75-Math.cos(a)*58);
      ctx.lineTo(75+Math.sin(a)*66,75-Math.cos(a)*66); ctx.stroke(); }
    const a=yaw*Math.PI/180; ctx.strokeStyle='#ffd23f'; ctx.lineWidth=3;
    ctx.beginPath(); ctx.moveTo(75,75);
    ctx.lineTo(75+Math.sin(a)*60,75-Math.cos(a)*60); ctx.stroke(); ctx.lineWidth=1;
    root.querySelector('#sys-orbit-lab').textContent=`yaw ${yaw} pitch ${pitch} ${orbit.state().cell}`;
    const y=document.getElementById('yaw'),p=document.getElementById('pitch');
    if(y){y.value=yaw;y.dispatchEvent(new Event('input'));}
    if(p){p.value=pitch;p.dispatchEvent(new Event('input'));} };
  let drag=false;
  cv.onpointerdown=e=>{drag=true;cv.setPointerCapture(e.pointerId);};
  cv.onpointermove=e=>{ if(!drag)return; const r=cv.getBoundingClientRect();
    orbit.yaw.fromPointer(75,75,e.clientX-r.left,e.clientY-r.top); drawDial(); };
  cv.onpointerup=()=>drag=false;
  cv.onwheel=e=>{ e.preventDefault(); orbit.pitch.set(orbit.pitch.value+(e.deltaY>0?-15:15)); drawDial(); };
  const search=root.querySelector('#sys-search'), res=root.querySelector('#sys-results');
  const renderSearch=()=>{ res.innerHTML=picker.search(search.value).slice(0,40)
    .map(r=>`<button data-bank="${r.bank}" data-label="${r.label}">${r.fav?'★ ':''}${r.bank}:${r.label}</button>`).join(' ');
    res.querySelectorAll('button').forEach(b=>b.onclick=()=>{ picker.pick(b.dataset.bank,b.dataset.label);
      const sel=document.getElementById(b.dataset.bank);
      if(sel){sel.value=b.dataset.label;sel.dispatchEvent(new Event('change'));} }); };
  search.oninput=renderSearch; renderSearch(); drawDial();
  const t0=performance.now();
  setInterval(()=>{ const t=(performance.now()-t0)/1000, c=masterClock(t);
    const ob=+root.querySelector('#sys-onion-b').value, oa=+root.querySelector('#sys-onion-a').value;
    root.querySelector('#sys-clock').textContent=
      `clock idle${c.idle} walk${c.walk} fight${c.fight} cape${c.cape} eyes:${c.eyes} onion:${onionSkin(c.walk,16,{before:ob,after:oa,loop:true}).length} skins`; },250);
  return {picker,orbit}; }
if(typeof document!=='undefined') mountControls();
// — Muse Cape (complete rig lane B)
