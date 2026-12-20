import json, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw
import rig
ROOT=os.path.dirname(os.path.abspath(__file__))
# GP overlays from turnaround front figure crop
ta=Image.open('/home/hatch/workspace/cape-afrobeatz-dec19/concept/afrobeatz-turnaround.webp').convert('RGB')
print('turnaround',ta.size)
front=ta.crop((0,int(ta.height*0.24),int(ta.width*0.27),int(ta.height*0.78)))
front=front.resize((560,1120))
front.save(f'{ROOT}/grease-pencil/turnaround-front.png')
a=np.asarray(front).astype(int)
ink=((a.mean(2)<90)).astype(np.uint8)*255
from scipy import ndimage
edge=ndimage.binary_dilation(ink>0,np.ones((3,3)))&~(ink>0)
full=front.copy(); d=ImageDraw.Draw(full)
ys,xs=np.where(edge); 
for y,x in zip(ys[::2],xs[::2]): d.point((x,y),fill=(0,220,255))
# shadow zones orange where dark grey
sh=(a.mean(2)>30)&(a.mean(2)<110)
ys,xs=np.where(sh)
for y,x in zip(ys[::6],xs[::6]): d.point((x,y),fill=(255,140,0))
full.save(f'{ROOT}/grease-pencil/gp-full-linework.png')
skel=front.copy(); d=ImageDraw.Draw(skel)
pts={'neck':(280,330),'shoulder_r':(185,380),'shoulder_l':(375,380),'elbow_r':(150,560),'elbow_l':(410,560),'wrist_r':(145,720),'wrist_l':(415,720),'hip_r':(225,650),'hip_l':(335,650),'knee_r':(220,900),'knee_l':(340,900),'ankle_r':(215,1060),'ankle_l':(345,1060)}
for a1,b in [('neck','shoulder_r'),('neck','shoulder_l'),('shoulder_r','elbow_r'),('elbow_r','wrist_r'),('shoulder_l','elbow_l'),('elbow_l','wrist_l'),('neck','hip_r'),('neck','hip_l'),('hip_r','knee_r'),('knee_r','ankle_r'),('hip_l','knee_l'),('knee_l','ankle_l')]:
    d.line([pts[a1],pts[b]],fill=(255,0,255),width=4)
for k,(x,y) in pts.items(): d.ellipse([x-9,y-9,x+9,y+9],outline=(255,255,0),width=3)
skel.save(f'{ROOT}/grease-pencil/gp-skeleton.png')
comb=full.copy(); comb.alpha_composite(skel.convert('RGBA')) if False else None
# combined: full + skeleton lines redrawn
d=ImageDraw.Draw(full)
for a1,b in [('neck','shoulder_r'),('neck','shoulder_l'),('shoulder_r','elbow_r'),('elbow_r','wrist_r'),('shoulder_l','elbow_l'),('elbow_l','wrist_l'),('hip_r','knee_r'),('knee_r','ankle_r'),('hip_l','knee_l'),('knee_l','ankle_l')]:
    d.line([pts[a1],pts[b]],fill=(255,0,255),width=3)
full.save(f'{ROOT}/grease-pencil/gp-combined.png')
json.dump(pts,open(f'{ROOT}/grease-pencil/landmarks.json','w'),indent=1)
# gates
meta=json.load(open(f'{ROOT}/pieces/meta.json'))
gate={'border_alpha_max':max(v['border_alpha'] for v in meta.values()),
 'pieces':len(meta),'hand_canonical_w':rig.HAND_W,'mouth_canonical_w':rig.MOUTH_W,'eyes_canonical_w':rig.EYES_W,
 'chain_continuity':'scene-level toggle, exactly one state, gate checks gold pixels present iff chain=True',
 'poses':list(rig.POSES)}
# chain pixel check
for chain in [True,False]:
    img=np.asarray(rig.render({'chain':chain})).astype(int)
    gold=((img[:,:,0]>150)&(img[:,:,1]>100)&(img[:,:,2]<90)).sum()
    gate[f'gold_px_chain_{chain}']=int(gold)
gate['pass']=gate['border_alpha_max']==0 and gate['gold_px_chain_True']>2000 and gate['gold_px_chain_False']<200
json.dump(gate,open(f'{ROOT}/proof/gate-v1.json','w'),indent=1); print(gate)
# poses sheet + video rap performance with song mix
sheet=Image.new('RGBA',(1800,1400),(24,18,38,255))
for i,(n,p) in enumerate(rig.POSES.items()):
    sheet.alpha_composite(rig.render(p).resize((450,700)),((i%4)*450,(i//4)*700))
sheet.convert('RGB').save(f'{ROOT}/proof/poses-v1.jpg',quality=88)
os.makedirs(f'{ROOT}/frames',exist_ok=True)
seq=[('idle',6),('rap_point',6),('rap_open',6),('grab_mic',6),('laugh',6),('idle_nochain',6),('rap_point',6),('idle',6)]
idx=0
for name,hold in seq:
    base=dict(rig.POSES[name])
    for f in range(hold):
        p=dict(base); p['bob']=base.get('bob',0)-abs(math.sin(f/hold*math.pi))*8
        img=rig.render(p).resize((640,996))
        canvas=Image.new('RGB',(1280,720),(24,18,38))
        canvas.paste(img,((1280-463)//2,-180),img)
        d=ImageDraw.Draw(canvas); d.text((40,660),'AfroBeatz - Took All My Hoes',fill=(255,215,120))
        canvas.save(f'{ROOT}/frames/{idx:03d}.png'); idx+=1
subprocess.run(['ffmpeg','-y','-framerate','12','-i',f'{ROOT}/frames/%03d.png',
 '-i','/home/hatch/workspace/cape-afrobeatz-dec19/audio/took-all-my-hoes-mix.mp3',
 '-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-shortest',
 f'{ROOT}/renders/afrobeatz-rig-v1-proof.mp4'],check=True,capture_output=True)
print('video frames',idx)
