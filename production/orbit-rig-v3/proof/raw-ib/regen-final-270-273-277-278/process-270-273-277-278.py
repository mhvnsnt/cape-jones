import json,sys,os,shutil,hashlib
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-final-270-273-277-278'
ib=int(sys.argv[1]); raw=sys.argv[2]
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash(p_or_im):
    im=p_or_im if isinstance(p_or_im,Image.Image) else Image.open(p_or_im)
    im=im.convert('RGBA')
    bg=Image.new('RGBA',im.size,(40,40,50,255)); bg.alpha_composite(im)
    a=np.asarray(bg.convert('L').resize((16,16),Image.BOX),dtype=float)
    return (a>a.mean()).flatten()
im=Image.open(raw).convert('RGB'); print('raw size',im.size); assert im.size==(800,1200)
arr=np.asarray(im).astype(np.int16)
key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
rgba=np.dstack([np.asarray(im),np.where(key,0,255).astype(np.uint8)])
stage=f'{BASE}/staging/ib-{ib:03d}.png'
Image.fromarray(rgba,'RGBA').save(stage)
shutil.copy(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json',stage+'.gate.json')
alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0)
bbox=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)]
margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
hh=ahash(Image.fromarray(rgba,'RGBA'))
da=int((hh!=ahash(os.path.join(ROOT,targets[ib]['a_file']))).sum())
db=int((hh!=ahash(os.path.join(ROOT,targets[ib]['b_file']))).sum())
print(json.dumps(dict(ib=ib,raw=os.path.basename(raw),bbox=bbox,margins_ltrb=margins,center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],ahash16_dist_a=da,ahash16_dist_b=db,sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest())))
# strip a|candidate|b
sheet=Image.new('RGB',(600,300),(40,40,50))
for j,p in enumerate([os.path.join(ROOT,targets[ib]['a_file']),stage,os.path.join(ROOT,targets[ib]['b_file'])]):
    s=Image.open(p).convert('RGBA').resize((200,300)); sheet.paste(s,(j*200,0),s)
sheet.save(f'{BASE}/strip-{ib}.png')
