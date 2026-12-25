import sys
sys.path.insert(0,"/home/hatch/workspace/cape-walk-cape-fix-dec19/laneA")
import render_lib_masc as rl
from PIL import Image,ImageDraw
# yaw: character faces -Z; yaw 180 = front view, 90 = side
rows=[]
for clip,times,label in [("walk_default_masc",[0,0.23,0.47,0.70],"walk_masc"),
                         ("walk_default_ik",[0,0.28,0.55,0.83],"walk_old_ik"),
                         ("idle_default_masc",[0,1.0],"idle_masc"),
                         ("idle_default_ik",[0,1.0],"idle_old_ik")]:
 rl.set_clip(clip)
 for yaw,yname in [(180,"front"),(90,"side")]:
  imgs=[]
  for t in times:
   im,_=rl.frame(t,0.5,yaw); im=im.resize((480,270))
   d=ImageDraw.Draw(im); d.text((8,8),f"{label} {yname} t={t:.2f}",fill=(255,255,0))
   imgs.append(im)
  sheet=Image.new("RGB",(480*len(imgs),270),(20,20,20))
  for i,im in enumerate(imgs): sheet.paste(im,(480*i,0))
  rows.append(sheet)
  print(label,yname,"done")
W=max(r.width for r in rows); H=sum(r.height for r in rows)
out=Image.new("RGB",(W,H),(0,0,0)); y=0
for r in rows: out.paste(r,(0,y)); y+=r.height
out.save("/home/hatch/workspace/cape-walk-cape-fix-dec19/laneA/contact_sheet.png")
print(out.size)
