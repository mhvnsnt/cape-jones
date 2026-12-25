import json, os, hashlib
import numpy as np
from PIL import Image
os.chdir('/home/hatch/workspace/cape-jones-rig')
base='proof/raw-ib/regen2-82-7-103-8-12-104-81-74-123-288-274-294'
sheets=[
 ([82,7,103], f'{base}/media-generation-create-one-image-exactly-2400x-0-a3b73bc9-547d-42cf-ac82-77f426fb3a05.webp'),
 ([8,12,104], f'{base}/media-generation-create-one-image-exactly-2400x-0-2aca0ea8-f386-4f08-9ad1-967d39d14df7.webp'),
 ([81,74,123], f'{base}/media-generation-create-one-image-exactly-2400x-0-4886d78e-660d-47cf-8be8-13486f5c9a9d.webp'),
 ([288,274,294], f'{base}/media-generation-create-one-image-exactly-2400x-0-5c86d7ef-2b66-4262-9498-fa2579f6026e.webp'),
]
targets={t['ib']:t for t in json.load(open('proof/raw-ib/targets.json'))}
os.makedirs(f'{base}/staged',exist_ok=True)
def bbox(a):
 ys,xs=np.where(a>10); return [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
def ahash_alpha(im):
 a=np.array(im.convert('RGBA'))[:,:,3]
 small=np.array(Image.fromarray(a).resize((16,16)),dtype=float); return small>small.mean()
def ahash_white(im):
 im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im)
 g=np.array(bg.convert('L').resize((16,16)),dtype=float); return g>g.mean()
rows=[]
for ids,path in sheets:
 sheet=Image.open(path).convert('RGB'); assert sheet.size==(2400,1200), sheet.size
 for j,ib in enumerate(ids):
  panel=sheet.crop((j*800,0,(j+1)*800,1200))  # exact crop only
  arr=np.array(panel).astype(int); r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
  key=(r-g>90)&(b-g>70)&(r>140)&(b>100)  # ONE magenta key only
  rgba=np.dstack([np.array(panel), np.where(key,0,255).astype(np.uint8)])
  out=Image.fromarray(rgba,'RGBA')
  staged=f'{base}/staged/ib-{ib:03d}.png'; out.save(staged)
  a=rgba[:,:,3]; bb=bbox(a); w=bb[2]-bb[0]+1; h=bb[3]-bb[1]+1
  t=targets[ib]; anchors=[]; anchor_ims=[]
  for k in ('a_file','b_file'):
   ai=Image.open(t[k]).convert('RGBA'); anchor_ims.append(ai); ab=bbox(np.array(ai)[:,:,3])
   anchors.append({'file':t[k],'label':t[k.replace('file','label')],'bbox':ab,'w':ab[2]-ab[0]+1,'h':ab[3]-ab[1]+1,'cx':(ab[0]+ab[2])/2,
    'ahash_alpha_dist':int((ahash_alpha(out)!=ahash_alpha(ai)).sum()),
    'ahash_white_dist':int((ahash_white(out)!=ahash_white(ai)).sum())})
  ab_dist=int((ahash_white(anchor_ims[0])!=ahash_white(anchor_ims[1])).sum())
  interp_h=(anchors[0]['h']+anchors[1]['h'])/2; interp_w=(anchors[0]['w']+anchors[1]['w'])/2; interp_cx=(anchors[0]['cx']+anchors[1]['cx'])/2
  opaque=a>10
  resid=int((opaque&(r-g>60)&(b-g>50)&(r>100)).sum())
  edge=int(opaque[0,:].sum()+opaque[-1,:].sum()+opaque[:,0].sum()+opaque[:,-1].sum())
  # cowl-ish mode: opaque pixels with 60<R<130,G<70,60<B<140
  cm=opaque&(r>60)&(r<140)&(g<80)&(b>60)&(b<150)
  cowl=[int(np.median(arr[:,:,i][cm])) if cm.sum()>50 else None for i in range(3)]
  margins=[bb[0],bb[1],799-bb[2],1199-bb[3]]
  rows.append({'ib':ib,'yaw_mid':t['yaw_mid'],'pitch_mid':t['pitch_mid'],'sheet':path,'panel':j,'staged':staged,
   'size':list(out.size),'bbox':bb,'margins_ltrb':margins,'w':w,'h':h,'cx':(bb[0]+bb[2])/2,
   'interp_w':interp_w,'interp_h':interp_h,'interp_cx':interp_cx,'h_ratio':round(h/interp_h,3),'w_ratio':round(w/interp_w,3),
   'cx_delta':round((bb[0]+bb[2])/2-interp_cx,1),'fill_bbox':round(float(opaque[bb[1]:bb[3]+1,bb[0]:bb[2]+1].mean()),4),
   'opaque_frac':round(float(opaque.mean()),4),'corners_alpha':[int(a[0,0]),int(a[0,-1]),int(a[-1,0]),int(a[-1,-1])],
   'edge_opaque':edge,'magenta_residue_opaque':resid,'cowl_median':cowl,'anchor_ab_ahash_white_dist':ab_dist,
   'sha256':hashlib.sha256(open(staged,'rb').read()).hexdigest()[:16],'anchors':anchors})
  print(ib,'bbox',bb,'marg',margins,'w/h',w,h,'interp',interp_w,interp_h,'ratios',rows[-1]['w_ratio'],rows[-1]['h_ratio'],
        'cxd',rows[-1]['cx_delta'],'edge',edge,'resid',resid,'cowl',cowl,'ahashW A/B/AB',anchors[0]['ahash_white_dist'],anchors[1]['ahash_white_dist'],ab_dist,
        'ahashA A/B',anchors[0]['ahash_alpha_dist'],anchors[1]['ahash_alpha_dist'])
json.dump(rows,open(f'{base}/qc-staged.json','w'),indent=1)
# strips A|NEW|B per sheet (proof only, scaled)
for si,(ids,path) in enumerate(sheets,1):
 strip=Image.new('RGB',(2400,340),(240,240,240))
 for j,ib in enumerate(ids):
  t=targets[ib]
  for k,im in enumerate([Image.open(t['a_file']).convert('RGBA'),Image.open(f'{base}/staged/ib-{ib:03d}.png'),Image.open(t['b_file']).convert('RGBA')]):
   small=im.resize((213,320)); strip.paste(small,(j*800+k*266+26,10),small)
 strip.save(f'{base}/strip-{si}.png')
print('strips done')
