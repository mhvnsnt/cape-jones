// Cape Jones Lane B — comp template: grounding shadow / rim / grain /
// DOF / parallax. Comp is its own stage (golden law 14): applied over
// exact drawn frames, palette lock held, never baked into pieces.
import { groundingShadow } from './shots.js';
export { groundingShadow };
export const COMP_TEMPLATES={
  'comp-hero':{shadow:'standing',rim:{color:'#ffd9a0',width:3,opacity:0.55,side:'left'},
    grain:{amount:0.05,size:1,seed:11},dof:{focus:0.5,amount:6},
    parallax:[{name:'bg-far',depth:0.15},{name:'bg-mid',depth:0.4},{name:'fg',depth:1.25}],
    vignette:0.28},
  'comp-day':{shadow:'walkContact',rim:{color:'#fff3d6',width:2,opacity:0.35,side:'right'},
    grain:{amount:0.03,size:1,seed:23},dof:{focus:0.5,amount:3},
    parallax:[{name:'bg-far',depth:0.2},{name:'bg-mid',depth:0.5},{name:'fg',depth:1.2}],
    vignette:0.15},
  'comp-interior':{shadow:'standing',rim:{color:'#ffb37a',width:2,opacity:0.4,side:'left'},
    grain:{amount:0.07,size:1,seed:37},dof:{focus:0.45,amount:9},
    parallax:[{name:'bg-far',depth:0.1},{name:'bg-mid',depth:0.35},{name:'fg',depth:1.3}],
    vignette:0.4} };
/** Parallax offset px for a layer at depth (0 far..1 character..>1 fg)
 *  given camera move px. Character plane depth=1 moves 1:1. */
export const parallaxOffset=(depth,camX,camY=0)=>[+(camX*depth).toFixed(2),+(camY*depth*0.6).toFixed(2)];
/** DOF blur px by layer depth vs focus depth. */
export const dofBlur=(depth,focus=0.5,amount=6)=>+(Math.abs(depth-focus)*amount*2).toFixed(2);
/** Deterministic film grain value -1..1 at (x,y,frame): same seed+frame
 *  reproduces exactly (render-farm safe), no Math.random. */
export function grainValue(x,y,frame,seed=11){ let h=(x*374761393+y*668265263+
  frame*1274126177+seed*974634211)>>>0; h=Math.imul(h^(h>>>13),1274126177)>>>0;
  return ((h^(h>>>16))>>>0)/2147483648-1; }
/** Rim light spec -> canvas shadow settings (offset toward rim side,
 *  blur = width; drawn from piece alpha, piece pixels untouched). */
export function rimCanvas(rim){ const dir=rim.side==='left'?-1:1;
  return {shadowColor:rim.color,shadowBlur:rim.width*2,
    shadowOffsetX:dir*rim.width,shadowOffsetY:-rim.width*0.5,
    globalAlpha:rim.opacity}; }
/** Ordered comp stack for a template + shot state (renderer-agnostic:
 *  canvas2d here, Godot/Natron/Blender mirror the same order). */
export function compStack(template='comp-hero',{footHeight=0,camX=0}={}){
  const t=COMP_TEMPLATES[template]; if(!t) throw new Error('unknown comp '+template);
  return [
    ...t.parallax.filter(l=>l.depth<1).map(l=>({stage:'parallax',layer:l.name,
      offset:parallaxOffset(l.depth,camX),blur:dofBlur(l.depth,t.dof.focus,t.dof.amount)})),
    {stage:'grounding-shadow',...groundingShadow(t.shadow,footHeight)},
    {stage:'character',note:'exact drawn frame, raw alpha, no crossfade'},
    {stage:'rim',...t.rim,canvas:rimCanvas(t.rim)},
    ...t.parallax.filter(l=>l.depth>1).map(l=>({stage:'parallax-fg',layer:l.name,
      offset:parallaxOffset(l.depth,camX),blur:dofBlur(l.depth,t.dof.focus,t.dof.amount)})),
    {stage:'grain',...t.grain},{stage:'vignette',amount:t.vignette}]; }
/** Canvas2d grounding shadow draw (ellipse + blur via radial gradient). */
export function drawGroundingShadow(ctx,cx,groundY,preset='standing',footHeight=0){
  const s=groundingShadow(preset,footHeight);
  const g=ctx.createRadialGradient(cx,groundY+s.offsetY,0,cx,groundY+s.offsetY,s.rx);
  g.addColorStop(0,`rgba(0,0,0,${s.opacity})`); g.addColorStop(1,'rgba(0,0,0,0)');
  ctx.save(); ctx.translate(cx,groundY+s.offsetY); ctx.scale(1,s.ry/s.rx);
  ctx.translate(-cx,-(groundY+s.offsetY)); ctx.fillStyle=g;
  ctx.beginPath(); ctx.arc(cx,groundY+s.offsetY,s.rx,0,7); ctx.fill(); ctx.restore();
  return s; }
// — Muse Cape (complete rig lane B)
