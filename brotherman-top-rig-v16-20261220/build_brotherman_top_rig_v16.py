import os,sys,math,subprocess
sys.path.insert(0,os.path.expanduser("~/workspace/brotherman-fix-20261220"))
sys.path.insert(0,"/tmp/bro16")
import build_brotherman_fix as old
import rig16_top as rig
from PIL import Image
OUT=os.path.expanduser("~/workspace/brotherman-top-rig-v16-20261220");os.makedirs(OUT,exist_ok=True)
def bro_char(cfg,t):
 au,al,lu,ll=cfg["arm_upper"],cfg["arm_lower"],cfg["leg_upper"],cfg["leg_lower"]
 cl=lambda v,lo,hi:max(lo,min(hi,v))
 pose={"upper_R":cl(abs(au["L"])*0.55,0,78),"fore_R":cl(abs(al["L"])*0.85,0,135),
 "upper_L":-cl(abs(au["R"])*0.55,0,78),"fore_L":-cl(abs(al["R"])*0.85,0,135),
 "thigh_R":cl(abs(lu["L"])*0.7,0,28),"shin_R":cl(ll["L"]*0.7,-24,24),"boot_R":cl(-ll["L"]*0.5,-15,15),
 "thigh_L":-cl(abs(lu["R"])*0.7,0,28),"shin_L":cl(ll["R"]*0.7,-24,24),"boot_L":cl(-ll["R"]*0.5,-15,15),
 "root":(0,int(cfg.get("bob",0)*0.6)),"hand_R":"open","hand_L":"open",
 "viseme":"rest" if cfg.get("mouth")!="Mouth_Shout.png" else "A",
 "blink":1.0 if ((t+1.4)%3.0)<0.12 else 0.0}
 if t>=8.5: pose.update({"upper_R":78,"fore_R":120,"upper_L":-38,"fore_L":-72,"hand_R":"fist","viseme":"A"})
 im,_=rig.render(pose,W=1440,H=1250,bg=(0,0,0,0))
 bb=im.getchannel("A").getbbox(); im=im.crop(bb)
 # scale to height 900, paste left bottom 1240, center x205
 h=700; w=int(im.width*h/im.height); im=im.resize((w,h),Image.LANCZOS)
 c=Image.new("RGBA",(720,1280),(0,0,0,0)); c.alpha_composite(im,(205-w//2,1240-h)); return c
def frame(t):
 c=old.bg_lot(720,1280).convert("RGBA");cfg=old.interp(old.K2,t);cfg["bob"]+=int(abs(math.sin(t*math.pi*2.2))*-12)
 cape=Image.new("RGBA",(720,1280),(0,0,0,0));old.paste_cape(cape,old.cape_char(cfg),500,1240,0.72)
 bro=bro_char(cfg,t)
 for beat in (6.5,9.0):
  if beat<=t<beat+0.7:
   u=(t-beat)/0.7;off=int((1-u)*110);alpha=int(110*(1-u)+30);old.ghost(c,bro,-off,alpha);old.ghost(c,cape,off,alpha)
 c.alpha_composite(bro,(0,0));c.alpha_composite(cape,(0,0));return c.convert("RGB")
def one(a):
 f,p=a;frame(f/12).save(p);return p
if __name__=="__main__":
 from multiprocessing import Pool
 name="cape-brotherman-top-rig-v16-parkinglot-20261220.mp4";dur=11.0;n=int(dur*12);fd="/tmp/bro16/frames";os.makedirs(fd,exist_ok=True)
 with Pool(3) as pool: pool.map(one,[(f,f"{fd}/{f:04d}.png") for f in range(n)])
 import shutil
 for f in (0,44,78,84,108,131): shutil.copy(f"{fd}/{f:04d}.png",os.path.join(OUT,name.replace(".mp4",f"-f{f*2}.png")))
 mp4=os.path.join(OUT,name)
 subprocess.run(["ffmpeg","-y","-framerate","12","-i",f"{fd}/%04d.png","-i","/var/tmp/tiktok-free/7720750617639128359-play.mp4","-map","0:v","-map","1:a","-t",str(dur),"-r","24","-c:v","libx264","-pix_fmt","yuv420p","-crf","18","-c:a","aac","-shortest","-movflags","+faststart",mp4],check=True,capture_output=True)
 print(mp4,os.path.getsize(mp4))
