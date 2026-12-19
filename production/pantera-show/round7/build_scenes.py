#!/usr/bin/env python3
"""Round7 scenes: swap (Duet clean-sliced Jones rig + Pantera facing Jones,
King-skeleton Tekken attires, Tripo Leo/Leopard untouched) and fight
(Pantera 3D vs Cape Jones 2D approved clean rig, facing each other, purple lot).
DIMENSION GATE (user Dec19 00:20): Jones 2D rig in this cut, ONLY Pantera 3D;
Jones 3D/Tripo rig = Spawn/3D-show contexts only, never substituted here.
Jones rig: cape-jones-rig/sliced/ via production/2d-parking-lot/clean-rig-cut/
render_clean_rig_cut.py figure() exactly (approved floor v4 29f543a7/v5 5d34d084).
No new Jones pieces, no square crops. Existing SFX only, no generated voice."""
import os,sys,json,math,subprocess,time,types
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=os.path.expanduser('~/workspace/cape-pantera-round7/scene')
sys.path.insert(0,ROOT);sys.path.insert(0,os.path.expanduser('~/workspace/cape-pantera-round7/pantera/tools'))
from render3d import Model,decimate,render_figure,toon
from facing_gate import facing
# --- load Duet Jones rig renderer with local sliced pieces ---
sys.modules['color_key']=types.ModuleType('color_key')
import importlib.util
spec=importlib.util.spec_from_file_location('duet_rig',os.path.join(ROOT,'duet-rig/render_clean_rig_cut.py'))
duet=importlib.util.module_from_spec(spec);spec.loader.exec_module(duet)
duet.SL=os.path.join(ROOT,'duet-rig/sliced');duet._cache.clear();duet._limbs.clear()
def _fast_place(piece,pivot,dest,angle):
 bbox=piece.split()[3].getbbox()
 if bbox is None:return Image.new('RGBA',(duet.CW,duet.CH),(0,0,0,0))
 crop=piece.crop(bbox);piv=(pivot[0]-bbox[0],pivot[1]-bbox[1])
 if not angle:
  layer=Image.new('RGBA',(duet.CW,duet.CH),(0,0,0,0))
  layer.alpha_composite(crop,(round(dest[0]-piv[0]),round(dest[1]-piv[1])));return layer
 import math as _m
 a=_m.radians(angle);c,sn=_m.cos(a),_m.sin(a)
 corners=[(0,0),(crop.width,0),(0,crop.height),(crop.width,crop.height)]
 rot=[(c*(x-piv[0])+sn*(y-piv[1]),-sn*(x-piv[0])+c*(y-piv[1])) for x,y in corners]
 minx=min(r[0] for r in rot);miny=min(r[1] for r in rot)
 ow=int(_m.ceil(max(r[0] for r in rot)-minx))+2;oh=int(_m.ceil(max(r[1] for r in rot)-miny))+2
 piv_out=(-minx,-miny)
 # in = piv + R^T (out - piv_out), R=[[c,sn],[-sn,c]]
 off=(piv[0]-(c*piv_out[0]-sn*piv_out[1]),piv[1]-(sn*piv_out[0]+c*piv_out[1]))
 out=crop.convert('RGBa').transform((ow,oh),Image.AFFINE,(c,-sn,off[0],sn,c,off[1]),resample=Image.BICUBIC).convert('RGBA')
 layer=Image.new('RGBA',(duet.CW,duet.CH),(0,0,0,0))
 layer.alpha_composite(out,(round(dest[0]-piv_out[0]),round(dest[1]-piv_out[1])))
 return layer
duet.place=_fast_place
_cape_cache={}
_orig_cape_warp=duet.cape_warp
def _cape_warp_cached(cape,sweep,flare,lift):
 key=(round(sweep,2),round(flare,2),round(lift,2))
 if key not in _cape_cache:_cape_cache[key]=_orig_cape_warp(cape,*key)
 return _cape_cache[key]
duet.cape_warp=_cape_warp_cached
W,H,FPS=1280,720,24
PLATE=Image.open(os.path.expanduser('~/workspace/cape-pantera-round6/composite/work/plate_nojones.png')).convert('RGB')
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
PANTERA={
 'classic':'/home/hatch/workspace/cape-pantera-round7/pantera/out/classic_V5_king_skeleton.glb',
 'snow_leopard':'/home/hatch/workspace/cape-pantera-round7/pantera/out/snow_leopard_V5_king_skeleton.glb',
 'crimson_rage':'/home/hatch/workspace/cape-pantera-round7/pantera/out/crimson_rage_V5_king_skeleton.glb',
 'bronze':'/home/hatch/workspace/cape-pantera-round7/pantera/out/bronze_V5_king_skeleton.glb',
 'leo_man':'/home/hatch/workspace/cape-pantera-round7/pantera/out/leo_man_V3_fist_thumb.glb',
 'leopard_king':'/home/hatch/workspace/cape-pantera-100-dec18/laneA/out/glb/leopard_king.glb'}
# DIMENSION GATE (user Dec19 00:20): this cut = Jones 2D approved clean rig ONLY,
# Pantera 3D only. Cape Jones 3D/Tripo rig is Spawn/3D-show contexts only, never here.
CAPE_3D_FORBIDDEN_IN_CUT=True
_models={}
def get_model(path):
 if path not in _models:_models[path]=decimate(Model(path))
 return _models[path]
def shadow(img,cx,feet_y,w=360):
 sh=Image.new('RGBA',(w,70),(0,0,0,0))
 ImageDraw.Draw(sh).ellipse([20,12,w-20,58],fill=(22,12,44,125))
 img.paste(sh.filter(ImageFilter.GaussianBlur(11)),(int(cx)-w//2,feet_y-30),sh.filter(ImageFilter.GaussianBlur(11)))
def paste_fig(img,fig,cx,feet_y):
 shadow(img,cx,feet_y)
 img.paste(fig,(int(cx)-fig.width//2,feet_y-fig.height+62),fig)
def bubble(img,text,cx,cy,tail_to):
 img=img.copy();d=ImageDraw.Draw(img);font=ImageFont.truetype(FONT,34)
 bb=d.textbbox((0,0),text,font=font);tw,th=bb[2]-bb[0],bb[3]-bb[1]
 x0,y0,x1,y1=cx-tw//2-26,cy-th//2-18,cx+tw//2+26,cy+th//2+20
 d.polygon([(cx-14,y1-4),(cx+20,y1-4),tail_to],fill=(255,252,244),outline=(18,10,26))
 d.rounded_rectangle([x0,y0,x1,y1],radius=22,fill=(255,252,244),outline=(18,10,26),width=4)
 d.text((cx-tw//2,cy-th//2-2),text,font=font,fill=(22,14,30));return img
def jones_fig(pose):
 fig=duet.figure(pose)
 # crop to content, scale to ~400px tall
 bbox=fig.split()[3].getbbox();fig=fig.crop(bbox)
 h=400;w=round(fig.width*h/fig.height)
 return duet.rim(fig.resize((w,h),Image.LANCZOS),(190,120,255),0.55,side=1)
def smooth(a,b,t):
 t=min(max(t,0),1);t=t*t*(3-2*t);return a+(b-a)*t
# Jones poses on Duet rig: arm_R is screen-right (toward Pantera).
# Angles PIL CCW+: raising screen-right arm out to the right = negative.
def jones_pose(f,seg_starts):
 breath=2.2*math.sin(2*math.pi*f/46)
 p=dict(cape_sweep=0.04*math.sin(f*0.11),cape_flare=0.03,cape_lift=0.0,breath=breath,
  upper_L=-6-2*math.sin(f*0.13),fore_L=8,wrist_L=0,upper_R=6+2*math.sin(f*0.13+1),fore_R=-8,wrist_R=0,
  thigh_L=2,shin_L=-2,thigh_R=-2,shin_R=2,head_x=10,head_y=0,nod=0,eyes='pupil',pupil_roll=0.15,mouth='halfsmile')
 if 48<=f<72: # his line: gesture toward Pantera
  k=f-48;g=smooth(0,1,min(k/6,1)) if k<18 else smooth(1,0,(k-18)/6)
  p['upper_R']=smooth(p['upper_R'],52,g);p['fore_R']=smooth(p['fore_R'],-18-7*math.sin(k*0.55),g)
  p['mouth']=['closed','A','O','E','halfsmile'][(k//5)%5]
 for si,st in enumerate(seg_starts[2:]):
  k=f-st;last=(si==len(seg_starts[2:])-1)
  if last:
   if 0<=k<3:u=smooth(20,70,k/2);uL=smooth(-20,-70,k/2)
   elif 3<=k<20:u=128-4*math.sin((k-8)*0.7);uL=-128+4*math.sin((k-8)*0.7)
   elif 20<=k<32:u=smooth(128,62,(k-20)/12);uL=smooth(-128,-26,(k-20)/12)
   elif 32<=k<48:u=smooth(62,20,(k-32)/16);uL=smooth(-26,-12,(k-32)/16)
   else:continue
   p['upper_R']=u;p['upper_L']=uL;p['fore_R']=-12;p['fore_L']=12
   p['thigh_L']=11;p['thigh_R']=-11;p['cape_sweep']+=0.10*math.exp(-k/9)*math.sin(k*0.5+0.4)
   p['mouth']='A' if 8<=k<20 else 'halfsmile'
  elif 0<=k<24:
   if k<3:u=smooth(20,48,k/2);uL=smooth(-12,-48,k/2)
   elif k<8:u=smooth(48,62,(k-3)/5);uL=smooth(-48,-26,(k-3)/5)
   elif k<16:u=62+5*math.sin((k-8)*0.9);uL=-26
   else:u=smooth(62,20,(k-16)/8);uL=smooth(-26,-12,(k-16)/8)
   p['upper_R']=u;p['upper_L']=uL;p['fore_R']=-10;p['fore_L']=14
   p['thigh_L']=11;p['shin_L']=-5;p['thigh_R']=-9;p['cape_sweep']+=0.10*math.exp(-k/9)*math.sin(k*0.5+0.4)
 return p
SEGMENTS=[(48,'classic','intro_b',0.20,2.20,798,862),(24,'classic','neutral',0.0,1.0,862,862),
 (24,'leo_man','t3_heavy',0.0,0.79,862,862),(24,'leopard_king','win_a',0.60,1.60,862,862),
 (24,'snow_leopard','t3_block',0.0,1.0,862,862),(24,'crimson_rage','t3_medium',0.0,1.04,862,862),
 (24,'bronze','intro_c',1.10,2.10,862,862),(48,'classic','win_b',0.60,2.60,862,862)]
PAN_YAW=-65.0  # classic-family facing screen-left toward Jones, 3/4 to camera
YAW={'leo_man':80.0,'leopard_king':80.0}  # Tripo attires forward axis opposite classic (measured)
def build_swap():
 work=os.path.join(ROOT,'swap_frames');os.makedirs(work,exist_ok=True)
 seg_starts=[];acc=0
 for s in SEGMENTS:seg_starts.append(acc);acc+=s[0]
 checks={'pantera_yaw_deg':PAN_YAW,'facing':{}}
 f=0;picks={}
 for si,(nf,name,clip,t0,t1,cx0,cx1) in enumerate(SEGMENTS):
  model=get_model(PANTERA[name])
  # facing gate: mean screen_x over segment samples (must be < -0.3 toward Jones)
  fwd=(0,0,-1)
  yaw=YAW.get(name,PAN_YAW)
  vals=[facing(PANTERA[name],clip,t0+(t1-t0)*k/4,yaw,fwd)['screen_x'] for k in range(5)]
  checks['facing'][f'{name}_{clip}']={'screen_x_samples':vals,'mean':round(float(np.mean(vals)),3),
   'toward_jones':bool(np.mean(vals)<-0.3)}
  prev_img=None
  for k in range(nf):
   if k%2==1 and prev_img is not None:
    prev_img.save(os.path.join(work,f'f{f:04d}.jpg'),quality=92);f+=1;continue
   if os.path.exists(os.path.join(work,f'f{f:04d}.jpg')):
    prev_img=Image.open(os.path.join(work,f'f{f:04d}.jpg')).copy()
    if f in (24,64,74,80,84,108,132,156,180,196,204,224):picks[f]=prev_img.copy()
    f+=1;continue
   t=t0+(t1-t0)*(k/max(nf-1,1))
   cx=cx0+(cx1-cx0)*(k/max(nf-1,1))
   if cx1!=cx0:cx=cx0+(cx-cx0)*(1-(1-k/max(nf-1,1))**2)
   fig=toon(render_figure(model,clip,t,yaw),name)
   if si>=2 and k<5:
    s=1.05-0.05*k/4;fig=fig.resize((int(550*s),int(550*s)),Image.LANCZOS)
    if k<2:
     sil=Image.new('RGBA',fig.size,(238,224,255,255));sil.putalpha(fig.split()[3])
     fig=Image.blend(fig,sil,0.85 if k==0 else 0.35)
   img=PLATE.copy()
   jf=jones_fig(jones_pose(f,seg_starts))
   shadow(img,430,574,300);img.paste(jf,(430-jf.width//2,574-jf.height),jf)
   paste_fig(img,fig,cx,574)
   if 56<=f<200:img=bubble(img,'hey man, you look different',400,108,(452,196))
   if f>=204:img=bubble(img,'shit, I changed clothes',845,102,(838,196))
   img.save(os.path.join(work,f'f{f:04d}.jpg'),quality=92);prev_img=img
   if f in (24,64,74,80,84,108,132,156,180,196,204,224):picks[f]=img.copy()
   f+=1
  print('swap seg',si,name,clip,'facing mean',checks['facing'][f'{name}_{clip}']['mean'],flush=True)
 # audio: existing round6 mix (Ep1 SFX slices, no voice) same timeline
 mix=os.path.expanduser('~/workspace/cape-pantera-round6/composite/work/round6_mix.wav')
 out=os.path.join(ROOT,'pantera-swap-scene-round7.mp4')
 subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(FPS),'-i',os.path.join(work,'f%04d.jpg'),
  '-i',mix,'-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k',
  '-shortest','-movflags','+faststart',out],check=True)
 sheet=Image.new('RGB',(1280,760),(12,8,24));d=ImageDraw.Draw(sheet);font=ImageFont.truetype(FONT,17)
 labels={24:'classic intro_b',64:'jones line',74:'recoil',80:'point',84:'leo heavy',108:'leopard win',
  132:'snow block',156:'crimson medium',180:'bronze intro',196:'both up',204:'punchline',224:'classic win'}
 for j,pf in enumerate([24,64,74,80,84,108,132,156,180,196,204,224]):
  x,y=(j%4)*320,(j//4)*240
  sheet.paste(picks[pf].resize((320,180)),(x,y));d.text((x+8,y+186),f'f{pf} {labels[pf]}',font=font,fill=(235,225,255))
 sheet.save(os.path.join(ROOT,'swap-contact-sheet.png'))
 json.dump(checks,open(os.path.join(ROOT,'swap_checks.json'),'w'),indent=1)
 print('SWAP DONE',out);return checks
# ---------------- fight scene ----------------
# (frames, pantera clip t0 t1, cape clip t0 t1, pan_cx, cape_cx, label)
FIGHT=[(36,'neutral',0.0,1.2,'idle_r6_clothsim',0.0,1.5,880,400,'faceoff'),
 (30,'t3_medium',0.0,1.04,'talk_gesture_r6_clothsim',0.0,1.25,820,430,'pantera medium, cape talks'),
 (30,'t3_heavy',0.0,0.79,'react_laugh',0.0,1.25,800,380,'heavy, cape recoils'),
 (30,'t3_block',0.0,1.0,'run_r6_clothsim',0.0,1.25,850,470,'cape rushes, pantera blocks'),
 (30,'t3_light',0.0,1.0,'walk_clean_r6_clothsim',0.0,1.25,810,430,'light exchange'),
 (36,'win_a',0.6,2.1,'idle_r6_clothsim',0.0,1.5,860,400,'pantera win pose')]
def fight_jones_pose(si,k,nf,f):
 p=jones_pose(f,[10**9]*10)  # base idle on Duet 2D rig, no swap beats
 u=k/max(nf-1,1)
 if si==0: p.update(upper_R=58,fore_R=-58,upper_L=-44,fore_L=48,mouth='halfsmile')
 elif si==1:
  p.update(upper_R=48+10*math.sin(k*0.6),fore_R=-16-8*math.sin(k*0.6+1),mouth=['closed','A','O','E'][(k//4)%4])
 elif si==2:
  g=math.sin(min(u*1.4,1)*math.pi)
  p.update(upper_R=20+118*g,upper_L=-20-118*g,fore_R=-14,fore_L=14,head_x=10-16*g,
   cape_sweep=p['cape_sweep']-0.16*g,mouth='O' if g>0.4 else 'halfsmile',thigh_L=8,thigh_R=-8)
 elif si==3:
  g=smooth(0,1,min(u*2,1)) if u<0.6 else smooth(1,0,(u-0.6)/0.4)
  p.update(upper_R=20+58*g,fore_R=-30+30*g,upper_L=-30,fore_L=30,thigh_L=14*g,thigh_R=-12*g,
   shin_L=-8*g,cape_sweep=p['cape_sweep']+0.14*g,mouth='A' if g>0.5 else 'halfsmile')
 elif si==4:
  b=abs(math.sin(k*0.55))
  p.update(upper_R=56+14*b,fore_R=-56,upper_L=-46-12*b,fore_L=50,breath=p['breath']+3*b,mouth='closed')
 else:
  p.update(upper_R=10,fore_R=-6,upper_L=-10,fore_L=6,nod=7,mouth='closed',head_x=4)
 return p
JONES_CX=[(400,400),(430,430),(430,352),(352,478),(430,415),(400,392)]
def build_fight():
 global PLATE
 assert CAPE_3D_FORBIDDEN_IN_CUT
 PLATE=Image.open(os.path.expanduser('~/workspace/cape-pantera-round6/composite/work/plate_nojones.png')).convert('RGB')
 _a=np.asarray(PLATE,np.float32);_a*=np.array([0.82,0.62,1.25]);PLATE=Image.fromarray(np.clip(_a,0,255).astype(np.uint8))  # purple-lot grade, no baked Jones
 work=os.path.join(ROOT,'fight_frames');os.makedirs(work,exist_ok=True)
 pan=get_model(PANTERA['classic'])
 checks={'pantera_yaw_deg':PAN_YAW,'dimension_casting':{'cape_jones':'2D approved clean rig (Duet cape-jones-rig/sliced, floor v4 29f543a7b/v5 5d34d084f)','pantera':'3D classic V5 King skeleton','cape_3d_tripo':'FORBIDDEN in this cut (Spawn/3D only, user Dec19 00:20)'},'facing':{}}
 f=0;picks={};total=sum(s[0] for s in FIGHT)
 for si,(nf,pc,pt0,pt1,cc,ct0,ct1,pcx,ccx,label) in enumerate(FIGHT):
  pv=[facing(PANTERA['classic'],pc,pt0+(pt1-pt0)*k/4,PAN_YAW)['screen_x'] for k in range(5)]
  checks['facing'][label]={'pantera_mean':round(float(np.mean(pv)),3),
   'pantera_toward_jones':bool(np.mean(pv)<-0.3),'jones':'2D rig posed toward Pantera (screen-right arm/head)'}
  prev_img=None
  for k in range(nf):
   if k%2==1 and prev_img is not None:
    prev_img.save(os.path.join(work,f'f{f:04d}.jpg'),quality=92);f+=1;continue
   u=k/max(nf-1,1)
   img=PLATE.copy()
   jf=jones_fig(fight_jones_pose(si,k,nf,f))
   pfig=toon(render_figure(pan,pc,pt0+(pt1-pt0)*u,PAN_YAW),'classic')
   shake=int(6*math.sin(k*2.4)*math.exp(-(k-10)/3)) if si in (2,4) and 10<=k<16 else 0
   jcx=JONES_CX[si][0]+(JONES_CX[si][1]-JONES_CX[si][0])*smooth(0,1,u)
   shadow(img,jcx+shake,574,300);img.paste(jf,(int(jcx+shake)-jf.width//2,574-jf.height),jf)
   paste_fig(img,pfig,pcx,574)
   img.save(os.path.join(work,f'f{f:04d}.jpg'),quality=92);prev_img=img
   if k in (6,nf//2,nf-4):picks[f]=(img.copy(),label)
   f+=1
  print('fight seg',si,label,checks['facing'][label],flush=True)
 dur=total/FPS
 mix=os.path.expanduser('~/workspace/cape-pantera-round6/composite/work/round6_mix.wav')
 out=os.path.join(ROOT,'pantera-vs-cape-fight-round7.mp4')
 subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(FPS),'-i',os.path.join(work,'f%04d.jpg'),
  '-stream_loop','-1','-i',mix,'-t',str(dur),'-c:v','libx264','-crf','17','-pix_fmt','yuv420p',
  '-c:a','aac','-b:a','160k','-movflags','+faststart',out],check=True)
 keys=sorted(picks);sheet=Image.new('RGB',(1280,((len(keys)+3)//4)*240),(12,8,24))
 d=ImageDraw.Draw(sheet);font=ImageFont.truetype(FONT,16)
 for j,pf in enumerate(keys):
  x,y=(j%4)*320,(j//4)*240;im,lab=picks[pf]
  sheet.paste(im.resize((320,180)),(x,y));d.text((x+8,y+186),f'f{pf} {lab}',font=font,fill=(235,225,255))
 sheet.save(os.path.join(ROOT,'fight-contact-sheet.png'))
 json.dump(checks,open(os.path.join(ROOT,'fight_checks.json'),'w'),indent=1)
 print('FIGHT DONE',out);return checks
if __name__=='__main__':
 which=sys.argv[1] if len(sys.argv)>1 else 'both'
 if which in ('swap','both'):build_swap()
 if which in ('fight','both'):build_fight()
