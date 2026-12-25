import json,hashlib,shutil,sys
import numpy as np
from PIL import Image
BASE='proof/raw-ib/regen-316-318-319-320'
targets={x['ib']:x for x in json.load(open('proof/raw-ib/targets.json'))}
def ahash(alpha):
 a=np.asarray(Image.fromarray((alpha>0).astype(np.uint8)*255).resize((16,16),Image.BOX),dtype=float); return a>a.mean()
# args: att ib genfile ib genfile
att=sys.argv[1]; pairs=[(int(sys.argv[i]),sys.argv[i+1]) for i in range(2,len(sys.argv),2)]
for ib,name in pairs:
 im=Image.open(f'{BASE}/gen/{name}').convert('RGB'); assert im.size==(800,1200),im.size
 arr=np.asarray(im).astype(np.int16); key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key
 rgba=np.dstack([np.asarray(im),np.where(key,0,255).astype(np.uint8)])
 stage=f'{BASE}/staging/ib-{ib:03d}-{att}.png'; Image.fromarray(rgba,'RGBA').save(stage)
 shutil.copy(f'assets/inbetween-raw/ib-{ib:03d}.png.gate.json',stage+'.gate.json')
 alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0); bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
 hh=ahash(alpha)
 da=int((hh!=ahash(np.asarray(Image.open(targets[ib]['a_file']).convert('RGBA'))[:,:,3])).sum())
 db=int((hh!=ahash(np.asarray(Image.open(targets[ib]['b_file']).convert('RGBA'))[:,:,3])).sum())
 print(ib,att,'bbox',bbox,'margins',[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]],'center',[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],'ahash',da,db,'sha',hashlib.sha256(open(stage,'rb').read()).hexdigest())
c=Image.new('RGB',(1200,400*len(pairs)),(255,0,255))
for r,(ib,name) in enumerate(pairs):
 for col,path in enumerate([f'{BASE}/refs/ib-{ib:03d}-a-magenta.png',f'{BASE}/staging/ib-{ib:03d}-{att}.png',f'{BASE}/refs/ib-{ib:03d}-b-magenta.png']):
  im=Image.open(path).convert('RGBA'); im.thumbnail((390,390)); c.paste(im,(col*400+5,r*400+5),im)
c.save(f'{BASE}/contact-{att}.jpg',quality=92)
