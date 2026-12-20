import rig13, os, subprocess, json, numpy as np
from PIL import Image, ImageDraw
os.makedirs('frames13',exist_ok=True); os.makedirs('renders',exist_ok=True)
seq=[{},rig13.POSES['flex'],rig13.POSES['shrug_tilt'],rig13.POSES['trap_stress'],
 {'thigh_R':35,'thigh_L':-35,'shin_R':10,'shin_L':10},{'thigh_R':-35,'thigh_L':35,'shin_R':10,'shin_L':10},{}]
frames=[]
for i in range(len(seq)-1):
 for t in [0,.33,.66]: frames.append(rig13.lerp_pose(seq[i],seq[i+1],t))
frames.append(seq[-1])
for i,p in enumerate(frames):
 img,_=rig13.render(p); img.resize((640,800)).convert('RGB').save(f'frames13/f{i:03d}.png'); print(i,flush=True)
subprocess.run(['ffmpeg','-y','-framerate','5','-i','frames13/f%03d.png','-c:v','libx264','-pix_fmt','yuv420p','-r','24','renders/brotherman-full-gp-rig-v13-proof.mp4'],check=True)
# zoom straps re-render
tiles=[]
for n in ['flex','idle','shrug_tilt','trap_stress']:
 im,J=rig13.render(rig13.POSES[n]); t=im.crop((260,170,700,540)); d=ImageDraw.Draw(t); d.text((8,8),n+' straps',fill=(255,255,255)); tiles.append(t)
z=Image.new('RGB',(880,740),(24,18,48))
for i,t in enumerate(tiles): z.paste(t,((i%2)*440,(i//2)*370))
z.save('proof/zoom-straps-v13.jpg',quality=90)
print('done')
