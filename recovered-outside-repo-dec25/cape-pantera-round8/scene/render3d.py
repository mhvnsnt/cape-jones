import os,sys,subprocess
import numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0,os.path.expanduser('~/workspace/cape-pantera-100-dec18/laneA/tools'))
from render import Model
RASTER=os.path.expanduser('~/workspace/cape-pantera-round6/composite/work/raster')
KEY=np.array([-0.45,0.75,0.65]);KEY/=np.linalg.norm(KEY)
def decimate(model,grid=0.012):
 out=[]
 for pos,jj,ww,idx,col in model.prims:
  if len(pos)<60000:out.append((pos,jj,ww,idx,col));continue
  key=np.round(pos/grid).astype(np.int64)
  _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
  nidx=inv[idx];keep=(nidx[:,0]!=nidx[:,1])&(nidx[:,1]!=nidx[:,2])&(nidx[:,0]!=nidx[:,2])
  out.append((pos[first],jj[first],ww[first],nidx[keep],col[first]))
 model.prims=out;return model
CW,CH,SCALE=880,880,365.0
def render_figure(model,clip,t,yaw_deg=0.0):
 """Front camera; yaw rotates figure about Y. Returns RGBA 880 canvas, feet near bottom."""
 parts=model.skinned(clip,t)
 a=np.radians(yaw_deg);R=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
 # bounds for centering (percentile x, feet y)
 xs=[];ys=[]
 rot=[]
 for sp,idx,col in parts:
  rp=sp@R.T;rot.append((rp,idx,col));xs.append(rp[:,0]);ys.append(rp[:,1])
 x=np.concatenate(xs);y=np.concatenate(ys)
 cx=(np.percentile(x,1.5)+np.percentile(x,98.5))/2;ground=np.percentile(y,0.3)
 tris=[]
 for sp,idx,col in rot:
  v0=sp[idx[:,1]]-sp[idx[:,0]];v1=sp[idx[:,2]]-sp[idx[:,0]]
  fn=np.cross(v0,v1);nrm=np.zeros_like(sp)
  for k in range(3):np.add.at(nrm,idx[:,k],fn)
  nrm/=np.maximum(np.linalg.norm(nrm,axis=1,keepdims=True),1e-9)
  sx=CW/2+(sp[:,0]-cx)*SCALE;sy=(CH-100)-(sp[:,1]-ground)*SCALE;dep=sp[:,2]
  dif=np.clip(nrm@KEY,0,1);rim=np.power(1-np.abs(nrm[:,2]),2.5)
  amb=np.array([0.40,0.33,0.60]);keyc=np.array([0.98,0.95,1.06]);rimc=np.array([0.80,0.34,0.52])
  shade=amb+dif[:,None]*keyc*0.88+rim[:,None]*rimc*0.5
  shade*=np.where(nrm[:,2]<0,0.55,1.0)[:,None]
  vc=np.clip(col*shade,0,1)*255
  tv=np.stack([sx,sy,dep,vc[:,0],vc[:,1],vc[:,2]],axis=1).astype(np.float32)
  tris.append(tv[idx].reshape(-1,18))
 T=np.concatenate(tris).astype(np.float32)
 hdr=np.array([CW,CH,len(T)],dtype=np.int32)
 out=subprocess.run([RASTER],input=hdr.tobytes()+T.tobytes(),capture_output=True).stdout
 return Image.fromarray(np.frombuffer(out,np.uint8).reshape(CH,CW,4).copy(),'RGBA')
def toon(fig_rgba,name=''):
 f=fig_rgba.resize((550,550),Image.LANCZOS)
 a=np.asarray(f).astype(np.float32);rgb,alpha=a[...,:3],a[...,3]
 rgb=np.where(rgb>198,198+(rgb-198)*0.5,rgb)
 lum=rgb.mean(axis=2,keepdims=True);shadow=np.clip(1-lum/170,0,1)
 rgb[...,0]*=1-0.10*shadow[...,0];rgb[...,2]*=1+0.16*shadow[...,0]
 grey=rgb.mean(axis=2,keepdims=True);rgb=rgb*0.92+grey*0.08
 if name=='classic':
  r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
  m=((b>85)&(r>65)&(g<r*0.55)&(b>g*1.5)).astype(np.float32)
  tgt=np.stack([r*0.38+14,g*0.6,b*0.55+26],axis=2)
  rgb=rgb*(1-m[...,None]*0.85)+tgt*(m[...,None]*0.85)
 levels=8;l1=np.maximum(rgb.mean(axis=2),1.0)
 q=np.round(l1/255*(levels-1))/(levels-1)*255
 rgb=rgb*(1-0.55)+rgb*(q/l1)[...,None]*0.55
 lum2=ndimage.gaussian_filter(rgb.mean(axis=2),1.0)
 gx=ndimage.sobel(lum2,axis=1);gy=ndimage.sobel(lum2,axis=0)
 edge=np.clip((np.hypot(gx,gy)-260)/260,0,1)*(alpha>40)
 rgb=rgb*(1-edge[...,None]*0.55)+np.array([20,12,30])*(edge[...,None]*0.55)
 out=np.dstack([np.clip(rgb,0,255),alpha]).astype(np.uint8)
 fig=Image.fromarray(out,'RGBA')
 al=alpha>40;dil=ndimage.binary_dilation(al,iterations=2)
 contour=np.zeros((550,550,4),np.uint8);contour[dil]=[16,9,26,255]
 base=Image.fromarray(contour,'RGBA');base.alpha_composite(fig)
 return base
def facing_deg(model,clip,t,yaw_deg):
 """Chest facing screen angle: 0 = facing screen-right, 180 = screen-left.
 From shoulder line in posed verts joints via node worlds."""
 sys.path.insert(0,os.path.expanduser('~/workspace/cape-pantera-round7/pantera/tools'))
 from glbkit import load,worlds,sample_clip
 return None
