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
 let key=normalize(vec3f(-.42,.74,.62));let light=.68+.48*max(dot(key,n),0.)+.08*n.y;
 let gloss=mix(.038,1.,orm.b)*pow(max(0.,dot(n,normalize(eye+key))),mix(100.,6.,orm.g));
 let color=albedo*light*mix(.7,1.,orm.r)+gloss;
 let edge=1.-smoothstep(.035,.32,abs(dot(nn,eye)));
 return vec4f(color+edge*jones_rim(c.thing)*.38,1.);
}`
export const passes=[{label:'Jones silhouette',shader:'cjMask',target:'cjOutline'}]
