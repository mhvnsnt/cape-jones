from PIL import Image
import numpy as np, pathlib, hashlib, json
base=pathlib.Path.home()/"workspace/cape-jones-ep1-genready"
out=base/"frames"; out.mkdir(exist_ok=True)
def load(p): return Image.open(base/p).convert('RGB').resize((1280,720),Image.LANCZOS)
# grade board05 purple -> sodium orange, protect cowl region (scaled coords)
im=load('boards/cj-pl-05.png'); a=np.array(im).astype(np.float32)
r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
purple=(b>r+15)&(b>g+25)
nr=np.clip(b*0.95,0,200); ng=np.clip(r*1.25+8,0,150); nb=np.clip(g*0.7,0,70)
# darken sky a bit for night sodium look
out_a=a.copy()
out_a[:,:,0]=np.where(purple,nr,r); out_a[:,:,1]=np.where(purple,ng,g); out_a[:,:,2]=np.where(purple,nb,b)
# restore protected cowl/head region x 430-600 y 230-380 (1280x720 scale, Jones centre)
from PIL import ImageDraw
mask_img=Image.new('L',(1280,720),0); md=ImageDraw.Draw(mask_img)
md.polygon([(608,242),(642,242),(648,318),(638,348),(612,348),(602,318)],fill=255)
md.polygon([(612,360),(638,360),(625,388)],fill=255)
hm=np.array(mask_img)>0
was_purple=(b>r+15)&(b>g+25)
sel=hm&was_purple
violet=np.array([62,20,115],dtype=np.float32)
for c in range(3): out_a[:,:,c]=np.where(sel,violet[c],out_a[:,:,c])
graded=Image.fromarray(out_a.astype(np.uint8))
graded.save(out/'CJEP01-S03_start.png')
mapping={'CJEP01-S01_start':'boards/cj-pl-01.png','CJEP01-S01_end':'boards/cj-pl-02.png',
'CJEP01-S02_start':'boards/cj-pl-03.png','CJEP01-S02_end':'boards/cj-pl-04.png',
'CJEP01-S03_end':'boards/cj-pl-05.png','CJEP01-S04_start':'boards/cj-pl-06.png','CJEP01-S04_end':'boards/cj-pl-07.png'}
for name,src in mapping.items(): load(src).save(out/f'{name}.png')
# contact sheet frames
files=sorted(out.glob('*.png')); sheet=Image.new('RGB',(1280,720),(0,0,0))
for i,f in enumerate(files):
 t=Image.open(f); t.thumbnail((320,180)); sheet.paste(t,((i%4)*320,(i//4)*180))
sheet.save(base/'contact-frames.jpg',quality=88)
for f in files: print(f.name, hashlib.sha256(f.read_bytes()).hexdigest()[:16], f.stat().st_size)
