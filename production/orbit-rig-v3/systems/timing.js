// Cape Jones Lane B — onion-skin / pose-to-pose / timing & spacing charts.
// Exact drawn frames only: onion skins are whole neighbouring drawings at
// reduced opacity with tint, NEVER blended into the current frame.
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
export const EASE={ linear:t=>t, slowIn:t=>t*t, slowOut:t=>1-(1-t)*(1-t),
  slowInOut:t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2,
  snap:t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2,
  overshoot:t=>{const c=1.70158;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2);} };
/** Onion-skin plan for frame f of total: previous tinted red, next green
 *  (Animate/Harmony convention), opacity falls off with distance. */
export function onionSkin(f,total,{before=2,after=2,opacity=0.45,loop=false}={}){
  const out=[];
  const idx=i=>loop?((i%total)+total)%total:i;
  for(let d=before;d>=1;d--){ const i=idx(f-d); if(i>=0&&i<total)
    out.push({frame:i,offset:-d,tint:'#ff4040',opacity:opacity/d}); }
  for(let d=1;d<=after;d++){ const i=idx(f+d); if(i>=0&&i<total)
    out.push({frame:i,offset:d,tint:'#40ff70',opacity:opacity/d}); }
  return out; }
/** Spacing chart: positions 0..1 for in-betweens between two keys.
 *  favor: 'in'|'out'|'even' (slow-in favours first key etc.), breakdown
 *  shifts the middle drawing off the halfway point (pose-to-pose craft). */
export function spacingChart(frames,{favor='inOut',breakdown=0.5}={}){
  const ease={in:EASE.slowIn,out:EASE.slowOut,even:EASE.linear,
    inOut:EASE.slowInOut,snap:EASE.snap}[favor]||EASE.slowInOut;
  const pos=[];
  for(let i=0;i<=frames;i++){ let t=i/frames;
    // piecewise remap so t=0.5 lands on breakdown position
    t=t<0.5? t*(breakdown/0.5) : breakdown+(t-0.5)*((1-breakdown)/0.5);
    pos.push(+ease(clamp(t,0,1)).toFixed(4)); }
  return pos; }
/** Pose-to-pose: keys [{frame,pose:{joint:deg}}] -> per-frame poses with
 *  spacing-chart interpolation; hold = exposure (1 ones,2 twos,3 threes).
 *  Returns exact frame list; held frames flagged, never counted drawn. */
export function poseToPose(keys,{hold=2,favor='inOut'}={}){
  const ks=[...keys].sort((a,b)=>a.frame-b.frame), out=[];
  const end=ks[ks.length-1].frame;
  for(let f=ks[0].frame;f<=end;f++){
    let a=ks[0],b=ks[ks.length-1];
    for(let i=0;i<ks.length-1;i++) if(f>=ks[i].frame&&f<=ks[i+1].frame){a=ks[i];b=ks[i+1];break;}
    const span=Math.max(1,b.frame-a.frame);
    const chart=spacingChart(span,{favor});
    const t=chart[f-a.frame], pose={};
    for(const j of new Set([...Object.keys(a.pose),...Object.keys(b.pose)]))
      pose[j]=+(((a.pose[j]||0)+((b.pose[j]||0)-(a.pose[j]||0))*t)).toFixed(3);
    out.push({frame:f,pose,key:f===a.frame||f===b.frame,held:hold>1&&(f-ks[0].frame)%hold!==0}); }
  if(hold>1) for(const r of out) if(r.held){ const src=out[r.frame-out[0].frame-((r.frame-out[0].frame)%hold)];
    if(src) r.pose={...src.pose}; }
  return out; }
/** Exposure sheet summary: ones/twos/threes counts in plain arithmetic. */
export function exposureSummary(frames){ const runs=[];
  frames.forEach((v,i)=>{ if(i===0||v!==frames[i-1]) runs.push({start:i,value:v,len:1});
    else runs[runs.length-1].len++; });
  return {total:frames.length,drawings:runs.length,
    ones:runs.filter(r=>r.len===1).length,twos:runs.filter(r=>r.len===2).length,
    threes:runs.filter(r=>r.len===3).length,holds:runs.filter(r=>r.len>3).length,runs}; }
/** Timing chart as SVG string (keys as ticks, spacing dots, breakdown). */
export function timingChartSVG(frames,{favor='inOut',width=720,height=180,label=''}={}){
  const pos=spacingChart(frames,{favor}), x0=40,x1=width-40,y=height/2;
  const dots=pos.map((p,i)=>`<circle cx="${(x0+p*(x1-x0)).toFixed(1)}" cy="${y}" r="${i===0||i===frames?7:4}" fill="${i===0||i===frames?'#ffd23f':'#7fd4ff'}"/><text x="${(x0+p*(x1-x0)).toFixed(1)}" y="${y+28}" fill="#ccc" font-size="11" text-anchor="middle">${i+1}</text>`).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}"><rect width="${width}" height="${height}" fill="#181820"/><line x1="${x0}" y1="${y}" x2="${x1}" y2="${y}" stroke="#555"/><text x="${x0}" y="30" fill="#eee" font-family="sans-serif" font-size="15">${label} spacing (${favor}, ${frames+1} drawings)</text>${dots}</svg>`; }
// — Muse Cape (complete rig lane B)
