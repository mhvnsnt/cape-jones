import json,os,hashlib
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-distinct-148-178-181-187'
GEN={148:'media-generation-create-one-single-panel-image-0-1dae9692-0abb-45c4-b90c-b7676f3b83d9.webp',
178:'media-generation-draw-a-single-new-animation-in-0-46de3433-b45b-47d2-9615-9b3fd3de52a5.webp',
181:'media-generation-one-single-panel-cartoon-frame-0-72ec199d-829c-415a-8d79-f65005075baa.webp',
187:'media-generation-create-one-single-panel-frame-0-a511f3a3-8e0d-4193-b675-1a6f47958b88.webp'}
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash_alpha(alpha):
 a=np.asarray(Image.fromarray((alpha>0).astype(np.uint8)*255).resize((16,16),Image.BOX),dtype=float)
 return (a>a.mean()).flatten()
def ahash_blackL(im):
 g=im.convert('RGBA'); bg=Image.new('RGBA',g.size,(0,0,0,255)); bg.alpha_composite(g)
 s=np.asarray(bg.convert('L').resize((16,16),Image.LANCZOS),dtype=float); return (s>s.mean()).flatten()
def ahash_magentaRGB(im):
 g=im.convert('RGBA'); bg=Image.new('RGBA',g.size,(255,0,255,255)); bg.alpha_composite(g)
 s=np.asarray(bg.convert('RGB').resize((16,16),Image.BILINEAR),dtype=float); return (s>s.mean()).flatten()
results=[]
for ib,name in GEN.items():
 im=Image.open(os.path.join(BASE,'gen',name)).convert('RGB')
 assert im.size==(800,1200),(ib,im.size)
 arr=np.asarray(im).astype(np.int16)
 key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
 rgba=np.dstack([np.asarray(im),np.where(key,0,255).astype(np.uint8)])
 out=Image.fromarray(rgba,'RGBA'); stage=f'{BASE}/staging/ib-{ib}.png'; out.save(stage)
 t=targets[ib]
 side={"cowl_target":[90,30,90],"source":"raw-alpha-drawn-inbetween","yaw":t['yaw_mid'],"pitch":t['pitch_mid'],
  "between":[t['a_label'],t['b_label']],"sources":[t['a_file'],t['b_file']],"resamples":0,
  "method":"generated-drawn in-between, identity/palette-by-prompt/scale locked, ONE magenta key, raw alpha untouched, NO palette/smooth/resample/warp/flood/crossfade",
  "palette":"cape-current","signed":"— Muse Cape (raw-alpha regen lane)"}
 json.dump(side,open(stage+'.gate.json','w'),indent=1)
 alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0); bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
 margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
 dists={}
 for label,fn in [('alphaBOX',lambda p: ahash_alpha(np.asarray(Image.open(p).convert('RGBA'))[:,:,3])),
                  ('blackL',lambda p: ahash_blackL(Image.open(p))),
                  ('magentaRGB',lambda p: ahash_magentaRGB(Image.open(p)))]:
  h=fn(stage); dists[label]=[int((h!=fn(os.path.join(ROOT,t['a_file']))).sum()),int((h!=fn(os.path.join(ROOT,t['b_file']))).sum())]
 r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
 pmask=(alpha>80)&(r>g+8)&(b>g+8)&(r<210)&(b<210)&(np.asarray(im).max(axis=2)>35)
 px=np.asarray(im)[pmask]; vals,counts=np.unique(px,axis=0,return_counts=True); mode=[int(x) for x in vals[counts.argmax()]]
 rec=dict(ib=ib,yaw_mid=t['yaw_mid'],pitch_mid=t['pitch_mid'],a_label=t['a_label'],b_label=t['b_label'],
  gen=f'proof/raw-ib/regen-distinct-148-178-181-187/gen/{name}',staging=f'proof/raw-ib/regen-distinct-148-178-181-187/staging/ib-{ib}.png',
  size=[800,1200],bbox=bbox,margins_ltrb=margins,center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],
  ahash16=dists,cowl_mode=mode,cowl_delta=[abs(mode[i]-[90,30,90][i]) for i in range(3)],
  sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest())
 results.append(rec); print(ib,'bbox',bbox,'margins',margins,'ahash',dists,'cowl',mode)
json.dump(results,open(f'{BASE}/qc-metric.json','w'),indent=1)
contact=Image.new('RGB',(1200,1600),(255,0,255))
for row,ib in enumerate([148,178,181,187]):
 for col,path in enumerate([f'{BASE}/refs/ib-{ib}-a-magenta.png',f'{BASE}/staging/ib-{ib}.png',f'{BASE}/refs/ib-{ib}-b-magenta.png']):
  im=Image.open(path).convert('RGBA'); im.thumbnail((390,390)); contact.paste(im,(col*400+5,row*400+5),im)
contact.save(f'{BASE}/contact.jpg',quality=92)
print('contact done')
