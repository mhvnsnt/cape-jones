import os,math,json,hashlib,subprocess
from PIL import Image,ImageDraw
import os
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))+'/';W,H=800,1200
SKEL=dict(neck=(408,294),shoulder_near=(452,332),shoulder_far=(330,334),waist=(412,556),
 hip_near=(428,634),hip_far=(370,636),cape_top=(430,292),torso_top=(400,300),head_base=(412,302))
# hands SWAPPED per owner: near uses hand_far source, far uses hand_near source
SRC=dict(cape='assets/drawn-pieces-8dir/3qR/cape.png',head='master/baked-rig/pieces/Head_Front.png',
 torso='assets/drawn-pieces-8dir/3qR/torso.png',pelvis='assets/drawn-pieces-8dir/3qR/pelvis.png',
 arm_near='assets/drawn-pieces-8dir/3qR/arm_near.png',arm_far='assets/drawn-pieces-8dir/3qR/arm_far.png',
 hand_near='assets/drawn-pieces-8dir/3qR/hand_far.png',hand_far='assets/drawn-pieces-8dir/3qR/hand_near.png',
 leg_near='assets/drawn-pieces-8dir/3qR/leg_far.png',leg_far='assets/drawn-pieces-8dir/3qR/leg_near.png',
 collar='master/baked-rig/pieces/Cape_Collar.png')
# heights derived: arm shoulder->wrist(hip level) ~290; torso top->waist 256+belt; pelvis waist->crotch; leg hip->ground 512
TH=dict(cape=520,head=210,torso=290,pelvis=160,arm_near=305,arm_far=295,hand_near=88,hand_far=84,leg_near=482,leg_far=472,collar=92)
PIV=dict(cape=(.84,.06),head=(.5,.97),torso=(.5,.04),pelvis=(.5,.10),arm_near=(.5,.05),arm_far=(.5,.05),
 hand_near=(.5,.06),hand_far=(.5,.06),leg_near=(.5,.03),leg_far=(.5,.03),collar=(.5,.38))
cache={}
def piece(n):
 if n not in cache:
  im=Image.open(R+SRC[n]).convert('RGBA');th=TH[n];tw=round(im.width*th/im.height)
  im=im.resize((tw,th),Image.LANCZOS);cache[n]=(im,(PIV[n][0]*tw,PIV[n][1]*th))
 return cache[n]
def rot(v,d):
 r=math.radians(d);return(v[0]*math.cos(r)+v[1]*math.sin(r),-v[0]*math.sin(r)+v[1]*math.cos(r))
def place(c,n,pivot,angle=0):
 im,pv=piece(n)
 if angle:
  r=im.rotate(angle,resample=Image.BICUBIC,expand=True);d=rot((pv[0]-im.width/2,pv[1]-im.height/2),angle)
  rpv=(r.width/2+d[0],r.height/2+d[1]);c.alpha_composite(r,(round(pivot[0]-rpv[0]),round(pivot[1]-rpv[1])))
 else:c.alpha_composite(im,(round(pivot[0]-pv[0]),round(pivot[1]-pv[1])))
def end(pivot,length,angle):
 d=rot((0,length),angle);return(pivot[0]+d[0],pivot[1]+d[1])
def render(p=None,mirror=False,guides=False):
 q=dict(arm_near=3,arm_far=-3,leg_near=1.5,leg_far=-1.5,head=0,torso=0,bob=0,cape=0);q.update(p or {});p=q
 c=Image.new('RGBA',(W,H),(38,34,52,255))
 def S(k):x,y=SKEL[k];return(x,y+p['bob'])
 place(c,'hand_far',end(S('shoulder_far'),TH['arm_far']*.97,p['arm_far']),p['arm_far'])
 place(c,'arm_far',S('shoulder_far'),p['arm_far'])
 place(c,'leg_far',S('hip_far'),p['leg_far'])
 place(c,'cape',S('cape_top'),-3+p['cape'])
 place(c,'pelvis',S('waist'),p['torso'])
 place(c,'leg_near',S('hip_near'),p['leg_near'])
 place(c,'head',S('head_base'),p['head'])
 place(c,'cape2' if False else 'torso',S('torso_top'),p['torso'])
 place(c,'collar',(S('neck')[0],S('neck')[1]+14),p['torso'])
 place(c,'hand_near',end(S('shoulder_near'),TH['arm_near']*.97,p['arm_near']),p['arm_near'])
 place(c,'arm_near',S('shoulder_near'),p['arm_near'])
 if guides:
  d=ImageDraw.Draw(c)
  for k,(x,y) in SKEL.items():d.ellipse([x-5,y-5,x+5,y+5],outline=(255,255,0));d.text((x+7,y-6),k,fill=(255,255,0))
 if mirror:c=c.transpose(Image.FLIP_LEFT_RIGHT)
 return c

if __name__=='__main__':
 out=R+'proof/3q-rig-computed/';os.makedirs(out,exist_ok=True)
 neutral=render();neutral.convert('RGB').save(out+'neutral-pose.jpg',quality=92)
 render(mirror=True).convert('RGB').save(out+'mirror-pose.jpg',quality=92)
 render(guides=True).convert('RGB').save(out+'joint-guides.jpg',quality=92)
 for name,box in [('closeup-hands',(240,520,560,760)),('closeup-hips-legs',(240,500,560,860)),('closeup-head-torso',(240,60,600,620))]:
  neutral.crop(box).resize(((box[2]-box[0])*2,(box[3]-box[1])*2),Image.LANCZOS).convert('RGB').save(out+name+'.jpg',quality=92)
 frames=[]
 for i in range(72):
  t=i/72*2*math.pi;s=math.sin(t)
  frames.append(render(dict(leg_near=13*s,leg_far=-13*s,arm_near=-11*s,arm_far=11*s,head=1.2*s,torso=2*s,bob=-5*abs(math.cos(t))+2,cape=2.5*math.sin(t-.8))).convert('RGB'))
 tmp='/tmp/3qframes2';os.makedirs(tmp,exist_ok=True)
 for i,f in enumerate(frames):f.save(f'{tmp}/f{i:03d}.png')
 subprocess.run(['ffmpeg','-y','-framerate','24','-i',tmp+'/f%03d.png','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',out+'movement-mirror-proof.mp4'],check=True,capture_output=True)
 sheet=Image.new('RGB',(W*3,H),(38,34,52));sheet.paste(neutral.convert('RGB'),(0,0))
 sheet.paste(render(mirror=True).convert('RGB'),(W,0));sheet.paste(frames[18],(2*W,0))
 sheet.save(out+'contact-sheet.jpg',quality=90)
 print('done')
