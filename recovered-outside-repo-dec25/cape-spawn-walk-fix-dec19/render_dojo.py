import os,subprocess
import numpy as np
import render_lib3 as R
from PIL import Image,ImageDraw,ImageFont,ImageFilter
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",28)
bg=Image.open("/home/hatch/workspace/cape-waves-dec19/laneA/dojo-purple-lot-frame.png").convert("RGB").resize((960,540))
# remove baked character: mirror left half over center-right region roughly
arr=np.asarray(bg).copy()
# patch center column band x 330..650 with mirrored texture from x 30..350
arr[:,330:650]=arr[:,350:30:-1][:, :320]
bg=Image.fromarray(arr).filter(ImageFilter.GaussianBlur(3))
os.makedirs("dojo_frames",exist_ok=True)
segs=[("walk_default_ik","DOJO - DEFAULT WALK UNHUNCHED, FOOT IK, FEET FLAT",90,3.3),
      ("idle_default_ik","DOJO - DEFAULT IDLE UNHUNCHED, GROUNDED",180,2.0),
      ("campy_hunched_walk","CAMPY HUNCHED - OPTION ONLY (KeyF)",90,2.2)]
i=0
for clip,label,yaw,dur in segs:
    T=R.set_clip(clip); n=int(dur*24)
    for k in range(n):
        im,mask=R.frame((k/24)%T,1.0,yaw)
        out=np.asarray(bg).copy(); a=np.asarray(im)
        # character occupies center; scale char down slightly and place feet on emblem
        # use mask directly (same 960x540), feet at y~470 in char render vs emblem ~470 bg
        sh=np.zeros_like(mask); sh[34:]=mask[:-34]; aa=np.zeros_like(a); aa[34:]=a[:-34]; out[sh]=aa[sh]
        img=Image.fromarray(out); d=ImageDraw.Draw(img)
        d.rectangle([0,0,960,50],fill=(10,5,25)); d.text((16,9),label,fill=(255,230,120),font=font)
        img.save(f"dojo_frames/f{i:04d}.png"); i+=1
    print(clip,i,flush=True)
subprocess.run(["ffmpeg","-y","-v","error","-framerate","24","-i","dojo_frames/f%04d.png","-c:v","libx264","-pix_fmt","yuv420p","-crf","19","-movflags","+faststart","out/dojo-walk-ik-proof.mp4"],check=True)
idx=[20,60,110,160]
ims=[Image.open(f"dojo_frames/f{j:04d}.png").resize((480,270)) for j in idx]
sheet=Image.new('RGB',(960,540))
for j,im in enumerate(ims): sheet.paste(im,((j%2)*480,(j//2)*270))
sheet.save("out/dojo-walk-ik-contact.png"); print("DONE",i)
