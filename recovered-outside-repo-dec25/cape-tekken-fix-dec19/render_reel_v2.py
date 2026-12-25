import sys,os,math,subprocess
sys.path.insert(0,'/home/hatch/workspace/cape-source-cloth-dec19');sys.path.insert(0,'/home/hatch/workspace/cape-tekken-fix-dec19')
os.chdir('/home/hatch/workspace/cape-source-cloth-dec19')
import numpy as np, render_lib_fix as R
import cloth_retarget as C, tekken_exported as T
from pose_fix import arm_pose, body_follow
from PIL import Image,ImageDraw,ImageFont
R.W_,R.H_=640,360; R.SCALE=150
FPS=10
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",15)
def smooth(u): return u*u*(3-2*u)
def pulse(t,a,b): return math.sin(smooth(min(1,max(0,(t-a)/(b-a))))*math.pi)
# segments: dur, label, setup(t_local)->(clip,ct,yaw)
SEGS=[]
def seg(dur,label,fn): SEGS.append((dur,label,fn))
seg(1.5,"TEKKEN 7 SOURCE rotsm_34 vlc_round2co intro - dncrotsm.arc",lambda t:('idle_default_masc',0.5,90,'tek',('dnc_intro',t)))
seg(2.0,"TEKKEN 7 SOURCE rotsm_586 ygcp_kamae1 direct - dncrotsm.arc",lambda t:('idle_default_masc',0.5,90,'tek',('dnc_direct',t)))
seg(2.0,"TEKKEN 7 SOURCE rotsm_129 dcto_kamae1 stance - dncrotsm.arc",lambda t:('idle_default_masc',0.5,90,'tek',('dnc_kamae_stance',t)))
seg(2.5,"HELD GLB walk_default_masc + cape cloth",lambda t:('walk_default_masc',t%0.93,200,None,None))
seg(2.0,"HELD GLB run + cape cloth",lambda t:('run',t%0.8,200,None,None))
seg(2.0,"HELD GLB wave + talk_gesture",lambda t:('wave' if t<1.25 else 'talk_gesture',(t%1.25),180,None,None))
def gate_pose(t):
    rot,scale={},{}
    if t<1.5: L,Rr=-170*pulse(t,0,1.5),-15
    elif t<3: L,Rr=-15,-170*pulse(t,1.5,3)
    else: L=Rr=-170*pulse(t,3,4.5)
    arm_pose(rot,scale,'L',L,-25,curl=20,thumb=15); arm_pose(rot,scale,'R',Rr,-25,curl=20,thumb=15)
    body_follow(rot,L,Rr); return rot,scale
seg(3.0,"AUTHORED SOLVER shoulder gate extremes - not source",lambda t:('idle_default_masc',0.5,180,'gate',t))
def finger_pose(t):
    rot,scale={},{}
    curl=85*pulse(t%1.5,0,1.5)
    arm_pose(rot,scale,'L',-80,-40,curl=curl,thumb=45*pulse(t%1.5,0,1.5))
    arm_pose(rot,scale,'R',-80,-40,curl=curl,thumb=45*pulse(t%1.5,0,1.5))
    body_follow(rot,-80,-80); return rot,scale
seg(2.0,"AUTHORED SOLVER fingers thumb fist - not source",lambda t:('idle_default_masc',0.5,180,'finger',t))
def dance_pose(t):
    rot,scale={},{}
    L=-90-70*math.sin(t*math.pi); Rr=-90+70*math.sin(t*math.pi)
    arm_pose(rot,scale,'L',L,-30,curl=50,thumb=25); arm_pose(rot,scale,'R',Rr,-30,curl=50,thumb=25)
    body_follow(rot,L,Rr,hips=6*math.sin(t*math.pi*2)); return rot,scale
seg(3.0,"AUTHORED Mochi Chao dance keys - not source",lambda t:('idle_default_masc',0.5,180+14*math.sin(t*math.pi/2),'dance',t))
total=sum(s[0] for s in SEGS); N=int(total*FPS)
os.makedirs('/home/hatch/workspace/cape-tekken-fix-dec19/frames',exist_ok=True)
# warm cloth settle
for fi in range(N):
    t=fi/FPS; acc=0
    for dur,label,fn in SEGS:
        if t<acc+dur: lt=t-acc; break
        acc+=dur
    clip,ct,yaw,kind,arg=fn(lt)
    R.set_clip(clip); C.ROT_OV.clear(); C.TRANS_OV.clear(); R.EXTRA_ROT={}; R.EXTRA_SCALE={}; R.EXTRA_TRANS={}
    blink=max(0,1-abs((t%2.7)-0.12)/0.12) if (t%2.7)<0.24 else 0
    R.MORPH_OVERRIDE={142:[blink,blink]}
    if kind=='tek':
        for (name,path),ch in T.ANIMS[arg[0]].items():
            if name not in C.NAME: continue
            if path=='rotation': C.ROT_OV[C.NAME[name]]=T.sample(ch,arg[1])
            elif path=='translation': C.TRANS_OV[C.NAME[name]]=T.sample(ch,arg[1])
    elif kind in ('gate','finger','dance'):
        rot,scale={'gate':gate_pose,'finger':finger_pose,'dance':dance_pose}[kind](arg)
        R.EXTRA_ROT=rot; R.EXTRA_SCALE=scale
    world=R.node_world(ct)
    anchors=np.array([world[8+r*8][:3,3] for r in range(11)])
    # cloth substeps in real time; extra settle first frame
    steps=8 if fi==0 else 1
    for _ in range(steps): pen,stretch=C.cloth_step(anchors,world,1/FPS)
    C.apply_cape(world)
    img,mask=R.frame(ct,0.35,yaw)
    d=ImageDraw.Draw(img); d.rectangle([0,330,640,360],fill=(0,0,0))
    d.text((8,336),label,font=font,fill=(255,235,160))
    img.save(f'/home/hatch/workspace/cape-tekken-fix-dec19/frames/f{fi:04d}.png')
    if fi%24==0: print(fi,'/',N,label,'pen',round(pen,4),'stretch',round(stretch,3),flush=True)
print('GATE',C.gate)
import json; json.dump(C.gate,open('/home/hatch/workspace/cape-tekken-fix-dec19/gate.json','w'),indent=1)
subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(FPS),'-i','/home/hatch/workspace/cape-tekken-fix-dec19/frames/f%04d.png','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','/home/hatch/workspace/your_files/god-molecule-cape-tekken-fixed-reel-dec19.mp4'],check=True)
# contact sheet every 2s
idx=list(range(0,N,24)); ims=[Image.open(f'/home/hatch/workspace/cape-tekken-fix-dec19/frames/f{i:04d}.png') for i in idx]
sheet=Image.new('RGB',(640*3,360*((len(ims)+2)//3)),(0,0,0))
for i,im in enumerate(ims): sheet.paste(im,((i%3)*640,(i//3)*360))
sheet.save('/home/hatch/workspace/your_files/god-molecule-cape-tekken-fixed-sheet-dec19.png')
print('DONE',total,'s',N,'frames')
