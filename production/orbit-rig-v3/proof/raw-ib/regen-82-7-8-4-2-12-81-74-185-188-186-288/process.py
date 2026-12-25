import json, os, hashlib
import numpy as np
from PIL import Image
base='proof/raw-ib/regen-82-7-8-4-2-12-81-74-185-188-186-288'
sheets=[
 ([82,7,8], f'{base}/media-generation-create-one-image-exactly-2400x-0-eec49d47-3838-451b-ab13-784ef9dfba75.webp'),
 ([4,2,12], f'{base}/media-generation-create-one-image-exactly-2400x-0-d08caf72-ebea-435d-a23b-f246dbfb8a57.webp'),
 ([81,74,185], f'{base}/media-generation-create-one-image-exactly-2400x-0-cb1afdab-46c6-4b4f-bcdc-1094a4fc0e90.webp'),
 ([188,186,288], f'{base}/media-generation-create-one-image-exactly-2400x-0-778b1599-7214-44a1-9ea1-eba840b4a928.webp'),
]
targets={t['ib']:t for t in json.load(open('proof/raw-ib/targets.json'))}
os.makedirs(f'{base}/staged',exist_ok=True)
def bbox(a):
 ys,xs=np.where(a>10); return [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
def ahash_alpha(im):
 a=np.array(im.convert('RGBA'))[:,:,3]
 small=np.array(Image.fromarray(a).resize((16,16)),dtype=float)
 return small>small.mean()
def ahash_white(im):
 im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im)
 g=np.array(bg.convert('L').resize((16,16)),dtype=float); return g>g.mean()
rows=[]
for ids,path in sheets:
 sheet=Image.open(path).convert('RGB')
 assert sheet.size==(2400,1200), sheet.size
 for j,ib in enumerate(ids):
  panel=sheet.crop((j*800,0,(j+1)*800,1200))  # exact crop only
  arr=np.array(panel).astype(int)
  r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
  key=(r-g>90)&(b-g>70)&(r>140)&(b>100)  # ONE magenta key, established signature
  rgba=np.dstack([np.array(panel), np.where(key,0,255).astype(np.uint8)])
  out=Image.fromarray(rgba,'RGBA')
  staged=f'{base}/staged/ib-{ib:03d}.png'; out.save(staged)
  a=rgba[:,:,3]; bb=bbox(a); w=bb[2]-bb[0]+1; h=bb[3]-bb[1]+1
  t=targets[ib]; anchors=[]
  for k in ('a_file','b_file'):
   ai=Image.open(t[k]).convert('RGBA'); ab=bbox(np.array(ai)[:,:,3])
   anchors.append({'file':t[k],'bbox':ab,'w':ab[2]-ab[0]+1,'h':ab[3]-ab[1]+1,'cx':(ab[0]+ab[2])/2,
                   'ahash_alpha_dist':int((ahash_alpha(out)!=ahash_alpha(ai)).sum()),
                   'ahash_white_dist':int((ahash_white(out)!=ahash_white(ai)).sum())})
  interp_h=(anchors[0]['h']+anchors[1]['h'])/2; interp_w=(anchors[0]['w']+anchors[1]['w'])/2
  interp_cx=(anchors[0]['cx']+anchors[1]['cx'])/2
  opaque=a>10
  # residual magenta-ish opaque (below key threshold) + cowl-ish mode
  resid=int((opaque&(r-g>60)&(b-g>50)&(r>100)).sum())
  edge=int(opaque[0,:].sum()+opaque[-1,:].sum()+opaque[:,0].sum()+opaque[:,-1].sum())
  rows.append({'ib':ib,'yaw_mid':t['yaw_mid'],'pitch_mid':t['pitch_mid'],'sheet':path,'panel':j,
   'staged':staged,'size':list(out.size),'bbox':bb,'w':w,'h':h,'cx':(bb[0]+bb[2])/2,
   'interp_w':interp_w,'interp_h':interp_h,'interp_cx':interp_cx,
   'h_ratio':round(h/interp_h,3),'w_ratio':round(w/interp_w,3),'cx_delta':round((bb[0]+bb[2])/2-interp_cx,1),
   'fill_bbox':round(float(opaque[bb[1]:bb[3]+1,bb[0]:bb[2]+1].mean()),4),
   'opaque_frac':round(float(opaque.mean()),4),'corners_alpha':[int(a[0,0]),int(a[0,-1]),int(a[-1,0]),int(a[-1,-1])],
   'edge_opaque':edge,'magenta_residue_opaque':resid,
   'sha256':hashlib.sha256(open(staged,'rb').read()).hexdigest()[:16],'anchors':anchors})
  print(ib,'bbox',bb,'w/h',w,h,'interp',interp_w,interp_h,'ratios',rows[-1]['w_ratio'],rows[-1]['h_ratio'],
        'cxd',rows[-1]['cx_delta'],'edge',edge,'resid',resid,'fill',rows[-1]['fill_bbox'],
        'ahashA/B alpha',anchors[0]['ahash_alpha_dist'],anchors[1]['ahash_alpha_dist'],
        'white',anchors[0]['ahash_white_dist'],anchors[1]['ahash_white_dist'])
json.dump(rows,open(f'{base}/qc-staged.json','w'),indent=1)
