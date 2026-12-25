import os,subprocess,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render_lib as R
from PIL import Image,ImageDraw,ImageFont,ImageFilter
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",26)
bg=Image.open(os.path.expanduser("~/workspace/cape-waves-dec19/laneA/dojo-purple-lot-frame.png")).convert("RGB").resize((960,540))
arr=np.asarray(bg).copy(); arr[:,330:650]=arr[:,350:30:-1][:,:320]
bg=Image.fromarray(arr).filter(ImageFilter.GaussianBlur(3))
os.makedirs("out/dojo_frames",exist_ok=True)
segs=[("walk","DOJO - MASCULINE DEFAULT WALK, FLOOR TRACKING",90,3.7),
      ("walk","FRONT - WIDE STANCE, ARM SWING, CAPE COLLIDERS",0,1.9),
      ("idle","DOJO - DEFAULT IDLE, FEET FLAT PLANTED",90,1.9),
      ("campy_hunched_walk","CAMPY HUNCHED - OPTION ONLY",90,1.9)]
i=0
for clip,label,yaw,dur in segs:
    T=R.set_clip(clip); n=int(dur*24)
    for k in range(n):
        im,mask=R.frame((k/24)%T,1.0,yaw)
        out=np.asarray(bg).copy(); a=np.asarray(im)
        sh=np.zeros_like(mask); sh[34:]=mask[:-34]; aa=np.zeros_like(a); aa[34:]=a[:-34]; out[sh]=aa[sh]
        img=Image.fromarray(out); d=ImageDraw.Draw(img)
        d.rectangle([0,0,960,50],fill=(10,5,25)); d.text((16,10),label,fill=(255,230,120),font=font)
        img.save(f"out/dojo_frames/f{i:04d}.png"); i+=1
    print(clip,label,i,flush=True)
subprocess.run(["ffmpeg","-y","-v","error","-framerate","24","-i","out/dojo_frames/f%04d.png","-c:v","libx264","-pix_fmt","yuv420p","-crf","19","-movflags","+faststart","out/dojo-walk-masc-capecloth-proof.mp4"],check=True)
idx=[20,70,120,180,210]
ims=[Image.open(f"out/dojo_frames/f{j:04d}.png").resize((480,270)) for j in idx[:4]]
sheet=Image.new('RGB',(960,540))
for j,im in enumerate(ims): sheet.paste(im,((j%2)*480,(j//2)*270))
sheet.save("out/dojo-walk-masc-contact.png"); print("DONE",i)
