import {stored,morph} from 'lib/motion/stored'
import {play,pose,stop} from 'lib/motion'
import {model} from './jones'
const rig=stored(model,{holds:[]})
// Default locomotion is the UNHUNCHED r7 pose/rig (owner Dec 19 2026):
// idle_default_r7 / walk_default_r7 upright, arms down. The hunched
// bent-arm campy walk is a selectable OPTION only (campy_hunched_walk,
// exact saved clip), never the default. Model: spawn/quality/walkfix GLB.
const tracks=['idle_default_ik','walk_default_ik','run_r7','wave_r7','talk_gesture_r7','react_laugh_r7','campy_hunched_walk','campy_hunched_idle'].map(name=>rig.motion(name))
// animation.extras.cj_speed_mps & final key times in Marq's file
export const speeds=[0,1.216,2.66]
let current=-1,remote=null,blinkAt=0,person=null
export function perform(p,act,amount,dt,stuck,campy){
 if(campy&&act===1)act=6;else if(campy&&act===0)act=7
 const j=p.jones,now=time.now
 if(person!==p){person=p;current=-1;blinkAt=now+2+3*Math.random()}
 if(act!==current||act===1||act===2){
  if(current>=0&&current!==act)stop(p,tracks[current],.25)
  play(p,tracks[act],{fade:current<0?0:.25,rate:act===1||act===6?amount*30/32:act===2?amount*30/22:30/119})
  current=act;j.act=act
 }
 if(!rig.bones)return
 // Resolve by name even on live rig changes: shoulder helpers can shift joint indices.
 const palm=rig.bones.RightHand
 if(!remote||remote.clicker===undefined)remote=spawn({at:[p,0,0,0],bone:palm,clicker:true,rotation:[0,0,0],passable:true})
 if(remote.bone!==palm)remote.bone=palm
 remote.at.x=.107;remote.at.y=-.048;remote.at.z=-.008
 remote.rotation.x=3.14159;remote.rotation.y=1.571;remote.rotation.z=-.09
 remote.size=[.78,.78,.88]
 const b=now-blinkAt
 const blink=Math.min(1,Math.max(0,Math.min(b/.075,(.218-b)/.105)))
 if(b>.22)blinkAt+=2+3*Math.random()
 if(blink!==j.blink){j.blink=blink;morph(p,'blink_L',blink);morph(p,'blink_R',blink)}
 for(let s of ['Left','Right']){
  pose(p,s+'UpLeg',-1.5,0,0,j.sit,true)
  pose(p,s+'Leg',1.67,0,0,j.sit,true)
  pose(p,s+'Foot',-.23,0,0,j.sit,true)
 }
 let point=j.point
 pose(p,'RightArm',0,.6,-.67,point,false);pose(p,'RightForeArm',0,.44,.75,point,false)
 pose(p,'RightHand',0,0,-.08,.94,false);pose(p,'LeftHand',0,0,0,act===3?.4:.94,false)
 for(let finger of ['Index','Middle','Ring','Pinky']){pose(p,'RightHand'+finger+'1',0,0,finger==='Index'?.37:.49,1,false);pose(p,'RightHand'+finger+'2',0,0,.54,1,false)}
 pose(p,'Spine1',-.19,0,.12,stuck?1:0,true)
}
