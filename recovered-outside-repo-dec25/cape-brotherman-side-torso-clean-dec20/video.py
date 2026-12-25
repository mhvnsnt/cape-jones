import os, json, importlib.util, subprocess
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.expanduser("~/workspace/cape-brotherman-angles-clean-dec20")
OUT=os.path.expanduser("~/workspace/cape-brotherman-side-torso-clean-dec20")
spec=importlib.util.spec_from_file_location("bc",f"{ROOT}/build_clean.py")
bc=importlib.util.module_from_spec(spec); spec.loader.exec_module(bc)
bc.META=json.load(open(f"{ROOT}/pieces/meta.json"))
def font(s): return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",s)
beats=[({},"side rest"),(bc.POSES["side_arm_up_no_stubs"],"arm up: CLEAN torso, no 2nd arm"),
 ({"upper_arm_near":-90,"forearm_near":0,"_lean":6},"clothesline side"),
 ({"upper_arm_near":-92,"forearm_near":-4,"_lean":5},"punch side"),({},"side rest")]
frames=f"{OUT}/frames"; os.makedirs(frames,exist_ok=True); idx=0
for bi in range(len(beats)-1):
 a,la=beats[bi]; b,lb=beats[bi+1]
 for i in range(5):
  t=i/4; e=t*t*(3-2*t); pose=bc.lerp(a,b,e)
  im=bc.render("side",pose,W=1100,H=1400)
  canvas=Image.new("RGBA",(900,900),(36,18,72,255))
  crop=im.crop((250,80,950,980)); crop.thumbnail((760,820))
  canvas.alpha_composite(crop,((900-crop.width)//2,10))
  d=ImageDraw.Draw(canvas); d.rectangle([0,840,900,900],fill=(0,0,0))
  d.text((24,856),lb if t>0.5 else la,fill=(255,255,255),font=font(30))
  canvas.convert("RGB").save(f"{frames}/f{idx:04d}.jpg",quality=90); idx+=1
subprocess.run(["ffmpeg","-y","-framerate","6","-i",frames+"/f%04d.jpg","-c:v","libx264",
 "-pix_fmt","yuv420p","-crf","18",f"{ROOT}/renders/brotherman-side-torso-clean-proof.mp4"],
 check=True,capture_output=True)
print("frames",idx)
