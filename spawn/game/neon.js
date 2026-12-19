export const schema='vec3f'
export function mesh(m){for(let i=0;i<6;i++){let a=i%3,b=(a+1)%3,c=(a+2)%3;for(let k of [0,1,2,2,1,3]){let p=[];p[a]=i<3?.5:-.5;p[b]=(k&1)-.5;p[c]=(k>>1)-.5;m.vertex(...p)}}}
// graded + tonemapped like the rest of the scene (light.js); strips were raw HDR beside a graded world
export const shader=`fn fragment(c:VertexOutput)->vec4f{return vec4f(tonemap(neon(c.thing)),1.);}`
