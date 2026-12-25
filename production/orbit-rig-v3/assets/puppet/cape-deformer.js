// Cape Jones cape mesh deformer (lane puppet-systems, Dec 22)
// Cape is a unique piece (most CN characters lack it): deform, don't just swap.
// Mesh: cols x rows grid over the cape piece; top row pinned at the measured
// cape_attach_L/R collar band (assets/pivots/cape-jones-pivots.json),
// displacement grows with row depth (hem moves most), Foster skew included.
// Draw order law: cape depth 0 behind body, wrap 95, back-view 85 (LAYERING-LAWS).
export const CAPE = {
  attachL:[180,300], attachR:[465,300], // figure px, measured collar band
  pieceOffset:[6,213], pieceSize:[632,1199],
  cols:6, rows:8,
  params:{ wind:0.35,        // -1..1 lateral stream (sign = direction)
           billow:0.5,       // 0..1 outward belly (hero/wrap poses)
           swayHz:0.9,       // hem sway frequency
           swayAmp:26,       // px at hem, level idle
           lift:0,           // 0..1 hem lift (run/fall/fight)
           lag:0.35,         // seconds of follow-through lag vs body motion
           skew:0.12 },      // Foster mandatory skew factor at hem
  presets:{
    idle:  {wind:0.15,billow:0.25,swayHz:0.7,swayAmp:18,lift:0.05},
    walk:  {wind:0.35,billow:0.45,swayHz:1.4,swayAmp:30,lift:0.2},
    fight: {wind:0.7, billow:0.9, swayHz:2.2,swayAmp:48,lift:0.55},
    wrap:  {wind:0,   billow:1.0, swayHz:0.4,swayAmp:8, lift:0.1},
    fall:  {wind:0.2, billow:1.0, swayHz:1.8,swayAmp:40,lift:0.95},
  },
};
/** Vertex offsets (figure px) for grid point (u,v in 0..1; v=0 collar, 1 hem)
 *  at time t (s). bodyVel = [vx,vy] px/s of character root (lag source). */
export function capeOffset(u, v, t, p=CAPE.params, bodyVel=[0,0]) {
  const depth = v*v;                                  // pinned at collar
  const sway = Math.sin(2*Math.PI*p.swayHz*(t-p.lag*v) + u*2.4) * p.swayAmp;
  const stream = p.wind * 150 * depth;                // wind streams hem sideways
  const belly = Math.sin(Math.PI*u) * p.billow;       // centre bellies most
  const dx = (sway + stream) * depth + belly * (u-0.5) * 90 * v;
  const dy = -p.lift * 260 * depth - belly * 46 * v
             + Math.cos(2*Math.PI*p.swayHz*(t-p.lag*v) + u*2.4) * p.swayAmp*0.35*depth
             - bodyVel[1]*p.lag*depth*0.4;
  const lagX = -bodyVel[0]*p.lag*depth*0.6;           // follow-through
  return [dx+lagX, dy];
}
/** Full mesh: returns rows x cols [x,y] in piece-local px + Foster skew kx.
 *  Feed to canvas drawImage strips, Godot Polygon2D UVs, or Animate warp. */
export function capeMesh(t, params={}, bodyVel=[0,0]) {
  const p = {...CAPE.params, ...params};
  const [W,H] = CAPE.pieceSize, verts = [];
  for (let r=0;r<CAPE.rows;r++) for (let c=0;c<CAPE.cols;c++) {
    const u=c/(CAPE.cols-1), v=r/(CAPE.rows-1);
    const [dx,dy] = capeOffset(u,v,t,p,bodyVel);
    verts.push({u,v,x:u*W+dx,y:v*H+dy,dx,dy});
  }
  return {cols:CAPE.cols, rows:CAPE.rows, verts, skewKx:p.skew*(0.5+p.wind)};
}
// Canvas renderer: horizontal strip warp (one resample, strip height = H/rows).
export function drawCapeWarped(ctx, img, t, params={}, bodyVel=[0,0]) {
  const {rows, verts} = capeMesh(t, params, bodyVel);
  const [W,H] = CAPE.pieceSize, strip = H/(rows-1);
  for (let r=0;r<rows-1;r++) {
    const a=verts[r*CAPE.cols], b=verts[r*CAPE.cols+CAPE.cols-1];
    const v=r/(rows-1);
    ctx.save();
    ctx.transform(1,0,(b.dx-a.dx)/W,1,a.dx,a.dy);    // strip skew = Foster
    ctx.drawImage(img,0,v*H,W,strip+1,0,v*H,W,strip+1);
    ctx.restore();
  }
}
