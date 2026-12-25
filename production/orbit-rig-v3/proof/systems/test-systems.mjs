// Lane B systems tests — run: node proof/systems/test-systems.mjs
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { LimbRig, squashStretch, bendPoint, envelopeWarp, CapeSpring, capeMesh }
  from '../../systems/ikfk.js';
import { labelFor, buildExposureSheet, fromWordTimings, fromRhubarb,
  graphemePhonemes, amplitudeEnvelope } from '../../systems/lipsync-auto.js';
import { onionSkin, spacingChart, poseToPose, exposureSummary, timingChartSVG }
  from '../../systems/timing.js';
import { Slider, Dial, OrbitDial, LabelPicker, POSE_PRESETS }
  from '../../systems/controls.js';
import { blinkAt, masterClock, cycleQA, accentEnvelope }
  from '../../systems/cycles-polish.js';
import { ShotLibrary, groundingShadow, SEED_SHOTS } from '../../systems/shots.js';
import { compStack, parallaxOffset, dofBlur, grainValue } from '../../systems/comp.js';
let n=0; const ok=(name,cond)=>{ assert(cond,name); n++; console.log('PASS',name); };

// IK/FK switch: blend animates 0->1, no pop at switch start, reaches IK pose
const arm=new LimbRig('arm_L'); arm.fk={root:-30,mid:-40};
const before=arm.step(); arm.switchTo('IK',6);
const first=arm.step();
ok('ikfk no-pop first frame', Math.abs(first.root-before.root)<8);
let last; for(let i=0;i<8;i++) last=arm.step();
ok('ikfk blend reaches 1', last.blend===1 && last.mode==='IK');
arm.switchTo('FK',4); for(let i=0;i<6;i++) last=arm.step();
ok('ikfk back to FK', last.blend===0);
const leg=new LimbRig('leg_R'); leg.target=[520,1240];
ok('leg IK solves finite', Object.values(leg.ikAngles()).every(Number.isFinite));
// deformers
const ss=squashStretch(0.3); ok('squash volume preserved', Math.abs(ss.sx*ss.sy-1)<1e-9);
ok('bend moves point', bendPoint([100,0],0.002)[1]!==0);
ok('envelope centre', envelopeWarp(0.5,0.5,[[0,0],[0,0],[0,0],[0,0],[20,10],[0,0],[0,0],[0,0],[0,0]],3,3)[0]===20);
const cape=new CapeSpring(); const hem0=cape.hem().map(p=>p[1]);
for(let i=0;i<48;i++) cape.step(1/24,{wind:0.6,lift:0.3});
ok('cape spring hem moves, collar pinned', cape.p[0][1]===300 &&
  cape.hem().some((p,i)=>Math.abs(p[1]-hem0[i])>1));
ok('cape mesh verts', capeMesh(0.5,{wind:0.5}).verts.length===48);
// lip-sync
ok('phoneme MBP closure', labelFor('M')==='viseme-mbp');
ok('IPA map', labelFor('ʃ')==='viseme-sz');
ok('grapheme digraph', graphemePhonemes('ship')[0]==='SH');
const sheet=buildExposureSheet(
  [{ph:'HH',start:0,end:0.1},{ph:'AH',start:0.1,end:0.25,amp:0.9},
   {ph:'M',start:0.25,end:0.3},{ph:'SIL',start:0.3,end:0.5}],{fps:24,hold:2});
ok('exposure sheet frames', sheet.totalFrames===12 && sheet.frames.includes('viseme-mbp'));
ok('held != drawings', sheet.drawings<sheet.totalFrames);
const wt=fromWordTimings([{word:'cape',start:0,end:0.4}]);
ok('word timings cover span', wt[0].start===0 && Math.abs(wt[wt.length-1].end-0.4)<1e-9);
ok('rhubarb import', fromRhubarb({mouthCues:[{start:0,end:0.2,value:'D'}]}).frames[0]==='viseme-ah');
ok('amplitude envelope', amplitudeEnvelope(new Float32Array(4800).fill(0.5),48000,24).length===2);
// timing / onion / pose-to-pose
const onion=onionSkin(5,16,{before:2,after:2});
ok('onion exact neighbours', onion.map(o=>o.frame).join()=== '3,4,6,7' &&
  onion[0].tint==='#ff4040' && onion[3].tint==='#40ff70');
ok('onion loop wrap', onionSkin(0,16,{before:1,after:0,loop:true})[0].frame===15);
const chart=spacingChart(8,{favor:'in'});
ok('spacing slow-in favours key1', chart[2]<0.25 && chart[0]===0 && chart[8]===1);
const p2p=poseToPose([{frame:1,pose:{a:0}},{frame:9,pose:{a:80}}],{hold:2});
ok('pose-to-pose twos held', p2p.length===9 && p2p[1].held && p2p[1].pose.a===p2p[0].pose.a);
ok('exposure summary', exposureSummary(['a','a','b','c','c','c']).drawings===3);
ok('timing svg', timingChartSVG(8,{label:'walk'}).includes('<svg'));
// controls
const sl=new Slider({id:'x',label:'x',min:-90,max:90,value:0,step:5});
ok('slider snap+clamp', sl.set(47)===45 && sl.set(999)===90);
ok('dial detent', new Dial({snap:11.25}).set(20)===22.5);
const orb=new OrbitDial(); orb.drag(90,45);
ok('orbit dial cell', orb.state().yaw===45 && orb.state().pitch===15);
const picker=new LabelPicker({eyes:['default-blank','wink-left'],mouths:['viseme-ah','viseme-oh']});
ok('label search', picker.search('viseme').length===2 && picker.search('wink')[0].bank==='eyes');
ok('label cycle wrap', picker.cycle('eyes','wink-left')==='default-blank');
ok('pose presets', POSE_PRESETS.fightGuard.elbow_L===-70);
// cycles polish (real data)
const cycles=JSON.parse(readFileSync(new URL('../../assets/puppet-systems/cycles.json',import.meta.url)));
for(const name of ['idle','walk','fight','cape']){
  const qa=cycleQA(cycles[name]);
  ok(`cycle ${name} QA frames=${qa.frames} loopDelta=${qa.loopDelta}`, qa.frames>0 && (qa.hasCape||qa.hasDeformer)); }
ok('master clock sync', masterClock(1).walk===12 && masterClock(1).cape===0);
ok('blink deterministic', blinkAt(3.1)===blinkAt(3.1));
ok('accent anticipation dip', accentEnvelope(0.09)<1 && accentEnvelope(0.26)>1);
// shots / shadow / comp
const lib=new ShotLibrary(); SEED_SHOTS.forEach(s=>lib.register(s));
const v2=lib.instantiate('shot-hero-idle','shot-hero-idle-v2',{camera:{yaw:45,pitch:0,zoom:1}});
ok('shot reuse versioned+hashed', v2.version===1 && v2.derivedFrom==='shot-hero-idle@v1' && v2.hash.length===8);
ok('shot diff', lib.diff(lib.get('shot-hero-idle'),v2).includes('camera.yaw'));
const sh0=groundingShadow('standing',0), sh1=groundingShadow('standing',420);
ok('shadow grounds + lifts', sh0.contact && sh1.opacity<sh0.opacity && sh1.rx<sh0.rx);
const stack=compStack('comp-hero',{footHeight:0,camX:100});
ok('comp stack order', stack.map(s=>s.stage).join(',').includes('grounding-shadow,character,rim'));
ok('parallax fg>bg', parallaxOffset(1.25,100)[0]>parallaxOffset(0.15,100)[0]);
ok('dof blur', dofBlur(0.15,0.5,6)>dofBlur(0.5,0.5,6));
ok('grain deterministic', grainValue(3,4,5)===grainValue(3,4,5) && grainValue(3,4,5)!==grainValue(3,4,6));
console.log(`\nALL ${n} TESTS PASS — Muse Cape (complete rig lane B)`);
