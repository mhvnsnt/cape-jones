import json,os,hashlib
import numpy as np
from PIL import Image
base='proof/raw-ib/ib82-12att-4sheets'
sheets=[f'{base}/media-generation-create-one-image-exactly-2400x-0-{h}.webp' for h in
 ['8ee62320-c9e9-49c6-b989-376473db0783','ed1985c3-78ee-43f3-9907-ff13db2b5974','cbfcd521-0f82-462a-83e3-3fb7a87d4275','d73c8876-64e6-4747-857d-d3fe06ff18ba']]
t=[x for x in json.load(open('proof/raw-ib/targets.json')) if x['ib']==82][0]
def bbox(a):
 ys,xs=np.where(a>10); return [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
def ahash(im,mode):
 im=im.convert('RGBA')
 if mode=='white':
  bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im); g=np.array(bg.convert('L').resize((16,16)),dtype=float)
 else:
  g=np.array(Image.fromarray(np.array(im)[:,:,3]).resize((16,16)),dtype=float)
 return g>g.mean()
anchors=[Image.open(t[k]).convert('RGBA') for k in ('a_file','b_file')]
ab_w=int((ahash(anchors[0],'white')!=ahash(anchors[1],'white')).sum())
ab_a=int((ahash(anchors[0],'alpha')!=ahash(anchors[1],'alpha')).sum())
rows=[]; att=0
os.makedirs(f'{base}/staged',exist_ok=True)
for si,path in enumerate(sheets,1):
 sheet=Image.open(path).convert('RGB'); assert sheet.size==(2400,1200),sheet.size
 for j in range(3):
  att+=1
  panel=sheet.crop((j*800,0,(j+1)*800,1200))  # exact crop only
  arr=np.array(panel).astype(int); r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
  key=(r-g>90)&(b-g>70)&(r>140)&(b>100)  # ONE magenta key only
  rgba=np.dstack([np.array(panel),np.where(key,0,255).astype(np.uint8)])
  out=Image.fromarray(rgba,'RGBA'); staged=f'{base}/staged/attempt-{att:02d}.png'; out.save(staged)
  a=rgba[:,:,3]; bb=bbox(a); w=bb[2]-bb[0]+1; h=bb[3]-bb[1]+1; opaque=a>10
  cm=opaque&(r>60)&(r<140)&(g<80)&(b>60)&(b<150)
  cowl=[int(np.median(arr[:,:,i][cm])) if cm.sum()>50 else None for i in range(3)]
  row=dict(attempt=att,sheet=si,panel=j,sheet_file=path,staged=staged,size=[800,1200],bbox=bb,
   margins_ltrb=[bb[0],bb[1],799-bb[2],1199-bb[3]],w=w,h=h,cx=(bb[0]+bb[2])/2,cy=(bb[1]+bb[3])/2,
   cx_delta_center=round((bb[0]+bb[2])/2-399.5,1),
   edge_opaque=int(opaque[0,:].sum()+opaque[-1,:].sum()+opaque[:,0].sum()+opaque[:,-1].sum()),
   magenta_residue_opaque=int((opaque&(r-g>60)&(b-g>50)&(r>100)).sum()),
   cowl_median=cowl,ahash_white_vs_a=int((ahash(out,'white')!=ahash(anchors[0],'white')).sum()),
   ahash_white_vs_b=int((ahash(out,'white')!=ahash(anchors[1],'white')).sum()),
   ahash_alpha_vs_a=int((ahash(out,'alpha')!=ahash(anchors[0],'alpha')).sum()),
   ahash_alpha_vs_b=int((ahash(out,'alpha')!=ahash(anchors[1],'alpha')).sum()),
   anchor_ab_ahash_white=ab_w,anchor_ab_ahash_alpha=ab_a,
   sha256=hashlib.sha256(open(staged,'rb').read()).hexdigest())
  rows.append(row)
  print(f"att{att:02d} s{si}p{j} bbox{bb} marg{row['margins_ltrb']} w/h{w}/{h} cxd{row['cx_delta_center']} edge{row['edge_opaque']} resid{row['magenta_residue_opaque']} cowl{cowl} ahW A/B/AB {row['ahash_white_vs_a']}/{row['ahash_white_vs_b']}/{ab_w} ahA {row['ahash_alpha_vs_a']}/{row['ahash_alpha_vs_b']}/{ab_a}")
json.dump(rows,open(f'{base}/qc-metrics.json','w'),indent=1)
# contact: anchors + 12 attempts, white bg, scaled proof only
cells=[('A y157.5',anchors[0])]+[(f"att{r['attempt']}",Image.open(r['staged'])) for r in rows]+[('B y168.75',anchors[1])]
cols=7; cw,ch=266,400; rows_n=2
contact=Image.new('RGB',(cols*cw,rows_n*ch),(255,255,255))
from PIL import ImageDraw
d=ImageDraw.Draw(contact)
for i,(lab,im) in enumerate(cells):
 x,y=(i%cols)*cw,(i//cols)*ch
 small=im.convert('RGBA').resize((240,360)); contact.paste(small,(x+13,y+30),small); d.text((x+10,y+8),lab,fill=(0,0,0))
contact.save(f'{base}/contact-anchors-12att.png')
print('contact',contact.size)
