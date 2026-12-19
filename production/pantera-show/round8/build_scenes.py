#!/usr/bin/env python3
"""Round8 scenes: fix round7 named defects.
Fight: Pantera strikes REACH Jones (spacing from measured strike reach,
probe_reach.py), Jones recoil starts ON the contact frame, Jones rush closes
the gap and his punch lands on Pantera's block. Natural guard (elbows tucked,
fists at chin) / bent asymmetric recoil from Duet clean 2D rig pieces only.
Swap: purple plate (not sodium), recoil decays per swap (no held T-spread),
crimson window ends before the leg-twist recovery, speech bubble ~2s.
DIMENSION GATE (user Dec19 00:20): Jones 2D approved clean rig ONLY in this
cut, Pantera 3D only. Jones 3D/Tripo = Spawn/3D contexts, never here.
Facing gate every segment. Layer cache so iteration recomposites fast.
GLB path: --glb-dir DIR (default round7 pantera/out V5 King skeleton);
--leo-glb / --leopard-glb for the Tripo attires (rigs untouched)."""
import os,sys,json,math,subprocess,hashlib,argparse
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=os.path.expanduser('~/workspace/cape-pantera-round8/scene')
sys.path.insert(0,ROOT)
from render3d import Model,decimate,render_figure,toon
from facing_gate import facing
from jones_common import (jones_fig_a,track,mix_pose,pose,GUARD,RECOIL,RECOIL_B,
 STARTLE,POINT,TALK,PUNCH,COCKED,TIRED,HANDS_UP,LOOK,LEAN_IN,RUSH,BASE)
CAPE_3D_FORBIDDEN_IN_CUT=True
W,H,FPS,FEET=1280,720,24,574
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ap=argparse.ArgumentParser()
ap.add_argument('--glb-dir',default=os.path.expanduser('~/workspace/cape-pantera-round7/pantera/out'))
ap.add_argument('--leo-glb',default=os.path.expanduser('~/workspace/cape-pantera-round7/pantera/out/leo_man_V3_fist_thumb.glb'))
ap.add_argument('--leopard-glb',default=os.path.expanduser('~/workspace/cape-pantera-100-dec18/laneA/out/glb/leopard_king.glb'))
ap.add_argument('which',nargs='?',default='both')
ap.add_argument('--proof',action='store_true',help='keyframe contact sheets only')
ARGS=ap.parse_args()
def glb_for(name):
 if name=='leo_man':return ARGS.leo_glb
 if name=='leopard_king':return ARGS.leopard_glb
 for fn in sorted(os.listdir(ARGS.glb_dir)):
  if fn.startswith(name) and fn.endswith('.glb'):return os.path.join(ARGS.glb_dir,fn)
 raise FileNotFoundError(f'{name} GLB not in {ARGS.glb_dir}')
PANTERA={n:glb_for(n) for n in ('classic','snow_leopard','crimson_rage','bronze','leo_man','leopard_king')}
PAN_YAW=-65.0
YAW={'leo_man':80.0,'leopard_king':80.0}
# purple-lot grade plate (no baked Jones) for BOTH scenes
PLATE=Image.open(os.path.expanduser('~/workspace/cape-pantera-round6/composite/work/plate_nojones.png')).convert('RGB')
_a=np.asarray(PLATE,np.float32);_a*=np.array([0.80,0.60,1.30])
PLATE=Image.fromarray(np.clip(_a,0,255).astype(np.uint8))
CACHE=os.path.join(ROOT,'cache');os.makedirs(CACHE+'/pantera',exist_ok=True);os.makedirs(CACHE+'/jones',exist_ok=True)
_models={}
def get_model(path):
 if path not in _models:_models[path]=decimate(Model(path))
 return _models[path]
def pantera_fig(name,clip,t):
 yaw=YAW.get(name,PAN_YAW)
 key=f"{name}_{clip}_{t:.3f}_{yaw:.0f}"
 path=os.path.join(CACHE,'pantera',key+'.png')
 if os.path.exists(path):return Image.open(path).convert('RGBA')
 fig=toon(render_figure(get_model(PANTERA[name]),clip,t,yaw),name)
 # swap pop scale handled at composite; cache base fig
 fig.save(path);return fig
def jones_layer(p):
 q={k:(round(v,1) if isinstance(v,float) else v) for k,v in sorted(p.items())}
 key=hashlib.md5(json.dumps(q,sort_keys=True).encode()).hexdigest()[:16]
 path=os.path.join(CACHE,'jones',key+'.png');meta=path+'.json'
 if os.path.exists(path) and os.path.exists(meta):
  m=json.load(open(meta));return Image.open(path).convert('RGBA'),m['ax'],m['fy'],m['right_rel']
 fig,ax,fy=jones_fig_a(p)
 a=np.asarray(fig)[...,3]>40;xs=np.nonzero(a.any(axis=0))[0]
 right_rel=float(xs.max()-ax)
 fig.save(path);json.dump({'ax':ax,'fy':fy,'right_rel':right_rel},open(meta,'w'))
 return fig,ax,fy,right_rel
def shadow(img,cx,w=320):
 sh=Image.new('RGBA',(w,70),(0,0,0,0))
 ImageDraw.Draw(sh).ellipse([20,12,w-20,58],fill=(22,12,44,125))
 sh=sh.filter(ImageFilter.GaussianBlur(11))
 img.paste(sh,(int(cx)-w//2,FEET-30),sh)
def bubble(img,text,cx,cy,tail_to):
 img=img.copy();d=ImageDraw.Draw(img);font=ImageFont.truetype(FONT,34)
 bb=d.textbbox((0,0),text,font=font);tw,th=bb[2]-bb[0],bb[3]-bb[1]
 x0,y0,x1,y1=cx-tw//2-26,cy-th//2-18,cx+tw//2+26,cy+th//2+20
 d.polygon([(cx-14,y1-4),(cx+20,y1-4),tail_to],fill=(255,252,244),outline=(18,10,26))
 d.rounded_rectangle([x0,y0,x1,y1],radius=22,fill=(255,252,244),outline=(18,10,26),width=4)
 d.text((cx-tw//2,cy-th//2-2),text,font=font,fill=(22,14,30));return img
def composite(jpose,jcx,pan_name,pan_clip,pan_t,pcx,flash=0.0,pan_scale=1.0,pan_flash=0.0):
 img=PLATE.copy()
 jf,ax,fy,jright=jones_layer(jpose)
 if flash>0:
  sil=Image.new('RGBA',jf.size,(255,250,240,255));sil.putalpha(jf.split()[3])
  jf=Image.blend(jf,sil,flash)
 shadow(img,jcx,300);img.paste(jf,(round(jcx-ax),round(FEET-fy)),jf)
 pf=pantera_fig(pan_name,pan_clip,pan_t)
 if pan_scale!=1.0:
  pf=pf.resize((round(550*pan_scale),round(550*pan_scale)),Image.LANCZOS)
 if pan_flash>0:
  sil=Image.new('RGBA',pf.size,(238,224,255,255));sil.putalpha(pf.split()[3])
  pf=Image.blend(pf,sil,pan_flash)
 shadow(img,pcx,360)
 img.paste(pf,(round(pcx-pf.width/2),round(FEET-pf.height+62*pan_scale)),pf)
 return img,jright
def bounce(f,amp=2.0,per=22):
 return amp*math.sin(2*math.pi*f/per)
# ================= FIGHT =================
# Measured reach (probe_reach.py, left_rel px from Pantera centre, 550 canvas):
# medium peak t.39 -164 chest; heavy t.43 -168 chest; light t.21 -137 face;
# block surface -95. Jones chest edge ~+52, head edge ~+32, punch fist +200.
PUNCH_LOW=pose(root_x=26,upper_R=74,fore_R=4,upper_L=12,fore_L=110,
 thigh_L=20,shin_L=-12,thigh_R=-22,shin_R=9,head_x=18,mouth='A',cape_sweep=0.16,cape_flare=0.08)
FIGHT_N=276
CONTACTS={58:'medium kick->Jones chest',106:'heavy kick->Jones chest',
 149:'Jones punch->Pantera block',191:'light jab->Jones face',210:'Jones counter->Pantera block'}
def fight_frame(f):
 """returns (jpose,jcx,clip,t,pcx,flash)"""
 breath=bounce(f)
 if f<36: # faceoff, guard bounce, closing slightly
  p=mix_pose(GUARD,GUARD,0);p['breath']=breath;p['cape_sweep']+=0.02*math.sin(f*0.12)
  return p,465,'neutral',1.2*f/35,track([(0,800),(35,788)],f),0.0
 if f<84: # Jones talks, Pantera medium interrupts on contact f58
  pcx=track([(36,788),(47,752),(54,712),(58,668),(62,682),(72,742),(83,762)],f)
  if f<48:
   p=dict(TALK);p['breath']=breath
   p['fore_R']=54+16*math.sin(f*0.55);p['upper_R']=36+6*math.sin(f*0.4)
   p['mouth']=['closed','A','O','E'][(f//4)%4]
   return p,465,'neutral',0.2+0.5*(f-36)/11,pcx,0.0
  t=1.04*(f-48)/24
  if f<58:
   p=dict(TALK);p['breath']=breath;p['mouth']=['A','O','E','closed'][(f//4)%4]
   p['fore_R']=54+16*math.sin(f*0.55);jcx=465;flash=0.0
  else:
   k=f-58
   if k<3:p=mix_pose(TALK,RECOIL,(k+1)/3)
   elif k<7:p=dict(RECOIL)
   else:p=mix_pose(RECOIL,GUARD,(k-7)/13)
   p['breath']=breath;jcx=track([(58,465),(64,402),(72,418),(83,448)],f)
   flash=0.28 if k==0 else (0.12 if k==1 else 0.0)
   if k<4:jcx+=3*math.sin(k*2.6)*math.exp(-k/1.6)
  return p,jcx,'t3_medium',min(t,1.04),pcx,flash
 if f<132: # heavy, contact f106, bigger recoil
  pcx=track([(84,762),(95,752),(102,706),(106,652),(112,690),(122,752),(131,768)],f)
  if f<96:
   p=dict(GUARD);p['breath']=breath
   return p,track([(84,448),(95,458)],f),'neutral',0.3+0.6*(f-84)/11,pcx,0.0
  t=0.79*(f-96)/18
  if f<106:
   p=dict(GUARD);p['breath']=breath;jcx=458;flash=0.0
  else:
   k=f-106
   if k<4:p=mix_pose(GUARD,RECOIL_B,(k+1)/4)
   elif k<9:p=dict(RECOIL_B)
   else:p=mix_pose(RECOIL_B,TIRED,(k-9)/11)
   p['breath']=breath;jcx=track([(106,458),(113,392),(122,412),(131,440)],f)
   flash=0.3 if k==0 else (0.13 if k==1 else 0.0)
   if k<5:jcx+=4*math.sin(k*2.6)*math.exp(-k/1.8)
  clip='t3_heavy' if f<115 else 'neutral'
  tt=min(t,0.79) if f<115 else 0.2+0.5*(f-115)/16
  return p,jcx,clip,tt,pcx,flash
 if f<180: # Jones rushes in, punch lands on block f149
  pcx=track([(132,768),(141,780),(149,763),(156,792),(179,782)],f)
  if f<146:
   k=f-132;sw=math.sin(k*0.85)
   p=dict(RUSH);p['breath']=breath*0.5
   p['thigh_L']=19*sw;p['shin_L']=-22*max(sw,0)-6;p['thigh_R']=-17*sw;p['shin_R']=11*max(-sw,0)+4
   p['upper_R']=30+14*sw;p['upper_L']=-46-12*sw
   if f>=142:p=mix_pose(p,COCKED,(f-142)/3)
   jcx=track([(132,424),(141,456),(145,476)],f)
  elif f<150:
   p=mix_pose(COCKED,PUNCH_LOW,(f-146)/3);p['breath']=0;jcx=478
  else:
   k=f-150
   p=mix_pose(PUNCH_LOW,GUARD,min(k/7,1));p['breath']=breath
   jcx=track([(150,478),(158,452),(179,455)],f)
  if f<142:clip,tt='neutral',0.4+0.4*(f-132)/9
  elif f<162:clip,tt='t3_block',min(0.85*(f-142)/20,0.85)
  else:clip,tt='neutral',0.2+0.6*(f-162)/17
  return p,jcx,clip,tt,pcx,0.0
 if f<228: # light jab to face f191, Jones counter to block f210
  pcx=track([(180,782),(186,726),(191,644),(197,692),(204,750),(210,757),(216,786),(227,800)],f)
  if f<186:
   p=dict(GUARD);p['breath']=breath;jcx=track([(180,455),(186,472)],f)
   return p,jcx,'neutral',0.3+0.4*(f-180)/5,pcx,0.0
  if f<204:
   t=1.0*(f-186)/23
   if f<191:p=dict(GUARD);jcx=472;flash=0.0
   else:
    k=f-191
    snap=pose(root_x=-18,upper_R=30,fore_R=128,upper_L=6,fore_L=118,
     thigh_L=14,shin_L=-9,thigh_R=-16,shin_R=7,head_x=-8,nod=-5,mouth='O',cape_sweep=-0.12)
    if k<3:p=mix_pose(GUARD,snap,(k+1)/3)
    elif k<6:p=snap
    else:p=mix_pose(snap,COCKED,(k-6)/7)
    jcx=track([(191,472),(196,448),(203,452)],f)
    flash=0.26 if k==0 else (0.11 if k==1 else 0.0)
   p['breath']=breath
   return p,jcx,'t3_light',min(t,1.0),pcx,flash
  # counter punch
  if f<208:p=mix_pose(COCKED,PUNCH_LOW,(f-204)/3);jcx=track([(204,452),(208,472)],f)
  elif f<213:p=dict(PUNCH_LOW);jcx=472
  else:p=mix_pose(PUNCH_LOW,GUARD,(f-213)/10);jcx=track([(213,472),(227,448)],f)
  p['breath']=breath
  clip,tt=('t3_block',0.08+0.32*(f-204)/9) if f<216 else ('neutral',0.3+0.5*(f-216)/11)
  return p,jcx,clip,tt,pcx,0.0
 # win pose, Jones tired -> hands up for him -> nod
 pcx=800
 if f<252:p=dict(TIRED);jcx=432
 elif f<268:p=mix_pose(TIRED,HANDS_UP,min((f-252)/5,1)) if f<263 else mix_pose(HANDS_UP,TIRED,(f-263)/5);jcx=432
 else:p=dict(TIRED);p['nod']=9+4*math.sin((f-268)*0.7);jcx=432
 p['breath']=breath
 return p,jcx,'win_a',0.6+1.5*(f-228)/47,pcx,0.0
# ================= SWAP =================
# (frames, attire, clip, t0, t1, pcx, jones settle pose, label)
SWAP=[(48,'classic','intro_b',0.20,2.20,815,'talk','classic intro'),
 (24,'classic','neutral',0.0,1.0,815,'point','classic neutral'),
 (24,'leo_man','t3_heavy',0.0,0.79,800,'guard','leo heavy'),
 (24,'leopard_king','win_a',0.60,1.60,800,'handsup','leopard win'),
 (24,'snow_leopard','t3_block',0.0,1.0,815,'guard','snow block'),
 (20,'crimson_rage','t3_medium',0.0,0.48,800,'look','crimson medium'),
 (24,'bronze','intro_c',1.10,2.10,815,'lean','bronze intro'),
 (48,'classic','win_b',0.60,2.60,815,'bothup','classic win')]
SWAP_N=sum(s[0] for s in SWAP)
SETTLE={'point':POINT,'guard':GUARD,'handsup':HANDS_UP,'look':LOOK,'lean':LEAN_IN}
def swap_frame(f):
 acc=0
 for si,(nf,name,clip,t0,t1,pcx,settle,label) in enumerate(SWAP):
  if f<acc+nf:
   k=f-acc;t=t0+(t1-t0)*(k/max(nf-1,1))
   breath=bounce(f)
   if si==0: # Jones line gesture
    p=dict(TALK);p['breath']=breath
    p['fore_R']=54+16*math.sin(f*0.5);p['upper_R']=36+6*math.sin(f*0.38)
    p['mouth']=['closed','A','O','E','halfsmile'][(f//5)%5] if f>=24 else 'halfsmile'
    if f<20:p=mix_pose(GUARD,p,f/19)
   elif si==len(SWAP)-1: # both up, then punchline point/talk
    if k<6:p=mix_pose(LEAN_IN,HANDS_UP,k/5)
    elif k<22:p=dict(HANDS_UP);p['upper_R']=134+4*math.sin(k*0.7);p['upper_L']=-130-4*math.sin(k*0.7)
    elif k<32:p=mix_pose(HANDS_UP,TALK,(k-22)/9)
    else:p=dict(TALK);p['fore_R']=54+12*math.sin(k*0.5);p['mouth']=['A','O','E','closed'][(k//4)%4]
    p['breath']=breath
   else:
    # startle on the pop, recoil peak k~4, settle by k~14, never held spread
    sp=SETTLE[settle]
    if k<2:p=mix_pose(sp,STARTLE,(k+1)/2)
    elif k<5:p=dict(STARTLE)
    elif k<15:p=mix_pose(STARTLE,sp,(k-5)/9)
    else:p=dict(sp)
    p['breath']=breath
    if settle=='guard':p['breath']=breath*1.4
    if settle=='point':p['upper_R']=86+3*math.sin(k*0.6)
   scale=1.0;pan_flash=0.0
   if si>=1 and k<4: # attire pop
    scale=1.05-0.05*k/3
    pan_flash=0.55 if k==0 else (0.25 if k==1 else 0.0)
   return p,450,name,clip,t,pcx,scale,pan_flash,label
  acc+=nf
 raise ValueError(f)
def facing_checks():
 checks={'pantera_glb':PANTERA,'pantera_yaw_deg':PAN_YAW,'facing':{},'contacts':{}}
 segs=[('fight neutral','classic','neutral',0,1.2),('fight medium','classic','t3_medium',0,1.04),
  ('fight heavy','classic','t3_heavy',0,0.79),('fight block','classic','t3_block',0,0.85),
  ('fight light','classic','t3_light',0,1.0),('fight win','classic','win_a',0.6,2.1)]
 acc=0
 for nf,name,clip,t0,t1,pcx,settle,label in SWAP:
  segs.append((f'swap {label}',name,clip,t0,t1));acc+=nf
 for label,name,clip,t0,t1 in segs:
  yaw=YAW.get(name,PAN_YAW)
  vals=[facing(PANTERA[name],clip,t0+(t1-t0)*k/4,yaw,(0,0,-1))['screen_x'] for k in range(5)]
  checks['facing'][label]={'mean':round(float(np.mean(vals)),3),
   'toward_jones':bool(np.mean(vals)<-0.3)}
 return checks
def sheet(picks,path,cols=4):
 keys=sorted(picks);rows=(len(keys)+cols-1)//cols
 sh=Image.new('RGB',(cols*320,rows*240),(12,8,24));d=ImageDraw.Draw(sh)
 font=ImageFont.truetype(FONT,16)
 for j,pf in enumerate(keys):
  x,y=(j%cols)*320,(j//cols)*240;im,lab=picks[pf]
  sh.paste(im.resize((320,180)),(x,y));d.text((x+8,y+186),f'f{pf} {lab}',font=font,fill=(235,225,255))
 sh.save(path)
def build(which,proof=False):
 assert CAPE_3D_FORBIDDEN_IN_CUT
 checks=facing_checks()
 if which in ('fight','both'):
  picks={};work=os.path.join(ROOT,'fight_frames');os.makedirs(work,exist_ok=True)
  keyframes=[8,30,44,56,58,60,66,78,90,103,106,109,118,128,138,145,149,154,166,184,189,191,194,200,207,210,214,222,240,258,272]
  frames=keyframes if proof else range(FIGHT_N)
  prev=None
  for f in frames:
   if not proof and f%2==1 and f not in CONTACTS and prev is not None:
    prev.save(os.path.join(work,f'f{f:04d}.jpg'),quality=92);continue
   jpose,jcx,clip,t,pcx,flash=fight_frame(f)
   img,jright=composite(jpose,jcx,'classic',clip,t,pcx,flash=flash)
   if f in CONTACTS:
    pf=pantera_fig('classic',clip,t);a=np.asarray(pf)[...,3]>40
    left_rel=float(np.nonzero(a.any(axis=0))[0].min()-275)
    checks['contacts'][str(f)]={'what':CONTACTS[f],'pantera_left_x':round(pcx+left_rel,1),
     'jones_cx':jcx,'jones_right_rel':round(jright,1)}
   if proof:picks[f]=(img,CONTACTS.get(f,''))
   else:
    img.save(os.path.join(work,f'f{f:04d}.jpg'),quality=92);prev=img
    if f in keyframes:picks[f]=(img.copy(),CONTACTS.get(f,''))
   print('fight',f,clip,round(t,2),'pcx',round(pcx),'jcx',round(jcx),flush=True)
  sheet(picks,os.path.join(ROOT,'fight-contact-sheet.png'))
  if not proof:
   mix=os.path.expanduser('~/workspace/cape-pantera-round6/composite/work/round6_mix.wav')
   out=os.path.join(ROOT,'pantera-vs-cape-fight-round8.mp4')
   subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(FPS),'-i',os.path.join(work,'f%04d.jpg'),
    '-stream_loop','-1','-i',mix,'-t',str(FIGHT_N/FPS),'-c:v','libx264','-crf','17','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','160k','-movflags','+faststart',out],check=True)
   print('FIGHT DONE',out)
 if which in ('swap','both'):
  picks={};work=os.path.join(ROOT,'swap_frames');os.makedirs(work,exist_ok=True)
  keyframes=[12,36,60,74,80,92,104,116,128,140,152,158,164,172,184,196,204,216,228]
  frames=keyframes if proof else range(SWAP_N)
  prev=None
  for f in frames:
   if not proof and f%2==1 and prev is not None:
    prev.save(os.path.join(work,f'f{f:04d}.jpg'),quality=92);continue
   jpose,jcx,name,clip,t,pcx,scale,pan_flash,label=swap_frame(f)
   img,_=composite(jpose,jcx,name,clip,t,pcx,pan_scale=scale,pan_flash=pan_flash)
   if 28<=f<76:img=bubble(img,'hey man, you look different',420,104,(468,192))
   if f>=SWAP_N-36:img=bubble(img,'shit, I changed clothes',838,100,(830,192))
   if proof:picks[f]=(img,label)
   else:
    img.save(os.path.join(work,f'f{f:04d}.jpg'),quality=92);prev=img
    if f in keyframes:picks[f]=(img.copy(),label)
   print('swap',f,label,round(t,2),flush=True)
  sheet(picks,os.path.join(ROOT,'swap-contact-sheet.png'))
  if not proof:
   mix=os.path.expanduser('~/workspace/cape-pantera-round6/composite/work/round6_mix.wav')
   out=os.path.join(ROOT,'pantera-swap-scene-round8.mp4')
   subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(FPS),'-i',os.path.join(work,'f%04d.jpg'),
    '-stream_loop','-1','-i',mix,'-t',str(SWAP_N/FPS),'-c:v','libx264','-crf','17','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','160k','-movflags','+faststart',out],check=True)
   print('SWAP DONE',out)
 json.dump(checks,open(os.path.join(ROOT,'checks.json'),'w'),indent=1)
 print(json.dumps(checks['facing'],indent=1));print(json.dumps(checks['contacts'],indent=1))
if __name__=='__main__':
 build(ARGS.which,proof=ARGS.proof)
