import os,subprocess,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render_lib as R
from PIL import Image,ImageDraw,ImageFont,ImageFilter
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",26)
bg=Image.open(os.path.expanduser("~/workspace/cape-waves-dec19/laneA/dojo-purple-lot-frame.png")).convert("RGB").resize((960,540))
arr=np.asarray(bg).copy(); arr[:,330:650]=arr[:,350:30:-1][:,:320]
bg=Image.fromarray(arr).filter(ImageFilter.GaussianBlur(3))
os.makedirs("dojo_frames",exist_ok=True)
segs=[("walk","FRONT - ARMS OUT, NO VICE GRIP",180,1.87),
      ("walk","SIDE - MASCULINE WALK, FLOOR TRACKING",90,1.87),
      ("idle","FRONT IDLE - WIDE STANCE, FEET FLAT",180,1.25)]
i=0
for clip,label,yaw,dur in segs:
    T=R.set_clip(clip); n=int(dur*24)
    for k in range(n):
        im,mask=R.frame((k/24)%T,1.0,yaw)
        out=np.asarray(bg).copy(); a=np.asarray(im)
        sh=np.zeros_like(mask); sh[34:]=mask[:-34]; aa=np.zeros_like(a); aa[34:]=a[:-34]; out[sh]=aa[sh]
        img=Image.fromarray(out); d=ImageDraw.Draw(img)
        d.rectangle([0,0,960,50],fill=(10,5,25)); d.text((16,10),label,fill=(255,230,120),font=font)
        img.save(f"dojo_frames/f{i:04d}.png"); i+=1
    print(clip,label,i,flush=True)
subprocess.run(["ffmpeg","-y","-v","error","-framerate","24","-i","dojo_frames/f%04d.png","-c:v","libx264","-pix_fmt","yuv420p","-crf","19","-movflags","+faststart","dojo-walk-frontfix-proof.mp4"],check=True)
idx=[10,30,55,100]
ims=[Image.open(f"dojo_frames/f{j:04d}.png").resize((480,270)) for j in idx]
sheet=Image.new('RGB',(960,540))
for j,im in enumerate(ims): sheet.paste(im,((j%2)*480,(j//2)*270))
sheet.save("dojo-walk-frontfix-contact.png"); print("DONE",i)
