import "./rim"
import {perform,speeds} from './actor'
import {buttons,panel} from './controls'
room.solo=true
import {nightInk} from "./look"
import {sound} from 'lib/sound'
import {surge} from './arrival'
const rgb=[[.49,.055,1],[1,.46,.085],[.08,1,.65],[1,.075,.29]],hue=[294,60,168,6]
const lamps=[],strips=[]
for(let [x,y,z,n] of [[0,3,1,42],[-3.5,1.65,-.95,12],[2.81,1.85,-1.39,16],[9.51,3.68,-2,85],[11,3,2,48],[11,6,-7,145]])lamps.push({t:spawn({at:[1,x,y,z],color:[.68,.24,60],'light/lamp':{range:10,castShadow:true,intensity:n}}),n,out:x>5})
for(let [x,y,z,w,h] of [[0,3.38,-2.78,9.95,.05],[-4.88,1.7,-2.78,.05,3.39],[4.88,1.7,-2.78,.05,3.39],[9.51,3.8,-2,.73,.084],[-3.73,1.48,-1.208,1.35,.94]])strips.push({t:spawn({neon:[1,1,1],at:[1,x,y,z],size:[w,h,.08]}),out:x>5})
let campy=false,loc=false,pick=0,colors=[2,1],hold=0,seated=false,reaction=0,until=0,snag=0,foot=0,once=false,started=false,running=false,focus=0,lotMix=0
function react(id,duration){reaction=id;until=time.now+duration}
function fx(name){sound(name,null,{gain:.45})}
export function step(dt){for(let p of having('walk','player'))if(p.player===me){
let a=p.at,j=p.jones,k=p.walk,now=time.now
if(!started){started=true;sound('cdn/music-dry-comedy-late-night-muted-trumpet-pizzicato-bass-brushes-loop.mp3',null,{group:'music',gain:.17})}
let press=i=>buttons[i].press.pressed
if(press(2)||k.sit.pressed){if(!loc){seated=!seated;a.x=0;a.z=seated?-1.36:0;until=0;fx('cdn/sfx-leather-sofa-squeaks.mp3')}else react(5,2.7)}
let dx=k.stick.right,dz=-k.stick.forward,m=Math.hypot(dx,dz),power=Math.min(m,1)
if(m<.07){dx=dz=m=power=0}
running=pointer.touch?power>(running?.72:.81):k.dash.held
let gait=running?2:1,step=dt*speeds[gait]/Math.max(1,m)
if(seated&&m>.2){seated=false;a.z=0}
let old=a.x,z0=a.z;if(!seated){a.z=Math.max(-.51,Math.min(1.44,a.z+dz*step));a.x=Math.max(-4.38,Math.min(13.24,a.x+dx*step));if(Math.abs(a.x-5)<.48)a.z=Math.min(.42,a.z)}
if(loc!==(a.x>5)){loc=!loc;pick=0;snag=now+1.18;fx('cdn/sfx-door-latch-clunk-fabric-rip.mp3');until=0}
if(now<snag)a.x=Math.max(4.56,Math.min(5.44,a.x))
let outside=loc?1:0
if(k.campy&&k.campy.pressed)campy=!campy
if(press(1)||k.next.pressed){pick=(pick+1)%4;fx('cdn/sfx-small-switch-tick.mp3')}
if(press(0)||k.remote.pressed){hold=now+.64;colors[outside]=pick;fx('cdn/sfx-plastic-remote-button-click-beep.mp3');if(loc&&pick===0){react(4,2.02);sound('cdn/value.077decb60ee620c51315b5488e77ee6f120193ba685a59007cecb86e9cbffab8.mp3');page.moment('streetlight repaired. technically.',4,3)}else react(!loc&&pick===1?3:5,3.45);if(colors[0]===1&&colors[1]===0&&!once){once=true;page.moment('not saved. just better.',6,4)}}
let flick=seated&&Math.sin(now*2.3)>.67&&Math.sin(now*36)>.1,dim=Math.sin(now*3.9)>.65&&Math.sin(now*44)>.1
let c=flick||surge>.25?0:colors[0]
for(let l of lamps){let i=l.out?colors[1]:c;l.t.color.h=hue[i];l.t['light/lamp'].intensity=l.n*(l.out&&i===1?.43:1)*(l.out&&dim?.23:1)}
for(let l of strips)l.t.neon=rgb[l.out?colors[1]:c].map(v=>v*(l.out&&dim?.23:2))
j.rim=rgb[loc?colors[1]:c]
const moving=m>0&&!seated&&Math.hypot(a.x-old,a.z-z0)>.00001
const stuck=now<snag,pointing=now<hold,speaking=now<until&&reaction===4
if(moving&&!speaking)until=0
const act=moving?gait:speaking?4:!seated&&now<until&&!pointing?reaction:0
j.sit+=(Number(seated)-j.sit)*(1-Math.exp(-dt*15));a.y=.008-.266*j.sit
j.point+=(Number(pointing)-j.point)*(1-Math.exp(-dt*21))
const face=moving?Math.atan2(dx,dz):0,delta=Math.PI+face-p.rotation.y
p.rotation.y+=Math.atan2(Math.sin(delta),Math.cos(delta))*(1-Math.exp(-dt*13))
perform(p,act,power,dt,stuck,campy)
if(moving&&now>foot){fx('cdn/sfx-footstep-shoe-thump.mp3');foot=now+(running?.37:.53)/power}
focus+=(Number(speaking&&!moving)-focus)*(1-Math.exp(-dt*4));lotMix+=(Number(loc)-lotMix)*(1-Math.exp(-dt*5))
for(let eye of having('eye')){
 eye.at.x=a.x;eye.at.z=a.z+4.42+.59*lotMix-2.67*focus;eye.at.y=1.71+.45*lotMix-.54*focus;eye.rotation.x=-.176+.043*lotMix+.067*focus;
 eye.camera=(canvas.width<canvas.height?.97:.645)+.074*lotMix-.085*focus
}
nightInk.set([...rgb[colors[1]],lotMix]);gpu.writeBuffer(nightInk) // .w drives the light.js grade;panel(pick,seated)
}}
