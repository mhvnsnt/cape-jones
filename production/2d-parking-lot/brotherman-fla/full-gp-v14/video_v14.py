import rig14, os, subprocess, json, shutil
from PIL import Image, ImageDraw
# v14: extra strap extension removed (fix_v14). Video rendered SAME pipeline as
# clean stills: full 960x1200 canvas, no 640x800 downscale, crf12 not default crf23.
shutil.rmtree('frames14', ignore_errors=True); os.makedirs('frames14'); os.makedirs('renders', exist_ok=True)
seq=[{},rig14.POSES['flex'],rig14.POSES['shrug_tilt'],rig14.POSES['trap_stress'],
 {'thigh_R':35,'thigh_L':-35,'shin_R':10,'shin_L':10},{'thigh_R':-35,'thigh_L':35,'shin_R':10,'shin_L':10},{}]
frames=[]
for i in range(len(seq)-1):
 for t in [0,.25,.5,.75]: frames.append(rig14.lerp_pose(seq[i],seq[i+1],t))
frames.append(seq[-1])
for i,p in enumerate(frames):
 img,_=rig14.render(p); img.convert('RGB').save(f'frames14/f{i:03d}.png'); print(i,flush=True)
subprocess.run(['ffmpeg','-y','-framerate','8','-i','frames14/f%03d.png','-c:v','libx264','-preset','slow','-crf','12','-pix_fmt','yuv420p','-r','24','renders/brotherman-full-gp-rig-v14-proof.mp4'],check=True)
# stills from identical render() pipeline
names=list(rig14.POSES)[:12]; tiles=[]
for n in names:
 im,J=rig14.render(rig14.POSES[n]); t=im.resize((480,600)); d=ImageDraw.Draw(t); d.text((8,8),n,fill=(255,255,255)); tiles.append(t)
sheet=Image.new('RGB',(1920,1800),(24,18,48))
for i,t in enumerate(tiles): sheet.paste(t,((i%4)*480,(i//4)*600))
sheet.save('proof/poses-v14.jpg',quality=90)
tiles=[]
for n in ['flex','idle','shrug_tilt','trap_stress']:
 im,J=rig14.render(rig14.POSES[n]); t=im.crop((260,170,700,540)); d=ImageDraw.Draw(t); d.text((8,8),n+' straps',fill=(255,255,255)); tiles.append(t)
z=Image.new('RGB',(880,740),(24,18,48))
for i,t in enumerate(tiles): z.paste(t,((i%2)*440,(i//2)*370))
z.save('proof/zoom-straps-v14.jpg',quality=92)
print('done',len(frames),'frames')
