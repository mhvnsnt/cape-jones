import os,math,subprocess,shutil
from rig2 import render,POSES
ROOT=os.path.expanduser("~/workspace/cape-brotherman-gp-dec19")
seq=[("idle_front",18),("walk_right",18),("idle_front",12),("walk_left",18),("idle_front",12),("flex",18)]
frames=[];prev=POSES["idle_front"]
def lerp(a,b,t):
 keys=set(a)|set(b);o={}
 for k in keys:
  va,vb=a.get(k,0),b.get(k,0)
  o[k]=vb if isinstance(vb,str) or k=="facing" and t>0.5 else va if isinstance(va,str) or k=="facing" else va+(vb-va)*t
 return o
idx=0;os.makedirs("/tmp/bmframes",exist_ok=True)
for name,n in seq:
 target=POSES[name]
 for i in range(n):
  t=(i+1)/n;t=t*t*(3-2*t)
  p=lerp(prev,target,t)
  if "walk" in name:p["root_y"]=-abs(math.sin(i/n*math.pi*2))*8;p["root_x"]=(30 if name=="walk_right" else -30)*math.sin(i/n*math.pi)
  render(p).resize((800,1024)).convert("RGB").save(f"/tmp/bmframes/{idx:04d}.png");idx+=1
 prev=target
subprocess.run(["ffmpeg","-y","-framerate","12","-i","/tmp/bmframes/%04d.png","-c:v","libx264","-pix_fmt","yuv420p","-r","24",f"{ROOT}/renders/brotherman-gp-placement-anatomy-proof.mp4"],check=True,capture_output=True)
print(idx,"frames")
