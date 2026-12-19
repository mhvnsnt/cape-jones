import {sound} from 'lib/sound'
export const schema='bool',local=true
let t=0,click=false
export let surge=0
export function step(dt){t+=dt;surge=t>3&&t<7?Math.pow(Math.max(0,Math.sin((t-3)*4)),3):0
if(t>5&&!click){click=true;sound('cdn/sfx-electrical-fluorescent-light-buzz-flickering-click.mp3',null,{gain:.3})
spawn({arrival:true,passable:true,ends:time.now+.25,at:[1,0,2,-2],color:[.7,.24,310],'light/lamp':{range:8,intensity:15}})}}
