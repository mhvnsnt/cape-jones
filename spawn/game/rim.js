export const shader=`
fn post(c:vec3f,uv:vec2f)->vec3f{
 let center=cjOutline(uv);
 let d=vec2f(2.25)/camera.resolution;
 let a=max(cjOutline(uv+vec2f(d.x,0)),cjOutline(uv-vec2f(d.x,0)));
 let b=max(cjOutline(uv+vec2f(0,d.y)),cjOutline(uv-vec2f(0,d.y)));
 let v=max(a,b);
 return mix(c,v.rgb*1.2,.85*max(0.,v.a-center.a));
}`
