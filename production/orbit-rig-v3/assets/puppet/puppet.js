// Cape Jones puppet systems: labels, masking, frame-sync cycles, easing (Dec22)
export const EASE={easeOut:t=>1-Math.pow(1-t,3),easeInOut:t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2,overshoot:t=>{const c=1.70158;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)},snap:t=>t*t*(3-2*t)};
export const cycleFrame=(t,fps,frames)=>Math.floor(t*fps)%frames; // graphic-symbol frame sync, scrub-locked
export function clipFace(ctx,box){ctx.beginPath();ctx.rect(box[0],box[1],box[2]-box[0],box[3]-box[1]);ctx.clip();} // mask swaps inside face
export const skew=(ctx,kx,ky)=>ctx.transform(1,ky,kx,1,0,0); // Foster mandatory skew
