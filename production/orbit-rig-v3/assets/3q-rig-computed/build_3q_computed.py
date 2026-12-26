"""3Q rig computed from baked front + baked side. Verdict owed, NOT baked. — Muse Cape (3Q compute lane)"""
import os,math,json,hashlib,subprocess
from PIL import Image,ImageDraw
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))+'/'
W,H=800,1200
# Computed skeleton: front normalized 1100x1500->800x1200, averaged t=0.5 with side skeleton
SKEL=dict(neck=(408,294),shoulder_near=(444,328),shoulder_far=(325,330),waist=(414,558),
 hip_near=(430,620),hip_far=(358,621),cape_top=(411,285),torso_top=(405,294),head_centre=(415,180))
SRC=dict(cape='assets/drawn-pieces-8dir/3qR/cape.png',head_cowl='master/baked-rig/pieces/Head_Front.png',
 face='assets/drawn-pieces-8dir/3qR/face.png',eyes='assets/drawn-pieces-8dir/3qR/eyes_default.png',
 torso='assets/drawn-pieces-8dir/3qR/torso.png',pelvis='assets/drawn-pieces-8dir/3qR/pelvis.png',
 arm_near='assets/drawn-pieces-8dir/3qR/arm_near.png',arm_far='assets/drawn-pieces-8dir/3qR/arm_far.png',
 hand_near='assets/drawn-pieces-8dir/3qR/hand_near.png',hand_far='assets/drawn-pieces-8dir/3qR/hand_far.png',
 leg_near='assets/drawn-pieces-8dir/3qR/leg_near.png',leg_far='assets/drawn-pieces-8dir/3qR/leg_far.png',
 collar='master/baked-rig/pieces/Cape_Collar.png')
# target heights interpolated front/side then canvas-normalized
TH=dict(cape=610,head_cowl=205,face=98,eyes=46,torso=305,pelvis=155,arm_near=385,arm_far=365,
 hand_near=92,hand_far=88,leg_near=505,leg_far=485,collar=105)
PIV=dict(cape=(.75,.05),head_cowl=(.5,.95),face=(.5,.5),eyes=(.5,.5),torso=(.5,.03),pelvis=(.5,.12),
 arm_near=(.5,.04),arm_far=(.5,.04),hand_near=(.5,.08),hand_far=(.5,.08),leg_near=(.5,.04),leg_far=(.5,.04),collar=(.5,.35))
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
def render(p=None,mirror=False):
 q=dict(arm_near=4,arm_far=-4,leg_near=2,leg_far=-2,head=0,torso=0,bob=0,cape=0);q.update(p or {});p=q
 c=Image.new('RGBA',(W,H),(38,34,52,255))
 def S(k):x,y=SKEL[k];return(x,y+p['bob'])
 # layering interpolated: far limbs behind cape (side law), cape behind torso, head/collar front (front peg)
 place(c,'arm_far',S('shoulder_far'),p['arm_far']);place(c,'hand_far',end(S('shoulder_far'),TH['arm_far']*.96,p['arm_far']),p['arm_far'])
 place(c,'leg_far',S('hip_far'),p['leg_far'])
 place(c,'cape',S('cape_top'),-4+p['cape'])
 place(c,'pelvis',S('waist'),p['torso'])
 place(c,'leg_near',S('hip_near'),p['leg_near'])
 place(c,'torso',S('torso_top'),p['torso'])
 place(c,'collar',(S('neck')[0],S('neck')[1]+18),p['torso'])
 hc=(SKEL['head_centre'][0],SKEL['head_centre'][1]+p['bob'])
 place(c,'head_cowl',(hc[0],hc[1]+105),p['head'])
 #place(c,'face',(hc[0]+6,hc[1]+46),p['head'])
 #place(c,'eyes',(hc[0]+2,hc[1]-18),p['head'])
 place(c,'arm_near',S('shoulder_near'),p['arm_near']);place(c,'hand_near',end(S('shoulder_near'),TH['arm_near']*.96,p['arm_near']),p['arm_near'])
 if mirror:c=c.transpose(Image.FLIP_LEFT_RIGHT)
 return c
if __name__=='__main__':
 out=R+'proof/3q-rig-computed/';os.makedirs(out,exist_ok=True)
 neutral=render();neutral.convert('RGB').save(out+'neutral-pose.jpg',quality=92)
 render(mirror=True).convert('RGB').save(out+'mirror-pose.jpg',quality=92)
 frames=[]
 for i in range(72):
  t=i/72*2*math.pi;s=math.sin(t)
  frames.append(render(dict(leg_near=15*s,leg_far=-15*s,arm_near=-12*s,arm_far=12*s,head=1.2*s,torso=2*s,bob=-5*abs(math.cos(t))+2,cape=2.5*math.sin(t-.8))).convert('RGB'))
 tmp='/tmp/3qframes';os.makedirs(tmp,exist_ok=True)
 for i,f in enumerate(frames):f.save(f'{tmp}/f{i:03d}.png')
 subprocess.run(['ffmpeg','-y','-framerate','24','-i',tmp+'/f%03d.png','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',out+'movement-mirror-proof.mp4'],check=True,capture_output=True)
 sheet=Image.new('RGB',(W*3,H),(38,34,52));sheet.paste(neutral.convert('RGB'),(0,0))
 sheet.paste(render(mirror=True).convert('RGB'),(W,0));sheet.paste(frames[18],(2*W,0))
 sheet.save(out+'contact-sheet.jpg',quality=90)
 # exploded
 ex=Image.new('RGB',(1200,800),(38,34,52));d=ImageDraw.Draw(ex)
 for i,n in enumerate(SRC):
  im,_=piece(n);im2=im.copy();im2.thumbnail((180,180));x,y=(i%6)*200,(i//6)*260
  ex.paste(im2,(x,y),im2);d.text((x+4,y+190),f"{n} h{TH[n]}",fill=(255,255,0))
 ex.save(out+'exploded.jpg',quality=90)
 print('done')
