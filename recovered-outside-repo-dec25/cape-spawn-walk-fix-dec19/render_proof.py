import os,subprocess,math
import render_lib2 as R
from PIL import Image,ImageDraw,ImageFont
try: font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",30)
except: font=ImageFont.load_default()
segs=[("idle_default_r7","DEFAULT IDLE - UNHUNCHED",180,0.0,2.0),
      ("walk_default_r7","DEFAULT WALK - UNHUNCHED (upright, arms down)",90,1.0,3.3),
      ("walk_default_r7","DEFAULT WALK - UNHUNCHED (front)",180,1.0,2.2),
      ("campy_hunched_walk","CAMPY HUNCHED WALK - OPTION ONLY (KeyF)",90,1.0,3.3)]
os.makedirs("frames",exist_ok=True); i=0
for clip,label,yaw,lot,dur in segs:
    T=R.set_clip(clip); n=int(dur*24)
    for k in range(n):
        im=R.frame((k/24)%T,lot,yaw)
        d=ImageDraw.Draw(im); d.rectangle([0,0,960,52],fill=(10,5,25)); d.text((18,10),label,fill=(255,230,120),font=font)
        im.save(f"frames/f{i:04d}.png"); i+=1
    print(clip,i,flush=True)
subprocess.run(["ffmpeg","-y","-v","error","-framerate","24","-i","frames/f%04d.png","-c:v","libx264","-pix_fmt","yuv420p","-crf","19","-movflags","+faststart","out/spawn-walkfix-proof.mp4"],check=True)
# contact sheet
idx=[24,90,150,210]
ims=[Image.open(f"frames/f{j:04d}.png").resize((480,270)) for j in idx]
sheet=Image.new('RGB',(960,540))
for j,im in enumerate(ims): sheet.paste(im,((j%2)*480,(j//2)*270))
sheet.save("out/spawn-walkfix-contact.png")
print("DONE",i,os.path.getsize("out/spawn-walkfix-proof.mp4"))
