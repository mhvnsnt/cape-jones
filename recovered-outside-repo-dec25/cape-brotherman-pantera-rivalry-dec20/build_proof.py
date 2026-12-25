import os, glob, sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.expanduser('~/workspace/cape-brotherman-gp-v16-dec20'))
import rig16
OUT=os.path.expanduser('~/workspace/cape-brotherman-pantera-rivalry-dec20')
PLATE=Image.new('RGB',(1280,720),(36,18,72))
PAN=sorted(glob.glob(os.path.expanduser('~/workspace/cape-pantera-round8/scene/cache/pantera/classic_*.png')))
def clip(name): return sorted([p for p in PAN if os.path.basename(p).startswith(name+'_')])
clips={n:clip(n) for n in ['classic_neutral','classic_t3_light','classic_t3_medium','classic_t3_block','classic_t3_heavy','classic_win_a']}
print({k:len(v) for k,v in clips.items()})
def font(s):
 for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
  if os.path.exists(p): return ImageFont.truetype(p,s)
 return ImageFont.load_default()
def pan_frame(name,t):
 fs=clips[name]; im=Image.open(fs[min(len(fs)-1,int(t*len(fs)))]).convert('RGBA')
 return im
_bc={}
def broth(pose):
 k=str(sorted((k,str(v)) for k,v in pose.items()))
 if k not in _bc:
  im,_=rig16.render(pose,W=960,H=1200,bg=(0,0,0,0)); _bc[k]=im
 return _bc[k].copy()
# timeline 12s 24fps: beats (dur, broth pose A,B, pan clip, label)
beats=[
 (2.0,'flex','laugh_open','classic_neutral','EP4/5 RIVALRY: BROTHERMAN (2D) vs PANTERA (3D)'),
 (2.0,'grab_point','expr_angry','classic_t3_light','Pantera light strike (Tekken t3 clip, round8)'),
 (2.0,'expr_angry','flex','classic_t3_block','BROTHERMAN answers, Pantera blocks'),
 (2.0,'flex','grab_point','classic_t3_medium','Pantera medium kick (Tekken t3 clip)'),
 (2.0,'expr_shout','flex','classic_t3_heavy','Heavy exchange, both still standing'),
 (2.0,'flex','laugh_open','classic_win_a','Rivalry continues... no winner yet'),
]
frames=os.path.join(OUT,'frames'); os.makedirs(frames,exist_ok=True)
idx=0; contact=[]
for dur,a,b,pc,label in beats:
 n=int(dur*24)
 for i in range(n):
  t=i/max(1,n-1); e=t*t*(3-2*t)
  pose=rig16.lerp_pose(rig16.POSES[a],rig16.POSES[b],0 if t<0.5 else 1)
  canvas=PLATE.copy().convert('RGBA')
  d=ImageDraw.Draw(canvas,'RGBA')
  # ring ropes/mat over plate (set dressing only, characters are actual rigs)
  d.rectangle([90,560,1190,700],fill=(30,20,70,180),outline=(255,210,80,255),width=4)
  for y,c in [(300,(255,70,90,255)),(360,(255,255,255,255)),(420,(80,160,255,255))]:
   d.line([90,y,1190,y],fill=c,width=6)
  for x in [90,1190]: d.rectangle([x-10,280,x+10,570],fill=(40,40,50,255))
  bm=broth(pose); bm.thumbnail((430,540))
  # BROTHERMAN advances toward center on his beats
  bx=int(120+90*math.sin(t*math.pi)); canvas.alpha_composite(bm,(bx,150))
  pm=pan_frame(pc,t); pm.thumbnail((430,540))
  px=int(760-70*math.sin(t*math.pi)); canvas.alpha_composite(pm,(px,170))
  d=ImageDraw.Draw(canvas)
  d.rectangle([0,660,1280,720],fill=(0,0,0))
  d.text((28,676),label,fill=(255,255,255),font=font(30))
  canvas.convert('RGB').save(f'{frames}/f{idx:04d}.jpg',quality=90)
  if i==n//2: contact.append(canvas.convert('RGB').resize((426,240)))
  idx+=1
sheet=Image.new('RGB',(1278,480))
for i,im in enumerate(contact): sheet.paste(im,((i%3)*426,(i//3)*240))
sheet.save(os.path.join(OUT,'proof/contact-sheet.jpg'),quality=92)
subprocess.run(['ffmpeg','-y','-framerate','24','-i',frames+'/f%04d.jpg','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',os.path.join(OUT,'proof/brotherman-vs-pantera-rivalry-proof.mp4')],check=True,capture_output=True)
print('frames',idx)
