export const local=true
import {build,material} from 'lib/mesh'
export {attributes} from 'lib/mesh'
export const shader=material()+`
fn cjRemoteMask(c:VertexOutput)->vec4f{return vec4f(.39,.32,.63,1.);}
`,schema='bool',bounds=2
export const passes=[{label:'Held remote',shader:'cjRemoteMask',target:'cjOutline'}]
export function mesh(m){build(m,g=>{
 g.color(.24,.03,278);g.box([-.048,-.019,-.112],[.048,.019,.112],.016)
 g.color(.94,.02,86);g.box([-.03,.019,-.091],[.03,.023,-.069],.002)
 for(let i=0;i<4;i++)for(let s of [-1,1]){g.color(.75,.18,[294,60,168,6][i]);g.cylinder([s*.019,.017,i*.033-.035],[s*.019,.027,i*.033-.035],.013)}
 g.color(.9,.02,200);g.emissive(.93,.06,250,2);g.box([-.026,-.011,-.116],[.026,.011,-.109],.003)
})}
