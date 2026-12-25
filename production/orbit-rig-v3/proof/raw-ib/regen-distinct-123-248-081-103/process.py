import json,os,hashlib,shutil,sys,glob
import numpy as np
from PIL import Image
ROOT=os.path.expanduser('~/workspace/cape-jones-rig')
BASE=f'{ROOT}/proof/raw-ib/regen-distinct-123-248-081-103'
targets={x['ib']:x for x in json.load(open(f'{ROOT}/proof/raw-ib/targets.json'))}
def ahash16_alpha(alpha):
 a=np.asarray(Image.fromarray((alpha>0).astype(np.uint8)*255).resize((16,16),Image.BOX),dtype=float)
 return (a>a.mean()).flatten()
def ahash16_white(im):
 im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im)
 g=np.asarray(bg.convert('L').resize((16,16),Image.BOX),dtype=float); return (g>g.mean()).flatten()
def anchor(p): return Image.open(os.path.join(ROOT,p)).convert('RGBA')
# args: ib:genfile pairs
results=[]
if os.path.exists(f'{BASE}/qc.json'): results=json.load(open(f'{BASE}/qc.json'))
for arg in sys.argv[1:]:
 ib_s,name=arg.split(':',1); ib=int(ib_s)
 im=Image.open(os.path.join(BASE,'gen',name)).convert('RGB')
 assert im.size==(800,1200),(ib,im.size)
 arr=np.asarray(im).astype(np.int16)
 key=(arr[:,:,0]>140)&(arr[:,:,1]<90)&(arr[:,:,2]>100)  # ONE magenta key only
 rgba=np.dstack([np.asarray(im),np.where(key,0,255).astype(np.uint8)])
 out=Image.fromarray(rgba,'RGBA')
 att=1+sum(1 for r in results if r['ib']==ib)
 stage=f'{BASE}/staging/ib-{ib:03d}-att{att}.png'; out.save(stage)
 shutil.copyfile(f'{ROOT}/assets/inbetween-raw/ib-{ib:03d}.png.gate.json',stage+'.gate.json')
 alpha=rgba[:,:,3]; ys,xs=np.where(alpha>0)
 bbox=[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
 margins=[bbox[0],bbox[1],800-bbox[2],1200-bbox[3]]
 A,B=anchor(targets[ib]['a_file']),anchor(targets[ib]['b_file'])
 hh=ahash16_alpha(alpha)
 da=int((hh!=ahash16_alpha(np.asarray(A)[:,:,3])).sum()); db=int((hh!=ahash16_alpha(np.asarray(B)[:,:,3])).sum())
 hw=ahash16_white(out); dwa=int((hw!=ahash16_white(A)).sum()); dwb=int((hw!=ahash16_white(B)).sum())
 ab=int((ahash16_alpha(np.asarray(A)[:,:,3])!=ahash16_alpha(np.asarray(B)[:,:,3])).sum())
 r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
 fringe=int(((alpha>0)&(r>100)&(g<120)&(b>80)&(r>g+40)&(b>g+20)).sum())
 corners=[list(map(int,im.getpixel(p))) for p in [(0,0),(799,0),(0,1199),(799,1199)]]
 rgb=np.asarray(im).astype(int)
 pmask=(alpha>80)&(rgb[:,:,0]>rgb[:,:,1]+8)&(rgb[:,:,2]>rgb[:,:,1]+8)&(rgb[:,:,0]<210)&(rgb[:,:,2]<210)&(rgb.max(axis=2)>35)
 px=rgb[pmask]; vals,counts=np.unique(px,axis=0,return_counts=True); mode=[int(x) for x in vals[counts.argmax()]] if len(px) else None
 # anchor interp bbox
 def abb(im2):
  yy,xx=np.where(np.asarray(im2)[:,:,3]>0); return [int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1]
 ba,bb2=abb(A),abb(B); interp=[(ba[i]+bb2[i])/2 for i in range(4)]
 rec=dict(ib=ib,attempt=att,yaw_mid=targets[ib]['yaw_mid'],pitch_mid=targets[ib]['pitch_mid'],
  a_label=targets[ib]['a_label'],b_label=targets[ib]['b_label'],gen=name,staging=os.path.relpath(stage,ROOT),
  size=[800,1200],bbox=bbox,width=bbox[2]-bbox[0],height=bbox[3]-bbox[1],margins_ltrb=margins,
  center=[(bbox[0]+bbox[2])/2,(bbox[1]+bbox[3])/2],interp_bbox=interp,
  ahash16_alpha_dist_a=da,ahash16_alpha_dist_b=db,ahash16_alpha_anchor_ab=ab,
  ahash16_white_dist_a=dwa,ahash16_white_dist_b=dwb,
  magenta_fringe_opaque_px=fringe,corners_rgb=corners,cowl_mode=mode,
  cowl_delta=[abs(mode[i]-[90,30,90][i]) for i in range(3)] if mode else None,
  sha256=hashlib.sha256(open(stage,'rb').read()).hexdigest(),
  metric_pass=bool(min(margins)>0 and da>2 and db>2))
 results.append(rec)
 print(ib,'att',att,'bbox',bbox,'margins',margins,'w/h',rec['width'],rec['height'],'interp',interp,
       'ahashA da/db/ab',da,db,ab,'ahashW',dwa,dwb,'fringe',fringe,'cowl',mode,'corners',corners,'metric',rec['metric_pass'])
 # strip A|new|B on white
 strip=Image.new('RGB',(1200,600),(255,255,255))
 for j,im2 in enumerate([A,out,B]):
  s=im2.resize((400,600)); strip.paste(s,(j*400,0),s)
 strip.save(f'{BASE}/strip-ib{ib:03d}-att{att}.png')
json.dump(results,open(f'{BASE}/qc.json','w'),indent=1)
