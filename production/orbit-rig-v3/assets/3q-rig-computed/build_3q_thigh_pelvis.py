import os,math,json,hashlib,subprocess,glob
from PIL import Image,ImageDraw
R=os.path.expanduser('~/workspace/cape-jones-rig')+'/'
sheet=glob.glob(R+'assets/3q-rig-computed/pieces-new/*.webp')[0]
im=Image.open(sheet).convert('RGB')
# magenta key one pass
px=im.load(); a=Image.new('L',im.size,0); ap=a.load()
for y in range(im.height):
 for x in range(im.width):
  r,g,b=px[x,y]
  ap[x,y]=0 if (r>120 and b>80 and g<110 and r>g*1.8 and b>g*1.5) else 255
rgba=im.convert('RGBA'); rgba.putalpha(a)
os.makedirs(R+'assets/3q-rig-computed/pieces-new',exist_ok=True)
for name,x0,x1 in [('pelvis_new',0,430),('thigh_near',430,880),('thigh_far',880,1280)]:
 c=rgba.crop((x0,0,x1,im.height)); bb=c.getchannel('A').getbbox(); c=c.crop(bb); c.save(R+f'assets/3q-rig-computed/pieces-new/{name}.png'); print(name,c.size)
# render based on placement
import importlib.util
spec=importlib.util.spec_from_file_location('b',R+'assets/3q-rig-computed/build_3q_placement.py')
# don't exec main; copy needed by exec up to render def then override SRC/TH/PIV/cache
src=open(R+'assets/3q-rig-computed/build_3q_placement.py').read().split("if __name__")[0]
g={'__file__':R+'assets/3q-rig-computed/build_3q_placement.py'}; exec(src,g)
g['SRC'].update(pelvis='assets/3q-rig-computed/pieces-new/pelvis_new.png',thigh_near='assets/3q-rig-computed/pieces-new/thigh_near.png',thigh_far='assets/3q-rig-computed/pieces-new/thigh_far.png')
g['TH'].update(pelvis=150,thigh_near=215,thigh_far=205)
g['PIV'].update(pelvis=(.5,.08),thigh_near=(.5,.10),thigh_far=(.5,.10))
g['cache'].clear()
W,H,SKEL,place,end,TH=g['W'],g['H'],g['SKEL'],g['place'],g['end'],g['TH']
def render(p=None,mirror=False):
 q=dict(arm_near=3,arm_far=-3,leg_near=1.5,leg_far=-1.5,head=0,torso=0,bob=0,cape=0);q.update(p or {});p=q
 c=Image.new('RGBA',(W,H),(38,34,52,255))
 def S(k):x,y=SKEL[k];return(x,y+p['bob'])
 place(c,'hand_far',end(S('shoulder_far'),TH['arm_far']*.97,p['arm_far']),p['arm_far'])
 place(c,'arm_far',S('shoulder_far'),p['arm_far'])
 place(c,'leg_far',S('hip_far'),p['leg_far']); place(c,'thigh_far',S('hip_far'),p['leg_far'])
 place(c,'cape',S('cape_top'),-3+p['cape'])
 place(c,'leg_near',S('hip_near'),p['leg_near']); place(c,'thigh_near',S('hip_near'),p['leg_near'])
 place(c,'pelvis',S('waist'),p['torso'])
 place(c,'head',S('head_base'),p['head']); place(c,'torso',S('torso_top'),p['torso'])
 place(c,'collar',(S('neck')[0],S('neck')[1]+14),p['torso'])
 place(c,'hand_near',end(S('shoulder_near'),TH['arm_near']*.97,p['arm_near']),p['arm_near'])
 place(c,'arm_near',S('shoulder_near'),p['arm_near'])
 if mirror:c=c.transpose(Image.FLIP_LEFT_RIGHT)
 return c
out=R+'proof/3q-rig-computed/'; neutral=render(); neutral.convert('RGB').save(out+'neutral-pose.jpg',quality=92)
render(mirror=True).convert('RGB').save(out+'mirror-pose.jpg',quality=92)
for name,box in [('closeup-hands',(240,520,560,760)),('closeup-hips-legs',(240,500,560,900)),('closeup-head-torso',(240,60,600,620))]:
 neutral.crop(box).resize(((box[2]-box[0])*2,(box[3]-box[1])*2),Image.LANCZOS).convert('RGB').save(out+name+'.jpg',quality=92)
# exploded new pieces
sheet2=Image.new('RGB',(900,500),(38,34,52)); x=20
for n in ['pelvis_new','thigh_near','thigh_far']:
 p=Image.open(R+f'assets/3q-rig-computed/pieces-new/{n}.png'); p.thumbnail((280,460)); sheet2.paste(p,(x,20),p); x+=300
sheet2.save(out+'new-thigh-pelvis-pieces.jpg',quality=92)
frames=[]
for i in range(72):
 t=i/72*2*math.pi;s=math.sin(t)
 frames.append(render(dict(leg_near=13*s,leg_far=-13*s,arm_near=-11*s,arm_far=11*s,head=1.2*s,torso=2*s,bob=-5*abs(math.cos(t))+2,cape=2.5*math.sin(t-.8))).convert('RGB'))
tmp='/tmp/3qframes3';os.makedirs(tmp,exist_ok=True)
for i,f in enumerate(frames):f.save(f'{tmp}/f{i:03d}.png')
subprocess.run(['ffmpeg','-y','-framerate','24','-i',tmp+'/f%03d.png','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',out+'movement-mirror-proof.mp4'],check=True,capture_output=True)
sheet3=Image.new('RGB',(W*3,H),(38,34,52));sheet3.paste(neutral.convert('RGB'),(0,0));sheet3.paste(render(mirror=True).convert('RGB'),(W,0));sheet3.paste(frames[18],(2*W,0));sheet3.save(out+'contact-sheet.jpg',quality=90)
# update manifest
mf=R+'assets/3q-rig-computed/3q-rig-computed.json'; d=json.load(open(mf))
d['status']='CANDIDATE new thigh+pelvis verdict owed NOT baked'
d['method']+='; NEW rounded thigh_near/far + pelvis without thigh baked in, drawn separate magenta one key tight alpha'
for n in ['pelvis_new','thigh_near','thigh_far']:
 p=R+f'assets/3q-rig-computed/pieces-new/{n}.png'; d['pieces'][n]={'source':f'assets/3q-rig-computed/pieces-new/{n}.png','sha256':hashlib.sha256(open(p,'rb').read()).hexdigest(),'blocklisted':False}
d['target_heights'].update(pelvis=150,thigh_near=215,thigh_far=205)
json.dump(d,open(mf,'w'),indent=1)
open(R+'3Q-THIGH-PELVIS-DEC25.md','w').write('# 3Q thigh + pelvis pieces\n\nNew upper-leg thigh pieces rounded both ends, clean alpha drawn separate; new pelvis without thigh baked into image. Placed/scaled computed front+side, hands/whole legs swapped correct. Proof neutral/movement. Verdict owed, NOT baked. Defects: thigh pieces plain/no knee cap (knee from whole leg below), pelvis belt duplicates torso belt area, front head interim.\n\n— Muse Cape (3Q thigh pelvis lane)\n')
print('done')
