// Marq's original skinned GLB. One actor, always in the tracking camera.
export const model='cdn/value.cc3ceeb1dfe024c9a0c09ffb227cce5ec49dfb1c83ff3090d4a96b66718ab595.glb'
export const bounds=1024
export const schema={sit:'f32',point:'f32',blink:'f32',rim:'vec3f',act:'u8'}
// NormalGL and ORM are the two shared JPEGs from this GLB, sampled as data.
export const textures={cjOutline:{size:1,format:'rgba8unorm'},cjNormals:{source:'cdn/value.e4ddad7a3153259e1ce256ce16c76a1ae1b000c0591aa4140e65f85f980e66eb.jpg',format:'rgba8unorm'},cjORM:{source:'cdn/value.2182b27dd704cd39a49483c6a998be4a6b98135260535f107a24b0dd721fea85.jpg',format:'rgba8unorm'}}
export const shader=`
fn cjMask(c:VertexOutput)->vec4f{return vec4f(jones_rim(c.thing),1.-jones_sit(c.thing)*smoothstep(.29,.42,.99-c.at.y));}
fn castShadow(c:VertexOutput)->bool{return true;}
fn fragment(c:VertexOutput)->vec4f {
 let albedo=painted(c).rgb;
 let nn=normalize(c.normal);let eye=normalize(camera.at-c.at);
 let nx=dpdx(c.at);let ny=dpdy(c.at);let tx=dpdx(c.uv);let ty=dpdy(c.uv);
 let X=cross(ny,nn);let Y=cross(nn,nx);let T=X*tx.x+Y*ty.x;let B=X*tx.y+Y*ty.y;
 let tex=textureSample(cjNormals,linearSampler,c.uv).xyz*2.-1.;let orm=textureSample(cjORM,linearSampler,c.uv).xyz;
 let n=normalize(nn+ (T*tex.x+B*tex.y)*inverseSqrt(max(max(dot(T,T),dot(B,B)),1e-18)));
 // wave-1 3-point rig (light.js): amber key fades lounge->lot, cool fill
 // holds, purple rim takes over; nightInk.w is follow.js lotMix. The
 // player's rim pick still shows, blended toward the lot purple.
 let lot=nightInk.w;
 let key=normalize(vec3f(-.42,.74,.62));let fillDir=normalize(vec3f(.55,.35,.65));
 let rimDir=normalize(vec3f(.35,.45,-.82));
 let light=.30+.55*cjKeyStrength(lot)*max(dot(key,n),0.)+.18*max(dot(fillDir,n),0.)+.08*n.y;
 let keyTint=mix(cjKeyAmber,vec3f(1.),.45);
 let gloss=mix(.038,1.,orm.b)*pow(max(0.,dot(n,normalize(eye+key))),mix(100.,6.,orm.g));
 let color=albedo*light*keyTint*mix(.7,1.,orm.r)+gloss*cjKeyAmber;
 let edge=1.-smoothstep(.035,.32,abs(dot(nn,eye)));
 let rimCol=mix(jones_rim(c.thing),cjRimPurple,lot*.65);
 let rimAmt=edge*(.20+.30*cjRimStrength(lot))*(.35+.65*max(dot(rimDir,n),0.));
 return vec4f(tonemap(color+rimCol*rimAmt),1.);
}`
export const passes=[{label:'Jones silhouette',shader:'cjMask',target:'cjOutline'}]
